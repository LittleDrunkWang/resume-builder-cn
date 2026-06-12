# Compatibility

Compatibility labels describe runtime evidence, not directory-shape
compatibility:

- **Verified**: actual platform discovery, explicit invocation, implicit
  invocation, and supporting-file access were tested.
- **Supported via symlink**: installation through the platform-native
  directory or a symlink was structurally validated; runtime evidence is
  recorded separately.
- **Experimental**: discovery paths or runtime behavior remain unverified.

Test results use only `Pass`, `Fail`, `Not tested`, or `Blocked`. A structural
layout test never upgrades a platform to Verified.

## Canonical source

Recommended user-level source directory:

```text
~/.agents/skills/resume-builder-cn
```

## v0.1.0 results

Test environment: macOS arm64, 2026-06-12.

| Platform | Compatibility | Tested version | Install path / mode | Skill list | Explicit invocation | Implicit invocation | Supporting files | Known limitations | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| Codex | Verified with limitation | `codex-cli 0.140.0-alpha.2` | `~/.agents/skills/resume-builder-cn` / directory copy | Pass | Pass | Fail | Pass | This version discovered a real directory copy but not a symlink at the canonical path. The implicit prompt did not invoke the skill. | `docs/smoke-tests/v0.1.0.md` |
| GitHub Copilot | Not tested | Client unavailable | Canonical `.agents/skills` layout / structural test | Not tested | Not tested | Not tested | Not tested | No Copilot client was installed on the test machine. | `docs/smoke-tests/v0.1.0.md` |
| Gemini CLI | Not tested | CLI unavailable | Canonical `.agents/skills` layout / structural test | Not tested | Not tested | Not tested | Not tested | Gemini desktop application is not accepted as Gemini CLI evidence. | `docs/smoke-tests/v0.1.0.md` |
| Claude Code | Supported via symlink | CLI unavailable | `~/.claude/skills/resume-builder-cn` / symlink layout | Not tested | Not tested | Not tested | Not tested | Runtime discovery and invocation were not tested. | `docs/smoke-tests/v0.1.0.md` |
| Cursor | Experimental | Client unavailable | Candidate `.cursor/skills` layout / structural test | Not tested | Not tested | Not tested | Not tested | Recheck paths and runtime behavior against the installed Cursor version. | `docs/smoke-tests/v0.1.0.md` |
| OpenCode | Experimental | CLI unavailable | Candidate OpenCode layout / structural test | Not tested | Not tested | Not tested | Not tested | Confirm the current official discovery path before changing compatibility status. | `docs/smoke-tests/v0.1.0.md` |

Supporting files means representative files from `references/`, `assets/`,
`examples/`, and `scripts/`.

For the tested Codex version, install the canonical source as a real clone or
copy. Do not rely on a symlink at `~/.agents/skills/resume-builder-cn`.
