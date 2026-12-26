"""中国：扩展窗口样本外预测的透明复现框架。
默认使用未来6/12个月工业增加值均值作为目标；宏观控制变量滞后一期。
结果应与论文表格核对，尤其是训练窗口和预测起点。
"""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
OUT = ROOT / "results"
OUT.mkdir(parents=True, exist_ok=True)
INPUT = DATA / "中国实证分析_数据汇总与回归结果.xlsx"

MACRO = ["CPI同比增长率(%)", "PPI同比增长率(%)",
         "M2同比增长率(%)", "制造业PMI(点)"]
SPREADS = ["10Y减1Y利差_pp", "10Y减3M利差_pp"]

def expanding_forecast(df, target, predictors, min_train=120):
    d = df[["月份", target] + predictors].copy().sort_values("月份")
    d[predictors] = d[predictors].shift(1)  # 仅使用滞后一期宏观信息
    d = d.dropna(subset=[target] + predictors).reset_index(drop=True)
    records = []
    for i in range(min_train, len(d)):
        train, test = d.iloc[:i], d.iloc[[i]]
        model = LinearRegression().fit(train[predictors], train[target])
        pred = float(model.predict(test[predictors])[0])
        records.append({"月份":test.iloc[0]["月份"], "实际值":test.iloc[0][target],
                        "预测值":pred, "训练样本量":len(train)})
    return pd.DataFrame(records)

def main():
    df = pd.read_excel(INPUT, sheet_name="中国月度总表_2006-2026")
    df["月份"] = pd.to_datetime(df["月份"])
    outputs, scores = [], []
    for h in [6, 12]:
        target = f"未来{h}个月工业增加值同比均值"
        for spread in SPREADS:
            specs = {
                "滞后宏观控制基准": MACRO,
                "滞后宏观控制+期限利差": MACRO + [spread],
            }
            for label, predictors in specs.items():
                pred = expanding_forecast(df, target, predictors)
                if pred.empty:
                    continue
                rmse = mean_squared_error(pred["实际值"], pred["预测值"]) ** 0.5
                mae = mean_absolute_error(pred["实际值"], pred["预测值"])
                scores.append({"预测期限":h, "期限利差":spread, "模型":label,
                               "预测数":len(pred), "RMSE":rmse, "MAE":mae})
                pred["预测期限"] = h
                pred["期限利差"] = spread
                pred["模型"] = label
                outputs.append(pred)
    with pd.ExcelWriter(OUT/"中国扩展窗口预测复现结果.xlsx") as w:
        pd.DataFrame(scores).to_excel(w, sheet_name="预测误差比较", index=False)
        if outputs:
            pd.concat(outputs, ignore_index=True).to_excel(w, sheet_name="逐期预测", index=False)
    print("已输出 results/中国扩展窗口预测复现结果.xlsx")
    print("重要：该脚本是透明的滞后一期扩展窗口框架；由于历史数据发布日期与实时版本未完整重建，不应称为严格实时预测。")

if __name__ == "__main__":
    main()
