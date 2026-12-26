# 收益率曲线预测研究：实证代码

## 目录与输入文件
将本目录放在 GitHub 仓库的 `analysis/` 下。代码默认读取：
- `data/processed/中国实证分析_数据汇总与回归结果.xlsx`
- `data/processed/美国数据_收益率_ACM期限溢价_纽约联储概率_合并版.xlsx`

## 脚本
- `01_data_audit.py`：数据字段、时间范围和缺失审计。
- `02_us_empirical.py`：美国10Y-3M利差的Logit/Probit样本内模型。
- `03_china_empirical.py`：中国未来6/12个月工业增加值增长的OLS-HAC回归。
- `04_china_oos.py`：中国滞后一期信息集的扩展窗口预测框架。

## 运行
在仓库根目录执行：
```bash
pip install -r analysis/requirements.txt
python analysis/01_data_audit.py
python analysis/02_us_empirical.py
python analysis/03_china_empirical.py
python analysis/04_china_oos.py
```

## 重要研究边界
1. 这些脚本根据当前保存的整理版Excel字段编写，不代表已恢复历史每一次原始代码运行。
2. 中国扩展窗口脚本采用滞后一期宏观变量，预测结果需与论文现有逐期预测表核对；样本窗口、最小训练样本量及缺失处理可能影响结果。
3. 美国脚本使用整理文件中已有的 `target_t12` 标签。应核对该标签的具体定义、NBER衰退日期映射及预测时点。
4. 运行结果与原Excel不一致时，先核查数据版本、样本筛选和变量定义，不要直接覆盖论文表格。
5. 当前代码不重建FRED、ACM、纽约联储和中国官方数据的历史实时版本，因此不能据此声称严格实时预测。
