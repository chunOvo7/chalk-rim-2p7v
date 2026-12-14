# 科研数据可视化（`research-data-visualizer` v3.1.0）

## 好任务

科研数据可视化不是“画出一张看起来漂亮的图”，而是从真实 CSV/SQLite 数据源到可投稿出版图件、统计注释、无障碍核验与可复现脚本的完整证据链。实际科研场景中，常见失误包括：把 `sample_id` 误作特征绘图、重复自变量（如 Concrete 养护龄期 `Age_days`）未聚合导致锯齿乱连或脚本硬崩、单样本组（`n=1`）或常数列导致绘图异常中止、截断柱状图基线、热图深浅底色文字对比不足、多图拼版留白失衡、或图中数值与结果 JSON/CSV 对不上。本 Skill 将数据画像、图表选型、诚实统计编码、出版导出与跨产物一致性核验封装为确定性闭环，确保每张图件可追溯、无障碍可读、可一键复跑。

## 好作品

本作品以零外部依赖的 Python 3.9+ 标准库核心（含只读 `sqlite3`、精确 t 临界表与 Cornish-Fisher 近似、Kruskal-Wallis + Welch/Holm 检验与纯 SVG 兜底）结合 Matplotlib/Pillow 出版渲染管线（SciPy 为可选项），通过 2 步极简流水线运行：

1. **只读画像与智能开箱骨架（`init`）**：调用 `scripts/viz_engine.py init` 扫描 `/input/` 全部 CSV/TSV 与 SQLite 表，输出精确行数与列分布（`data-profile.json`、`corpus-digest.md`），自动排除 `id`/`sample_id` 列，识别分组列、重复 `x` 序列、高维数值矩阵（最高 18 列）与最强相关对，直接预生成 3–4 张立即可跑且符合出版规范的 starter 规格（`viz-spec.starter.json`）并写入诚实 `partial` 检查点。
2. **出版渲染、软降级容错与全链路核验（`build`）**：调用 `scripts/viz_engine.py build` 输出可编辑 `.svg`（`svg.fonttype='none'`）、矢量 `.pdf`（`pdf.fonttype=42`）、300-DPI `.png`、均衡拼版 `figure_composite.png`、全图型数值溯源表 `figure_data_summary.csv`、四联原图/灰度/红绿色盲审计图 `accessibility_audit.png` 与 `accessibility-audit.json`、独立图注 `figure-captions.md`、字节级复跑脚本 `plot_repro.py` 与独立核验工具 `verify_data_viz.py`。对重复 `x` 缺省 `replicates`、`n=1` 单样本组、常数列与超长标签执行确定性软降级出图并如实记入警告与图注，杜绝 Harness 边缘输入崩盘。

## 好效果

- **v3.1.0 核心升级**：
  1. **零边缘软崩**：折线图遇重复 `x` 未传 `replicates` 自动软降级为 `mean ± 95% CI` 误差带并记入警告；`bar_with_error` 与 `violin` 对 `n=1` / 常数列软降级出图；重复文件名自动消歧；超长分类标签分级回退。
  2. **`init` 智能自动配图骨架**：自动识别多表/多库角色并排除 ID 列，一步预生成 3–4 张覆盖趋势线、分组分布、13×13+ 高维相关热图与回归散点的可跑规格，大幅减少 Agent 试错轮次。
  3. **顶刊视觉与契约一致性**：13×13+ 热图采用 W3C WCAG 相对亮度逐格自动黑白反色与等高色标；显著性括号按跨度分层并自适应扩容 `ylim` 防止撞标题；散点/折线角注与图例智能避让数据密集区；重写均衡布局 `figure_composite.png`（大号矢量字体面板标 `A/B/C...`）与四联色盲/灰度预览；`figure_data_summary.csv` 覆盖含热图在内的全部图型，`result.json` 完整对齐 `output_contract.required_fields` 与 `required_files`，并由 `verify_data_viz.py` 执行端到端跨文件校验。
- **本地验证**：在本目录执行 `python3 -B -m unittest discover -s tests -v` 与 `python3 -B benchmarks/run_ablation.py` 可完整复核全部单元测试与 6 项确定性消融探针（本地验证不代表平台测评分数）。
