# resume-builder-cn

[English](README.en.md) | [兼容性](COMPATIBILITY.md) | [安全与隐私](SECURITY.md)

`resume-builder-cn` 是一个中文优先、证据驱动的简历制作 Agent Skill。它通过候选人
信息建档、岗位在线检索、要求抽取、证据匹配、经历筛选和内容追溯，生成中文、英文
或双语简历，并提供可编辑 HTML、Markdown 和可选 PDF。

> resume-builder-cn is a Chinese-first, evidence-driven resume-building Agent
> Skill. Codex runtime behavior is recorded through an actual smoke test;
> GitHub Copilot and Gemini CLI currently have structural Agent Skills tests
> only. Claude Code is supported through its native `.claude/skills` layout or
> symlink, while Cursor and OpenCode remain experimental targets.

兼容性标签以实际 smoke test 为准。当前版本的完整测试结果见
[COMPATIBILITY.md](COMPATIBILITY.md)。

## 核心能力

- 通过分阶段对话建立可复用的候选人信息库。
- 在线检索岗位、团队、实验室和公司官方页面。
- 区分岗位明确要求、可靠推断和市场通用信息。
- 将经历、技能、论文、专利和奖励拆分为原子证据。
- 按岗位要求进行 0-5 分匹配评分和经历采用决策。
- 保留 `岗位来源 -> 要求 -> 证据 -> bullet` 追溯链。
- 生成学生、职场、科研、中文、英文和双语简历。
- 输出 ATS 友好 HTML、可编辑 Markdown、内容微调表和可选 PDF。
- 通过排版规则避免中文术语断行和中英文正文对齐异常。

## 快速使用

显式调用：

```text
Use $resume-builder-cn to help me build a Chinese resume.
```

岗位定制：

```text
Use $resume-builder-cn.
请先在线检索并分析目标岗位，再与我的经历进行匹配评分，
筛选适合的项目和成果，最后生成中文 HTML 简历。

岗位链接：
[URL]

我的现有简历：
[上传文件或粘贴内容]
```

仅诊断：

```text
Use $resume-builder-cn to review my resume.
只输出问题诊断、缺失信息和按优先级排列的修改建议，
暂时不要重写整份简历。
```

## 安装

推荐的 canonical source directory：

```text
~/.agents/skills/resume-builder-cn
```

从 GitHub 安装：

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/LittleDrunkWang/resume-builder-cn.git \
  ~/.agents/skills/resume-builder-cn
```

更新：

```bash
git -C ~/.agents/skills/resume-builder-cn pull --ff-only
```

Codex、GitHub Copilot 和 Gemini CLI 使用 canonical Agent Skills 目录结构。当前
`codex-cli 0.140.0-alpha.2` 的实际测试要求 canonical path 是实体 clone/copy，
不能是 symlink。Copilot 和 Gemini CLI 在本机未安装，因此当前只完成结构测试。
Claude Code 使用原生目录：

```bash
mkdir -p ~/.claude/skills
ln -s ~/.agents/skills/resume-builder-cn \
  ~/.claude/skills/resume-builder-cn
```

Cursor 和 OpenCode 目前作为实验性兼容目标。安装路径和状态必须以
[COMPATIBILITY.md](COMPATIBILITY.md) 中对应版本的实际测试结果为准。

### 安装辅助脚本

macOS/Linux：

```bash
# 从 canonical clone 中运行；默认展示计划并等待确认
./scripts/install-platform-links.sh --platform all

# 只预览
./scripts/install-platform-links.sh --platform all --dry-run

# 显式测试实验性平台
./scripts/install-platform-links.sh --platform cursor --dry-run

