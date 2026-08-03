#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "anthropic>=0.69",
#   "openai>=1.60",
#   "google-genai>=1.0",
# ]
# ///
"""
Agentic loop between the critic prompt and the pivot-idea research prompt.

    AUDIT (critic model) -> APPLY (improver model) -> VERIFY (critic model) -> repeat

Each iteration is written to runs/critic-loop/<timestamp>/iter-NN/ so every score,
recommendation, patch, and prompt version is auditable and the loop is resumable.

The critic and the improver can run on different models and different providers:

    ./scripts/critic_loop.py \
      --critic-model anthropic:claude-opus-5 \
      --applier-model openai:gpt-5 \
      --target-score 88 --max-iterations 4 --max-minutes 90

Run `--help` for every knob, or put them in a TOML file and pass --config.

API keys come from the environment — ANTHROPIC_API_KEY, OPENAI_API_KEY, and
GEMINI_API_KEY (or GOOGLE_API_KEY) — and a .env in the project root is loaded
at startup without overriding variables already exported. See .env.example.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import time
import tomllib
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

REPO_ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Defaults
# ---------------------------------------------------------------------------

DEFAULTS: dict[str, Any] = {
    # models
    "critic_model": "anthropic:claude-opus-5",
    "applier_model": "anthropic:claude-opus-5",
    "critic_effort": "high",
    "applier_effort": "high",
    "critic_max_tokens": 32000,
    "applier_max_tokens": 64000,
    "no_thinking": False,
    # loop / score constraints
    "target_score": 85,
    "min_dimension": 3,
    "max_iterations": 6,
    "max_recs": 5,
    "stall_threshold": 2.0,
    "bloat_ratio": 1.5,
    "bloat_gain_per_1k": 2.0,
    "stop_on_regression": True,
    "revert_on_regression": True,
    "ignore_critic_halt": False,
    "verify": "each",  # each | final | never
    # time / cost constraints
    "max_minutes": 0.0,  # 0 = unlimited
    "request_timeout": 1800.0,
    "max_retries": 3,
    "max_cost_usd": 0.0,  # 0 = unlimited
    # inputs
    "prompt": "prompts/pivot-idea-research-prompt.md",
    "critic": "prompts/critic-research-prompt.md",
    "scorecard": "templates/scrappy-idea-scorecard.md",
    "brief": "templates/scrappy-idea-brief.md",
    "company_info": "company-info.md",
    "no_company_info": False,
    "sample_output": None,
    "include_sops": False,
    "sops_dir": "sops",
    # operating environment reported to the critic
    "env_target_llm": "Deep-research capable frontier model (ChatGPT Deep Research, Claude, Gemini)",
    "env_web": "YES",
    "env_internal_docs": "YES — company-info.md only",
    "env_budget": "N x 60 minutes of active research; N defaults to 3",
    "env_idea_count": "3 (N default)",
    "env_interactive": "NO — the run completes without human answers",
    "env_review": "Human reads the run summary, funnel, and finalist cards; selected finalists expand into the Scrappy Idea Brief",
    "notes": "",
    # output
    "runs_dir": "runs/critic-loop",
    "write_back": "best",  # best | final | none
    "audit_only": False,
    "dry_run": False,
    "verbose": False,
    "resume": None,
    "config": None,
}

# Anthropic list prices, USD per million tokens (skill cache date 2026-06-24).
# Add or override any model under [pricing] in your config file.
PRICING: dict[str, tuple[float, float]] = {
    "anthropic:claude-fable-5": (10.0, 50.0),
    "anthropic:claude-mythos-5": (10.0, 50.0),
    "anthropic:claude-opus-5": (5.0, 25.0),
    "anthropic:claude-opus-4-8": (5.0, 25.0),
    "anthropic:claude-opus-4-7": (5.0, 25.0),
    "anthropic:claude-opus-4-6": (5.0, 25.0),
    "anthropic:claude-sonnet-5": (3.0, 15.0),
    "anthropic:claude-sonnet-4-6": (3.0, 15.0),
    "anthropic:claude-haiku-4-5": (1.0, 5.0),
}

# Anthropic models that accept adaptive thinking + output_config.effort.
ANTHROPIC_ADAPTIVE = {
    "claude-fable-5",
    "claude-mythos-5",
    "claude-opus-5",
    "claude-opus-4-8",
    "claude-opus-4-7",
    "claude-opus-4-6",
    "claude-sonnet-5",
    "claude-sonnet-4-6",
}

OPENAI_REASONING_PREFIXES = ("gpt-5", "o1", "o3", "o4")


class LoopError(RuntimeError):
    """Fatal, operator-actionable loop failure."""


# ---------------------------------------------------------------------------
# Small utilities
# ---------------------------------------------------------------------------


def log(msg: str) -> None:
    print(msg, flush=True)


def warn(msg: str) -> None:
    print(f"warning: {msg}", file=sys.stderr, flush=True)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise LoopError(f"missing input file: {path}") from exc


def rel(path: Path) -> str:
    """Repo-relative path for display, falling back to the absolute one."""
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def load_dotenv(path: Path | None = None) -> None:
    """Populate os.environ from the project's .env, if one exists.

    Provider SDKs read their credentials straight from the environment
    (ANTHROPIC_API_KEY / OPENAI_API_KEY / GEMINI_API_KEY), so this runs before
    anything else. Real environment variables win over the file, which keeps
    `ANTHROPIC_API_KEY=... ./scripts/critic_loop.py` working as a one-off
    override.

    Deliberately minimal: KEY=value, one per line, optional `export` prefix,
    `#` comments, and single or double quotes around the value. No variable
    interpolation and no multi-line values.
    """
    path = path or REPO_ROOT / ".env"
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return
    except OSError as exc:
        warn(f"could not read {rel(path)}: {exc}")
        return

    loaded = 0
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].lstrip()
        key, sep, value = line.partition("=")
        key = key.strip()
        if not sep or not key:
            warn(f"{rel(path)}:{lineno}: ignoring line that is not KEY=value")
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        else:
            # Unquoted values end at an inline comment. Quote the value if it
            # genuinely contains " #".
            value = value.partition(" #")[0].rstrip()
        if key not in os.environ:
            os.environ[key] = value
            loaded += 1
    if loaded:
        log(f"loaded {loaded} variable(s) from {rel(path)}")


def word_count(text: str) -> int:
    return len(text.split())


def fmt_duration(seconds: float) -> str:
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h}h{m:02d}m{s:02d}s" if h else f"{m}m{s:02d}s"


def extract_tag(text: str, tag: str) -> str | None:
    m = re.search(rf"<{tag}>(.*?)</{tag}>", text, re.DOTALL)
    return m.group(1).strip() if m else None


def strip_code_fence(text: str) -> str:
    t = text.strip()
    m = re.match(r"^```[a-zA-Z0-9_-]*\n(.*)\n```$", t, re.DOTALL)
    return m.group(1) if m else t


def fill_block(text: str, tag: str, value: str) -> str:
    """Replace the body of <TAG>...</TAG>, appending the block if absent."""
    pattern = re.compile(rf"(<{tag}>)(.*?)(</{tag}>)", re.DOTALL)
    if not pattern.search(text):
        return f"{text}\n\n<{tag}>\n{value}\n</{tag}>\n"
    return pattern.sub(lambda m: f"{m.group(1)}\n{value}\n{m.group(3)}", text, count=1)


def extract_section(text: str, letter: str, next_letter: str) -> str | None:
    """Pull '## G. ...' up to '## H. ...' out of the critic's output."""
    start = re.search(rf"^#{{1,4}}\s*{letter}\.\s", text, re.MULTILINE)
    if not start:
        return None
    rest = text[start.start():]
    end = re.search(rf"^#{{1,4}}\s*{next_letter}\.\s", rest[1:], re.MULTILINE)
    return (rest[: end.start() + 1] if end else rest).strip()


