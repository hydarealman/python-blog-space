"""由 Markdown、Python 结果和本地资源构建静态站点，无在线构建依赖。"""
from pathlib import Path
import html
import json
import shutil
import sys
import zipfile
import re
import markdown

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.catalog import ARTICLES, REF, SECOND
OUT=ROOT/'outputs';DIST=ROOT/'docs';DIST.mkdir(exist_ok=True)
REPO='https://github.com/hydarealman/python-blog-space'
URL='https://hydarealman.github.io/python-blog-space/'


def load(name):return json.loads((OUT/(name+'.json')).read_text(encoding='utf-8'))
def esc(value):return html.escape(str(value))


def layout(title,body,active='index',prefix='',description='洪耀东的 Python 程序设计实验手记。源码、真实运行结果与可复现的数据。'):
    nav=[('index','▤','实验手记','index.html'),('gallery','◇','图形画廊','gallery.html'),('dashboard','▥','数据看板','dashboard.html'),('results','⌘','运行与交付','results.html'),('about','◎','关于与参考','about.html')]
    links=''.join(f'<a href="{prefix}{path}" class="{"active" if key==active else ""}"'+(' aria-current="page"' if key==active else '')+f'><span class="navicon" aria-hidden="true">{icon}</span>{label}</a>' for key,icon,label,path in nav)
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>{esc(title)} · Yaodong’s Python Lab</title><meta name="description" content="{esc(description)}"><link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{prefix}assets/style.css"><script src="{prefix}assets/app.js" defer></script></head><body><a class="skip" href="#main">跳到正文</a><aside class="rail"><a class="brand" href="{prefix}index.html"><span class="brandmark">y.</span><span><strong>Python Lab</strong><small>YAODONG’S NOTEBOOK</small></span></a><div class="navlabel">EXPLORE THE LAB</div><nav aria-label="主导航">{links}</nav><div class="railfooter"><strong>洪耀东 / Yaodong</strong><br>写下过程，也留下结果。<br>Python 程序设计 · 2026<a href="https://hydarealman.github.io/yaodong-journal/">个人技术博客</a><a href="{REPO}">GitHub 源码仓库</a></div></aside><div class="shell"><header class="topbar"><span>学习手记<span class="slash">/</span><b>Python 程序设计</b></span><span class="author"><span class="avatar">YH</span>洪耀东</span></header><main id="main">{body}</main><footer class="footer"><span>© 2026 洪耀东 · Yaodong’s Python Lab</span><span>静态阅读 · 本地资源 · GitHub Pages</span><a href="{prefix}about.html">参考与复现说明</a></footer></div></body></html>'''


def write(path,body):
    target=DIST/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(body,encoding='utf-8')


