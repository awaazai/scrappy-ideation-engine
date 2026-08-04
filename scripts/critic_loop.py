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
Agentic loop between a critic prompt and the artifact it audits.

    AUDIT (critic model) -> APPLY (improver model) -> VERIFY (critic model) -> repeat

Two targets. `--target prompt` (the default) audits the pivot-idea research
prompt. `--target sops` audits the nine sops/research-*.md files as one bundled
artifact, with the research prompt supplied as read-only context so the critic
can check each SOP against the call site that invokes it.

Each iteration is written to runs/<loop>/<timestamp>/iter-NN/ so every score,
recommendation, patch, and artifact version is auditable and the loop is resumable.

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
    # The critic emits sections A-K, including four full-width tables and up to
    # five paste-ready REC blocks, and adaptive thinking is billed against the
    # same ceiling. 32k truncates mid-audit.
    "critic_max_tokens": 64000,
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
    # what is under audit: the research prompt, or the SOP set it delegates to
    "target": "prompt",
    # inputs
    "prompt": "prompts/pivot-idea-research-prompt.md",
    # Both of these are target-dependent. The values here are the ones for
    # --target prompt; --target sops swaps in its own unless you set them.
    "critic": "prompts/critic-research-prompt.md",
    "scorecard": "templates/scrappy-idea-scorecard.md",
    "brief": "templates/scrappy-idea-brief.md",
    "company_info": "company-info.md",
    "no_company_info": False,
    "sample_output": None,
    "include_sops": True,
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
    "redo_audit": False,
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

# Models where thinking runs even when the `thinking` param is omitted. On these,
# silence means adaptive-on, so turning thinking off requires an explicit
# {"type": "disabled"} — omitting the field is NOT the same as disabling it.
ANTHROPIC_THINKING_ON_BY_DEFAULT = {
    "claude-opus-5",
    "claude-sonnet-5",
    "claude-fable-5",
    "claude-mythos-5",
}

# Models that reject {"type": "disabled"} at any effort — thinking is always on.
ANTHROPIC_THINKING_ALWAYS_ON = {"claude-fable-5", "claude-mythos-5"}

# Models that reject disabled thinking above a given effort level.
ANTHROPIC_DISABLED_EFFORT_CAP = {"claude-opus-5": "high"}

EFFORT_ORDER = ["low", "medium", "high", "xhigh", "max"]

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

# Mutable so --no-thinking can empty it, the same way it empties
# ANTHROPIC_ADAPTIVE. A model matching nothing here gets no reasoning param.
OPENAI_REASONING_PREFIXES = ["gpt-5", "o1", "o3", "o4"]

# Set by --no-thinking. A flag rather than an emptied model set, because
# suppressing thinking now means sending something, not sending nothing.
NO_THINKING = False


def anthropic_thinking_config(model: str, effort: str) -> tuple[dict[str, Any], str | None]:
    """Build the thinking / output_config payload for one Anthropic request.

    Returns (extra, note). `note` is a human-readable caveat to log when the
    request could not honour --no-thinking exactly as asked."""
    extra: dict[str, Any] = {}
    if model not in ANTHROPIC_ADAPTIVE:
        return extra, None

    if not NO_THINKING:
        extra["thinking"] = {"type": "adaptive"}
        extra["output_config"] = {"effort": effort}
        return extra, None

    if model in ANTHROPIC_THINKING_ALWAYS_ON:
        # Sending {"type": "disabled"} is a 400 here; omitting it is the only
        # legal form, and thinking still runs.
        extra["output_config"] = {"effort": effort}
        return extra, f"{model} cannot disable thinking; running at effort {effort}"

    note = None
    cap = ANTHROPIC_DISABLED_EFFORT_CAP.get(model)
    if cap and EFFORT_ORDER.index(effort) > EFFORT_ORDER.index(cap):
        note = f"{model} rejects disabled thinking above {cap}; clamping effort {effort} -> {cap}"
        effort = cap

    # Explicit, not omitted: on the current models an absent `thinking` field
    # means adaptive-on, so silence would leave thinking running.
    extra["thinking"] = {"type": "disabled"}
    extra["output_config"] = {"effort": effort}
    return extra, note

# Below this much remaining wall clock, a full-size request cannot complete, so
# the loop stops cleanly instead of issuing one that is certain to time out.
MIN_VIABLE_SECONDS = 120.0


def _is_timeout(exc: BaseException) -> bool:
    name = type(exc).__name__.lower()
    return "timeout" in name or "timed out" in str(exc).lower()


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


def estimate_tokens(text: str) -> int:
    """Rough visible-token count. Only used to separate emitted text from
    reasoning where the provider does not report the split itself, so a
    ballpark is enough."""
    return round(len(text) / 3.6)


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


def bundle_files(paths: list[Path]) -> str:
    """Concatenate files into one artifact, delimited by filename.

    Same delimiter bundle.sh writes, so the model sees a format it already meets
    elsewhere in this repo, and a bundle can be eyeballed as a single document."""
    return "\n\n".join(
        f"===== FILE: {p.name} =====\n\n{read_text(p).strip()}\n" for p in paths
    )


BUNDLE_DELIM = re.compile(r"^=====\s*FILE:\s*(\S+?)\s*=====\s*$", re.MULTILINE)


def parse_bundle(text: str) -> dict[str, str]:
    """Split a delimited bundle back into {filename: content}.

    Structural problems raise rather than return a partial result: this is what
    stands between a malformed model response and nine overwritten SOP files."""
    matches = list(BUNDLE_DELIM.finditer(text))
    if not matches:
        raise LoopError(
            "the bundle contains no '===== FILE: name =====' delimiters, so it "
            "cannot be split back into files"
        )
    if text[: matches[0].start()].strip():
        raise LoopError(
            "the bundle has text before its first '===== FILE:' delimiter; that "
            "content belongs to no file and would be lost"
        )

    files: dict[str, str] = {}
    for i, m in enumerate(matches):
        name = m.group(1)
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[m.end() : end].strip()
        if name in files:
            raise LoopError(f"the bundle contains {name} twice")
        if not body:
            raise LoopError(f"the bundle's entry for {name} is empty")
        files[name] = body + "\n"
    return files