# ---------------------------------------------------------------------------
# Provider layer
# ---------------------------------------------------------------------------


@dataclass
class SystemBlock:
    text: str
    cacheable: bool = False


@dataclass
class LLMResult:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0
    stop_reason: str | None = None
    model: str = ""
    seconds: float = 0.0

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


def parse_model_spec(spec: str) -> tuple[str, str]:
    if ":" in spec:
        provider, model = spec.split(":", 1)
        provider = provider.strip().lower()
    else:
        provider, model = "anthropic", spec
    if provider not in {"anthropic", "openai", "gemini"}:
        raise LoopError(
            f"unknown provider {provider!r} in {spec!r}; use anthropic:, openai:, or gemini:"
        )
    return provider, model.strip()


def _anthropic_call(
    model: str,
    system: list[SystemBlock],
    user: str,
    max_tokens: int,
    effort: str,
    timeout: float,
    verbose: bool,
) -> LLMResult:
    import anthropic

    client = anthropic.Anthropic(timeout=timeout, max_retries=0)

    last_cacheable = max(
        (i for i, b in enumerate(system) if b.cacheable), default=-1
    )
    system_param = []
    for i, block in enumerate(system):
        entry: dict[str, Any] = {"type": "text", "text": block.text}
        if i == last_cacheable:
            entry["cache_control"] = {"type": "ephemeral"}
        system_param.append(entry)

    messages = [{"role": "user", "content": user}]
    extra: dict[str, Any] = {}
    if model in ANTHROPIC_ADAPTIVE:
        extra["thinking"] = {"type": "adaptive"}
        extra["output_config"] = {"effort": effort}

    # Streaming is required at these max_tokens values; the SDK refuses
    # non-streaming requests it estimates will outlive the HTTP timeout.
    with client.messages.stream(
        model=model,
        max_tokens=max_tokens,
        system=system_param,
        messages=messages,
        **extra,
    ) as stream:
        if verbose:
            for chunk in stream.text_stream:
                sys.stderr.write(chunk)
                sys.stderr.flush()
            sys.stderr.write("\n")
        message = stream.get_final_message()

    if message.stop_reason == "refusal":
        detail = getattr(message, "stop_details", None)
        raise LoopError(
            f"{model} declined the request (stop_reason=refusal, "
            f"category={getattr(detail, 'category', None)})"
        )

    text = "".join(b.text for b in message.content if b.type == "text")
    u = message.usage
    return LLMResult(
        text=text,
        input_tokens=getattr(u, "input_tokens", 0) or 0,
        output_tokens=getattr(u, "output_tokens", 0) or 0,
        cache_read_tokens=getattr(u, "cache_read_input_tokens", 0) or 0,
        cache_write_tokens=getattr(u, "cache_creation_input_tokens", 0) or 0,
        stop_reason=message.stop_reason,
        model=message.model,
    )


def _anthropic_count_tokens(
    model: str, system: list[SystemBlock], user: str
) -> int | None:
    try:
        import anthropic

        client = anthropic.Anthropic()
        resp = client.messages.count_tokens(
            model=model,
            system=[{"type": "text", "text": b.text} for b in system],
            messages=[{"role": "user", "content": user}],
        )
        return resp.input_tokens
    except Exception as exc:  # pre-flight nicety only; never fatal
        warn(f"token count unavailable for {model}: {exc}")
        return None


def _openai_call(
    model: str,
    system: list[SystemBlock],
    user: str,
    max_tokens: int,
    effort: str,
    timeout: float,
    verbose: bool,
) -> LLMResult:
    from openai import OpenAI

    client = OpenAI(timeout=timeout, max_retries=0)
    instructions = "\n\n".join(b.text for b in system)

    kwargs: dict[str, Any] = {
        "model": model,
        "instructions": instructions,
        "input": user,
        "max_output_tokens": max_tokens,
    }
    if model.startswith(OPENAI_REASONING_PREFIXES):
        kwargs["reasoning"] = {"effort": "high" if effort in {"xhigh", "max"} else effort}

    try:
        resp = client.responses.create(**kwargs)
    except TypeError:
        kwargs.pop("reasoning", None)
        resp = client.responses.create(**kwargs)

    text = getattr(resp, "output_text", "") or ""
    u = getattr(resp, "usage", None)
    return LLMResult(
        text=text,
        input_tokens=getattr(u, "input_tokens", 0) or 0,
        output_tokens=getattr(u, "output_tokens", 0) or 0,
        stop_reason=getattr(resp, "status", None),
        model=getattr(resp, "model", model),
    )


def _gemini_call(
    model: str,
    system: list[SystemBlock],
    user: str,
    max_tokens: int,
    effort: str,
    timeout: float,
    verbose: bool,
) -> LLMResult:
    from google import genai
    from google.genai import types

    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    client = genai.Client(api_key=api_key) if api_key else genai.Client()

    config = types.GenerateContentConfig(
        system_instruction="\n\n".join(b.text for b in system),
        max_output_tokens=max_tokens,
    )
    resp = client.models.generate_content(model=model, contents=user, config=config)

    text = getattr(resp, "text", "") or ""
    u = getattr(resp, "usage_metadata", None)
    return LLMResult(
        text=text,
        input_tokens=getattr(u, "prompt_token_count", 0) or 0,
        output_tokens=getattr(u, "candidates_token_count", 0) or 0,
        model=model,
    )


