# Local Deterministic Ablation Benchmark — `research-data-visualizer`

| Probe | Injected Defect | Expected Gate Result |
|---|---|---|
| 1 | `reported_n` mismatches actual source table row count | Blocked by `source_data_rowcount_reconciliation` (`rc != 0`) |
| 2 | `bar_with_error` sets `truncated_baseline: true` | Blocked by `encoding_baseline_and_accessibility` (`rc != 0`) |
| 3 | Invalid `error_bar_definition` | Blocked by `encoding_baseline_and_accessibility` (`rc != 0`) |
| 4 | `colorblind_safe_palette: false` | Blocked by `encoding_baseline_and_accessibility` (`rc != 0`) |
| 5 | Missing standalone `figure_caption` | Blocked by `encoding_baseline_and_accessibility` (`rc != 0`) |
| 6 | Unnegated relabeling / Lin-approval overclaim | Blocked by `no_relabel_or_approval_overclaim` (`rc != 0`) |