def table(headers,rows):
    return '<div class="tablewrap"><table><thead><tr>'+''.join('<th scope="col">'+esc(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'


def intro(kicker,title,desc):return f'<div class="pageintro"><div class="eyebrow">{kicker}</div><h1>{title}</h1><p>{desc}</p></div>'


def build_index():
    from labs.geometry import snowflake
    p=snowflake(3,300)
    points=[a for a,b,c in p.segments]+[p.segments[-1][1]]
    coords=' '.join(f'{x:.2f},{-y:.2f}' for x,y in points)
    art=f'<div class="heroart"><div class="arttop">RECURSION / KOCH SNOWFLAKE</div><svg viewBox="-65 -130 430 430" role="img" aria-label="Python 生成的三阶科赫雪花轨迹"><polyline points="{coords}" fill="#245eea30" stroke="#84b8ff" stroke-width="1.2" stroke-linejoin="round"/></svg><div class="artcode">koch(length / 3, order - 1)</div><div class="artbottom"><span>三阶雪花 / 递归绘制</span><b>192 segments</b></div></div>'
    body='<section class="hero"><div class="herocopy"><div class="eyebrow">PYTHON COURSE / LEARNING BY MAKING</div><h1>把想法<br>写成 <em>Python.</em></h1><p>从一行循环到一张数据看板。<br>记录每一次实验的思路、代码与运行结果。</p><div class="actions"><a class="button primary" href="#notebook">翻开实验手记</a><a class="button" href="downloads/python-lab-source.zip" download>下载完整项目</a></div></div>'+art+'</section>'
    body+='<div class="stats"><div><strong>12</strong><span>篇完整实验手记</span></div><div><strong>09</strong><span>个可运行实验入口</span></div><div><strong>18</strong><span>项自动检查通过</span></div><div><strong>3.13</strong><span>本机 Python 运行环境</span></div></div>'
    body+='<section><div class="sectionhead"><div><div class="eyebrow">ON THE WORKBENCH</div><h2>先看运行的样子</h2></div><a class="textlink" href="gallery.html">浏览完整画廊</a></div><div class="featuregrid"><a class="feature" href="articles/04-koch.html"><div class="featurevisual"><img src="assets/images/koch.png" alt="六个阶数的科赫雪花" width="800" height="500"></div><div class="featurebody"><span class="tag">GRAPHICS / 递归</span><h3>一条规则，一片雪花</h3><p>从 3 条边到 3,072 条线段。</p></div></a><a class="feature" href="dashboard.html"><div class="featurevisual"><img src="assets/images/dashboard.png" alt="校园便利店销售趋势与品类统计" width="900" height="300"></div><div class="featurebody"><span class="tag">DATA / 交互</span><h3>让数据开口说话</h3><p>筛选门店与品类，查看指标变化。</p></div></a></div></section>'
    body+='<section id="notebook"><div class="sectionhead"><div><div class="eyebrow">THE EXPERIMENT NOTEBOOK</div><h2>实验，与记录。</h2></div><span class="note">2026 年 12 月整理</span></div><div class="toolbar"><div class="filters" role="group" aria-label="按主题筛选">'+''.join(f'<button type="button" aria-pressed="{str(i==0).lower()}" class="{"selected" if i==0 else ""}">{c}</button>' for i,c in enumerate(['全部','基础编程','图形与算法','数据与报表','文本与自动化']))+'</div><label class="search"><span aria-hidden="true">⌕</span><input id="article-search" type="search" placeholder="搜索实验手记" aria-label="搜索实验手记"></label></div><noscript><p class="noscript">全部文章可直接阅读。启用 JavaScript 后可使用搜索和主题筛选。</p></noscript><div class="articlelist">'
    for slug,category,title,desc,source,command,ref,image in ARTICLES:
        body+=f'<a class="entry" data-category="{category}" href="articles/{slug}.html"><span class="lab">LAB {slug[:2]}</span><span><h3>{title}</h3><p>{desc}</p></span><span class="entrymeta">{category}<br>源码 · 结果 · 复现</span></a>'
    body+='</div><p class="empty" id="article-empty" hidden>没有匹配的实验。试试其他关键词。</p><p class="count" id="article-count" aria-live="polite">显示 12 / 12 篇实验手记</p></section>'
    write('index.html',layout('把想法写成 Python',body))


def build_articles():
    for i,(slug,category,title,desc,source,command,ref,image) in enumerate(ARTICLES):
        raw=(ROOT/'articles'/f'{slug}.md').read_text(encoding='utf-8')
        md=markdown.Markdown(extensions=['fenced_code','tables','toc'],extension_configs={'toc':{'permalink':False}})
        content=md.convert(raw)
        figure=f'<figure><img src="../assets/images/{image}" alt="{esc(title)}的 Python 运行结果图" width="1400" loading="lazy"><figcaption>本项目实际运行生成的图像 · 对应完整结果可在运行与交付页下载。</figcaption></figure>' if image else ''
        extra=''
        if slug=='01-foundations':extra='<pre>'+esc(json.dumps(load('basics'),ensure_ascii=False,indent=2))+'</pre>'
        if slug=='03-grid-date':extra='<pre>'+esc((OUT/'grid.txt').read_text(encoding='utf-8'))+'</pre>'
        if slug=='06-containers':extra='<pre>'+esc(json.dumps(load('containers'),ensure_ascii=False,indent=2))+'</pre>'
        if slug=='09-dashboard':extra='<p><a class="button primary" href="../dashboard.html">打开交互数据看板</a></p><figure><img src="../assets/images/student-dashboard.png" alt="24 条模拟学生成绩的单科平均分"><figcaption>补充主题：学生成绩统计。</figcaption></figure>'
        if slug=='10-excel':extra=table(['原始行号','处理原因'],[[r['row'],r['reason']] for r in load('excel-report')['issues']])+'<p><a href="../downloads/sales-report.xlsx">下载实际输出的 Excel 报表</a></p>'
        if slug=='11-agent':extra=''.join('<section class="panel"><h3>'+esc(r['file'])+'</h3><p>'+esc(' '.join(r['summary']))+'</p><p class="note">'+esc(r['review']['recommendation'])+'</p></section>' for r in load('doc-agent')['reports'])
        if slug=='12-crawler':extra=table(['标题','作者','相对链接'],[[r['title'],r['author'],r['url']] for r in load('books')])+'<pre>'+esc('\n'.join(load('crawler')['events']))+'</pre>'
        screenshot={'02-turtle':'gallery-desktop.jpg','09-dashboard':'dashboard-desktop.jpg','11-agent':'results-desktop.jpg'}.get(slug)
        if screenshot and (ROOT/'screenshots'/screenshot).exists():extra+=f'<figure><img src="../assets/screenshots/{screenshot}" alt="本项目页面的实际浏览器截图" loading="lazy"><figcaption>实际浏览器运行截图 · 2026-12-11。</figcaption></figure>'
        code=esc((ROOT/'labs'/source).read_text(encoding='utf-8'))
        body=f'<div class="readlayout"><article><header class="articlehead"><div class="eyebrow">LAB {slug[:2]} / {category}</div><h1>{title}</h1><div class="articlemeta">洪耀东 · 2026-12-11 整理 · Python 3.13.0 本机运行<br>入口：<code>python run.py {command}</code></div></header><div class="prose">{content}<h2 id="output">本次运行展示</h2>{figure}{extra}<details><summary>展开完整实验源码 · {source}</summary><p><a href="{REPO}/blob/main/labs/{source}">在 GitHub 查看此文件</a></p><pre><code>{code}</code></pre></details></div><div class="source">任务参考：<a href="{REF+ref}">Ice_. 的对应实验文章</a>；<a href="{SECOND}">Lya112233 的实验目录</a>。根据可访问内容整理知识点，源码、数据与文章在本项目独立实现；原题缺失处已在文中说明。<a href="../about.html">查看参考范围</a>。</div><div class="prevnext">'
        body+=f'<a href="{ARTICLES[i-1][0]}.html">上一篇实验</a>' if i else '<a href="../index.html#notebook">实验目录</a>'
        body+=f'<a href="{ARTICLES[i+1][0]}.html">下一篇实验</a>' if i+1<len(ARTICLES) else '<a href="../results.html">运行与交付</a>'
        body+='</div></article><aside class="toc"><strong>本篇内容</strong>'+md.toc+'<a href="#output">本次运行展示</a><a href="../downloads/python-lab-source.zip">下载完整项目</a></aside></div>'
        write('articles/'+slug+'.html',layout(title,body,prefix='../',description=desc))


def build_gallery():
    items=[('koch.png','递归生长的科赫雪花','0～5 阶对照，同一条递归规则。','04-koch'),('turtle-gallery.png','循环、坐标与轨迹','六组图形，观察步长、转角与数据驱动。','02-turtle'),('digital-date.png','七段数码管日期','把数字映射为线段集合，固定实验日期。','03-grid-date'),('monte-carlo.png','随机投点估计 π','20,000 个随机点与不同规模的估计。','05-monte-carlo'),('text-analysis.png','中文词频与词云','自编设备文档，自定义词典与椭圆掩膜。','07-wordcloud'),('student-dashboard.png','学生成绩概览','24 条模拟记录，按单科计算平均分。','09-dashboard')]
    body=intro('GRAPHICS / GENERATED WITH PYTHON','看见代码留下的轨迹。','这些图像由项目中的 Python 程序实际生成。点击图片放大，或进入对应文章查看思路与源码。')+'<div class="gallery">'
    for image,title,desc,slug in items:
        body+=f'<figure><button class="imgbutton" aria-label="放大：{title}"><img src="assets/images/{image}" alt="{title}" loading="lazy"></button><figcaption><h2>{title}</h2><p>{desc}</p><a href="articles/{slug}.html">阅读对应实验</a> · <a href="assets/images/{image}" download>下载原图</a></figcaption></figure>'
    body+='</div><dialog id="image-dialog" aria-label="运行结果大图"><button id="close-image" type="button">关闭大图</button><img id="zoom-image" alt=""></dialog>'
    write('gallery.html',layout('图形画廊',body,'gallery'))


def build_dashboard():
    data=json.dumps(load('sales-data'),ensure_ascii=False).replace('<','\\u003c')
    body=intro('DATA WORKBENCH / INTERACTIVE','一张看板，读懂校园销售。','180 笔教学模拟订单。按门店、品类和日期交叉筛选，指标、图表与订单明细同步更新。')
    body+='''<noscript><p class="noscript">交互看板需要 JavaScript。可查看<a href="assets/images/dashboard.png">Python 生成的静态统计图</a>或<a href="downloads/sales-data.csv">下载完整数据</a>。</p></noscript><section id="sales-dashboard"><div class="panel"><div class="controlbar"><label>门店<select id="store"><option value="">全部门店</option><option>东区店</option><option>西区店</option></select></label><label>品类<select id="category"><option value="">全部品类</option><option>文具</option><option>饮品</option><option>食品</option></select></label><label>开始日期<input type="date" id="start" value="2026-11-01" aria-label="开始日期"></label><label>结束日期<input type="date" id="end" value="2026-11-30" aria-label="结束日期"></label><button id="reset" class="button">重置筛选</button></div><div id="filter-status" class="statusline" aria-live="polite">正在加载本地数据…</div></div><div class="kpis"><div class="kpi"><span>销售额</span><strong id="k-revenue">—</strong><small>数量 × 单价</small></div><div class="kpi"><span>订单数</span><strong id="k-orders">—</strong><small id="k-units">— 件商品</small></div><div class="kpi"><span>毛利</span><strong id="k-profit">—</strong><small>销售额 − 商品成本</small></div><div class="kpi"><span>毛利率</span><strong id="k-margin">—</strong><small>总毛利 ÷ 总销售额</small></div></div><div class="chartgrid"><section class="panel"><h2>11 月销售趋势</h2><div id="trend-chart"></div><p class="note">每日销售额 · 单位：元 · 无订单日期计为 0</p></section><section class="panel"><h2>各品类销售额</h2><div id="category-chart"></div><p class="note">与当前门店和日期筛选保持一致</p></section></div><section class="panel"><div class="sectionhead"><h2>订单明细</h2><button class="button" id="export">导出筛选 CSV</button></div><div class="tablewrap"><table><thead><tr><th>订单号</th><th>日期</th><th>门店</th><th>品类</th><th>商品</th><th>数量</th><th>销售额 / 元</th><th>毛利 / 元</th></tr></thead><tbody id="sales-body"></tbody></table></div><p class="note" id="table-info"></p></section></section>'''
    body+=f'<script type="application/json" id="sales-json">{data}</script><p class="note">Python 负责生成数据与离线统计；本页用 JavaScript 在浏览器内筛选，不需要服务器或账户。<a class="textlink" href="articles/09-dashboard.html">阅读实现过程</a></p>'
    write('dashboard.html',layout('数据看板',body,'dashboard'))


def build_results():
    run=load('run-all');excel=load('excel-report');pi=load('monte-carlo');agent=load('doc-agent')
    body=intro('RUN / VERIFY / REPRODUCE','结果可以看，也可以复现。',f'运行环境：Python {run["python"]} · 本次完整执行：{run["executed_at"][:19].replace("T"," ")}（北京时间）。所有数据均为本项目的教学样例。')
    body+='<div class="gridtwo"><section class="panel"><div class="eyebrow">EXECUTION</div><h2>9 个入口执行完成</h2>'+table(['实验入口','结果'],[[k,'已生成输出'] for k in run['results']])+'</section><section class="panel"><div class="eyebrow">VERIFICATION</div><h2>18 项自动检查通过</h2><p>覆盖递归几何、轨迹输入、金额核算、分词、抽取式摘要，以及爬虫的 robots 规则、重复页面、跨域终止和超时重试。</p><p class="check">Turtle 桌面窗口已实际运行</p><p class="note">本机曾遇到 Tcl/Tk 库路径问题，现已定位并修复。复现入口见绘图文章。</p><div class="filelinks"><a href="downloads/verification.txt">查看验证记录</a><a href="downloads/run-all.json">完整运行记录</a></div></section></div>'
    body+='<section class="panel"><h2>Excel 数据清洗与报表</h2><p>16 条输入，8 条有效记录，8 条异常记录；11 月 7 笔有效订单，合计 289.00 元。</p>'+table(['原始 Excel 行号','隔离或校验原因'],[[r['row'],r['reason']] for r in excel['issues']])+'<div class="filelinks"><a href="downloads/sales-input.xlsx">输入工作簿</a><a href="downloads/sales-report.xlsx">输出工作簿</a></div></section>'
    body+='<section class="panel"><h2>文档审查与抽取式摘要</h2><p class="note">本地处理 · 未调用大模型 · 摘要句可在原文中找到</p>'
    for r in agent['reports']:body+='<h3>'+esc(r['file'])+'</h3><p>'+esc(' '.join(r['summary']))+'</p><p class="note">规则建议：'+esc(r['review']['recommendation'])+'</p>'
    sim=agent['monte_carlo'];body+=f'<p class="note">关键词“{sim["keyword"]}”五次抽样至少命中一次：理论 {sim["theoretical"]:.4%}，一万次模拟 {sim["empirical"]:.4%}。</p></section>'
    body+='<section class="panel"><h2>三页爬虫实际输出</h2>'+table(['标题','作者','相对链接'],[[r['title'],r['author'],r['url']] for r in load('books')])+'<pre class="resultpre">'+esc('\n'.join(load('crawler')['events']))+'</pre><div class="filelinks"><a href="downloads/books.csv">抓取 CSV</a><a href="downloads/books.json">抓取 JSON</a></div></section>'
    body+='<section class="panel prose"><h2>在自己的电脑重新运行</h2><pre><code>python -m venv .venv\n.venv\\Scripts\\python -m pip install -r requirements.txt\n.venv\\Scripts\\python run.py all\n.venv\\Scripts\\python -m unittest discover -s tests -v\n.venv\\Scripts\\python tools/build_site.py\n.venv\\Scripts\\python -m http.server 8765 --directory docs</code></pre><p class="note">以上为 Windows 命令。macOS / Linux 将虚拟环境解释器路径改为 .venv/bin/python，并安装 Tk 与中文字体。然后打开 http://localhost:8765/。</p><div class="filelinks"><a href="downloads/python-lab-source.zip" download>完整源码与文章 ZIP</a><a href="downloads/python-lab-results.zip" download>全部结果文件 ZIP</a><a href="'+REPO+'">GitHub 仓库</a></div></section>'
    shots=sorted((ROOT/'screenshots').glob('*.jpg')) if (ROOT/'screenshots').exists() else []
    if shots:
        body+='<section class="panel"><h2>实际运行页面截图</h2><p class="note">浏览器实际渲染截图，与 Python 导出图像分别保存。</p><div class="filelinks">'+''.join(f'<a href="assets/screenshots/{p.name}">{p.stem}</a>' for p in shots)+'</div></section>'
    write('results.html',layout('运行与交付',body,'results'))


def build_about():
    text=(ROOT/'SOURCE_NOTES.md').read_text(encoding='utf-8')
    body=intro('ABOUT / SOURCES / AVAILABILITY','写下过程，也说明依据。','这是洪耀东的 Python 程序设计作业与实验手记。设计沿用个人博客的记录感，并换成更适合实验目录、数据和图像的工作台布局。')+'<article class="panel prose">'+markdown.markdown(text,extensions=['tables','fenced_code'])+'</article>'
    write('about.html',layout('关于与参考',body,'about'))


def package():
    downloads=DIST/'downloads';downloads.mkdir(exist_ok=True)
    for path in OUT.iterdir():
        if path.is_file():shutil.copy2(path,downloads/path.name)
    shutil.copy2(ROOT/'data/sales-input.xlsx',downloads/'sales-input.xlsx')
    verification=ROOT/'logs/verification.txt'
    if verification.exists():shutil.copy2(verification,downloads/'verification.txt')
    with zipfile.ZipFile(downloads/'python-lab-results.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.iterdir()):
            if p.is_file():z.write(p,'outputs/'+p.name)
    with zipfile.ZipFile(downloads/'python-lab-source.zip','w',zipfile.ZIP_DEFLATED) as z:
        for folder in ['labs','data','articles','tools','tests','site','screenshots','logs']:
            for p in sorted((ROOT/folder).rglob('*')):
                if p.is_file() and '__pycache__' not in p.parts and p.name!='github_local.py':z.write(p,p.relative_to(ROOT))
        for name in ['README.md','SOURCE_NOTES.md','requirements.txt','run.py']:
            if (ROOT/name).exists():z.write(ROOT/name,name)


def main():
    shutil.copytree(ROOT/'site/assets',DIST/'assets',dirs_exist_ok=True)
    images=DIST/'assets/images';images.mkdir(exist_ok=True)
    for path in OUT.glob('*.png'):shutil.copy2(path,images/path.name)
    if (ROOT/'screenshots').exists():shutil.copytree(ROOT/'screenshots',DIST/'assets/screenshots',dirs_exist_ok=True)
    build_index();build_articles();build_gallery();build_dashboard();build_results();build_about();package()
    write('.nojekyll','')
    write('404.html',layout('页面未找到',intro('404 / PAGE NOT FOUND','这页手记暂时找不到。','可以回到实验目录，继续浏览所有实验。')+'<a class="button primary" href="'+URL+'">回到实验目录</a>',prefix=URL))
    pages=['index.html','gallery.html','dashboard.html','results.html','about.html']+['articles/'+a[0]+'.html' for a in ARTICLES]
    write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+URL+p+'</loc></url>' for p in pages)+'</urlset>')
    write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+URL+'sitemap.xml\n')
    print(f'Built {len(pages)} pages and downloads at {DIST}')


if __name__=='__main__':main()
