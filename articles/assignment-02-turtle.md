# 实验2：利用 Turtle 绘制科赫雪花

科赫雪花从一个等边三角形开始，每一轮都用四条较短的线段替换原来的一条边。这个实验把替换规则写成递归函数，再比较不同阶数的图形。

## 递归函数

0阶直接画线。其余情况把长度缩小到三分之一，画四段，转角依次为60°、−120°、60°和0°：

```python
def koch(pen, length, order):
    if order == 0:
        pen.forward(length)
    else:
        for angle in (60, -120, 60, 0):
            koch(pen, length / 3, order - 1)
            pen.left(angle)
```

三条完整曲线顺时针连接，每条结束后右转120°。局部凸起朝三角形外侧。程序记录画笔轨迹，既可以交给Turtle窗口回放，也可以导出图片。

## 改变阶数

![科赫雪花程序](../screenshots/assignments/koch-window.jpg)

选择3阶时，雪花有192条线段。程序也生成0～4阶的对照结果，线段数依次为3、12、48、192、768。

![递归生成的雪花与三角形](../screenshots/assignments/koch-details.jpg)

图右侧是补充练习谢尔宾斯基三角形：取三条边的中点，保留三个角上的子三角形，继续细分。3阶有27个小三角形，保留面积为初始面积的0.421875。

## 检查长度和面积

初始边长为L，初始面积 `A0=sqrt(3)*L*L/4`。n阶科赫雪花的线段数、周长和面积分别为：

```text
线段数 = 3 × 4^n
周长   = 3L × (4/3)^n
面积   = A0 × [8/5 − 3/5 × (4/9)^n]
```

L取300，0～4阶周长为900、1200、1600、约2133.333和2844.444。程序累计线段长度，用鞋带公式计算顶点围成的面积，再与公式比较。已经检查的阶数中，终点到起点的距离小于 `10^-8`。

随着阶数增加，面积趋近初始三角形面积的8/5，周长继续增长。谢尔宾斯基三角形则每层留下3个子三角形，面积比例为 `(3/4)^n`。

## 运行及Tk环境

```powershell
python assignments/02-turtle/main.py
python -m streamlit run assignments/02-turtle/main.py -- --ui
python run.py turtle --mode koch
```

三条命令分别生成结果文件、打开参数界面和打开Turtle桌面窗口。阶数越高，线段数越多，程序对阶数设了上限。

Windows虚拟环境找不到 `init.tcl` 时，需要检查基础Python安装中的 `tcl/tcl8.6` 和 `tcl/tk8.6`。程序在目录存在时设置库路径；没有安装Tk组件时，需要修复Python安装。
