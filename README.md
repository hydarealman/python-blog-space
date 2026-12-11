# Python 课程作业1～7

博客：https://hydarealman.github.io/python-blog-space/

每份作业包含运行入口、实验代码、输入数据、结果文件和实际 Python 界面截图。

| 作业 | 题目 | 项目入口 | 核心实现 |
| --- | --- | --- | --- |
| 作业1 | Python 基础练习与 Excel 自动报表 | [项目目录](assignments/01-basics-excel) | [basics.py](labs/basics.py)、[excel_report.py](labs/excel_report.py)、[statistics.py](labs/statistics.py) |
| 实验2 | 利用 Turtle 绘制科赫雪花 | [项目目录](assignments/02-turtle) | [geometry.py](labs/geometry.py)、[fractals.py](labs/fractals.py) |
| 实验2 | 数据看板的设计与实现 | [项目目录](assignments/02-dashboard) | [dashboard.py](labs/dashboard.py) |
| 作业3 | 函数、字符田字格与文件轨迹绘制 | [项目目录](assignments/03-functions-grid) | [grid_lab.py](labs/grid_lab.py)、[geometry.py](labs/geometry.py) |
| 作业4 | 列表、元组与集合的特性探究 | [项目目录](assignments/04-containers) | [containers.py](labs/containers.py) |
| 作业5 | 中文分词、词频统计与词云 | [项目目录](assignments/05-wordcloud) | [text_analysis.py](labs/text_analysis.py) |
| 作业6 | 本地文档审查与摘要 Agent | [项目目录](assignments/06-document-agent) | [doc_agent.py](labs/doc_agent.py)、[text_analysis.py](labs/text_analysis.py) |
| 作业7 | 静态网页爬虫与面向对象重构 | [项目目录](assignments/07-crawler) | [crawler.py](labs/crawler.py) |

## 安装与运行

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
python assignments/07-crawler/main.py
python -m streamlit run assignments/07-crawler/main.py -- --ui
```

将最后两条命令中的目录替换为对应作业即可。也可以使用 `python -m streamlit run assignments/app.py`，打开网址后通过 `?assignment=1` 至 `?assignment=7` 选择作业；独立科赫雪花实验使用 `?assignment=8`。

## 文件位置

- `assignments/`：八份作业入口和 Python 操作界面。
- `labs/`：各实验的具体实现；`data/`：样例输入。
- `outputs/`：计算结果和每份作业的真实运行记录。
- `screenshots/assignments/`：Python 程序界面实际截图。
- `articles/assignment-01.md` 至 `assignment-07.md`：博客正文。
- `docs/`：八篇文章及下载文件。

## 检查与发布

```powershell
python -m unittest discover -s tests -v
python tools/build_site.py
python tools/check_site.py
git add .
git commit -m "Update Python homework"
git push origin main
```

GitHub Pages 使用 main 分支的 `/docs` 发布。Windows 使用系统微软雅黑；Linux 绘图需要中文字体，可安装 `fonts-wqy-microhei`。桌面 Turtle 还需要 Tk。