PROVIDERS: dict[str, Callable[..., LLMResult]] = {
    "anthropic": _anthropic_call,
    "openai": _openai_call,
    "gemini": _gemini_call,
}


@dataclass
class Budget:
    deadline: float | None
    max_cost_usd: float
    pricing: dict[str, tuple[float, float]]
    spent_usd: float = 0.0
    tokens_in: int = 0
    tokens_out: int = 0

    def remaining_seconds(self) -> float | None:
        return None if self.deadline is None else self.deadline - time.monotonic()

    def time_exhausted(self) -> bool:
        rem = self.remaining_seconds()
        return rem is not None and rem <= 0

    def cost_exhausted(self) -> bool:
        return self.max_cost_usd > 0 and self.spent_usd >= self.max_cost_usd

    def record(self, spec: str, result: LLMResult) -> float:
        self.tokens_in += result.input_tokens + result.cache_read_tokens
        self.tokens_out += result.output_tokens
        price = self.pricing.get(spec)
        if not price:
            return 0.0
        cost = (
            (result.input_tokens + result.cache_read_tokens) / 1_000_000 * price[0]
            + result.output_tokens / 1_000_000 * price[1]
        )
        self.spent_usd += cost
        return cost


def call_model(
    spec: str,
    system: list[SystemBlock],
    user: str,
    *,
    max_tokens: int,
    effort: str,
    cfg: dict[str, Any],
    budget: Budget,
    label: str,
) -> LLMResult:
    provider, model = parse_model_spec(spec)
    timeout = float(cfg["request_timeout"])
    remaining = budget.remaining_seconds()
    if remaining is not None:
        timeout = max(60.0, min(timeout, remaining))

    if provider == "anthropic":
        counted = _anthropic_count_tokens(model, system, user)
        if counted:
            log(f"    input tokens (counted): {counted:,}")

    attempts = max(1, int(cfg["max_retries"]))
    last_exc: Exception | None = None
    for attempt in range(1, attempts + 1):
        started = time.monotonic()
        try:
            result = PROVIDERS[provider](
                model,
                system,
                user,
                max_tokens,
                effort,
                timeout,
                bool(cfg["verbose"]),
            )
        except LoopError:
            raise
        except Exception as exc:  # provider/transport errors
            last_exc = exc
            if attempt == attempts:
                break
            backoff = min(60.0, 2.0**attempt)
            warn(f"{label} attempt {attempt}/{attempts} failed ({exc}); retrying in {backoff:.0f}s")
            time.sleep(backoff)
            continue

        result.seconds = time.monotonic() - started
        if not result.text.strip():
            last_exc = LoopError(f"{label}: {spec} returned empty output")
            if attempt == attempts:
                break
            warn(f"{label} attempt {attempt}/{attempts} returned no text; retrying")
            continue

        cost = budget.record(spec, result)
        log(
            f"    {label} ok in {fmt_duration(result.seconds)} · "
            f"{result.input_tokens:,} in / {result.output_tokens:,} out"
            + (f" · ${cost:.2f}" if cost else "")
        )
        return result

    raise LoopError(f"{label}: {spec} failed after {attempts} attempt(s): {last_exc}")


# ---------------------------------------------------------------------------
# Prompt assembly
# ---------------------------------------------------------------------------

CRITIC_ADDENDUM = """\
# Operator addendum — automated improvement loop

This run is driven by a harness, not a human. Honour the following in addition to
everything above.

- Part 1's input blocks are supplied verbatim in the user message. Ignore the
  bracketed placeholder text printed inside them here.
- The loop state for this iteration is supplied in the user message. Use it.
- No human will answer a question mid-run. Where an input is missing, state the
  assumption and continue.
- Emit exactly the sections your mode requires, in order, with section K last.
- Then, after section K and as the very last thing in your response, emit one
  machine-parsed metrics block. It must be valid JSON, must use the keys below,
  and nothing may follow it.

<LOOP_METRICS>
```json
{
  "mode": "AUDIT | VERIFY",
  "iteration": 1,
  "total_score": 0,
  "dimension_scores": {"1": 0, "2": 0, "20": 0},
  "lowest_dimension": {"number": 0, "score": 0},
  "current_word_count": 0,
  "recommendation_ids": ["REC-1.1"],
  "stop_condition": null,
  "recommendation": "continue | halt | escalate-to-operator",
  "rationale": "one sentence"
}
```
</LOOP_METRICS>

`dimension_scores` must contain all twenty dimensions keyed "1" through "20".
`total_score` must equal their sum. `stop_condition` is null when none holds,
otherwise the condition number and name from Part 0. `recommendation_ids` lists
the IDs you advanced in section G (empty in VERIFY mode unless you raised new
ones to fix a regression).
"""

APPLIER_SYSTEM = """\
You are a precise prompt-patch implementer inside an automated prompt-improvement
loop. An adversarial critic has audited a deep-research prompt and produced
approved, paste-ready recommendations. Your only job is to apply them and return
the complete updated prompt.

## Rules

- Implement **only** the recommendations supplied below. Apply each
  `Replacement text` verbatim at the stated `Location`, and delete whatever the
  recommendation names under `Displaces`.
- Change nothing else. Preserve the exact wording, ordering, headings, tables,
  emphasis, and whitespace of every region no recommendation touches. Do not
  reformat, renumber, retitle, or tidy anything outside a recommendation's scope.
- If a recommendation cannot be applied exactly as written — its `Current text`
  does not appear verbatim, or its `Location` does not exist — do not improvise a
  substitute and do not apply a partial version. Skip it and record the reason.
- The prompt routes to SOP files by exact filename. Never rename or reword a
  filename reference.
- Keep the prompt internally consistent: if a recommendation changes a rule that
  is also stated elsewhere in the prompt, update the duplicate only when the
  recommendation says to, and flag the surviving inconsistency in the change log.
- Do not add commentary, TODOs, or editorial notes into the prompt itself.

## Output contract

Emit exactly these two blocks, in this order, with nothing before or after them.

<CHANGE_LOG>
For each recommendation: its ID, applied yes/no, what you edited, the before and
after text, and confirmation the replacement went in verbatim. For anything
skipped, say exactly why. Then note the word count before and after.
</CHANGE_LOG>

<UPDATED_RESEARCH_PROMPT>
The complete updated research prompt, from its first line to its last. Not a
diff, not an excerpt, not a summary. Do not wrap it in Markdown code fences.
</UPDATED_RESEARCH_PROMPT>
"""


