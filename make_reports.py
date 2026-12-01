# -*- coding: utf-8 -*-
"""从 r1/results/results1.json 生成 reports/、FAILURE_REPORT.md、README.md 和 expected.json。数字全部从结果文件读，不手填。"""
import json, os

H = os.path.dirname(os.path.abspath(__file__))
REPO = "https://github.com/runningshark/ashare_quantsplaybook_timing_failureprove"
ARCH = "https://github.com/runningshark/ashare-failure-archive"
R = json.load(open(os.path.join(H, "r9", "results", "results9.json"), encoding="utf-8"))

META = {
 "I03": ("rsrs_right_skewed_zscore", "RSRS 右偏标准分：沪深300 最高价对最低价 16 天回归的斜率，300 天标准分 × R² × 斜率，> 0.7 买、< −0.7 卖",
         "光大证券 2017、2019 年的 RSRS 择时报告，经QuantsPlaybook（hugo2046/QuantsPlaybook，GitHub 6,000 多星的券商研报复现库，提交 3f83a77）复现。研报称 2007–2019 年沪深300 不计成本年化 25.82%（另一处 23.75%）、夏普 1.20、最大回撤 50.49%。",
         ["全区间择时超额 {mean}（t = {t}），过了 3.1 的门槛，但全部来自训练段：训练段（2010–2018）{mean_train}（t {t_train}），验证段（2019 年起，研报发表以后）{mean_val}（t {t_val}）。",
          "年化 {ann}，一直持有沪深300 {idx_ann}；最大回撤 {mdd}。中证500 的变体只有 {v_中证500}（t {v_t_中证500}）。研报发表以后就没有了。"]),
 "I05": ("llt_low_lag_trendline", "LLT 低延迟趋势线（d = 60）：沪深300 的 LLT 今天高于昨天就持有，否则空仓",
         "广发证券 2017 年《低延迟趋势线与交易择时》，经QuantsPlaybook（hugo2046/QuantsPlaybook，GitHub 6,000 多星的券商研报复现库，提交 3f83a77）复现：上证指数 2005–2013 年，d 从 20 到 90 都有正收益（不计成本）。",
         ["择时超额 {mean}（t = {t}），平移检验 p = {shift_p}：不显著；验证段只有 {mean_val}。",
          "d = 30 的变体是负的（{v_d=30}），d = 90 也很小：参数换一下就没了。2010 年以后进出 {trades} 次，不扣成本是 {mean_cost0}。"]),
 "I06": ("index_higher_moment", "指数高阶矩：沪深300 20 天五阶矩的指数平滑（每 90 天按过去表现选平滑系数），上升就持有",
         "广发证券 2015 年《指数高阶矩择时策略》，经QuantsPlaybook（hugo2046/QuantsPlaybook，GitHub 6,000 多星的券商研报复现库，提交 3f83a77）复现。",
         ["择时超额 {mean}（t = {t}）；训练段 {mean_train}（t {t_train}），验证段 {mean_val}：2019 年以后为负。",
          "换手很高（2010 年以后 {trades} 次进出），不扣成本是 {mean_cost0}，成本翻倍 t {t_cost2}。固定平滑系数、中证500、晚一天三个变体都不显著。"]),
 "I07": ("williams_alligator", "鳄鱼线：沪深300 中价的 5、8、13 日平滑均线分别右移 3、5、8 天，嘴唇 > 牙齿 > 下颚时持有",
         "招商证券 2024 年《基于鳄鱼线的指数择时及轮动策略》（比尔·威廉斯的鳄鱼线），经QuantsPlaybook（hugo2046/QuantsPlaybook，GitHub 6,000 多星的券商研报复现库，提交 3f83a77）复现；对方自己写“未复现出研报结果”。",
         ["择时超额 {mean}（t = {t}），平移检验 p = {shift_p}：和随便挑一半日子持有差不多。",
          "中证500、晚一天两个变体也不显著。"]),
}
REMAIN = {}
EXTRA = {}
KIND_NAME = {"event": "事件类", "xsec": "横截面类", "index": "指数类"}
CRIT = {"event": ["扣成本后 t ≥ 3.1", "训练段、验证段 t 都 ≥ 2", "成本翻倍后 t ≥ 2", "变体全部为正"]}
CRIT["xsec"] = CRIT["event"]; CRIT["index"] = CRIT["event"] + ["平移检验 p ≤ 0.01"]


def pct(x, d=2, plus=True):
    s = ("%+." + str(d) + "f%%") % (100 * x) if plus else ("%." + str(d) + "f%%") % (100 * x)
    return s.replace("-", "−")


def tf(x): return ("%.2f" % x).replace("-", "−")


def headline(k, v):
    if v["kind"] == "event":
        s = "每笔超出随手进场 %s（t = %s）" % (pct(v["mean"]), tf(v["t"]))
    elif v["kind"] == "xsec":
        s = "扣成本后超出等权全市场 %s/年（t = %s）" % (pct(v["mean"]), tf(v["t"]))
    elif k == "D06":
        s = "扣成本后对沪深300 回归的超额 %s/年（t = %s）" % (pct(v["mean"]), tf(v["t"]))
    else:
        s = "择时超额 %s/年（t = %s）" % (pct(v["mean"]), tf(v["t"]))
    s += "；训练段 / 验证段 t %s / %s" % (tf(v["t_train"]), tf(v["t_val"]))
    if "shift_p" in v: s += "；平移检验 p = %.3f" % v["shift_p"]
    return s


