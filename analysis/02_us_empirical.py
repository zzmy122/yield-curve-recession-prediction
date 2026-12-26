"""美国：以10Y-3M期限利差预测未来12个月衰退的Logit/Probit模型。
使用项目已整理的月度数据和target_t12标签；不自行改写衰退标签。
"""
from pathlib import Path
import pandas as pd
import numpy as np
import statsmodels.api as sm
from sklearn.metrics import roc_auc_score, brier_score_loss, mean_squared_error

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
OUT = ROOT / "results"
OUT.mkdir(parents=True, exist_ok=True)
INPUT = DATA / "美国数据_收益率_ACM期限溢价_纽约联储概率_合并版.xlsx"

def fit_model(y, x, model_name):
    X = sm.add_constant(x.astype(float))
    if model_name == "Logit":
        fit = sm.Logit(y.astype(int), X).fit(disp=False, maxiter=200)
    else:
        fit = sm.Probit(y.astype(int), X).fit(disp=False, maxiter=200)
    prob = fit.predict(X)
    return fit, prob

def main():
    df = pd.read_excel(INPUT, sheet_name="US主样本_1989-2026")
    df["Month"] = pd.to_datetime(df["Month"])
    df = df.sort_values("Month")
    # 数据包中的标签定义为t+12个月是否处于NBER衰退期
    if "target_t12" not in df.columns:
        raise ValueError("工作表缺少target_t12，请检查输入数据版本。")
    sample = df[["Month", "Spread_10Y_3M_pp", "target_t12"]].dropna().copy()
    sample["target_t12"] = sample["target_t12"].astype(int)
    y = sample["target_t12"]
    x = sample[["Spread_10Y_3M_pp"]]

    summary, coefficients = [], []
    for name in ["Logit", "Probit"]:
        fit, prob = fit_model(y, x, name)
        summary.append({
            "模型": name, "样本量": int(fit.nobs), "衰退观测数": int(y.sum()),
            "常数项": fit.params["const"],
            "利差系数": fit.params["Spread_10Y_3M_pp"],
            "利差系数标准误": fit.bse["Spread_10Y_3M_pp"],
            "利差系数p值": fit.pvalues["Spread_10Y_3M_pp"],
            "样本内AUC": roc_auc_score(y, prob),
            "样本内Brier": brier_score_loss(y, prob)
        })
        for term in fit.params.index:
            coefficients.append({"模型":name, "变量":term, "系数":fit.params[term],
                                 "标准误":fit.bse[term], "p值":fit.pvalues[term]})

    with pd.ExcelWriter(OUT/"美国模型复现结果.xlsx") as w:
        pd.DataFrame(summary).to_excel(w, sheet_name="模型比较", index=False)
        pd.DataFrame(coefficients).to_excel(w, sheet_name="模型系数", index=False)
        sample.assign(预测概率_logit=fit_model(y,x,"Logit")[1].values).to_excel(
            w, sheet_name="模型输入与概率", index=False)
    print("已输出 results/美国模型复现结果.xlsx")
    print("注意：这是基于当前整理数据的样本内复现；若要严格复现原表样本外结果，需使用原始预测起点与逐期训练样本设定。")

if __name__ == "__main__":
    main()