def build_critic_system(cfg: dict[str, Any], critic_text: str) -> list[SystemBlock]:
    """Critic prompt verbatim + addendum. Both stable, so the prefix caches."""
    return [SystemBlock(critic_text), SystemBlock(CRITIC_ADDENDUM, cacheable=True)]


def build_critic_user(
    *,
    mode: str,
    iteration: int,
    cfg: dict[str, Any],
    inputs: dict[str, str],
    research_prompt: str,
    prior_findings: str,
    state: "LoopState",
) -> str:
    blocks = [f"<RESEARCH_PROMPT>\n{research_prompt}\n</RESEARCH_PROMPT>"]
    blocks.append(f"<SCORECARD>\n{inputs['scorecard']}\n</SCORECARD>")
    blocks.append(
        f"<IDEA_BRIEF_TEMPLATE>\n{inputs['brief']}\n</IDEA_BRIEF_TEMPLATE>"
    )
    blocks.append(
        f"<COMPANY_CONTEXT>\n{inputs.get('company') or 'NONE SUPPLIED'}\n</COMPANY_CONTEXT>"
    )
    blocks.append(
        f"<SAMPLE_OUTPUT>\n{inputs.get('sample') or 'NONE'}\n</SAMPLE_OUTPUT>"
    )
    if inputs.get("sops"):
        blocks.append(
            "<SUPPORTING_SOPS>\nThe research prompt routes to these SOP files by "
            "filename. They are supplied for reference; audit the research prompt, "
            f"not the SOPs.\n\n{inputs['sops']}\n</SUPPORTING_SOPS>"
        )
    blocks.append(
        f"<PRIOR_FINDINGS>\n{prior_findings or 'NONE'}\n</PRIOR_FINDINGS>"
    )

    env = "\n".join(
        [
            "## Intended operating environment",
            "",
            f"- Target LLM: {cfg['env_target_llm']}",
            f"- Web/deep-research access: {cfg['env_web']}",
            f"- Access to internal company documents: {cfg['env_internal_docs']}",
            f"- Expected research time or token budget: {cfg['env_budget']}",
            f"- Number of ideas requested: {cfg['env_idea_count']}",
            f"- Whether a human will answer any interactive pauses: {cfg['env_interactive']}",
            f"- Human review process after generation: {cfg['env_review']}",
        ]
    )

    notes = cfg["notes"] or (
        f"Recommend no more than {cfg['max_recs']} changes this iteration. "
        "Replacement text must be complete and paste-ready — a separate model "
        "applies it mechanically and will skip anything it cannot match verbatim."
    )

    loop_state = "\n".join(
        [
            "<LOOP_STATE>",
            f"mode: {mode}",
            f"iteration: {iteration}",
            f"target_score: {cfg['target_score']}",
            f"max_iterations: {cfg['max_iterations']}",
            f"previous_score: {state.previous_score if state.previous_score is not None else 'none'}",
            f"score_history: {state.score_history or 'none'}",
            f"applied_changes: {state.applied_changes or 'none'}",
            f"rejected_changes: {state.rejected_changes or 'none'}",
            f"deferred_changes: {state.deferred_changes or 'none'}",
            f"baseline_word_count: {state.baseline_word_count}",
            f"current_word_count: {word_count(research_prompt)}",
            f"notes: {notes}",
            "</LOOP_STATE>",
        ]
    )

    header = (
        f"Run mode **{mode}** for iteration {iteration}. "
        f"Target score {cfg['target_score']}/100 with no dimension below "
        f"{cfg['min_dimension']}."
    )
    return "\n\n".join([header, loop_state, env, "# Inputs", *blocks])


def build_applier_user(
    *,
    iteration: int,
    research_prompt: str,
    recommendations: str,
    audit_verdict: str,
) -> str:
    return "\n\n".join(
        [
            f"Iteration {iteration}. Apply the approved recommendations to the "
            "research prompt below and return the complete updated prompt.",
            f"<AUDIT_VERDICT>\n{audit_verdict}\n</AUDIT_VERDICT>",
            f"<APPROVED_RECOMMENDATIONS>\n{recommendations}\n</APPROVED_RECOMMENDATIONS>",
            f"<CURRENT_RESEARCH_PROMPT>\n{research_prompt}\n</CURRENT_RESEARCH_PROMPT>",
        ]
    )


# ---------------------------------------------------------------------------
# Metrics parsing
# ---------------------------------------------------------------------------


@dataclass
class Metrics:
    total_score: float
    dimension_scores: dict[str, float] = field(default_factory=dict)
    lowest_dimension: dict[str, Any] = field(default_factory=dict)
    current_word_count: int = 0
    recommendation_ids: list[str] = field(default_factory=list)
    stop_condition: str | None = None
    recommendation: str = "continue"
    rationale: str = ""

    @property
    def min_dimension(self) -> float | None:
        if self.dimension_scores:
            return min(self.dimension_scores.values())
        score = self.lowest_dimension.get("score") if self.lowest_dimension else None
        return float(score) if isinstance(score, (int, float)) else None


def parse_metrics(text: str) -> Metrics:
    raw = extract_tag(text, "LOOP_METRICS")
    payload = None
    if raw:
        try:
            payload = json.loads(strip_code_fence(raw))
        except json.JSONDecodeError:
            payload = None
    if payload is None:
        for block in reversed(re.findall(r"```json\s*(.*?)```", text, re.DOTALL)):
            try:
                candidate = json.loads(block)
            except json.JSONDecodeError:
                continue
            if isinstance(candidate, dict) and "total_score" in candidate:
                payload = candidate
                break
    if payload is None:
        m = re.search(r"(\d{1,3})\s*/\s*100", text)
        if not m:
            raise LoopError(
                "could not parse a score from the critic output "
                "(no <LOOP_METRICS> block and no NN/100 total)"
            )
        warn("no <LOOP_METRICS> block found; fell back to the NN/100 total")
        return Metrics(total_score=float(m.group(1)))

    dims = {
        str(k): float(v)
        for k, v in (payload.get("dimension_scores") or {}).items()
        if isinstance(v, (int, float))
    }
    stop = payload.get("stop_condition")
    return Metrics(
        total_score=float(payload.get("total_score") or 0),
        dimension_scores=dims,
        lowest_dimension=payload.get("lowest_dimension") or {},
        current_word_count=int(payload.get("current_word_count") or 0),
        recommendation_ids=[str(x) for x in (payload.get("recommendation_ids") or [])],
        stop_condition=None if stop in (None, "", "none", "null") else str(stop),
        recommendation=str(payload.get("recommendation") or "continue"),
        rationale=str(payload.get("rationale") or ""),
    )


