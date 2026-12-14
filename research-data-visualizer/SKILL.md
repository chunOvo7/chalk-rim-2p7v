---
name: research-data-visualizer
description: Publication-grade research data visualization engine supporting CSV/TSV/JSON tables and read-only SQLite databases. Automates data profiling, ID-excluded smart starter chart blueprints, exact N reconciliation, edge-case soft degradation (repeated-x line auto-aggregation, n=1 singleton and constant-column safety), Okabe-Ito colorblind-safe & grayscale-readable styling, zero-baseline bar enforcement, WCAG contrast-inverted high-dimensional correlation heatmaps (up to 18 cols), adaptive significance brackets, editable SVG + vector PDF + 300-DPI PNG export, balanced multi-panel composite plates, 4-way accessibility audit, and reproducible plot_repro.py delivery.
license: MIT
metadata:
  version: "3.1.0"
  compatibility: "Python 3.9+ stdlib core (incl. sqlite3) with Matplotlib/Pillow (optional SciPy)"
---

# Research Data Visualizer（科研数据可视化引擎 v3.1）

> 预算护栏：**64 请求 / 900 秒 / 16,384 tokens**。坚持 **2 步闭环（`init` 画像与智能配图骨架 → 按需微调 `viz-spec.json` → `build` 出图与全链路核验）**；详尽参数见 [references/domain-rules.md](./references/domain-rules.md)。

## 硬红线
1. **真实数据、精确 `N` 对账与零硬崩**：直接从 `/input/` CSV/TSV/SQLite（只读 URI，多表必写 `table_name`）绘图；`reported_n` 严格等于源表行数，严禁静默丢行或插补（全部清洗策略写入 `cleaning_rules[]`）。遇边缘输入（折线图重复 `x` 未显式设 `replicates`、单样本组 `n=1`、常数零方差列、超长标签）严禁崩溃退出：引擎自动软降级出图（如重复 `x` 自动 `mean ± 95% CI`、`n=1` 仅绘原始值无误差棒）并将降级依据记入 `warnings[]`、图注与 `result.json`。
2. **诚实编码、顶刊统计标注与无障碍配色**：采用 Okabe-Ito 色盲友好配色 + 冗余非色彩编码（差异线型、标记、填充纹与直标数值）；柱状图强制 `y=0` 基线（`truncated_baseline: false`）；显式声明 `error_bar_definition`（`sd`/`se`/`ci95`/`iqr`/`none`，无 SciPy 时自动用精确 t 临界表 + Cornish-Fisher）；支持 `scatter`（自动 OLS + 95% CI 阴影带、智能避让角注 `r/ρ/R²/p` 与样本量 `n`）、`box`/`violin`/`bar_with_error`（支持 `show_points: true`、自适应顶部 `ylim` 留白的 Kruskal-Wallis + Holm 显著性括号）、双因子分组图、最多 18 列 `heatmap_corr`（`cividis` + 逐格 WCAG 对比度自适应黑白反色 + 对齐色标）及带中位数/IQR 标注的 `histogram`。
3. **可编辑出版导出与全链路一致核验**：锁定 `svg.fonttype='none'`、`pdf.fonttype=42`，同步输出 `.svg` + `.pdf` + 300-DPI `.png`、均衡排版 `figure_composite.png`（带大号清晰面板标 `A/B/C...`）、覆盖全部图型（含热图）的 `figure_data_summary.csv`、`accessibility-audit.json` 与四联原图/灰度/红绿色盲预览 `accessibility_audit.png`、独立图注 `figure-captions.md` 及 `plot_repro.py`；绝不篡改数据集版本或虚构批准。

## 第 1 步：只读画像与智能开箱骨架（`init`）

```bash
python3 -B /skills/weekly-skill/scripts/viz_engine.py init \
  --case /input/case.json --input /input --work /app/work --output /app/output
cp /app/work/viz-spec.starter.json /app/work/viz-spec.json
```

阅读 `/app/work/corpus-digest.md`（32 KB）与 `/app/work/data-profile.json`：`init` 已自动识别并排除 `id`/`sample_id` 列，侦测分组列、重复 `x` 序列、高维数值特征（如 13 列理化矩阵）与最强相关变量对，并在 `viz-spec.starter.json` 预生成 **3–4 张立即可跑且符合出版规范的 starter 图表规格**；按 `/input/task.md` 与 `case.json` 的 `output_contract` 增删或微调即可。

## 第 2 步：渲染出版级图包与独立一致性核验（`build`）

在 `/app/work/viz-spec.json` 确认 `cleaning_rules[]`、`charts[]`（含 `chart_type`、`source_rel`、`table_name`、`x_col`/`y_col`/`group_col`/`columns`、`reported_n`、`error_bar_definition`、`truncated_baseline: false`、`colorblind_safe_palette: true`、`selection_rationale`、`rejected_alternatives`、`figure_caption` 及 `contract_fields`），可选写 `/app/work/answer.md`，运行：

```bash
python3 -B /skills/weekly-skill/scripts/viz_engine.py build \
  --spec /app/work/viz-spec.json --answer-file /app/work/answer.md \
  --case /input/case.json --input /input --index /app/work/material-index.json \
  --work /app/work --output /app/output
python3 -B /app/output/verify_data_viz.py --output-dir /app/output --input-dir /input
```

目视检查 `/app/output/*.png`、`figure_composite.png` 与 `accessibility_audit.png`（确认无标签压盖、显著性括号不撞标题、热图深浅格反色清晰、灰度/色盲四联可辨、零基线完整），再对照 `validation.json` 修正问题后重跑至 `PASS`。默认非阻断收敛（退出码 `0`），最终回复简明汇报数据行数、选图理由、统计与无障碍核验结果及 `/app/output/` 交付清单。
