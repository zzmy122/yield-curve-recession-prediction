"""中国：期限利差与未来工业增加值增长的OLS-HAC回归。
使用已整理的未来6/12个月工业增加值同比均值，不填补缺失值。
"""
from pathlib import Path
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
OUT = ROOT / "results"
OUT.mkdir(parents=True, exist_ok=True)
INPUT = DATA / "中国实证分析_数据汇总与回归结果.xlsx"

SPREADS = ["10Y减1Y利差_pp", "10Y减3M利差_pp"]
CONTROLS = ["工业增加值同比增长率(%)", "CPI同比增长率(%)",
            "PPI同比增长率(%)", "M2同比增长率(%)", "制造业PMI(点)"]
TARGETS = {6:"未来6个月工业增加值同比均值",
           12:"未来12个月工业增加值同比均值"}

def estimate(d, target, spread, controls=None, maxlags=12):
    cols = [target, spread] + (controls or [])
    z = d[cols].dropna()
    X = sm.add_constant(z[[spread] + (controls or [])])
    fit = sm.OLS(z[target], X).fit(cov_type="HAC",
                                  cov_kwds={"maxlags":maxlags})
    return fit, len(z)

def main():
    df = pd.read_excel(INPUT, sheet_name="中国月度总表_2006-2026")
    df["月份"] = pd.to_datetime(df["月份"])
    rows, coef_rows = [], []
    for h, target in TARGETS.items():
        for spread in SPREADS:
            for label, controls in [("仅利差", []), ("加入宏观控制变量", CONTROLS)]:
                fit, n = estimate(df, target, spread, controls)
                rows.append({"预测期限":f"未来{h}个月", "期限利差":spread,
                             "模型":label, "样本量":n,
                             "利差系数":fit.params[spread],
                             "HAC标准误":fit.bse[spread],
                             "t统计量":fit.tvalues[spread],
                             "p值":fit.pvalues[spread],
                             "R²":fit.rsquared, "调整R²":fit.rsquared_adj})
                for v in fit.params.index:
                    coef_rows.append({"预测期限":f"未来{h}个月","期限利差":spread,
                                      "模型":label,"变量":v,"系数":fit.params[v],
                                      "HAC标准误":fit.bse[v],"p值":fit.pvalues[v]})
    with pd.ExcelWriter(OUT/"中国OLS_HAC复现结果.xlsx") as w:
        pd.DataFrame(rows).to_excel(w, sheet_name="回归结果", index=False)
        pd.DataFrame(coef_rows).to_excel(w, sheet_name="完整系数", index=False)
    print("已输出 results/中国OLS_HAC复现结果.xlsx")
    print("注意：当前代码按完整案例删除缺失值；请与原结果表核对各模型样本量及HAC滞后阶数。")

if __name__ == "__main__":
    main()