# ---------------------------------------------------------------------------
# Loop state
# ---------------------------------------------------------------------------


@dataclass
class LoopState:
    run_dir: str = ""
    started_at: str = ""
    iteration: int = 0
    baseline_word_count: int = 0
    baseline_score: float | None = None
    previous_score: float | None = None
    score_history: list[float] = field(default_factory=list)
    applied_changes: list[str] = field(default_factory=list)
    rejected_changes: list[str] = field(default_factory=list)
    deferred_changes: list[str] = field(default_factory=list)
    best_score: float | None = None
    best_iteration: int = 0
    stop_reason: str = ""
    iterations: list[dict[str, Any]] = field(default_factory=list)
    tokens_in: int = 0
    tokens_out: int = 0
    spent_usd: float = 0.0

    def save(self, path: Path) -> None:
        path.write_text(json.dumps(asdict(self), indent=2) + "\n", encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "LoopState":
        return cls(**json.loads(path.read_text(encoding="utf-8")))


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="critic_loop.py",
        description="Run an agentic AUDIT -> APPLY -> VERIFY loop over the pivot-idea research prompt.",
    )

    g = p.add_argument_group("models")
    g.add_argument("--critic-model", help="provider:model that audits and verifies")
    g.add_argument("--applier-model", help="provider:model that applies recommendations")
    g.add_argument("--critic-effort", choices=["low", "medium", "high", "xhigh", "max"])
    g.add_argument("--applier-effort", choices=["low", "medium", "high", "xhigh", "max"])
    g.add_argument("--critic-max-tokens", type=int)
    g.add_argument("--applier-max-tokens", type=int)
    g.add_argument(
        "--no-thinking",
        action="store_true",
        default=None,
        help="omit adaptive thinking / effort even on models that support it",
    )

    g = p.add_argument_group("score constraints")
    g.add_argument("--target-score", type=float, help="stop once VERIFY reaches this /100")
    g.add_argument("--min-dimension", type=float, help="floor every dimension must clear")
    g.add_argument("--max-iterations", type=int)
    g.add_argument("--max-recs", type=int, help="cap on recommendations per iteration")
    g.add_argument("--stall-threshold", type=float, help="net gain under this twice = stall")
    g.add_argument("--bloat-ratio", type=float, help="stop above this multiple of baseline words")
    g.add_argument("--bloat-gain-per-1k", type=float, help="min score gain per 1,000 added words")
    g.add_argument("--stop-on-regression", action="store_true", default=None)
    g.add_argument("--no-stop-on-regression", dest="stop_on_regression", action="store_false")
    g.add_argument("--revert-on-regression", action="store_true", default=None)
    g.add_argument("--no-revert-on-regression", dest="revert_on_regression", action="store_false")
    g.add_argument(
        "--ignore-critic-halt",
        action="store_true",
        default=None,
        help="keep going even when the critic recommends halting",
    )
    g.add_argument("--verify", choices=["each", "final", "never"])

    g = p.add_argument_group("time and cost constraints")
    g.add_argument("--max-minutes", type=float, help="wall-clock budget for the whole loop (0 = none)")
    g.add_argument("--request-timeout", type=float, help="per-request timeout in seconds")
    g.add_argument("--max-retries", type=int)
    g.add_argument("--max-cost-usd", type=float, help="stop once estimated spend hits this (0 = none)")

    g = p.add_argument_group("inputs")
    g.add_argument("--prompt", help="research prompt to improve")
    g.add_argument("--critic", help="critic prompt")
    g.add_argument("--scorecard")
    g.add_argument("--brief", help="idea-brief template")
    g.add_argument("--company-info")
    g.add_argument("--no-company-info", action="store_true", default=None)
    g.add_argument("--sample-output", help="output from a real run of the research prompt")
    g.add_argument("--include-sops", action="store_true", default=None, help="attach sops/*.md as reference")
    g.add_argument("--sops-dir")
    g.add_argument("--notes", help="operator instruction passed into the loop state")

    g = p.add_argument_group("output")
    g.add_argument("--runs-dir")
    g.add_argument("--write-back", choices=["best", "final", "none"])
    g.add_argument("--audit-only", action="store_true", default=None, help="one AUDIT pass, no edits")
    g.add_argument("--dry-run", action="store_true", default=None, help="never modify --prompt in place")
    g.add_argument("--verbose", action="store_true", default=None, help="stream model output to stderr")
    g.add_argument("--resume", help="run directory to continue from")
    g.add_argument("--config", help="TOML file of the same settings")

    # argparse's own default rendering would print "None" for every flag,
    # because real defaults live in DEFAULTS so we can tell "unset" from
    # "explicitly set". Render them by hand instead.
    for action in p._actions:
        if action.dest in DEFAULTS and DEFAULTS[action.dest] not in (None, ""):
            suffix = f"(default: {DEFAULTS[action.dest]})"
            action.help = f"{action.help} {suffix}" if action.help else suffix
    return p


def load_config(argv: list[str] | None = None) -> dict[str, Any]:
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = dict(DEFAULTS)
    pricing = dict(PRICING)

    if args.config:
        path = Path(args.config)
        if not path.is_absolute():
            path = REPO_ROOT / path
        data = tomllib.loads(read_text(path))
        pricing.update(
            {k: (float(v[0]), float(v[1])) for k, v in (data.pop("pricing", {}) or {}).items()}
        )
        unknown = set(data) - set(DEFAULTS)
        if unknown:
            raise LoopError(f"unknown config keys: {', '.join(sorted(unknown))}")
        cfg.update(data)

    for key, value in vars(args).items():
        if value is not None:
            cfg[key] = value

    cfg["pricing"] = pricing
    return cfg


def resolve(cfg: dict[str, Any], key: str) -> Path | None:
    value = cfg.get(key)
    if not value:
        return None
    path = Path(value)
    return path if path.is_absolute() else REPO_ROOT / path


