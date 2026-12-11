# 作业2：数据看板与 Turtle 递归绘图

本次完成两部分实验：使用 Streamlit、Pandas 和 Plotly 制作数据看板；使用递归算法生成科赫雪花与谢尔宾斯基三角形，并用数量、长度和面积规律检查图形。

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

## 四、科赫雪花的递归实现

将线段三等分，用四条长度为原长度三分之一的线段替换原线段。四段之间的转角依次为60°、−120°、60°和0°。递归到0阶时直接画线。

```python
def koch(pen, length, order):
    if order == 0:
        pen.forward(length)
    else:
        for angle in (60, -120, 60, 0):
            koch(pen, length / 3, order - 1)
            pen.left(angle)
```

三条外边顺时针连接，每条画完右转120°。初始边长为L时，n阶线段数为 `3*4**n`，周长为 `3*L*(4/3)**n`。面积为 `A0*(8/5-3/5*(4/9)**n)`，其中 `A0=sqrt(3)*L*L/4`。

程序用同一份画笔轨迹完成图片导出和 Turtle 窗口回放。0～5阶均核对线段数量、总长度和终点闭合误差。

## 五、谢尔宾斯基三角形

每次计算三条边的中点，保留三个角上的子三角形，递归细分，中间三角形留空。0阶返回初始三角形，n阶保留 `3**n` 个小三角形，保留面积占初始面积的 `(3/4)**n`。

![递归程序实际计算的三阶科赫雪花与谢尔宾斯基三角形](../screenshots/assignments/02-fractals-detail.jpg)

三阶时，科赫雪花有192条线段；谢尔宾斯基三角形有27个小三角形，面积比例为0.421875。界面的阶数滑块直接调用递归函数，改变阶数会重新生成图形。

## 六、运行方法与实验分析

```powershell
python assignments/02-dashboard-fractals/main.py
python -m streamlit run assignments/02-dashboard-fractals/main.py -- --ui
python run.py turtle --mode koch
```

数据看板的核心是统一统计口径。所有展示都应当基于筛选后的数据，否则可能出现指标变化、图表不变的情况。递归图形的核心则是正确的终止条件与相似变换：科赫曲线每层产生四个子问题，三角形每层产生三个子问题，计算量都会随阶数快速增加。

因此程序限制递归阶数，并用公式校验图形。单凭画面看起来接近并不足以证明算法正确；线段数、面积比例和闭合误差提供了可以复核的依据。
