# 科研数据可视化领域规则与高级选项（v3.1）

## 1. 图表类型、统计编码与边缘软降级细则
- **`bar_with_error`**：支持单因子与双因子分组（同时提供 `x_col` 与 `group_col`）；`error_bar_definition` 取 `sd` / `se` / `ci95`（精确双侧 t 临界值，无 SciPy 时自动使用标准库精确表与 Cornish-Fisher 近似）/ `iqr`（以中位数为中心，上下四分位数按线性插值）/ `none`；强制 `y=0` 基线并保留负值；单因子图自动叠加差异填充纹、数值直标及 Kruskal-Wallis + Holm 显著性括号（2–4 组，自动扩容顶部 `ylim`）；若任一组 `n=1` 且请求误差棒，**不中断出图**，改为仅展示原始值并标注 `(n=1)`，同时记入 `warnings[]` 与 `result.json`。
- **`box` / `violin`**：支持 `group_order` 指定分组顺序、`show_points: true`（黄金分割抖动点置于中位数/IQR 之下不遮挡统计中枢）、双因子分组箱线图与自动 Kruskal-Wallis + Holm 显著性括号（按跨度由窄到宽分层，杜绝交叉与撞标题）；若某组 `n=1` 或零方差（常数列），`violin` 自动跳过该组 KDE 改绘原始水平线/散点标记并记录软降级警告，绝不触发奇异矩阵异常。
- **`line`**：按 `x_col` 排序，使用 `group_col` 区分不同序列（图例自动标注各组样本量 `n=`），差异线型 + 标记 + 阴影误差带（`ci95`/`sd`/`se`/`iqr`）；显式缺失 `y` 保持断线，绝不跨缺失插值连线；若存在重复 `x` 而调用方未设 `replicates`，自动软降级为 `replicates="mean"` + `ci95` 阴影带并在 `warnings[]` 与图注中如实披露。
- **`scatter`**：支持 `group_col` 差异颜色与标记编码，自动计算并记录整体与分组 `r / ρ / R² / p` 与 `n`；设 `show_trendline: true` 时叠加分组 OLS 线性拟合与 95% 置信阴影带，统计角注与图例自动避让数据密集象限；常数列自动跳过回归线并记录警告。
- **`heatmap_corr`**：支持 `columns` 声明 2–18 个数值字段（未传时自动排除 `id`/`sample_id` 等标识列），采用 `cividis` 色盲友好配色与对齐高度色标，逐格计算完整观测 Pearson `r` 与有效配对数 `n=`，按 W3C WCAG 相对亮度公式自动切换白字/深墨字反色确保零压盖、高对比；全部非对角线配对同步落盘至 `figure_data_summary.csv`。
- **`histogram`**：单变量分布直方图，自动标注样本量 `N`、均值（SD）、中位数虚线与 IQR；常数列自动单箱渲染并记录警告。

## 2. `init` 智能骨架与数据/契约全链路核验
- `init` 自动扫描 `/input/` 全部 CSV/TSV 与只读 SQLite 表，排除 ID 列并识别分组列、重复 `x` 列、高维数值列及最强相关对，预生成 3–4 张立即可跑的出版级 starter 图表规格（`viz-spec.starter.json`）。
- 多表 SQLite 必须显式传 `table_name`；CSV 重名列、空表头或行宽错位会自动拦截并隔离记录至 `exceptions[]`。
- `build` 自动对齐 `/input/case.json` 的 `output_contract`（支持 JSON Schema `properties`、`required_fields` 与 `required_files` 如 `accessibility_audit.json` / `figures/`），并同步生成均衡拼版 `figure_composite.png` 与四联 `accessibility_audit.png`（原图 / BT.709 灰度 / 绿色盲 / 红色盲）。
- 复跑命令：`python3 -B /app/output/plot_repro.py /input /app/work/recheck`（末项须为全新目录，自动核验输入 SHA-256 与渲染 PNG 字节级一致性）。