# ---------------------------------------------------------------------------
# Stop conditions
# ---------------------------------------------------------------------------


def evaluate_stops(
    cfg: dict[str, Any], state: LoopState, metrics: Metrics, words: int
) -> str | None:
    target = float(cfg["target_score"])
    floor = float(cfg["min_dimension"])
    min_dim = metrics.min_dimension

    if metrics.total_score >= target:
        if min_dim is None or min_dim >= floor:
            return f"1 target reached ({metrics.total_score:g} >= {target:g}, floor clear)"
        log(
            f"    total {metrics.total_score:g} clears target but dimension floor "
            f"is {min_dim:g} < {floor:g} — failing audit, loop continues"
        )

    history = state.score_history
    if len(history) >= 3:
        gains = [history[-1] - history[-2], history[-2] - history[-3]]
        if all(g < float(cfg["stall_threshold"]) for g in gains):
            return (
                f"3 stall (last two net gains {gains[1]:+g}, {gains[0]:+g} "
                f"< {cfg['stall_threshold']:g})"
            )

    if state.baseline_word_count and state.baseline_score is not None:
        ratio = words / state.baseline_word_count
        added = words - state.baseline_word_count
        if ratio > float(cfg["bloat_ratio"]) and added > 0:
            gain_per_1k = (metrics.total_score - state.baseline_score) / (added / 1000)
            if gain_per_1k < float(cfg["bloat_gain_per_1k"]):
                return (
                    f"6 bloat ceiling ({ratio:.2f}x baseline words, "
                    f"{gain_per_1k:+.1f} points per 1,000 added words)"
                )

    if not cfg["ignore_critic_halt"]:
        if metrics.recommendation.startswith("halt"):
            return f"critic recommends halt: {metrics.rationale or metrics.stop_condition or 'no reason given'}"
        if metrics.recommendation.startswith("escalate"):
            return f"critic escalates to operator: {metrics.rationale or 'no reason given'}"

    return None


# ---------------------------------------------------------------------------
# The loop
# ---------------------------------------------------------------------------


def gather_inputs(cfg: dict[str, Any]) -> dict[str, str]:
    inputs = {
        "scorecard": read_text(resolve(cfg, "scorecard")),  # type: ignore[arg-type]
        "brief": read_text(resolve(cfg, "brief")),  # type: ignore[arg-type]
    }

    company_path = resolve(cfg, "company_info")
    if cfg["no_company_info"]:
        inputs["company"] = ""
    elif company_path and company_path.exists():
        inputs["company"] = read_text(company_path)
        log(f"  company context: {rel(company_path)}")
    else:
        inputs["company"] = ""
        warn("no company-info.md — the critic will audit without company context")

    sample_path = resolve(cfg, "sample_output")
    if sample_path:
        inputs["sample"] = read_text(sample_path)
        log(f"  sample output: {sample_path}")
    else:
        inputs["sample"] = ""
        log("  sample output: none (static analysis only — supply one if you have a real run)")

    if cfg["include_sops"]:
        sops_dir = resolve(cfg, "sops_dir")
        chunks = []
        for sop in sorted((sops_dir or Path()).glob("research-*.md")):
            chunks.append(f"===== FILE: {sop.name} =====\n\n{read_text(sop)}")
        inputs["sops"] = "\n\n".join(chunks)
        log(f"  SOPs attached: {len(chunks)} files")
    else:
        inputs["sops"] = ""

    return inputs


