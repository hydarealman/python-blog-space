# 实验2：数据看板的设计与实现

本次实验使用 Streamlit、Pandas 和 Plotly 制作数据看板，完成销售与学生成绩数据的统计、筛选、可视化和结果导出。

## 一、数据看板的实验任务

看板应有明确的数据来源、统计指标、可视化图表、筛选条件和明细导出。销售主题采用校园便利店样例，学生主题采用成绩样例。两份数据分别统计，筛选后的指标、图表和明细都从同一份 DataFrame 计算。

销售数据覆盖11月、两家门店和三个品类，共180笔订单。每条记录包含日期、门店、商品、品类、数量、价格、成本、销售额和毛利。学生数据包含24名学生，分为两个班级，记录数学、Python和英语成绩。

## 二、统计口径与处理过程

先生成数据，再按门店、品类和日期区间筛选。对筛选结果计算销售额、订单数、商品件数、毛利和毛利率。毛利率使用总毛利除以总销售额，不能简单平均每笔订单的毛利率。

```python
revenue = df['revenue'].sum()
profit = df['profit'].sum()
margin = profit / revenue if revenue else 0
daily = df.groupby('date', as_index=False)['revenue'].sum()
```

折线图展示每日销售额，条形图比较品类，环形图展示门店贡献，分组柱状图比较门店与品类组合。订单明细和导出的 CSV 使用同一个筛选结果。

## 三、Python 看板的实际运行截图

![Streamlit 销售数据看板运行结果](../screenshots/assignments/02-dashboard-run.jpg)

全部数据得到180笔订单、860件商品，销售额4,312.50元，毛利1,713.70元，毛利率39.74%。

![程序实际生成的 Plotly 折线图、条形图、环形图和分组柱状图](../screenshots/assignments/02-dashboard-charts.jpg)

实际操作门店和品类控件，选择“东区店”和“食品”后，结果变为26笔订单、销售额807.00元。它不是只改变页面标签，而是 Python 重新筛选数据后计算得到的结果。

![选择东区店和食品后的 Python 运算结果](../screenshots/assignments/02-dashboard-filtered.jpg)

学生看板可以按班级筛选，展示人数、Python平均分、及格率、单科均分图和原始成绩明细。

![学生成绩看板的运行界面](../screenshots/assignments/02-students-run.jpg)

## 四、运行方法

```powershell
python assignments/02-dashboard/main.py
python -m streamlit run assignments/02-dashboard/main.py -- --ui
```

第一条命令生成销售数据、学生成绩及统计图，第二条启动截图中的 Python 看板。选择门店、品类和日期后，程序会重新筛选 DataFrame，再计算指标和图表。

## 五、实验分析与总结

数据看板的核心是统一统计口径。各指标、图表、明细和导出文件必须基于同一份筛选结果，否则可能出现指标变化而图表未变化的情况。毛利率应按总毛利除以总销售额计算，不能对每一笔订单的毛利率简单求平均。

当筛选结果为空时，程序显示空状态，金额与订单数为零，并避免除零。销售与学生成绩使用各自的统计口径，学生及格率按人数计算，销售毛利率按金额计算。通过全量数据核对、交叉筛选和导出文件比较，可以检查从数据到展示的完整过程。
