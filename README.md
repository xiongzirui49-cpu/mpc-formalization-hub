# MPC Formalization Hub

一站式**全时代数理计文献索引 → 合规按需拉取 → OCR 风险质检 → Lean 4 形式化验证**云端仓库。

* **云端自动跑索引**：`.github/workflows/cloud-index-sync.yml` 每周日自动联邦检索 `zbMATH Open`（含 `JFM 1868–1942`）、`Crossref`、`DBLP`、`INSPIRE-HEP`、`Internet Archive`，只提交轻量**元数据指针**到 `provenance/discovered_candidates.csv`（绝不提交版权 PDF）。
* **网页点一下就能拉论文 + 生成 Lean 框架**：打开 **Actions → Cloud Fetch & Lean Scaffold → Run workflow**，填入 `arxiv:<id>`、`ia:<identifier>` 或开放 PDF 直链，云端会自动下载为临时 Artifact 并生成带出处头的 `MPCCandidates/*.lean` 模板。
* **严格 Lean 4 验证门禁**：`MPCProofs/` 强制零 `sorry`、零 `admit`、零 `native_decide`、零自定义 `axiom`。

## 外部贡献者 3 步复用

```bash
# 1. 克隆并一键同步 Lean 4.36.0 + Mathlib 缓存
git clone <YOUR_REPO_URL>
cd mpc-formalization-hub
lake exe cache get && lake build

# 2. 通过零依赖 CLI 搜文献 / 拉开放扫描件到私有 workspace/
python -m mpc_hub.cli search "prime gap" --sources zbmath_jfm,zbmath,ia --rows 5
python -m mpc_hub.cli fetch ia:<ARCHIVE_IDENTIFIER>

# 3. 质检 OCR 文本（防西里尔形近字母 / 失配公式）并生成 Lean 4 陈述模板
python -m mpc_hub.cli qa-ocr workspace/my_ocr.md
python -m mpc_hub.cli scaffold ia:<ARCHIVE_IDENTIFIER> --name MyTheorem --zone statements
```

## 目录规范

| 目录 | 规则 |
|---|---|
| `MPCProofs/` | 严格机器验证区：零 `sorry`，仅允许标准公理 |
| `MPCStatements/` | 命题陈述区：允许 `sorry`，必须标明 `Source` 与 `Review status` |
| `MPCCandidates/` | OCR 草稿与试验区 |
| `provenance/` | 公开索引指针与自动同步查询配置 |
| `workspace/` | 本地/私有拉取目录（`.gitignore` 已屏蔽，永不入库） |