def check_bundle_update(before: str, after: str) -> dict[str, str]:
    """Parse an updated bundle and refuse it unless it is a patch of the original.

    The file set is fixed for the whole run. A rename detaches the file from
    every call site that routes to it by name; a dropped file disappears
    silently; a file that lost most of its words was summarised, not patched."""
    old = parse_bundle(before)
    new = parse_bundle(after)

    missing = sorted(set(old) - set(new))
    added = sorted(set(new) - set(old))
    if missing or added:
        raise LoopError(
            "the improver changed the file set, which is not allowed"
            + (f"; missing: {', '.join(missing)}" if missing else "")
            + (f"; unexpected: {', '.join(added)}" if added else "")
            + ". Files must never be added, dropped, or renamed."
        )

    for name, body in new.items():
        was, now = word_count(old[name]), word_count(body)
        if now < was * 0.4:
            raise LoopError(
                f"{name} came back at {now:,} words against {was:,} before — that "
                "is a truncation or a summary, not a patched file"
            )
        if old[name].lstrip().startswith("---") and not body.lstrip().startswith("---"):
            raise LoopError(f"{name} lost its frontmatter block")
    return new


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
    reasoning_tokens: int = 0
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
    extra, note = anthropic_thinking_config(model, effort)
    if note:
        warn(note)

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
    if model.startswith(tuple(OPENAI_REASONING_PREFIXES)):
        # Omitting `reasoning` does not disable it — the model falls back to its
        # own default, which is higher than "low". The floor is an explicit
        # "minimal", the same lesson as the Anthropic thinking field.
        level = "minimal" if NO_THINKING else effort
        if level in {"xhigh", "max"}:
            level = "high"
        kwargs["reasoning"] = {"effort": level}

    # Stream for the same reason the Anthropic adapter does: APPLY regenerates
    # the entire research prompt, so a single non-streaming request routinely
    # outlives the HTTP timeout and dies with "Request timed out" after having
    # done all the work.
    def _stream() -> Any:
        with client.responses.stream(**kwargs) as stream:
            if verbose:
                for event in stream:
                    if getattr(event, "type", "") == "response.output_text.delta":
                        sys.stderr.write(getattr(event, "delta", "") or "")
                        sys.stderr.flush()
                sys.stderr.write("\n")
            return stream.get_final_response()

    try:
        resp = _stream()
    except TypeError:
        kwargs.pop("reasoning", None)
        resp = _stream()

    text = getattr(resp, "output_text", "") or ""
    u = getattr(resp, "usage", None)
    details = getattr(u, "output_tokens_details", None)
    return LLMResult(
        text=text,
        input_tokens=getattr(u, "input_tokens", 0) or 0,
        output_tokens=getattr(u, "output_tokens", 0) or 0,
        reasoning_tokens=getattr(details, "reasoning_tokens", 0) or 0,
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


# ---------------------------------------------------------------------------
# Dry-run stubs
#
# --dry-run exercises everything except the network: config resolution, input
# loading, prompt assembly, response parsing, the stop-condition state machine
# and every artifact the run writes. The model layer is replaced by canned
# responses shaped exactly like the contract the critic prompt specifies, so a
# change that breaks parsing, section extraction or the loop's control flow
# fails here instead of after a paid audit.
# ---------------------------------------------------------------------------


def _stub_metrics_block(
    *, score: float, floor: int, words: int, recs: list[str], rationale: str
) -> str:
    """A <LOOP_METRICS> block matching what parse_metrics expects."""
    dims = {
        str(n): float(floor if n in (3, 4, 20) else min(5, floor + 1))
        for n in range(1, 21)
    }
    payload = {
        "total_score": score,
        "dimension_scores": dims,
        "lowest_dimension": {
            "number": 3,
            "name": "Problem-discovery methodology",
            "score": float(floor),
        },
        "current_word_count": words,
        "recommendation_ids": recs,
        "stop_condition": None,
        "recommendation": "continue",
        "rationale": rationale,
    }
    return (
        "<LOOP_METRICS>\n```json\n"
        + json.dumps(payload, indent=2)
        + "\n```\n</LOOP_METRICS>"
    )


def _stub_trajectory(iteration: int, label: str) -> tuple[float, int]:
    """Deterministic rising scores, so the loop terminates on a real stop
    condition rather than running out of iterations."""
    score = 62.0 + 6.0 * (iteration - 1) + (5.0 if label == "VERIFY" else 0.0)
    score = min(score, 92.0)
    return score, (2 if score < 75 else 3)


def _stub_audit(iteration: int, label: str, words: int) -> str:
    score, floor = _stub_trajectory(iteration, label)
    recs = [f"REC-{iteration}.{n}" for n in (1, 2)]
    body = [
        f"# A. Executive verdict\n\n**Total score: {score:g} / 100** "
        f"(stub {label.lower()} for iteration {iteration} — no model was called).\n\n"
        f"**Readiness: No.** This is dry-run output.",
        "# B. Dimension scores\n\n| # | Dimension | Score /5 |\n|---:|---|---:|\n"
        f"| 3 | Problem-discovery methodology | {floor} |",
        "# C. Mechanism inventory and verdicts\n\nStub.",
        "# D. Failure-mode results\n\nStub.",
        "# E. Path-trace results\n\nStub.",
        "# F. Contradictions and tensions\n\nStub.",
    ]
    if label == "AUDIT":
        body.append(
            "# G. Prioritized recommendations\n\n"
            + "\n\n".join(
                f"### {rid} — stub recommendation {n}\n\n"
                f"- **Dimensions affected:** 3\n"
                f"- **Severity:** High\n"
                f"- **Location:** stub\n"
                f"- **Replacement text:** stub\n"
                f"- **Word delta:** +0"
                for n, rid in enumerate(recs, 1)
            )
        )
        body.append("# H. Word budget\n\nStub.")
    else:
        body.append("# I. Regression report\n\nStub — no regressions.")
        recs = []
    body.append(
        "# K. Loop metrics\n\n"
        + _stub_metrics_block(
            score=score,
            floor=floor,
            words=words,
            recs=recs,
            rationale=f"dry-run stub {label.lower()}",
        )
    )
    return "\n\n".join(body) + "\n"


def _stub_apply(iteration: int, artifact: str, updated_tag: str) -> str:
    """Echo the artifact back with a marker, so the >=40% length guards pass and
    the word-delta, bundle-splitting and bloat arithmetic still get exercised."""
    updated = (
        artifact.rstrip()
        + f"\n\n<!-- dry-run iteration {iteration}: no edits were applied -->\n"
    )
    return (
        f"<CHANGE_LOG>\nDry run — REC-{iteration}.1 and REC-{iteration}.2 were not "
        "applied because no model was called.\n</CHANGE_LOG>\n\n"
        f"<{updated_tag}>\n{updated}\n</{updated_tag}>\n"
    )


def _dry_run_call(
    spec: str,
    system: list[SystemBlock],
    user: str,
    *,
    label: str,
    iteration: int,
    artifact_dir: Path | None,
) -> LLMResult:
    estimated_in = (sum(len(b.text) for b in system) + len(user)) // 4
    if artifact_dir is not None:
        dump = artifact_dir / f"request-{label.lower()}.md"
        dump.write_text(
            "\n\n".join(
                [f"# {label} request that would have been sent to {spec}", ""]
                + [
                    f"## system block {n}"
                    + (" (cacheable)" if b.cacheable else "")
                    + f"\n\n{b.text}"
                    for n, b in enumerate(system, 1)
                ]
                + ["## user\n\n" + user]
            ),
            encoding="utf-8",
        )
        log(f"    [dry run] wrote {rel(dump)}")

    # The critic and the improver wrap the artifact in different tags, and the
    # SOP audit carries the research prompt alongside the artifact — so the
    # artifact tags are tried first, in target order.
    artifact_under_test, updated_tag = "", "UPDATED_RESEARCH_PROMPT"
    for tag, updated in (
        ("SOP_SET", "UPDATED_SOP_SET"),
        ("CURRENT_SOP_SET", "UPDATED_SOP_SET"),
        ("RESEARCH_PROMPT", "UPDATED_RESEARCH_PROMPT"),
        ("CURRENT_RESEARCH_PROMPT", "UPDATED_RESEARCH_PROMPT"),
    ):
        found = extract_tag(user, tag)
        if found:
            artifact_under_test, updated_tag = found, updated
            break
    if not artifact_under_test:
        raise LoopError(
            f"[dry run] the assembled {label} payload contains no artifact block "
            "(<SOP_SET>, <CURRENT_SOP_SET>, <RESEARCH_PROMPT> or "
            "<CURRENT_RESEARCH_PROMPT>) — prompt assembly is broken"
        )

    if label == "APPLY":
        text = _stub_apply(iteration, artifact_under_test, updated_tag)
    else:
        text = _stub_audit(iteration, label, word_count(artifact_under_test))

    log(f"    [dry run] no request sent · ~{estimated_in:,} input tokens would have been")
    visible = estimate_tokens(text)
    return LLMResult(
        text=text,
        input_tokens=estimated_in,
        output_tokens=visible * 3,  # stand-in for a reasoning-heavy response
        reasoning_tokens=visible * 2,
        stop_reason="end_turn",
        model=f"dry-run:{spec}",
    )


@dataclass
class Budget:
    deadline: float | None
    max_cost_usd: float
    pricing: dict[str, tuple[float, float]]
    spent_usd: float = 0.0
    tokens_in: int = 0
    tokens_out: int = 0
    unpriced: set[str] = field(default_factory=set)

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
            # Silently returning 0 makes the run look cheaper than it was, and
            # --max-cost-usd stops counting this model entirely.
            if spec not in self.unpriced:
                self.unpriced.add(spec)
                warn(
                    f"no price for {spec}: its spend is missing from the run total "
                    "and from --max-cost-usd. Add it under [pricing] in your config."
                )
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
    iteration: int = 0,
    artifact_dir: Path | None = None,
) -> LLMResult:
    provider, model = parse_model_spec(spec)
    # A dry run swaps out the provider and the budget, but flows through the
    # rest of this function so retries, truncation handling, telemetry and
    # logging are all exercised rather than skipped.
    dry = bool(cfg["dry_run"])

    timeout = float(cfg["request_timeout"])
    remaining = budget.remaining_seconds()
    budget_clamped = False
    if not dry and remaining is not None and remaining < timeout:
        # The wall-clock budget is the binding constraint. Clamping to it keeps
        # --max-minutes honest, but below the floor the request cannot finish
        # and retrying only burns what is left.
        budget_clamped = True
        timeout = max(60.0, remaining)
        if remaining < MIN_VIABLE_SECONDS:
            raise LoopError(
                f"{label}: only {remaining:.0f}s of the --max-minutes budget remain, "
                f"which is not enough for a {max_tokens:,}-token request. Raise "
                "--max-minutes or lower --critic-max-tokens / --applier-max-tokens."
            )

    if provider == "anthropic" and not dry:
        # The pre-count is itself an API call, so it stays off the dry path.
        counted = _anthropic_count_tokens(model, system, user)
        if counted:
            log(f"    input tokens (counted): {counted:,}")

    def telemetry(**fields: Any) -> None:
        """Append one line per attempt, successful or not. Failed attempts cost
        wall clock and are billed by the provider, but are recorded nowhere
        else — which makes elapsed time impossible to reconcile against spend."""
        if artifact_dir is None:
            return
        line = {"label": label, "model": spec, "iteration": iteration, **fields}
        with (artifact_dir.parent / "calls.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(line) + "\n")

    attempts = max(1, int(cfg["max_retries"]))
    last_exc: Exception | None = None
    for attempt in range(1, attempts + 1):
        started = time.monotonic()
        try:
            result = (
                _dry_run_call(
                    spec, system, user,
                    label=label, iteration=iteration, artifact_dir=artifact_dir,
                )
                if dry
                else PROVIDERS[provider](
                    model,
                    system,
                    user,
                    max_tokens,
                    effort,
                    timeout,
                    bool(cfg["verbose"]),
                )
            )
        except LoopError:
            raise
        except Exception as exc:  # provider/transport errors
            last_exc = exc
            telemetry(
                attempt=attempt,
                seconds=round(time.monotonic() - started, 1),
                outcome="error",
                error=f"{type(exc).__name__}: {exc}"[:200],
            )
            if attempt == attempts:
                break
            if budget_clamped and _is_timeout(exc):
                # The deadline shortened the timeout, so the next attempt gets a
                # shorter one still. Retrying cannot succeed; it only spends
                # what is left of the budget.
                raise LoopError(
                    f"{label}: timed out after {timeout:.0f}s, which is all the "
                    "--max-minutes budget allowed. Not retrying — a second attempt "
                    "would get less time than the first. Raise --max-minutes."
                ) from exc
            backoff = min(60.0, 2.0**attempt)
            warn(f"{label} attempt {attempt}/{attempts} failed ({exc}); retrying in {backoff:.0f}s")
            time.sleep(backoff)
            continue

        result.seconds = time.monotonic() - started
        if not result.text.strip():
            last_exc = LoopError(f"{label}: {spec} returned empty output")
            telemetry(
                attempt=attempt,
                seconds=round(result.seconds, 1),
                outcome="empty",
                output_tokens=result.output_tokens,
                reasoning_tokens=result.reasoning_tokens,
            )
            if attempt == attempts:
                break
            warn(f"{label} attempt {attempt}/{attempts} returned no text; retrying")
            continue

        # Nothing is charged on a dry run: no tokens were actually spent.
        cost = 0.0 if dry else budget.record(spec, result)
        # A truncated response is not a short response: the trailing sections
        # the loop depends on (recommendations, <LOOP_METRICS>) are simply
        # absent, which downstream reads as "the critic had nothing to say".
        # Retrying at the same ceiling would truncate identically, so fail.
        truncated = result.stop_reason in ("max_tokens", "incomplete", "length")
        # Output tokens include reasoning. Only OpenAI reports the split; for
        # Anthropic we can at best difference against a rough visible-token
        # estimate, so label that as an estimate rather than passing it off as
        # a measurement.
        if result.reasoning_tokens and result.output_tokens:
            share = f" ({result.reasoning_tokens / result.output_tokens:.0%} reasoning)"
        else:
            share = ""
        telemetry(
            attempt=attempt,
            seconds=round(result.seconds, 1),
            outcome="truncated" if truncated else "ok",
            input_tokens=result.input_tokens,
            cache_read_tokens=result.cache_read_tokens,
            output_tokens=result.output_tokens,
            reasoning_tokens=result.reasoning_tokens,
            visible_tokens_est=estimate_tokens(result.text),
            stop_reason=result.stop_reason,
            cost_usd=round(cost, 4),
            priced=dry or spec in budget.pricing,
        )
        log(
            f"    {label} {'TRUNCATED' if truncated else 'ok'} in "
            f"{fmt_duration(result.seconds)} · "
            f"{result.input_tokens:,} in / {result.output_tokens:,} out{share}"
            + (f" · ${cost:.2f}" if cost else "")
        )
        if truncated:
            raise LoopError(
                f"{label}: {spec} hit the {max_tokens:,}-token output ceiling and was "
                f"cut off mid-response (stop_reason={result.stop_reason}); its trailing "
                "sections are missing. Raise the matching *_max_tokens setting "
                "(critic_max_tokens / applier_max_tokens) and re-run. Note that "
                "extended-thinking tokens count against this ceiling."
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
- Audit only the artifact the user message names as under audit. Every other
  input block is read-only context.
- No human will answer a question mid-run. Where an input is missing, state the
  assumption and continue.
- The harness counts iterations, scores, stalls, regressions and growth itself,
  and applies those stop conditions without your help. Never set `halt` or
  `escalate-to-operator` for one of them, and never on a prediction about what a
  later pass might score. `halt` means there is nothing left worth doing now;
  `escalate-to-operator` means a blocker exists **now** that editing this
  artifact cannot fix. Anything conditional on a future result is not either of
  those — advance your recommendations, set `continue`, and say what you would
  want decided in the section that carries findings the loop does not apply.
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

SOPS_APPLIER_SYSTEM = """\
You are a precise patch implementer inside an automated improvement loop. An
adversarial critic has audited a set of research SOP files — supplied to you as
one bundle, each file introduced by a `===== FILE: name.md =====` delimiter —
and produced approved, paste-ready recommendations. Your only job is to apply
them and return the complete updated bundle.

## Rules

- Implement **only** the recommendations supplied below. Each names a `File`;
  apply its `Replacement text` verbatim at the stated `Location` inside that file
  and nowhere else, and delete whatever the recommendation names under
  `Displaces`.
- Change nothing else. Preserve the exact wording, ordering, headings, tables,
  emphasis, and whitespace of every file and every region no recommendation
  touches. Do not reformat, renumber, retitle, harmonise, or tidy anything
  outside a recommendation's scope.
- Return **every** file from the input bundle, in the same order, each under a
  `===== FILE: name.md =====` delimiter reproduced character for character. Never
  add a file, drop a file, rename a file, or alter a file's frontmatter `name:`
  field — the research prompt routes to these files by exact filename, so a
  rename silently detaches the SOP from every call site.
- If a recommendation cannot be applied exactly as written — its `Current text`
  does not appear verbatim in the named file, or its `Location` does not exist —
  do not improvise a substitute and do not apply a partial version. Skip it and
  record the reason.
- These files are deliberately compressed. Apply the replacement text as given;
  do not expand, elaborate, or add transitions around it.
- Do not add commentary, TODOs, or editorial notes into the files themselves.

## Output contract

Emit exactly these two blocks, in this order, with nothing before or after them.

<CHANGE_LOG>
For each recommendation: its ID, the file, applied yes/no, what you edited, the
before and after text, and confirmation the replacement went in verbatim. For
anything skipped, say exactly why. Then note the per-file word count before and
after, and confirm the file set is unchanged.
</CHANGE_LOG>

<UPDATED_SOP_SET>
The complete updated bundle, from the first delimiter to the last file's last
line. Not a diff, not an excerpt, not only the files you changed. Do not wrap it
in Markdown code fences.
</UPDATED_SOP_SET>
"""


@dataclass(frozen=True)
class Target:
    """What this run audits, and the tags and defaults that go with it."""

    name: str
    noun: str  # how the critic user message refers to it
    artifact_tag: str  # wraps the artifact in the AUDIT/VERIFY message
    current_tag: str  # wraps it in the APPLY message
    updated_tag: str  # what the improver returns it in
    supplies: tuple[str, ...]  # every artifact block this target puts in the message
    applier_system: str
    defaults: dict[str, Any]  # overrides applied unless the operator set them


TARGETS: dict[str, Target] = {
    "prompt": Target(
        name="prompt",
        noun="research prompt",
        artifact_tag="RESEARCH_PROMPT",
        current_tag="CURRENT_RESEARCH_PROMPT",
        updated_tag="UPDATED_RESEARCH_PROMPT",
        supplies=("RESEARCH_PROMPT",),
        applier_system=APPLIER_SYSTEM,
        defaults={},
    ),
    "sops": Target(
        name="sops",
        noun="SOP set",
        artifact_tag="SOP_SET",
        current_tag="CURRENT_SOP_SET",
        updated_tag="UPDATED_SOP_SET",
        # The research prompt rides along as the read-only caller.
        supplies=("SOP_SET", "RESEARCH_PROMPT"),
        applier_system=SOPS_APPLIER_SYSTEM,
        defaults={
            "critic": "prompts/critic-sops-prompt.md",
            "runs_dir": "runs/sop-critic-loop",
            # They are the artifact; attaching them again as reference would
            # duplicate 3,600 words and blur what is under audit.
            "include_sops": False,
            # Looser than the prompt target's 1.5x on purpose: an SOP earns its
            # words with named retrieval paths and required derivations, which
            # are bulky and are the whole point. The critic prompt's density
            # test does the discriminating; this is only a runaway backstop.
            "bloat_ratio": 1.6,
        },
    ),
}


def sop_paths(cfg: dict[str, Any]) -> list[Path]:
    sops_dir = resolve(cfg, "sops_dir")
    paths = sorted((sops_dir or Path()).glob("research-*.md"))
    if not paths:
        raise LoopError(f"no research-*.md files under {rel(sops_dir or Path())}")
    return paths


def load_artifact(cfg: dict[str, Any], target: Target) -> str:
    """Read whatever this run audits, as one string."""
    if target.name == "sops":
        return bundle_files(sop_paths(cfg))
    return read_text(resolve(cfg, "prompt"))  # type: ignore[arg-type]


def write_artifact(cfg: dict[str, Any], target: Target, text: str) -> str:
    """Write it back, and describe what was written."""
    if target.name == "sops":
        paths = {p.name: p for p in sop_paths(cfg)}
        files = check_bundle_update(bundle_files(list(paths.values())), text)
        for name, body in files.items():
            paths[name].write_text(body, encoding="utf-8")
        return f"{len(files)} files in {rel(resolve(cfg, 'sops_dir') or Path())}/"
    path = resolve(cfg, "prompt")
    assert path
    path.write_text(text, encoding="utf-8")
    return rel(path)


def build_critic_system(cfg: dict[str, Any], critic_text: str) -> list[SystemBlock]:
    """Critic prompt verbatim + addendum. Both stable, so the prefix caches."""
    return [SystemBlock(critic_text), SystemBlock(CRITIC_ADDENDUM, cacheable=True)]


def build_critic_user(
    *,
    mode: str,
    iteration: int,
    cfg: dict[str, Any],
    target: Target,
    inputs: dict[str, str],
    artifact: str,
    prior_findings: str,
    state: "LoopState",
) -> str:
    blocks = [
        f"<{target.artifact_tag}>\n{artifact}\n</{target.artifact_tag}>"
    ]
    if target.name == "sops":
        # The caller, not the artifact. Its call sites are what the SOPs are
        # judged against, so the audit is meaningless without it — but an edit
        # to it here would be silently discarded, since only sops/ is written
        # back.
        blocks.append(
            "<RESEARCH_PROMPT>\nRead-only context: the governing prompt that "
            "invokes these SOPs by filename. Audit the SOP set against the "
            "demands it makes at each call site. Do not edit it; defects that "
            "belong to it go in section H2.\n\n"
            f"{inputs['research_prompt']}\n</RESEARCH_PROMPT>"
        )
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

    if target.name == "sops":
        sop_env = (
            "- How the SOPs reach the run: attached or concatenated alongside the "
            "research prompt, and read by the same model mid-run"
        )
    else:
        sop_env = "- Supporting SOP files the prompt routes to by filename: " + (
            "AVAILABLE at run time (supplied below in <SUPPORTING_SOPS>)"
            if inputs.get("sops")
            else "NOT available at run time"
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
            sop_env,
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
            f"current_word_count: {word_count(artifact)}",
            f"notes: {notes}",
            "</LOOP_STATE>",
        ]
    )

    header = (
        f"Run mode **{mode}** for iteration {iteration}. Under audit: the "
        f"{target.noun}, supplied below in <{target.artifact_tag}>. "
        f"Target score {cfg['target_score']}/100 with no dimension below "
        f"{cfg['min_dimension']}."
    )
    return "\n\n".join([header, loop_state, env, "# Inputs", *blocks])


def build_applier_user(
    *,
    iteration: int,
    target: Target,
    artifact: str,
    recommendations: str,
    audit_verdict: str,
) -> str:
    return "\n\n".join(
        [
            f"Iteration {iteration}. Apply the approved recommendations to the "
            f"{target.noun} below and return it complete.",
            f"<AUDIT_VERDICT>\n{audit_verdict}\n</AUDIT_VERDICT>",
            f"<APPROVED_RECOMMENDATIONS>\n{recommendations}\n</APPROVED_RECOMMENDATIONS>",
            f"<{target.current_tag}>\n{artifact}\n</{target.current_tag}>",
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
    # Halts and escalations the critic raised mid-iteration and the loop
    # completed the iteration anyway. Kept so the operator still sees them.
    deferred_stops: list[str] = field(default_factory=list)
    iterations: list[dict[str, Any]] = field(default_factory=list)
    tokens_in: int = 0
    tokens_out: int = 0
    spent_usd: float = 0.0

    def save(self, path: Path) -> None:
        path.write_text(json.dumps(asdict(self), indent=2) + "\n", encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "LoopState":
        return cls(**json.loads(path.read_text(encoding="utf-8")))


@dataclass
class PendingApply:
    """An iteration whose AUDIT succeeded but whose APPLY never landed."""

    iteration: int
    audit_text: str
    metrics: Metrics
    recommendations: str
    audited_prompt: str
    source: Path


def find_pending_apply(run_dir: Path) -> PendingApply | None:
    """Locate an iteration that bought an audit and then died before writing
    prompt-after.md. Its recommendations are already paid for; re-auditing
    would charge for the same work twice and discard them."""
    iter_dirs = sorted(d for d in run_dir.glob("iter-*") if d.is_dir())
    if not iter_dirs:
        return None
    last = iter_dirs[-1]
    if (last / "prompt-after.md").exists():
        return None  # APPLY completed; nothing stranded

    recs_file = last / "recommendations.md"
    audit_file = last / "audit.md"
    if not recs_file.exists() or not audit_file.exists():
        return None  # the audit itself never completed

    recommendations = read_text(recs_file)
    if "REC-" not in recommendations:
        return None

    try:
        iteration = int(last.name.split("-")[1])
    except (IndexError, ValueError):
        return None

    metrics_file = last / "audit-metrics.json"
    audit_text = read_text(audit_file)
    if metrics_file.exists():
        payload = json.loads(metrics_file.read_text(encoding="utf-8"))
        payload.pop("min_dimension", None)  # derived property, not a field
        metrics = Metrics(**payload)
    else:
        metrics = parse_metrics(audit_text)

    # The recommendations quote `Current text` verbatim, so they must be applied
    # to exactly the text that was audited — not to whatever the prompt file
    # holds now.
    previous = run_dir / f"iter-{iteration - 1:02d}" / "prompt-after.md"
    audited_from = previous if previous.exists() else run_dir / "prompt-before.md"
    if not audited_from.exists():
        return None

    return PendingApply(
        iteration=iteration,
        audit_text=audit_text,
        metrics=metrics,
        recommendations=recommendations,
        audited_prompt=read_text(audited_from),
        source=audited_from,
    )


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="critic_loop.py",
        description="Run an agentic AUDIT -> APPLY -> VERIFY loop over the research prompt or the SOP set.",
    )

    g = p.add_argument_group("target")
    g.add_argument(
        "--target",
        choices=sorted(TARGETS),
        help="what to audit: the research prompt, or sops/research-*.md as one "
        "bundle with the research prompt as read-only context. Selecting sops "
        "also switches --critic and --runs-dir unless you set them",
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
    g.add_argument(
        "--include-sops",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="attach sops/*.md as reference (use --no-include-sops to audit the "
        "prompt as if the SOPs are unavailable at run time)",
    )
    g.add_argument("--sops-dir")
    g.add_argument("--notes", help="operator instruction passed into the loop state")

    g = p.add_argument_group("output")
    g.add_argument("--runs-dir")
    g.add_argument("--write-back", choices=["best", "final", "none"])
    g.add_argument("--audit-only", action="store_true", default=None, help="one AUDIT pass, no edits")
    g.add_argument(
        "--dry-run",
        action="store_true",
        default=None,
        help="make no API calls: run the whole loop against canned responses to "
        "validate config, prompt assembly, parsing and stop conditions",
    )
    g.add_argument("--verbose", action="store_true", default=None, help="stream model output to stderr")
    g.add_argument("--resume", help="run directory to continue from")
    g.add_argument(
        "--redo-audit",
        action="store_true",
        default=None,
        help="on --resume, re-audit from scratch instead of reusing a completed "
        "audit whose recommendations were never applied",
    )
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
    explicit: set[str] = set()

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
        explicit |= set(data)

    for key, value in vars(args).items():
        if value is not None:
            cfg[key] = value
            explicit.add(key)

    target = TARGETS.get(str(cfg["target"]))
    if target is None:
        raise LoopError(
            f"unknown target {cfg['target']!r}; use one of {', '.join(sorted(TARGETS))}"
        )
    # A target carries its own critic, runs directory and length ceiling. They
    # are defaults, not overrides: anything the operator named on the command
    # line or in the config file wins.
    for key, value in target.defaults.items():
        if key not in explicit:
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
    cfg: dict[str, Any],
    state: LoopState,
    metrics: Metrics,
    words: int,
    *,
    phase: str = "verify",
    has_recs: bool = False,
) -> str | None:
    """Decide whether the loop stops here.

    `phase` is where in the iteration this is being asked. Score-driven
    conditions apply identically at both, but a stop the critic asks for is only
    binding at an iteration boundary — see the halt handling below."""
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

    if not cfg["ignore_critic_halt"] and metrics.recommendation.startswith(
        ("halt", "escalate")
    ):
        escalating = metrics.recommendation.startswith("escalate")
        verb = "escalates to operator" if escalating else "recommends halt"
        claimed = (metrics.stop_condition or "").strip()
        reason = metrics.rationale or claimed or "no reason given"

        # Stop conditions 1/2/3/4/6 are counted by the harness, which has the
        # real iteration number and score history; 5 and 7 are the critic's
        # judgement calls. Reaching this line means the countable ones were all
        # evaluated above and none fired, so a halt citing one of them is the
        # model mis-reading the loop state — do not obey it.
        number = re.match(r"\s*(\d)", claimed)
        if number and number.group(1) in {"1", "2", "3", "4", "6"}:
            warn(
                f"critic {verb} on condition {claimed!r}, but the harness counts "
                f"iteration {state.iteration} of {cfg['max_iterations']} at "
                f"{metrics.total_score:g}/{target:g} — that condition does not hold. "
                "Continuing; pass --ignore-critic-halt to silence this class of "
                "disagreement entirely."
            )
        elif phase == "audit" and has_recs:
            # An audit that advances recommendations and then asks to stop is
            # asking to throw away work already paid for. Whatever the critic
            # wants the operator to decide, it can be decided just as well one
            # APPLY and one VERIFY later — and then with a measured result
            # instead of a prediction about one. Deferred, not discarded: it is
            # re-raised at VERIFY if it still holds, and recorded either way.
            state.deferred_stops.append(f"iteration {state.iteration}: {verb} — {reason}")
            log(
                f"    critic {verb} mid-iteration ({reason}) — deferring the "
                "decision until this iteration's changes have been applied and "
                "verified"
            )
        else:
            return f"critic {verb}: {reason}"

    return None


# ---------------------------------------------------------------------------
# The loop
# ---------------------------------------------------------------------------


def gather_inputs(cfg: dict[str, Any], target: Target) -> dict[str, str]:
    inputs = {
        "scorecard": read_text(resolve(cfg, "scorecard")),  # type: ignore[arg-type]
        "brief": read_text(resolve(cfg, "brief")),  # type: ignore[arg-type]
    }

    if target.name == "sops":
        # Not optional here. An SOP is only as good as the call site that
        # invokes it, and the call sites live in the research prompt.
        prompt_path = resolve(cfg, "prompt")
        assert prompt_path
        inputs["research_prompt"] = read_text(prompt_path)
        log(f"  caller (read-only): {rel(prompt_path)}")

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

    if target.name == "sops":
        # The SOPs are the artifact, not reference material alongside it.
        inputs["sops"] = ""
    elif cfg["include_sops"]:
        paths = sorted((resolve(cfg, "sops_dir") or Path()).glob("research-*.md"))
        inputs["sops"] = bundle_files(paths)
        log(f"  SOPs attached: {len(paths)} files")
    else:
        inputs["sops"] = ""

    return inputs


def run(cfg: dict[str, Any]) -> int:
    target = TARGETS[str(cfg["target"])]
    critic_path = resolve(cfg, "critic")
    assert critic_path

    # A critic prompt declares an input block for every artifact it expects, so
    # a mismatch is detectable before spending anything. Pairing the wrong pair
    # is easy — --target with a --config that names a critic — and the result is
    # a full-price audit against the wrong contract.
    critic_text = read_text(critic_path)
    expects = {
        t.artifact_tag for t in TARGETS.values() if f"<{t.artifact_tag}>" in critic_text
    }
    if target.artifact_tag not in expects:
        raise LoopError(
            f"{rel(critic_path)} has no <{target.artifact_tag}> input block, so it "
            f"was not written to audit the {target.noun}. Point --critic at a "
            f"critic prompt that accepts <{target.artifact_tag}>, or change --target."
        )
    unsupplied = sorted(expects - set(target.supplies))
    if unsupplied:
        raise LoopError(
            f"{rel(critic_path)} expects "
            + ", ".join(f"<{t}>" for t in unsupplied)
            + f", which --target {target.name} never supplies. That critic belongs "
            "to another target."
        )
    artifact = load_artifact(cfg, target)

    pending: PendingApply | None = None

    if cfg["resume"]:
        run_dir = Path(cfg["resume"])
        if not run_dir.is_absolute():
            run_dir = REPO_ROOT / run_dir
        state = LoopState.load(run_dir / "state.json")
        latest = sorted(run_dir.glob("iter-*/prompt-after.md"))
        if latest:
            artifact = read_text(latest[-1])
            log(f"resuming from {rel(latest[-1])}")
        start_iteration = state.iteration + 1

        pending = find_pending_apply(run_dir)
        if pending:
            # Re-enter the aborted iteration rather than stepping past it, so
            # its half-finished work is either completed or properly redone.
            start_iteration = pending.iteration
            artifact = pending.audited_prompt
            n_recs = len(re.findall(r"^#{1,4}\s*REC-", pending.recommendations, re.MULTILINE))
            log(
                f"iteration {pending.iteration} aborted after its audit with "
                f"{n_recs} recommendation(s) never applied"
            )
            if cfg["redo_audit"]:
                log("  --redo-audit: discarding that audit and re-auditing from scratch")
                pending = None
            else:
                log(f"  reusing that audit; applying against {rel(pending.source)}")
                live = load_artifact(cfg, target)
                if live != pending.audited_prompt:
                    warn(
                        f"the {target.noun} has changed since that audit ran "
                        f"({word_count(live):,} words now vs "
                        f"{word_count(pending.audited_prompt):,} then). The "
                        "recommendations quote the audited text verbatim, so they are "
                        "applied to that, not to the current files. Use --redo-audit to "
                        "audit afresh instead."
                    )
    else:
        stamp = datetime.now().strftime("%Y-%m-%d-%H%M%S")
        run_dir = (resolve(cfg, "runs_dir") or REPO_ROOT / "runs") / stamp
        run_dir.mkdir(parents=True, exist_ok=True)
        state = LoopState(
            run_dir=str(run_dir),
            started_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            baseline_word_count=word_count(artifact),
        )
        (run_dir / "prompt-before.md").write_text(artifact, encoding="utf-8")
        serialisable = {k: v for k, v in cfg.items() if k != "pricing"}
        (run_dir / "config.json").write_text(
            json.dumps(serialisable, indent=2) + "\n", encoding="utf-8"
        )
        start_iteration = 1

    if start_iteration > int(cfg["max_iterations"]):
        raise LoopError(
            f"nothing to do: the next iteration to run is {start_iteration} but "
            f"--max-iterations is {cfg['max_iterations']}. Raise it to continue."
        )

    log(f"run directory: {rel(run_dir)}")
    log(
        f"auditing: the {target.noun} ({word_count(artifact):,} words) against "
        f"{rel(critic_path)}"
    )
    log(f"critic:   {cfg['critic_model']} (effort {cfg['critic_effort']})")
    log(f"improver: {cfg['applier_model']} (effort {cfg['applier_effort']})")
    log(
        f"targets:  {cfg['target_score']:g}/100, every dimension >= "
        f"{cfg['min_dimension']:g}, <= {cfg['max_iterations']} iterations"
        + (f", <= {cfg['max_minutes']:g} min" if cfg["max_minutes"] else "")
        + (f", <= ${cfg['max_cost_usd']:g}" if cfg["max_cost_usd"] else "")
    )
    if target.name == "sops" and cfg["include_sops"]:
        warn(
            "--include-sops is ignored with --target sops: the SOPs are the "
            "artifact under audit, not reference material beside it"
        )
    inputs = gather_inputs(cfg, target)

    if cfg["no_thinking"]:
        # On current Anthropic models an omitted `thinking` field means
        # adaptive-on, so this sets a flag that sends {"type": "disabled"}
        # explicitly rather than emptying the model set. OpenAI is the older
        # semantics: dropping the reasoning param is enough.
        global NO_THINKING
        NO_THINKING = True
        log("  reasoning minimised on both providers (--no-thinking)")
    else:
        for role, spec, eff in (
            ("critic", cfg["critic_model"], cfg["critic_effort"]),
            ("improver", cfg["applier_model"], cfg["applier_effort"]),
        ):
            prov, mdl = parse_model_spec(spec)
            applies = (prov == "anthropic" and mdl in ANTHROPIC_ADAPTIVE) or (
                prov == "openai" and mdl.startswith(tuple(OPENAI_REASONING_PREFIXES))
            )
            if not applies:
                warn(
                    f"--{'critic' if role == 'critic' else 'applier'}-effort {eff} "
                    f"has no effect on {spec}: that model takes no reasoning-effort "
                    "parameter, so it runs at its own default."
                )
            elif prov == "openai" and eff in {"xhigh", "max"}:
                warn(f"effort {eff} is clamped to 'high' for {spec}")

    budget = Budget(
        deadline=(time.monotonic() + cfg["max_minutes"] * 60) if cfg["max_minutes"] else None,
        max_cost_usd=float(cfg["max_cost_usd"]),
        pricing=cfg["pricing"],
        spent_usd=state.spent_usd,
    )
    critic_system = build_critic_system(cfg, critic_text)
    applier_system = [SystemBlock(target.applier_system, cacheable=True)]

    prior_findings = ""
    best_artifact = artifact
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
            # The bookkeeping below is idempotent (score_history dedupes, the
            # baseline and best-score updates are guarded), so replaying a
            # cached audit lands the state exactly where the aborted run left it.
            resumed = pending if pending and pending.iteration == iteration else None
            if resumed:
                log("  [AUDIT] cached — reusing the completed audit, no request sent")
                audit_text = resumed.audit_text
                audit_metrics = resumed.metrics
            else:
                log("  [AUDIT]")
                audit = call_model(
                    cfg["critic_model"],
                    critic_system,
                    build_critic_user(
                        mode="AUDIT",
                        iteration=iteration,
                        cfg=cfg,
                        target=target,
                        inputs=inputs,
                        artifact=artifact,
                        prior_findings=prior_findings,
                        state=state,
                    ),
                    max_tokens=int(cfg["critic_max_tokens"]),
                    effort=cfg["critic_effort"],
                    cfg=cfg,
                    budget=budget,
                    label="AUDIT",
                    iteration=iteration,
                    artifact_dir=iter_dir,
                )
                audit_text = audit.text
                (iter_dir / "audit.md").write_text(audit_text, encoding="utf-8")
                audit_metrics = parse_metrics(audit_text)
                (iter_dir / "audit-metrics.json").write_text(
                    json.dumps(asdict(audit_metrics), indent=2) + "\n", encoding="utf-8"
                )

            words = word_count(artifact)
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
                best_artifact = artifact

            record: dict[str, Any] = {
                "iteration": iteration,
                "audit_score": audit_metrics.total_score,
                "audit_lowest_dimension": audit_metrics.min_dimension,
                "words_before": words,
                "recommendation_ids": audit_metrics.recommendation_ids,
            }

            # On a resumed iteration prefer the file on disk: it is what the
            # aborted run was about to apply, and it may have been hand-pruned.
            # Read before the stop check, because whether this audit produced
            # applicable work decides whether a critic-requested stop binds now
            # or after the work lands.
            recommendations = (
                resumed.recommendations if resumed else extract_section(audit_text, "G", "H")
            )
            has_recs = bool(recommendations and "REC-" in recommendations)

            stop = evaluate_stops(
                cfg, state, audit_metrics, words, phase="audit", has_recs=has_recs
            )
            if cfg["audit_only"]:
                stop = stop or "audit-only mode"
            if not stop and not has_recs:
                stop = "5 diminishing returns (audit advanced no recommendations)"
            if stop:
                state.stop_reason = stop
                state.iterations.append(record)
                log(f"  stopping: {stop}")
                break
            assert recommendations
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
                    target=target,
                    artifact=artifact,
                    recommendations=recommendations,
                    audit_verdict=extract_section(audit_text, "A", "B") or "",
                ),
                max_tokens=int(cfg["applier_max_tokens"]),
                effort=cfg["applier_effort"],
                cfg=cfg,
                budget=budget,
                label="APPLY",
                iteration=iteration,
                artifact_dir=iter_dir,
            )
            (iter_dir / "apply.md").write_text(applied.text, encoding="utf-8")

            updated = extract_tag(applied.text, target.updated_tag)
            if not updated:
                raise LoopError(
                    f"the improver returned no <{target.updated_tag}> block; see "
                    f"{rel(iter_dir / 'apply.md')}"
                )
            updated = strip_code_fence(updated)
            new_words = word_count(updated)
            if new_words < words * 0.4:
                raise LoopError(
                    f"the improver returned {new_words:,} words against {words:,} before — "
                    f"that is a truncation or a summary, not a patched {target.noun}. "
                    f"Stopping rather than writing it. See {rel(iter_dir / 'apply.md')}"
                )
            if target.name == "sops":
                # Validate the split here, not at write-back: a bundle that
                # cannot be split into the same nine files is a failed APPLY,
                # and the next iteration must not audit it.
                check_bundle_update(artifact, updated)

            change_log = extract_tag(applied.text, "CHANGE_LOG") or ""
            (iter_dir / "change-log.md").write_text(change_log, encoding="utf-8")
            (iter_dir / "prompt-after.md").write_text(updated, encoding="utf-8")
            previous_artifact = artifact
            artifact = updated
            state.applied_changes.extend(
                r for r in audit_metrics.recommendation_ids if r not in state.applied_changes
            )
            record["words_after"] = new_words
            log(f"    {words:,} -> {new_words:,} words ({new_words - words:+,})")

            prior_findings = "\n\n".join(
                [
                    f"## Iteration {iteration} audit — sections A and G",
                    extract_section(audit_text, "A", "B") or "",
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
                    target=target,
                    inputs=inputs,
                    artifact=artifact,
                    prior_findings=prior_findings,
                    state=state,
                ),
                max_tokens=int(cfg["critic_max_tokens"]),
                effort=cfg["critic_effort"],
                cfg=cfg,
                budget=budget,
                label="VERIFY",
                iteration=iteration,
                artifact_dir=iter_dir,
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
                best_artifact = artifact

            if gain < 0 and cfg["stop_on_regression"]:
                if cfg["revert_on_regression"]:
                    # best_artifact already points at the highest-scoring version
                    # seen, which the AUDIT pass above set to previous_artifact if
                    # this iteration's starting text was the best so far.
                    artifact = previous_artifact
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
            stop = evaluate_stops(cfg, state, verify_metrics, word_count(artifact))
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

    final_artifact = best_artifact if cfg["write_back"] == "best" else artifact
    (run_dir / "prompt-final.md").write_text(final_artifact, encoding="utf-8")

    wrote = "nothing"
    if (
        cfg["write_back"] != "none"
        and not cfg["dry_run"]
        and not cfg["audit_only"]
        and not failed
    ):
        on_disk = load_artifact(cfg, target)
        if final_artifact != on_disk:
            (run_dir / "prompt-original.md").write_text(on_disk, encoding="utf-8")
            try:
                wrote = (
                    f"{write_artifact(cfg, target, final_artifact)} "
                    f"({cfg['write_back']} version)"
                )
            except LoopError as exc:
                # Never lose the summary and state over a failed write-back: the
                # winning version is already saved as prompt-final.md.
                failed = True
                wrote = f"nothing — write-back failed: {exc}"
                warn(str(exc))

    state.save(run_dir / "state.json")
    write_summary(run_dir, cfg, state, elapsed, wrote)

    log("\n=== aborted ===" if failed else "\n=== done ===")
    log(f"stop reason: {state.stop_reason}")
    for deferred in state.deferred_stops:
        log(f"deferred:    {deferred}")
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

    calls_table = ""
    calls_file = run_dir / "calls.jsonl"
    if calls_file.exists():
        calls = [json.loads(l) for l in calls_file.read_text().splitlines() if l.strip()]
        lines = [
            "",
            "## Model calls",
            "",
            "| Iter | Call | Outcome | Time | Out tok | Reasoning | Cost |",
            "|---:|---|---|---:|---:|---:|---:|",
        ]
        for r in calls:
            out = r.get("output_tokens") or 0
            reasoning = r.get("reasoning_tokens") or 0
            if reasoning and out:
                hidden_cell = f"{reasoning:,} ({reasoning / out:.0%})"
            elif out:
                # Anthropic does not break out thinking tokens; the gap against a
                # rough visible estimate is not a measurement, so don't print one.
                hidden_cell = "not reported"
            else:
                hidden_cell = "—"
            cost_cell = (
                f"${r.get('cost_usd', 0):.2f}" if r.get("priced", True) else "unpriced"
            )
            lines.append(
                f"| {r.get('iteration', '—')} | {r['label']} | {r['outcome']} | "
                f"{fmt_duration(r.get('seconds', 0))} | {out:,} | "
                f"{hidden_cell} | {cost_cell} |"
            )
        wasted = sum(r.get("seconds", 0) for r in calls if r["outcome"] in ("error", "empty"))
        if wasted:
            lines += ["", f"{fmt_duration(wasted)} was spent on attempts that failed and were retried."]
        calls_table = "\n".join(lines) + "\n"

    target = TARGETS[str(cfg["target"])]
    if target.name == "sops":
        artifact_line = (
            f"- Under audit: the SOP set in `{cfg['sops_dir']}/` as one bundle, "
            f"with `{cfg['prompt']}` as read-only context"
        )
        files_note = (
            "\nFor `--target sops`, `prompt-before.md`, `prompt-after.md` and "
            "`prompt-final.md` hold the whole SOP set as one delimited bundle; "
            "write-back splits it back into the individual files.\n"
        )
    else:
        artifact_line = f"- Under audit: `{cfg['prompt']}`"
        files_note = ""

    summary = f"""# Critic-loop run {run_dir.name}

{artifact_line}
- Critic prompt: `{cfg['critic']}`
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

{calls_table}
## Score history

{state.score_history}

## Applied recommendations

{", ".join(state.applied_changes) or "none"}

## Deferred halts and escalations

{chr(10).join(f"- {d}" for d in state.deferred_stops) or "none"}

Raised by the critic mid-iteration and deferred so the iteration could finish.
Read them: each one is a decision the critic wanted from you.

## Files

Per iteration: `audit.md`, `audit-metrics.json`, `recommendations.md`, `apply.md`,
`change-log.md`, `prompt-after.md`, `verify.md`, `verify-metrics.json`.
Run level: `prompt-before.md`, `prompt-final.md`, `state.json`, `config.json`,
`calls.jsonl` (one line per model attempt, including ones that failed).
{files_note}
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