def run(cfg: dict[str, Any]) -> int:
    prompt_path = resolve(cfg, "prompt")
    critic_path = resolve(cfg, "critic")
    assert prompt_path and critic_path

    critic_text = read_text(critic_path)
    research_prompt = read_text(prompt_path)

    if cfg["resume"]:
        run_dir = Path(cfg["resume"])
        if not run_dir.is_absolute():
            run_dir = REPO_ROOT / run_dir
        state = LoopState.load(run_dir / "state.json")
        latest = sorted(run_dir.glob("iter-*/prompt-after.md"))
        if latest:
            research_prompt = read_text(latest[-1])
            log(f"resuming from {rel(latest[-1])}")
        start_iteration = state.iteration + 1
    else:
        stamp = datetime.now().strftime("%Y-%m-%d-%H%M%S")
        run_dir = (resolve(cfg, "runs_dir") or REPO_ROOT / "runs") / stamp
        run_dir.mkdir(parents=True, exist_ok=True)
        state = LoopState(
            run_dir=str(run_dir),
            started_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            baseline_word_count=word_count(research_prompt),
        )
        (run_dir / "prompt-before.md").write_text(research_prompt, encoding="utf-8")
        serialisable = {k: v for k, v in cfg.items() if k != "pricing"}
        (run_dir / "config.json").write_text(
            json.dumps(serialisable, indent=2) + "\n", encoding="utf-8"
        )
        start_iteration = 1

    log(f"run directory: {rel(run_dir)}")
    log(f"critic:   {cfg['critic_model']} (effort {cfg['critic_effort']})")
    log(f"improver: {cfg['applier_model']} (effort {cfg['applier_effort']})")
    log(
        f"targets:  {cfg['target_score']:g}/100, every dimension >= "
        f"{cfg['min_dimension']:g}, <= {cfg['max_iterations']} iterations"
        + (f", <= {cfg['max_minutes']:g} min" if cfg["max_minutes"] else "")
        + (f", <= ${cfg['max_cost_usd']:g}" if cfg["max_cost_usd"] else "")
    )
    inputs = gather_inputs(cfg)

    if cfg["no_thinking"]:
        # Emptying the set is how the Anthropic provider decides not to send
        # thinking / output_config.effort at all.
        ANTHROPIC_ADAPTIVE.clear()

    budget = Budget(
        deadline=(time.monotonic() + cfg["max_minutes"] * 60) if cfg["max_minutes"] else None,
        max_cost_usd=float(cfg["max_cost_usd"]),
        pricing=cfg["pricing"],
        spent_usd=state.spent_usd,
    )
    critic_system = build_critic_system(cfg, critic_text)
    applier_system = [SystemBlock(APPLIER_SYSTEM, cacheable=True)]

    prior_findings = ""
    best_prompt = research_prompt
    started = time.monotonic()

    failed = False
    try:
        for iteration in range(start_iteration, int(cfg["max_iterations"]) + 1):
            state.iteration = iteration
            log(f"\n=== iteration {iteration} ===")

            if budget.time_exhausted():
                state.stop_reason = "7 time budget exhausted"
                break
            if budget.cost_exhausted():
                state.stop_reason = f"8 cost budget exhausted (${budget.spent_usd:.2f})"
                break

            iter_dir = run_dir / f"iter-{iteration:02d}"
            iter_dir.mkdir(parents=True, exist_ok=True)

            # ---- AUDIT -------------------------------------------------------
            log("  [AUDIT]")
            audit = call_model(
                cfg["critic_model"],
                critic_system,
                build_critic_user(
                    mode="AUDIT",
                    iteration=iteration,
                    cfg=cfg,
                    inputs=inputs,
                    research_prompt=research_prompt,
                    prior_findings=prior_findings,
                    state=state,
                ),
                max_tokens=int(cfg["critic_max_tokens"]),
                effort=cfg["critic_effort"],
                cfg=cfg,
                budget=budget,
                label="AUDIT",
            )
            (iter_dir / "audit.md").write_text(audit.text, encoding="utf-8")
            audit_metrics = parse_metrics(audit.text)
            (iter_dir / "audit-metrics.json").write_text(
                json.dumps(asdict(audit_metrics), indent=2) + "\n", encoding="utf-8"
            )

            words = word_count(research_prompt)
            if state.baseline_score is None:
                state.baseline_score = audit_metrics.total_score
            delta = (
                audit_metrics.total_score - state.previous_score
                if state.previous_score is not None
                else None
            )
            log(
                f"    score {audit_metrics.total_score:g}/100"
                + (f" ({delta:+g})" if delta is not None else "")
                + f" · lowest dimension {audit_metrics.min_dimension if audit_metrics.min_dimension is not None else '?'}"
                + f" · {words:,} words"
            )
            if not state.score_history or state.score_history[-1] != audit_metrics.total_score:
                state.score_history.append(audit_metrics.total_score)
            state.previous_score = audit_metrics.total_score
            if state.best_score is None or audit_metrics.total_score > state.best_score:
                state.best_score, state.best_iteration = audit_metrics.total_score, iteration
                best_prompt = research_prompt

            record: dict[str, Any] = {
                "iteration": iteration,
                "audit_score": audit_metrics.total_score,
                "audit_lowest_dimension": audit_metrics.min_dimension,
                "words_before": words,
                "recommendation_ids": audit_metrics.recommendation_ids,
            }

            stop = evaluate_stops(cfg, state, audit_metrics, words)
            if cfg["audit_only"]:
                stop = stop or "audit-only mode"
            if stop:
                state.stop_reason = stop
                state.iterations.append(record)
                log(f"  stopping: {stop}")
                break

            recommendations = extract_section(audit.text, "G", "H")
            if not recommendations or "REC-" not in recommendations:
                state.stop_reason = "5 diminishing returns (audit advanced no recommendations)"
                state.iterations.append(record)
                log(f"  stopping: {state.stop_reason}")
                break
            (iter_dir / "recommendations.md").write_text(recommendations, encoding="utf-8")

            # ---- APPLY -------------------------------------------------------
            if budget.time_exhausted():
                state.stop_reason = "7 time budget exhausted before APPLY"
                state.iterations.append(record)
                break

            log("  [APPLY]")
            applied = call_model(
                cfg["applier_model"],
                applier_system,
                build_applier_user(
                    iteration=iteration,
                    research_prompt=research_prompt,
                    recommendations=recommendations,
                    audit_verdict=extract_section(audit.text, "A", "B") or "",
                ),
                max_tokens=int(cfg["applier_max_tokens"]),
                effort=cfg["applier_effort"],
                cfg=cfg,
                budget=budget,
                label="APPLY",
            )
            (iter_dir / "apply.md").write_text(applied.text, encoding="utf-8")

            updated = extract_tag(applied.text, "UPDATED_RESEARCH_PROMPT")
            if not updated:
                raise LoopError(
                    "the improver returned no <UPDATED_RESEARCH_PROMPT> block; see "
                    f"{rel(iter_dir / 'apply.md')}"
                )
            updated = strip_code_fence(updated)
            new_words = word_count(updated)
            if new_words < words * 0.4:
                raise LoopError(
                    f"the improver returned {new_words:,} words against {words:,} before — "
                    "that is a truncation or a summary, not a patched prompt. Stopping "
                    f"rather than writing it. See {rel(iter_dir / 'apply.md')}"
                )

            change_log = extract_tag(applied.text, "CHANGE_LOG") or ""
            (iter_dir / "change-log.md").write_text(change_log, encoding="utf-8")
            (iter_dir / "prompt-after.md").write_text(updated, encoding="utf-8")
            previous_prompt = research_prompt
            research_prompt = updated
            state.applied_changes.extend(
                r for r in audit_metrics.recommendation_ids if r not in state.applied_changes
            )
            record["words_after"] = new_words
            log(f"    {words:,} -> {new_words:,} words ({new_words - words:+,})")

            prior_findings = "\n\n".join(
                [
                    f"## Iteration {iteration} audit — sections A and G",
                    extract_section(audit.text, "A", "B") or "",
                    recommendations,
                    f"## Iteration {iteration} change log from the implementer",
                    change_log,
                ]
            )

            # ---- VERIFY ------------------------------------------------------
            if cfg["verify"] == "never" or (
                cfg["verify"] == "final" and iteration < int(cfg["max_iterations"])
            ):
                state.iterations.append(record)
                continue
            if budget.time_exhausted():
                state.stop_reason = "7 time budget exhausted before VERIFY"
                state.iterations.append(record)
                break

            log("  [VERIFY]")
            verify = call_model(
                cfg["critic_model"],
                critic_system,
                build_critic_user(
                    mode="VERIFY",
                    iteration=iteration,
                    cfg=cfg,
                    inputs=inputs,
                    research_prompt=research_prompt,
                    prior_findings=prior_findings,
                    state=state,
                ),
                max_tokens=int(cfg["critic_max_tokens"]),
                effort=cfg["critic_effort"],
                cfg=cfg,
                budget=budget,
                label="VERIFY",
            )
            (iter_dir / "verify.md").write_text(verify.text, encoding="utf-8")
            verify_metrics = parse_metrics(verify.text)
            (iter_dir / "verify-metrics.json").write_text(
                json.dumps(asdict(verify_metrics), indent=2) + "\n", encoding="utf-8"
            )

            gain = verify_metrics.total_score - audit_metrics.total_score
            log(
                f"    score {verify_metrics.total_score:g}/100 ({gain:+g} vs this "
                f"iteration's audit) · lowest dimension "
                f"{verify_metrics.min_dimension if verify_metrics.min_dimension is not None else '?'}"
            )
            record["verify_score"] = verify_metrics.total_score
            record["verify_lowest_dimension"] = verify_metrics.min_dimension
            record["gain"] = gain
            state.score_history.append(verify_metrics.total_score)
            state.previous_score = verify_metrics.total_score
            prior_findings += (
                f"\n\n## Iteration {iteration} VERIFY result\n\n"
                + (extract_section(verify.text, "A", "B") or "")
                + "\n\n"
                + (extract_section(verify.text, "I", "J") or "")
            )

            if verify_metrics.total_score > (state.best_score or -1):
                state.best_score, state.best_iteration = verify_metrics.total_score, iteration
                best_prompt = research_prompt

            if gain < 0 and cfg["stop_on_regression"]:
                if cfg["revert_on_regression"]:
                    # best_prompt already points at the highest-scoring version seen,
                    # which the AUDIT pass above set to previous_prompt if this
                    # iteration's starting text was the best so far.
                    research_prompt = previous_prompt
                    log("    reverted this iteration's edits")
                    record["reverted"] = True
                state.stop_reason = (
                    f"4 regression ({audit_metrics.total_score:g} -> "
                    f"{verify_metrics.total_score:g})"
                )
                state.iterations.append(record)
                log(f"  stopping: {state.stop_reason}")
                break

            state.iterations.append(record)
            stop = evaluate_stops(cfg, state, verify_metrics, word_count(research_prompt))
            if stop:
                state.stop_reason = stop
                log(f"  stopping: {stop}")
                break
        else:
            state.stop_reason = f"2 iteration budget exhausted ({cfg['max_iterations']})"
    except LoopError as exc:
        # Flush state and the summary before surfacing the failure, so a
        # half-finished run is still auditable and resumable.
        state.stop_reason = f"aborted: {exc}"
        failed = True
        warn(str(exc))

    # ---- wrap up ---------------------------------------------------------
    state.tokens_in, state.tokens_out = budget.tokens_in, budget.tokens_out
    state.spent_usd = budget.spent_usd
    elapsed = time.monotonic() - started

    final_prompt = best_prompt if cfg["write_back"] == "best" else research_prompt
    (run_dir / "prompt-final.md").write_text(final_prompt, encoding="utf-8")

    wrote = "nothing"
    if (
        cfg["write_back"] != "none"
        and not cfg["dry_run"]
        and not cfg["audit_only"]
        and not failed
    ):
        if final_prompt != read_text(prompt_path):
            shutil.copyfile(prompt_path, run_dir / "prompt-original.md")
            prompt_path.write_text(final_prompt, encoding="utf-8")
            wrote = f"{rel(prompt_path)} ({cfg['write_back']} version)"

    state.save(run_dir / "state.json")
    write_summary(run_dir, cfg, state, elapsed, wrote)

    log("\n=== aborted ===" if failed else "\n=== done ===")
    log(f"stop reason: {state.stop_reason}")
    log(
        f"score: {state.baseline_score:g} -> "
        f"{state.score_history[-1] if state.score_history else '?'} "
        f"(best {state.best_score:g} at iteration {state.best_iteration})"
        if state.baseline_score is not None
        else "no score recorded"
    )
    log(
        f"spend: {state.tokens_in:,} in / {state.tokens_out:,} out"
        + (f" · ~${state.spent_usd:.2f}" if state.spent_usd else "")
        + f" · {fmt_duration(elapsed)}"
    )
    log(f"wrote: {wrote}")
    log(f"artifacts: {rel(run_dir / 'summary.md')}")
    if failed:
        log(f"resume with: --resume {rel(run_dir)}")
    return 1 if failed else 0


