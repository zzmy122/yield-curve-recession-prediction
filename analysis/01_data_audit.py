"""检查中美实证数据文件、字段、样本区间与缺失情况。"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
OUT = ROOT / "results"
OUT.mkdir(parents=True, exist_ok=True)

FILES = {
    "china": "中国实证分析_数据汇总与回归结果.xlsx",
    "us": "美国数据_收益率_ACM期限溢价_纽约联储概率_合并版.xlsx",
}

def main():
    reports = []
    p = DATA / FILES["china"]
    if p.exists():
        df = pd.read_excel(p, sheet_name="中国月度总表_2006-2026")
        date_col = "月份"
        reports.append({"数据集":"中国", "行数":len(df),
                        "起始月份":pd.to_datetime(df[date_col]).min(),
                        "结束月份":pd.to_datetime(df[date_col]).max(),
                        "字段数":len(df.columns)})
        for c in df.columns:
            reports.append({"数据集":"中国变量缺失", "变量":c,
                            "缺失数":int(df[c].isna().sum())})
    else:
        print(f"缺少文件：{p}")

    p = DATA / FILES["us"]
    if p.exists():
        df = pd.read_excel(p, sheet_name="US主样本_1989-2026")
        reports.append({"数据集":"美国", "行数":len(df),
                        "起始月份":pd.to_datetime(df["Month"]).min(),
                        "结束月份":pd.to_datetime(df["Month"]).max(),
                        "字段数":len(df.columns)})
        for c in df.columns:
            reports.append({"数据集":"美国变量缺失", "变量":c,
                            "缺失数":int(df[c].isna().sum())})
    else:
        print(f"缺少文件：{p}")

    pd.DataFrame(reports).to_excel(OUT/"数据审计报告.xlsx", index=False)
    print("已输出 results/数据审计报告.xlsx")

if __name__ == "__main__":
    main()
