# 作业3：函数、字符田字格与文件轨迹绘制

先写一个函数打印4×4田字格，再把小格数量、内部宽度和高度都做成参数。另一部分从文件读取画笔指令，绘制五角星。

## 拼接田字格

`grid(n, width, height)` 中，n是横向和纵向的小格数量，width是格内字符宽度，height是格内空白行数。默认 `(4,4,2)` 得到13行、每行21列。

```python
edge = '+' + ('-' * width + '+') * n
middle = '|' + (' ' * width + '|') * n
```

每层先放一条水平边界，再放height条内部行，最后补底边。相邻小格共享边界，所以只在最左侧单独放一个加号，后面重复“横线加连接点”。

![田字格程序](../screenshots/assignments/grid-and-star.jpg)

![网格与文件轨迹](../screenshots/assignments/grid-output.jpg)

## 换一组参数

把n、width、height改成3、2、1，输出变为7行、每行10列：

```text
+--+--+--+
|  |  |  |
+--+--+--+
|  |  |  |
+--+--+--+
|  |  |  |
+--+--+--+
```

![参数修改后的输出](../screenshots/assignments/grid-parameters.jpg)

行数为 `n*(height+1)+1`，列数为 `n*(width+1)+1`。输入必须是正整数；n=1仍能画出一个完整小格，n=0会报错。固定格内尺寸时，输出字符数随n的平方增长。

## 读轨迹文件

`data/trajectory.txt` 每行六列：距离、转向、角度、R、G、B。1表示左转，−1表示右转，颜色分量取0～1。每行先设置颜色，再前进和转向。

```text
240,-1,144,0.13,0.38,0.93
```

五次前进240、右转144°得到五角星。程序先检查所有行，再执行绘图；列数不对、非数值、负距离、无穷值和越界颜色会报告对应行号。最终位置与起点的距离也用于检查轨迹是否闭合。

## 运行

```powershell
python assignments/03-functions-grid/main.py
python -m streamlit run assignments/03-functions-grid/main.py -- --ui
python run.py turtle --mode trajectory
```

字符输出保存在 `outputs/grid.txt`。函数返回字符串，文件读取函数返回线段数据，显示方式可以分别换成终端、参数界面或Turtle窗口。