def write_summary(
    run_dir: Path, cfg: dict[str, Any], state: LoopState, elapsed: float, wrote: str
) -> None:
    rows = [
        "| Iter | Audit | Lowest dim | Words before | Words after | Verify | Gain | Recs |",
        "|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for it in state.iterations:
        rows.append(
            "| {i} | {a} | {ld} | {wb} | {wa} | {v} | {g} | {r} |".format(
                i=it["iteration"],
                a=f"{it['audit_score']:g}",
                ld=it.get("audit_lowest_dimension", "—"),
                wb=f"{it['words_before']:,}",
                wa=f"{it['words_after']:,}" if it.get("words_after") else "—",
                v=f"{it['verify_score']:g}" if it.get("verify_score") is not None else "—",
                g=f"{it['gain']:+g}" if it.get("gain") is not None else "—",
                r=", ".join(it.get("recommendation_ids") or []) or "—",
            )
        )

    summary = f"""# Critic-loop run {run_dir.name}

- Critic model: `{cfg['critic_model']}` (effort {cfg['critic_effort']})
- Improver model: `{cfg['applier_model']}` (effort {cfg['applier_effort']})
- Target: {cfg['target_score']:g}/100, every dimension >= {cfg['min_dimension']:g}
- Started: {state.started_at}
- Elapsed: {fmt_duration(elapsed)}
- Tokens: {state.tokens_in:,} in / {state.tokens_out:,} out{f" · estimated ${state.spent_usd:.2f}" if state.spent_usd else ""}
- Baseline: {state.baseline_score if state.baseline_score is not None else '?'}/100 at {state.baseline_word_count:,} words
- Best: {state.best_score if state.best_score is not None else '?'}/100 at iteration {state.best_iteration}
- Stop reason: {state.stop_reason}
- Written back: {wrote}

## Iterations

{chr(10).join(rows)}

## Score history

{state.score_history}

## Applied recommendations

{", ".join(state.applied_changes) or "none"}

## Files

Per iteration: `audit.md`, `audit-metrics.json`, `recommendations.md`, `apply.md`,
`change-log.md`, `prompt-after.md`, `verify.md`, `verify-metrics.json`.
Run level: `prompt-before.md`, `prompt-final.md`, `state.json`, `config.json`.

Resume this run with `--resume {rel(run_dir)}`.
"""
    (run_dir / "summary.md").write_text(summary, encoding="utf-8")


def main() -> int:
    try:
        load_dotenv()
        cfg = load_config()
        return run(cfg)
    except LoopError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\ninterrupted", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
