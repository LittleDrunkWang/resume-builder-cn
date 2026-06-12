#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: install-platform-links.sh [options]

Options:
  --platform codex|copilot|gemini|claude|cursor|opencode|all
  --scope user|project
  --target PATH          Project root when --scope project is used
  --source PATH          Skill source; defaults to the repository root
  --mode symlink|copy|junction
  --dry-run
  --force                Back up one conflicting target; never delete it
  --verify
  --yes                  Skip the confirmation prompt
  -h, --help

Cursor and OpenCode are experimental targets. --platform all excludes them.
The default action is a preview followed by confirmation.
EOF
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE="$(cd "$SCRIPT_DIR/.." && pwd)"
PLATFORM="all"
SCOPE="user"
PROJECT_TARGET=""
MODE="symlink"
DRY_RUN=false
FORCE=false
VERIFY_ONLY=false
ASSUME_YES=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --platform) PLATFORM="${2:?missing platform}"; shift 2 ;;
    --scope) SCOPE="${2:?missing scope}"; shift 2 ;;
    --target) PROJECT_TARGET="${2:?missing target}"; shift 2 ;;
    --source) SOURCE="${2:?missing source}"; shift 2 ;;
    --mode) MODE="${2:?missing mode}"; shift 2 ;;
    --dry-run) DRY_RUN=true; shift ;;
    --force) FORCE=true; shift ;;
    --verify) VERIFY_ONLY=true; shift ;;
    --yes) ASSUME_YES=true; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

SOURCE="$(cd "$SOURCE" && pwd)"
[[ -f "$SOURCE/SKILL.md" ]] || { echo "SKILL.md not found in $SOURCE" >&2; exit 1; }
[[ "$SCOPE" == "user" || "$SCOPE" == "project" ]] || {
  echo "Invalid scope: $SCOPE" >&2; exit 2;
}
[[ "$MODE" == "symlink" || "$MODE" == "copy" || "$MODE" == "junction" ]] || {
  echo "Invalid mode: $MODE" >&2; exit 2;
}
if [[ "$MODE" == "junction" ]]; then
  echo "junction mode is available only in install-platform-links.ps1" >&2
  exit 2
fi
if [[ "$SCOPE" == "project" ]]; then
  [[ -n "$PROJECT_TARGET" ]] || { echo "--target is required for project scope" >&2; exit 2; }
  mkdir -p "$PROJECT_TARGET"
  BASE="$(cd "$PROJECT_TARGET" && pwd)"
else
  BASE="$HOME"
fi

platforms=()
case "$PLATFORM" in
  all) platforms=(codex copilot gemini claude) ;;
  codex|copilot|gemini|claude|cursor|opencode) platforms=("$PLATFORM") ;;
  *) echo "Invalid platform: $PLATFORM" >&2; exit 2 ;;
esac

target_for() {
  local platform="$1"
  if [[ "$SCOPE" == "user" ]]; then
    case "$platform" in
      codex|copilot|gemini) printf '%s/.agents/skills/resume-builder-cn' "$BASE" ;;
      claude) printf '%s/.claude/skills/resume-builder-cn' "$BASE" ;;
      cursor) printf '%s/.cursor/skills/resume-builder-cn' "$BASE" ;;
      opencode) printf '%s/.config/opencode/skills/resume-builder-cn' "$BASE" ;;
    esac
  else
    case "$platform" in
      codex|copilot|gemini) printf '%s/.agents/skills/resume-builder-cn' "$BASE" ;;
      claude) printf '%s/.claude/skills/resume-builder-cn' "$BASE" ;;
      cursor) printf '%s/.cursor/skills/resume-builder-cn' "$BASE" ;;
      opencode) printf '%s/.opencode/skills/resume-builder-cn' "$BASE" ;;
    esac
  fi
}

verify_target() {
  local target="$1"
  local required=(
    "SKILL.md"
    "references/candidate_classification.md"
    "assets/templates/resume_ats_clean.html"
    "examples/quick_diagnosis_student_resume.md"
    "scripts/check_resume.py"
  )
  local item
  for item in "${required[@]}"; do
    [[ -r "$target/$item" ]] || { echo "VERIFY FAIL: $target/$item" >&2; return 1; }
  done
  echo "VERIFY PASS: $target"
}

declare -a unique_targets=()
for platform in "${platforms[@]}"; do
  target="$(target_for "$platform")"
  duplicate=false
  for existing in "${unique_targets[@]:-}"; do
    [[ "$existing" == "$target" ]] && duplicate=true
  done
  if [[ "$duplicate" == false ]]; then
    unique_targets+=("$target")
  fi
  if [[ "$platform" == "cursor" || "$platform" == "opencode" ]]; then
    echo "EXPERIMENTAL: $platform requires version-specific runtime verification."
  fi
  if [[ "$SCOPE" == "user" && "$target" == "$HOME/.agents/skills/resume-builder-cn" \
    && "$MODE" == "symlink" && "$SOURCE" != "$target" ]]; then
    echo "WARNING: codex-cli 0.140.0-alpha.2 did not discover a symlink at the canonical path."
    echo "         Prefer a real git clone or --mode copy for the canonical directory."
  fi
  echo "PLAN: $platform | $MODE | $SOURCE -> $target"
done

if [[ "$VERIFY_ONLY" == true ]]; then
  for target in "${unique_targets[@]}"; do verify_target "$target"; done
  exit 0
fi
if [[ "$DRY_RUN" == true ]]; then
  echo "DRY RUN: no filesystem changes were made."
  exit 0
fi
if [[ "$ASSUME_YES" != true ]]; then
  read -r -p "Create the paths shown above? [y/N] " answer
  [[ "$answer" == "y" || "$answer" == "Y" ]] || { echo "Cancelled."; exit 0; }
fi

for target in "${unique_targets[@]}"; do
  if [[ "$target" == "$SOURCE" ]]; then
    echo "SKIP: source already equals target: $target"
    verify_target "$target"
    continue
  fi
  if [[ -e "$target" || -L "$target" ]]; then
    if [[ "$FORCE" != true ]]; then
      echo "Refusing to overwrite existing target: $target" >&2
      exit 1
    fi
    backup="${target}.backup-$(date +%Y%m%d-%H%M%S)"
    echo "BACKUP: $target -> $backup"
    mv "$target" "$backup"
  fi
  mkdir -p "$(dirname "$target")"
  if [[ "$MODE" == "symlink" ]]; then
    ln -s "$SOURCE" "$target"
  else
    cp -R "$SOURCE" "$target"
  fi
  verify_target "$target"
done
