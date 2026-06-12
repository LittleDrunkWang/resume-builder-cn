# resume-builder-cn

[中文](README.md) | [Compatibility](COMPATIBILITY.md) |
[Security and privacy](SECURITY.md)

`resume-builder-cn` is a Chinese-first, evidence-driven resume-building Agent
Skill. It collects reusable candidate evidence, researches target roles,
scores requirement fit, selects relevant experience, and generates Chinese,
English, or bilingual resumes with traceable claims.

> resume-builder-cn is a Chinese-first, evidence-driven resume-building Agent
> Skill. Codex runtime behavior is recorded through an actual smoke test;
> GitHub Copilot and Gemini CLI currently have structural Agent Skills tests
> only. Claude Code is supported through its native `.claude/skills` layout or
> symlink, while Cursor and OpenCode remain experimental targets.

Compatibility labels are governed by actual smoke-test evidence. See
[COMPATIBILITY.md](COMPATIBILITY.md) for the current results.

## Capabilities

- Conversational candidate intake and reusable master profiles.
- Online role, company, team, and laboratory research.
- Explicit separation of job requirements, reliable inferences, and market
  signals.
- Atomic candidate evidence and 0-5 requirement-fit scoring.
- Lead, support, and omit decisions for experience selection.
- Traceability from job source to requirement, evidence, and final bullet.
- Student, experienced, research, Chinese, English, and bilingual formats.
- ATS-friendly HTML, editable Markdown, tuning sheets, and optional PDF.

## Quick start

```text
Use $resume-builder-cn.
Research this target role, assess my evidence against its requirements,
select the strongest projects, and create an editable HTML resume.
```

## Installation

Recommended canonical source directory:

```text
~/.agents/skills/resume-builder-cn
```

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/LittleDrunkWang/resume-builder-cn.git \
  ~/.agents/skills/resume-builder-cn
```

Update with:

```bash
git -C ~/.agents/skills/resume-builder-cn pull --ff-only
```

Codex, GitHub Copilot, and Gemini CLI use the canonical Agent Skills directory
structure. The actual `codex-cli 0.140.0-alpha.2` test required a real clone or
copy at the canonical path; a symlink there was not discovered. Copilot and
Gemini CLI were not installed on the test machine, so their current evidence
is structural only. Claude Code uses its native directory:

```bash
mkdir -p ~/.claude/skills
ln -s ~/.agents/skills/resume-builder-cn \
  ~/.claude/skills/resume-builder-cn
```

Cursor and OpenCode remain experimental compatibility targets. Consult
[COMPATIBILITY.md](COMPATIBILITY.md) before using a version-specific path.

### Installation helpers

macOS/Linux:

```bash
./scripts/install-platform-links.sh --platform all --dry-run
./scripts/install-platform-links.sh --platform all
./scripts/install-platform-links.sh --platform all --verify
```

Windows PowerShell:

```powershell
.\scripts\install-platform-links.ps1 -Platform all -DryRun
.\scripts\install-platform-links.ps1 -Platform claude -Mode junction
```

The installers support symlink, copy, dry-run, force, and verification modes.
They never overwrite an existing target by default. Force mode renames one
conflicting target to a timestamped backup instead of deleting it.

## Validation

```bash
python3 scripts/validate_skill.py .
python3 scripts/scan_sensitive_data.py --root .
python3 scripts/smoke_test_layouts.py --skill-root .
PYTHONPYCACHEPREFIX=/tmp/resume-builder-cn-pycache \
  python3 -m py_compile scripts/*.py
```

Structural layout tests prove file placement and readability only. They do not
prove runtime discovery or invocation.

## Privacy

This repository must not contain real resumes, personal profiles, job
application records, transcripts, certificates, unpublished personal
documents, or user-specific candidate data.

All examples are fictional and for format demonstration only.

Users should run the skill on their own local files and avoid committing
generated resumes or personal profiles unless they intentionally want to
version them.

The privacy scanner redacts matched values from logs:

```bash
python3 scripts/scan_sensitive_data.py --root .
```

## License

[MIT](LICENSE)
