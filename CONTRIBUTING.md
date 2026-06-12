# Contributing

Contributions should improve truthful resume construction, evidence
traceability, job matching, layout quality, or cross-platform Agent Skills
compatibility.

Before opening a pull request:

```bash
python3 scripts/validate_skill.py .
python3 scripts/scan_sensitive_data.py --root .
python3 scripts/smoke_test_layouts.py --skill-root .
PYTHONPYCACHEPREFIX=/tmp/resume-builder-cn-pycache \
  python3 -m py_compile scripts/*.py
```

Requirements:

- Do not add real candidate data or generated application materials.
- Mark every example with the `fictional-data` marker.
- Keep `SKILL.md` platform-neutral; place platform packaging in repository
  documentation and installation scripts.
- Record compatibility claims only after an actual platform smoke test.
- Add or update the relevant entry in `COMPATIBILITY.md` when platform
  behavior changes.

