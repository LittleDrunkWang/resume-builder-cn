# Security and Privacy

## Privacy boundary

This repository must not contain real resumes, personal profiles, job
application records, transcripts, certificates, unpublished personal
documents, or user-specific candidate data.

All examples are fictional and for format demonstration only.

Users should run the skill on their own local files and avoid committing
generated resumes or personal profiles unless they intentionally want to
version them.

本仓库不得包含真实简历、个人档案、求职记录、成绩单、证书、未公开个人文件或
特定用户的候选人数据。所有示例均为虚构内容，仅用于展示格式和工作流。用户应在
自己的本地工作目录中处理材料，不应将生成简历或个人信息库提交到本仓库。

## Repository safeguards

- `scripts/scan_sensitive_data.py` scans text content without printing matched
  values.
- High-risk document formats and candidate-output paths are ignored by Git.
- Every Markdown file under `examples/` must carry the `fictional-data` marker.
- CI blocks releases when an unapproved sensitive-data finding is present.
- Smoke tests use only the fictional fixture in `tests/fixtures/`.

Run the release gate locally:

```bash
python3 scripts/scan_sensitive_data.py --root .
```

## Reporting

Do not open a public issue containing personal data, credentials, or an
unredacted resume. Report security or privacy concerns through a private
GitHub security advisory for this repository.

