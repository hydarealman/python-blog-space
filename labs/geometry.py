"""同一份画笔轨迹既可用 Matplotlib 导出，也可交给 Turtle 回放。"""
import math
from dataclasses import dataclass, field
from .common import COLORS, plt, save_fig, save_json, DATA


@dataclass
class Pen:
    x: float = 0
    y: float = 0
    heading: float = 0
    color: str = COLORS[0]
    segments: list = field(default_factory=list)

    def forward(self, length):
        a = math.radians(self.heading)
        x, y = self.x + length * math.cos(a), self.y + length * math.sin(a)
        self.segments.append(((self.x, self.y), (x, y), self.color))
        self.x, self.y = x, y

    def left(self, angle):
        self.heading += angle


def koch(pen, length, order):
    if order == 0:
        pen.forward(length)
    else:
        for angle in (60, -120, 60, 0):
            koch(pen, length / 3, order - 1)
            pen.left(angle)


def snowflake(order=3, length=300):
    if not isinstance(order, int) or isinstance(order, bool) or not 0 <= order <= 6:
        raise ValueError('阶数必须为 0～6 的整数')
    if not math.isfinite(length) or length <= 0:
        raise ValueError('边长必须为有限正数')
    pen = Pen()
    for _ in range(3):
        koch(pen, length, order)
        pen.left(-120)
    return pen


def grid(n=4, width=4, height=2):
    if any(not isinstance(v, int) or isinstance(v, bool) or v < 1 for v in (n, width, height)):
        raise ValueError('网格数、格内宽高必须为正整数')
    edge = '+' + ('-' * width + '+') * n
    middle = '|' + (' ' * width + '|') * n
    return '\n'.join([row for _ in range(n) for row in [edge] + [middle] * height] + [edge])


def rotating_squares():
    pen = Pen()
    for i in range(18):
        pen.color = COLORS[i % len(COLORS)]
        for _ in range(4):
            pen.forward(100)
            pen.left(90)
        pen.left(20)
    return pen


def basics_paths():
    snake = Pen()
    for i in range(180):
        x = i * 2
        y = 30 * math.sin(i * math.pi / 45)
        snake.segments.append(((snake.x, snake.y), (x, y), COLORS[0]))
        snake.x, snake.y = x, y
    triangle = Pen()
    for _ in range(3):
        triangle.forward(180); triangle.left(120)
    stacked = Pen()
    for shift in (0, 110):
        stacked.x, stacked.y = shift, 0
        for _ in range(3):
            stacked.forward(180); stacked.left(120)
    spiral = Pen()
    for i in range(1, 61):
        spiral.color = COLORS[i % 5]; spiral.forward(4 * i); spiral.left(90)
    return [snake, triangle, stacked, spiral]


def read_trajectory(path):
    rows = []
    for line_no, raw in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith('#'):
            continue
        parts = raw.split(',')
        if len(parts) != 6:
            raise ValueError(f'第 {line_no} 行应为 距离,转向,角度,R,G,B 六列')
        try:
            distance, turn, angle, r, g, b = map(float, parts)
        except ValueError:
            raise ValueError(f'第 {line_no} 行存在非数值字段') from None
        if not all(math.isfinite(v) for v in (distance, turn, angle, r, g, b)) or distance < 0 or turn not in (1, -1) or not all(0 <= c <= 1 for c in (r, g, b)):
            raise ValueError(f'第 {line_no} 行距离、方向或 RGB 越界')
        rows.append((distance, turn, angle, r, g, b))
    if not rows:
        raise ValueError('轨迹文件没有有效数据')
    pen = Pen()
    for distance, turn, angle, r, g, b in rows:
        pen.color = (r, g, b); pen.forward(distance); pen.left(turn * angle)
    return pen


SEGMENTS = {'a':((0,2),(1,2)), 'b':((1,2),(1,1)), 'c':((1,1),(1,0)),
            'd':((1,0),(0,0)), 'e':((0,0),(0,1)), 'f':((0,1),(0,2)), 'g':((0,1),(1,1))}
DIGITS = dict(zip('0123456789', ['abcdef','bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg','abfgcd']))


def draw_path(ax, pen):
    from matplotlib.collections import LineCollection
    ax.add_collection(LineCollection([(a,b) for a,b,c in pen.segments], colors=[c for a,b,c in pen.segments], linewidths=1.4))
    ax.autoscale(); ax.set_aspect('equal'); ax.axis('off')


def run():
    fig, axs = plt.subplots(2, 3, figsize=(14, 9))
    for ax, pen, title in zip(axs.flat, basics_paths() + [rotating_squares(), read_trajectory(DATA/'trajectory.txt')], ['正弦蟒蛇轨迹（参数曲线）','等边三角形','叠放三角形','方形螺旋','旋转方形 · 18 × 20°','数据驱动五角星']):
        draw_path(ax, pen); ax.set_title(title, pad=18)
    fig.suptitle('Python 画笔实验室 / 循环、坐标与轨迹', fontsize=20)
    save_fig(fig, 'turtle-gallery')
    fig, axs = plt.subplots(2, 3, figsize=(13, 8))
    stats=[]
    for n, ax in enumerate(axs.flat):
        p=snowflake(n); draw_path(ax,p); ax.set_title(f'{n} 阶 · {len(p.segments):,} 条线段')
        stats.append({'order':n,'segments':len(p.segments),'perimeter':900*(4/3)**n,'closure_error':math.hypot(p.x,p.y)})
    fig.suptitle('科赫雪花 / 递归使局部规则生长', fontsize=20)
    save_fig(fig,'koch'); save_json('koch',stats)
    fig, ax = plt.subplots(figsize=(14, 4))
    for i, ch in enumerate('20261211'):
        for name, (a,b) in SEGMENTS.items():
            active=name in DIGITS[ch]; dx=i*1.6+(0.5 if i>=4 else 0)+(0.5 if i>=6 else 0)
            ax.plot([a[0]+dx,b[0]+dx],[a[1],b[1]],color=COLORS[0] if active else '#e1e8f3',lw=8,solid_capstyle='round')
    ax.set_aspect('equal'); ax.axis('off'); ax.set_title('七段数码管 · 固定实验日期 2026-12-11',pad=28)
    save_fig(fig,'digital-date')
    from .common import OUT
    (OUT/'grid.txt').write_text(grid(),encoding='utf-8')
    return {'koch':stats,'trajectory_segments':len(read_trajectory(DATA/'trajectory.txt').segments)}


def show_turtle(mode='koch', close_after=None):
    # Windows venv 的 Tk 库位于基础 Python 安装目录；只使用实际存在的安装文件。
    import os
    import sys
    from pathlib import Path
    for variable, library in [('TCL_LIBRARY','tcl8.6'),('TK_LIBRARY','tk8.6')]:
        folder=Path(sys.base_prefix)/'tcl'/library
        if sys.platform=='win32' and folder.is_dir():os.environ.setdefault(variable,str(folder))
    import turtle
    pen = snowflake(3) if mode=='koch' else read_trajectory(DATA/'trajectory.txt') if mode=='trajectory' else rotating_squares()
    screen=turtle.Screen(); screen.setup(1000,800); screen.title('Python 实验室 · '+mode); screen.tracer(0)
    t=turtle.Turtle(); t.hideturtle(); t.pensize(2)
    for a,b,c in pen.segments:
        t.penup(); t.goto(*a); t.pendown(); t.pencolor(c); t.goto(*b)
    screen.update()
    if close_after:
        screen.ontimer(screen.bye, close_after)
    screen.mainloop()