def tag(k, v):
    if v["t"] <= -2: return "确认失败（显著为负）"
    if v["mean"] < 0: return "确认失败（为负）"
    if v["t_val"] < 0: return "确认失败（验证段为负）"
    return "确认失败（不显著）"


def fmtdict(k, v):
    f = {}
    for kk, x in v.items():
        if isinstance(x, float):
            if kk in ("t", "t_train", "t_val", "t_cost2", "t_cost0", "beta"): f[kk] = tf(x)
            elif kk == "shift_p": f[kk] = "%.3f" % x
            elif kk == "turnover": f[kk] = "%.0f" % x
            elif kk in ("win", "exposure"): f[kk] = pct(x, 0, False)
            elif kk in ("gross_on", "gross_day"): f[kk] = pct(x)
            else: f[kk] = pct(x)
    f["med"] = pct(v.get("med_net", 0))
    if "trades" in v: f["trades"] = str(int(v["trades"]))
    if v["kind"] != "event":
        for kk in ("mean", "mean_train", "mean_val", "mean_cost0"): f[kk] += "/年"
    for name, z in v["variants"].items():
        f["v_" + name] = pct(z["mean"]) + ("/年" if v["kind"] != "event" else "")
        f["v_t_" + name] = tf(z["t"])
    return f


def table(k, v):
    rows = []
    if v["kind"] == "event":
        rows += [("每笔超出随手进场（按进场日平均）", "**%s**（t = %s）" % (pct(v["mean"]), tf(v["t"]))),
                 ("训练段 / 验证段", "%s（t %s）/ %s（t %s）" % (pct(v["mean_train"]), tf(v["t_train"]), pct(v["mean_val"]), tf(v["t_val"]))),
                 ("每笔净收益（扣成本）", "平均 %s，中位数 %s" % (pct(v["net"]), pct(v["med_net"]))),
                 ("不扣成本 / 同期随手进场", "%s / %s" % (pct(v["gross"]), pct(v["bench"]))),
                 ("胜率（净收益 > 0）", pct(v["win"], 1, False)),
                 ("交易笔数 / 有交易的天数", "%d / %d" % (v["n"], v["days"]))]
    elif v["kind"] == "xsec":
        rows += [("扣成本后超出等权全市场", "**%s/年**（t = %s）" % (pct(v["mean"]), tf(v["t"]))),
                 ("训练段 / 验证段", "%s（t %s）/ %s（t %s）" % (pct(v["mean_train"]), tf(v["t_train"]), pct(v["mean_val"]), tf(v["t_val"]))),
                 ("扣成本后年化 / 等权全市场", "%s / %s" % (pct(v["ann"]), pct(v["bench_ann"]))),
                 ("最大回撤", pct(v["mdd"], 1)),
                 ("每年换手（单边）", "%.1f 倍" % v["turnover"])]
    else:
        rows += [("择时超额（对指数回归的截距）", "**%s/年**（t = %s）" % (pct(v["mean"]), tf(v["t"]))),
                 ("训练段 / 验证段", "%s（t %s）/ %s（t %s）" % (pct(v["mean_train"]), tf(v["t_train"]), pct(v["mean_val"]), tf(v["t_val"]))),
                 ("年化 / 一直持有", "%s / %s" % (pct(v["ann"]), pct(v["idx_ann"]))),
                 ("最大回撤 / 一直持有", "%s / %s" % (pct(v["mdd"], 1), pct(v["idx_mdd"], 1))),
                 ("平均仓位", pct(v["exposure"], 1, False))]
        if "shift_p" in v: rows.append(("平移检验", "p = %.3f" % v["shift_p"]))
    unit0 = "" if v["kind"] == "event" else "/年"
    rows.append(("不扣成本 / 成本翻倍", "%s%s（t %s）/ t %s" % (pct(v["mean_cost0"]), unit0, tf(v["t_cost0"]), tf(v["t_cost2"]))))
    unit = "" if v["kind"] == "event" else "/年"
    rows.append(("邻近变体", "；".join("%s %s%s（t %s）" % (n, pct(z["mean"]), unit, tf(z["t"])) for n, z in v["variants"].items())))
    return "| 项目 | 复核结果 |\n|---|---|\n" + "\n".join("| %s | %s |" % r for r in rows)


