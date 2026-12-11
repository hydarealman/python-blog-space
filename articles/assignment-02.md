# 实验2：数据看板的设计与实现

用校园便利店的样例订单做销售统计。页面按门店、品类和日期筛选，同时显示销售额、订单数、商品件数、毛利和毛利率。

## 数据和计算方法

样例共180笔订单，覆盖2026年11月、两家门店和三个品类。每笔记录包含商品、数量、单价和成本，销售额为数量乘单价，毛利为数量乘单价与成本之差。

Pandas先筛出符合条件的记录，再计算指标和图表：

```python
revenue = df['revenue'].sum()
profit = df['profit'].sum()
margin = profit / revenue if revenue else 0
daily = df.groupby('date', as_index=False)['revenue'].sum()
```

毛利率按总毛利除以总销售额计算。不同订单金额不同，直接平均各订单毛利率会改变统计口径。图表、明细和导出的CSV都使用同一个筛选后的DataFrame。

## 销售统计页面

![销售统计](../screenshots/assignments/sales-dashboard.jpg)

全部记录对应860件商品，销售额4,312.50元，毛利1,713.70元，毛利率39.74%。

折线图看每天的变化，条形图比较品类，环形图比较门店贡献，分组柱状图查看门店内的品类差异。

![销售图表](../screenshots/assignments/sales-charts.jpg)

把门店设为“东区店”、品类设为“食品”，剩下26笔订单，金额807.00元。修改筛选后，页面重新计算数值，CSV也只导出这26笔。

![东区店食品销售](../screenshots/assignments/sales-filtered.jpg)

没有订单的筛选结果显示为零，程序在计算毛利率前判断销售额，避免除零。

## 学生成绩统计

另一组数据记录24名学生的数学、Python和英语成绩，分为两个班级。切换到学生成绩后，可以按班级查看人数、Python平均分、及格率和各科均分。

![学生成绩统计](../screenshots/assignments/student-scores.jpg)

学生及格率按达到60分的人数除以学生数计算；单科均分使用该科全部成绩。这部分与销售统计分别使用自己的数据，避免把人数、订单数或金额混在一起。

## 运行

```powershell
python assignments/02-dashboard/main.py
python -m streamlit run assignments/02-dashboard/main.py -- --ui
```

前一条命令生成CSV、JSON和统计图，后一条启动Streamlit页面。检查时先核对全量总额，再筛选一个门店与品类，最后比较导出的明细和页面数值。