# 验证已安装目录
./scripts/install-platform-links.sh --platform all --verify
```

Windows PowerShell：

```powershell
.\scripts\install-platform-links.ps1 -Platform all -DryRun
.\scripts\install-platform-links.ps1 -Platform claude -Mode junction
.\scripts\install-platform-links.ps1 -Platform all -Verify
```

支持的安装参数：

- `--mode symlink|copy|junction`
- `--dry-run`
- `--force`
- `--verify`

Shell 版本还支持 `--scope`、`--target`、`--source` 和 `--yes`。`junction` 仅由
PowerShell 版本提供。

安全行为：

- 默认先展示源路径和目标路径，再等待确认。
- `--dry-run` 不写入文件。
- 永不默认覆盖已有目录或链接。
- `--force` 将单个冲突目标重命名为时间戳备份，不执行删除。
- `--platform all` 不包含 Cursor 和 OpenCode。

## 工作模式

| 模式 | 适用场景 | 默认输出 |
|---|---|---|
| 快速诊断 | 只要求检查或优化建议 | 诊断、缺失信息、修改建议 |
| 通用重写 | 有旧简历但无明确岗位 | 优化后的简历内容 |
| 岗位定制 | 有 JD、岗位链接或目标公司 | 岗位分析、匹配矩阵、定制简历 |
| 完整交付 | 明确要求 HTML、PDF 或完整文件包 | 简历文件、追溯表和微调文件 |

岗位定制使用稳定 ID：

- 岗位来源：`JS-001`
- 岗位要求：`RQ-001`
- 候选人证据：`EV-001`
- 简历 bullet：`BL-001`

## 模板与微调

主要模板位于 `assets/templates/`：

- `resume_ats_clean.html`：ATS 单栏 HTML。
- `resume_editable_tuning.html`：可调字号、行高、页边距和对齐方式。
- `content_tuning_sheet.md`：逐条调整 bullet 长度、语气和关键词。
- `resume_student_zh.md` / `resume_student_en.md`：学生简历。
- `resume_experienced_zh.md` / `resume_experienced_en.md`：职场简历。
- `resume_research_cv_zh.md`：中文科研简历/CV。
- `job_analysis_report.md`、`matching_matrix.md` 和
  `evidence_trace_table.md`：岗位分析与追溯制品。

在可编辑 HTML 顶部修改 CSS 变量即可微调：

```css
:root {
  --body-size: 10pt;
  --line-height: 1.34;
  --page-padding-x: 14mm;
  --page-padding-y: 12mm;
  --content-align: justify;
}
```

正文英文间距过大时，将 `--content-align` 改为 `left`。学校、学院、学位、专业和
技术术语使用 `keep-token`，避免“物理化学”等短字段在内部断行。

## 开发与验证

依赖：

- Python 3
- PyYAML
- Chrome、Chromium 或 Microsoft Edge，仅在导出 PDF 时需要

运行发布门禁：

```bash
python3 scripts/validate_skill.py .
python3 scripts/scan_sensitive_data.py --root .
python3 scripts/smoke_test_layouts.py --skill-root .
PYTHONPYCACHEPREFIX=/tmp/resume-builder-cn-pycache \
  python3 -m py_compile scripts/*.py
```

如本机安装了 Codex 的官方 `skill-creator`，还可运行：

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" .
```

Smoke test 记录见 `docs/smoke-tests/`。目录结构测试只证明文件可安装和读取，不代表
平台已经成功发现或调用 Skill。

## Privacy

This repository must not contain real resumes, personal profiles, job
application records, transcripts, certificates, unpublished personal
documents, or user-specific candidate data.

All examples are fictional and for format demonstration only.

Users should run the skill on their own local files and avoid committing
generated resumes or personal profiles unless they intentionally want to
version them.

本仓库不得包含真实简历、个人档案、求职记录、成绩单、证书、未公开个人文件或
特定用户的候选人数据。所有示例均为虚构内容，仅用于格式演示。请在独立本地工作
目录中处理个人材料。

提交前运行：

```bash
python3 scripts/scan_sensitive_data.py --root .
```

扫描器不会在日志中回显完整敏感值。详细规则见 [SECURITY.md](SECURITY.md)。

## License

[MIT](LICENSE)
