# MPC Formalization Hub

一站式**全时代数理计文献索引 → 合规按需拉取 → OCR 风险质检 → Lean 4 形式化验证**云端仓库。

* **云端自动跑索引**：`.github/workflows/cloud-index-sync.yml` 每周日自动联邦检索 `zbMATH Open`（含 `JFM 1868–1942`）、`Crossref`、`DBLP`、`INSPIRE-HEP`、`Internet Archive`，只提交轻量**元数据指针**到 `provenance/discovered_candidates.csv`（绝不提交版权 PDF）。
* **网页生成来源指针与 Lean 草稿**：Actions → Cloud Source Pointer & Lean Scaffold → Run workflow，仅上传元数据与未核验模板。原始扫描件与完整 OCR 只允许存放在私人 Drive / Colab / gitignored workspace；公开 Actions 的 artifact 不是私有存储。
* **严格 Lean 4 验证门禁**：`MPCProofs/` 源码检查、完整导入清单与传递公理审计；仅允许 `propext`、`Classical.choice`、`Quot.sound`；`MPCStatements` 未核验模板不能当作证明。

## 外部贡献者 3 步复用

```bash
# 1. 克隆并一键同步 Lean 4.36.0 + Mathlib 缓存
git clone https://github.com/xiongzirui49-cpu/mpc-formalization-hub.git
cd mpc-formalization-hub
lake exe cache get && lake build MPCProofs MPCStatements
python -m unittest discover -s tests -v
python scripts/proof_zone_gate.py

# 2. 通过零依赖 CLI 搜文献 / 拉开放扫描件到私有 workspace/
python -m mpc_hub.cli search "prime gap" --sources zbmath_jfm,zbmath,ia --rows 5
python -m mpc_hub.cli fetch ia:<ARCHIVE_IDENTIFIER> # 仅对合法、可公开访问的文件，私有保存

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

## 历史文献核验

OCR 语法质检通过不代表公式或定理正确。逐页人工核对原始版本、页码、假设与量词后，才标记 human_verified_statement。提交证明前必须保持原命题不变，并通过 CI。详见 [CONTRIBUTING.md](CONTRIBUTING.md)。历史全文、OCR 和大型索引不入公开仓；来源元数据遵循各自许可。

## Historical source collaboration / 历史文献协作

[Start here: source-to-Lean workflow](docs/HISTORICAL_WORKFLOW.md) · [Russian/Soviet source routes](provenance/russian_source_routes.csv) · [Missing-volume and locator queue](provenance/historical_gap_queue.csv). No full-corpus download or re-index is required. Record source and license status separately from Lean verification.