def method(v):
    if v["kind"] == "event":
        return ("明天开盘买、按持有期开盘卖（开盘涨停的买不进，开盘跌停或停牌的卖不出、顺延）。每笔交易扣成本后的收益，减去同一段时间（同样的开盘到开盘）全股票池等权的收益，叫“超出随手进场”。同一天进场的几笔先平均，"
                "再对每天的平均值算均值和 Newey-West 10 阶 t。")
    if v["kind"] == "xsec":
        return ("月末（或周末）收盘排序，下一个交易日开盘调仓，只做多一组、等权；停牌和开盘跌停的卖不出、开盘涨停的买不进。"
                "每天扣成本后的收益减去全股票池等权的收益，均值和 Newey-West 10 阶 t，年化按 244 天。")
    return (("中证1000" if v.get("code") == "sh000852" else "沪深300") + " 收盘点位，收盘出信号、按收盘成交，ETF 成本每边 0.05%。策略每天净收益对同一个指数每天收益回归的截距（年化 244 天），"
            "Newey-West 10 阶 t" + ("；平移检验：仓位序列循环平移 1000 次，p = 平移后截距不小于真实值的比例。" if v["kind"] == "index" and "shift_p" in v else "。"))


def reasons(k, v):
    f = fmtdict(k, v); lines = [s.format(**f) for s in META[k][3]]
    names = CRIT[v["kind"]]; c = v["criteria"]
    lines.append("按登记的标准：" + "；".join(("满足" if ok else "不满足") + "“" + n + "”" for n, ok in zip(names, c)) + "。")
    return "\n".join("%d. %s" % (i + 1, s) for i, s in enumerate(lines))


CMD = "```bash\ngit clone %s\ncd ashare_quantsplaybook_timing_failureprove\npip install numpy pandas\npy verify.py\n```" % REPO


def fname(k): return "%s_%s.md" % (k, META[k][0])


def report(k, v):
    no = int(k[1:])
    txt = ["# %d · %s · %s" % (66 + int(k[1:]), k, META[k][1]), "",
           "属于 [A股量化失败合集](%s)。来自A股第九轮，总览见 [FAILURE_REPORT.md](../FAILURE_REPORT.md)。" % ARCH, "",
           "## 一句话结论", "", headline(k, v) + "。" + tag(k, v) + "。", "",
           "## 原始声称", "", "- 出处：" + META[k][2] + "参数照对方 notebook 和研报。", "",
           "## 复核方法", "",
           "- 被检验的规则：%s。" % META[k][1],
           "- 数据：chenditc/investment_data 的 qlib 格式日线（2026-12-01 版，`r9/dl9.py` 下载并核对 SHA-256），2010-01-01 到 2026-11-30，含已退市股票；训练段到 2018 年底。",
           "- 股票池：沪深主板、创业板、科创板，上市满 60 个交易日，当天有成交。T+1；开盘涨停买不进，开盘跌停或停牌卖不出、顺延。",
           "- 成本：每边佣金 0.025% + 滑点 0.10%，卖出加印花税（2023-08-28 起 0.05%，之前 0.10%）；指数类按 ETF 每边 0.05%。",
           "- 统计（%s）：%s" % (KIND_NAME[v["kind"]], method(v)),
           "- 规则、参数、通过标准在计算任何收益之前写进了[《事先登记_A股第九轮》](../r9/事先登记_A股第九轮.md)，SHA-256 在 [r1/登记哈希.txt](../r9/登记哈希.txt)。", "",
           "## 实际数字", "", table(k, v), "",
           "## 失败原因", "", reasons(k, v), "",
           "## 剩下的东西", "", REMAIN.get(k, "没有。" if v["t"] < 2 else "见上面的变体；没有达到登记的门槛。"), "",
           "## 复现命令", "", CMD, "",
           "## 已知缺陷 / 未验证部分", "",
           "- 没有 ST 标记：ST 股的涨跌停是 5%，这里按 10% 认，ST 股“开盘涨停买不进”会认漏。",
           "- 没有市值数据，不能控制市值；滑点 0.10% 是假设，没有考虑排队和容量。",
           EXTRA.get(k, ""),
           "- 同一轮的 I01、I02、I04（RSRS 斜率、标准分、标准分加价格过滤）按登记的标准是“待观察”，按合集的规矩不公开。研报的区间从 2005 或 2007 年开始，这里从 2010 年开始，2008 年大熊市不在里面。",
           "- A股合集累计登记 73 个主检验（A01–I07），t 的门槛 3.1。", "", "不构成任何投资建议。", ""]
    return "\n".join(txt)


rows = []
os.makedirs(os.path.join(H, "reports"), exist_ok=True)
for k, v in R.items():
    if v["verdict"] != "失败": continue
    open(os.path.join(H, "reports", fname(k)), "w", encoding="utf-8").write(report(k, v))
    rows.append("| %d | %s | %s | %s | %s | [详情](reports/%s) |" % (66 + int(k[1:]), k, META[k][1], tag(k, v), headline(k, v), fname(k)))
TAB = "| # | 编号 | 规则 | 结论 | 关键数字 | 档案 |\n|---|---|---|---|---|---|\n" + "\n".join(rows)
open(os.path.join(H, "r9", "table_rows.md"), "w", encoding="utf-8").write(TAB + "\n")
exp = {k: {"no": 66 + int(k[1:]), "value": v["mean"], "t": v["t"]} for k, v in R.items() if v["verdict"] == "失败"}
json.dump(exp, open(os.path.join(H, "expected.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("写了 %d 份档案" % len(R))
