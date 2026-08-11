#!/usr/bin/env bash
# Collect everything a research run needs into build/upload/ (flat, for tools that
# take file attachments) and build/ideation-engine-bundle.md (one file, for tools
# that only take pasted text).
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="$root/build/upload"
bundle="$root/build/ideation-engine-bundle.md"

if [ ! -f "$root/company-info.md" ]; then
  echo "error: company-info.md not found." >&2
  echo "  cp templates/company-info.template.md company-info.md" >&2
  exit 1
fi

rm -rf "$root/build"
mkdir -p "$out"

# Order matters for the concatenated bundle: governing prompt, then company
# evidence, then the frameworks, then the SOPs it routes to.
files=(
  "$root/prompts/pivot-idea-research-prompt.md"
  "$root/company-info.md"
  "$root/templates/scrappy-idea-scorecard.md"
  "$root/templates/scrappy-idea-brief.md"
  "$root"/sops/research-*.md
)

# The expansion prompt is attached, never pasted — it is long enough that chat
# tools convert a paste into an uneditable attachment, so its Run configuration
# comes from the launch message instead. It ships as a file for the later
# expansion call and stays out of the research bundle, where it would read as a
# second set of governing instructions.
cp "${files[@]}" "$root/prompts/brief-expansion-prompt.md" "$out/"

for f in "${files[@]}"; do
  printf '\n\n===== FILE: %s =====\n\n' "$(basename "$f")" >> "$bundle"
  cat "$f" >> "$bundle"
done

echo "$(ls "$out" | wc -l | tr -d ' ') files -> $out"
echo "single-file bundle -> $bundle (research run only)"
