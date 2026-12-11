# Yaodong’s Python Lab

洪耀东的 Python 程序设计实验项目：12 篇文章、9 个实验入口、真实运行结果、图形画廊与静态交互数据看板。

- 在线博客：https://hydarealman.github.io/python-blog-space/
- 源码仓库：https://github.com/hydarealman/python-blog-space
- 题目参考与推断边界：[SOURCE_NOTES.md](SOURCE_NOTES.md)

## 快速运行（Windows PowerShell）

已在 Python 3.13.0 验证。推荐 Python 3.11～3.13。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py all
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe tools/build_site.py
.\.venv\Scripts\python.exe -m http.server 8765 --directory docs
```

打开 http://localhost:8765/。本地服务只用于预览；公开博客由 GitHub Pages 提供静态页面。

macOS / Linux 使用 `.venv/bin/python`。Linux 如需图形与中文，请安装 `python3-tk` 和 `fonts-wqy-microhei`。词云需要中文字体；Windows 默认使用微软雅黑。

## 实验入口

| 命令（前缀 python run.py） | 内容 | 主要输出 |
| --- | --- | --- |
| basics | 基础八题 | basics.json |
| geometry | 图形、田字格、数码管、雪花与轨迹 | turtle-gallery.png、koch.png、grid.txt |
| pi | 蒙特卡洛圆周率 | monte-carlo.png / json |
| containers | 列表、元组与集合 | containers.json |
| text | 中文分词、词频与词云 | word-frequency.csv、text-analysis.png |
| dashboard | 校园销售及学生成绩 | sales-data.csv / json、统计图 |
| excel | Excel 清洗与报表 | sales-report.xlsx |
| agent | 文档审查与抽取式摘要 | doc-agent.html / json |
| crawler | 本地三页网页爬虫 | books.csv / json、crawler.json |

桌面 Turtle：`python run.py turtle --mode koch`，mode 也可为 `squares` 或 `trajectory`。加 `--auto-close 1500` 可在 1.5 秒后自动关闭，用于环境检查。Windows 库路径从基础 Python 安装目录自动检测。

## 文件位置

- `labs/`：实验源码；`run.py`：统一入口。
- `data/`：自编语料、词典、轨迹、爬虫练习站与 Excel 输入。
- `outputs/`：Python 实际执行结果。
- `articles/`：12 篇 Markdown 原稿。
- `site/assets/`：本地 CSS、JavaScript 与站点图标。
- `tools/build_site.py`：静态生成器；`tools/check_site.py`：内部链接检查。
- `screenshots/`：桌面和移动页面的实际浏览器截图。
- `logs/verification.txt`：自动检查、Turtle 与构建验证记录。
- `docs/`：可直接托管的完整站点，包含文章、下载包和图像。

## 更新博客

修改文章、数据或代码后，运行相关实验和检查，再执行 `python tools/build_site.py`、`python tools/check_site.py`。把源码及 `docs/` 一并提交并推送到 main。GitHub Pages 从 main 分支的 `/docs` 发布，工作流检查内部链接与实验核心逻辑。

```powershell
git add .
git commit -m "Update Python lab notes"
git push origin main
```

本项目使用相对路径，没有域名续费、数据库或在线登录。保留本地 `docs/` 和下载包可以独立归档；GitHub 服务本身的可用性无法由本项目保证。
