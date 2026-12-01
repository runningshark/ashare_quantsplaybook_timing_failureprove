# ashare_quantsplaybook_timing_failureprove

**GitHub 上 6,000 多星的 QuantsPlaybook 复现的券商研报择时策略（RSRS 右偏标准分、LLT 低延迟趋势线、指数高阶矩、鳄鱼线）：A股第九轮的 4 条失败。** 属于 [A股量化失败合集 ashare-failure-archive](https://github.com/runningshark/ashare-failure-archive)。

同一轮的 I01、I02、I04（RSRS 斜率、RSRS 标准分、标准分加价格过滤）按登记的标准是“待观察”，按合集的规矩不公开。

| # | 编号 | 规则 | 结论 | 关键数字 | 档案 |
|---|---|---|---|---|---|
| 69 | I03 | RSRS 右偏标准分：沪深300 最高价对最低价 16 天回归的斜率，300 天标准分 × R² × 斜率，> 0.7 买、< −0.7 卖 | 确认失败（验证段为负） | 择时超额 +9.25%/年（t = 3.53）；训练段 / 验证段 t 4.63 / −0.26；平移检验 p = 0.000 | [详情](reports/I03_rsrs_right_skewed_zscore.md) |
| 71 | I05 | LLT 低延迟趋势线（d = 60）：沪深300 的 LLT 今天高于昨天就持有，否则空仓 | 确认失败（不显著） | 择时超额 +3.83%/年（t = 1.49）；训练段 / 验证段 t 1.51 / 0.35；平移检验 p = 0.037 | [详情](reports/I05_llt_low_lag_trendline.md) |
| 72 | I06 | 指数高阶矩：沪深300 20 天五阶矩的指数平滑（每 90 天按过去表现选平滑系数），上升就持有 | 确认失败（验证段为负） | 择时超额 +4.17%/年（t = 1.61）；训练段 / 验证段 t 2.04 / −0.18；平移检验 p = 0.023 | [详情](reports/I06_index_higher_moment.md) |
| 73 | I07 | 鳄鱼线：沪深300 中价的 5、8、13 日平滑均线分别右移 3、5、8 天，嘴唇 > 牙齿 > 下颚时持有 | 确认失败（不显著） | 择时超额 +1.89%/年（t = 0.74）；训练段 / 验证段 t 0.81 / 0.09；平移检验 p = 0.185 | [详情](reports/I07_williams_alligator.md) |

- 总览：[FAILURE_REPORT.md](FAILURE_REPORT.md)；档案：[reports/](reports/)；登记和代码在 `r9/`（引擎沿用前几轮）
- 数据约 570 MB，不随仓库转发，`py verify.py` 第一次运行时自动下载固定版本并核对 SHA-256

```bash
git clone https://github.com/runningshark/ashare_quantsplaybook_timing_failureprove
cd ashare_quantsplaybook_timing_failureprove
pip install numpy pandas
py verify.py
```

不构成任何投资建议。
