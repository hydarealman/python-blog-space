"""生成作业博客；两个实验2各有独立文章、入口和下载包。"""
from pathlib import Path
import ast
import hashlib
import html
import json
import shutil
import sys
import zipfile
import markdown
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from assignments.registry import PROJECTS
DIST=ROOT/'docs'
REPO='https://github.com/hydarealman/python-blog-space'
BASE='https://hydarealman.github.io/python-blog-space/'
DESCRIPTIONS={1:'基础计算、随机投点和 Excel 清洗报表，附工作簿、代码及程序运行截图。',2:'使用 Streamlit、Pandas、Plotly 制作校园便利店销售及学生成绩数据看板。',8:'使用 Turtle 画笔轨迹递归绘制科赫雪花，验证线段数、周长、面积与闭合误差。',3:'用函数生成任意 N×N 字符田字格，读取轨迹文件绘制五角星。',4:'切片删除、浅拷贝、可哈希性、保序去重及选课集合统计。',5:'jieba 分词、自定义词典、词频 CSV、矩形和椭圆中文词云。',6:'批量处理文档、抽取原句摘要、规则审查和异常文件测试。',7:'实际抓取三页网页，完成字段提取、分页去重、循环终止及 CSV 导出。'}
OUTPUTS={1:['basics.json','monte-carlo.json','monte-carlo.png','excel-report.json','sales-report.xlsx'],2:['dashboard.json','sales-data.csv','sales-data.json','student-data.csv','student-dashboard.png'],8:['fractals.json','fractals.png','koch.json','koch.png','turtle-gallery.png','digital-date.png'],3:['grid-lab.json','grid.txt','grid-trajectory.png'],4:['containers.json'],5:['text-analysis.json','word-frequency.csv','wordcloud.png','wordcloud-rectangle.png','text-analysis.png'],6:['doc-agent.json','doc-agent.html','agent-fault-test.json'],7:['books.csv','books.json','crawler.json']}


def post_id(number):return PROJECTS[number].get('article_id',f'assignment-{number:02}')
def label(number):return PROJECTS[number].get('label',f'作业{number}')


def asset_version(path):
    """文件内容变化时更新 URL，避免浏览器继续使用旧截图或下载包。"""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def write(path,content):
    path=DIST/path;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(content,encoding='utf-8')


def shell(title,body,prefix=''):
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} - Python作业博客</title><meta name="description" content="Python课程作业1至作业7的代码、实验过程和运行截图"><link rel="icon" href="{prefix}assets/favicon.svg"><link rel="stylesheet" href="{prefix}assets/style.css"></head><body><a class="skip" href="#content">跳到正文</a><header><div class="top"><a class="brand" href="{prefix}index.html"><span>Python</span> 作业博客</a><nav><a href="{prefix}index.html">全部作业</a><a href="{REPO}/tree/main/assignments">GitHub源码</a></nav><span class="author">洪耀东</span></div></header><main id="content">{body}</main></body></html>'''


def extract_function(path,name):
    source=path.read_text(encoding='utf-8');tree=ast.parse(source)
    fn=next(node for node in tree.body if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name==name)
    return '\n'.join(source.splitlines()[fn.lineno-1:fn.end_lineno])


def source_sections(number):
    p=PROJECTS[number];parts=['<h2 id="source-code">完整源码</h2>']
    for name in p['sources']:
        path=ROOT/'labs'/name
        if number==3 and name=='geometry.py':code='\n\n'.join(extract_function(path,f) for f in ['Pen','grid','read_trajectory','draw_path'])
        elif number==6 and name=='text_analysis.py':code='\n\n'.join(extract_function(path,f) for f in ['tokenizer','word_counts'])
        else:code=path.read_text(encoding='utf-8')
        parts.append(f'<h3>{html.escape(name)}</h3><p><a href="{REPO}/blob/main/labs/{name}">在GitHub查看 {name}</a></p><pre><code>{html.escape(code)}</code></pre>')
    ui={1:'excel_view',2:'dashboard_view',3:'grid_view',4:'containers_view',5:'text_view',6:'agent_view',7:'crawler_view',8:'fractal_view'}[number]
    code=extract_function(ROOT/'assignments/ui.py',ui)
    parts.append(f'<h3>Python 运行界面：{ui}()</h3><p><a href="{REPO}/blob/main/assignments/ui.py">查看完整界面代码及依赖导入</a></p><pre><code>{html.escape(code)}</code></pre>')
    return ''.join(parts)


def article(number):
    p=PROJECTS[number];raw=(ROOT/'articles'/(post_id(number)+'.md')).read_text(encoding='utf-8')
    soup=BeautifulSoup(markdown.markdown(raw,extensions=['fenced_code','tables','toc']),'html.parser');soup.h1.decompose()
    for img in soup.select('img'):
        old=img['src'];assert old.startswith('../screenshots/assignments/')
        file=ROOT/old.removeprefix('../');assert file.is_file(),f'缺少运行截图: {file}'
        img['src']='../assets/runs/'+file.name+'?v='+asset_version(file);img['loading']='lazy';img['width']='1280';img['height']='720'
    files=''.join(f'<a href="../downloads/{name}">{name}</a>' for name in OUTPUTS[number])
    package_version=asset_version(DIST/'downloads'/(post_id(number)+'.zip'))
    body=f'<div class="breadcrumb"><a href="../index.html">全部作业</a> / {label(number)}</div><article class="post"><h1>{label(number)}：{p["title"]}</h1><p class="meta">洪耀东　2026-12-11　Python 课程作业</p><div class="source-links"><a href="{REPO}/tree/main/assignments/{p["slug"]}">本作业GitHub源码</a><a href="../downloads/{post_id(number)}.zip?v={package_version}" download>下载本作业项目</a></div>'
    body+=str(soup)+f'<h2>结果文件</h2><p class="filelinks">{files}</p>'+source_sections(number)
    body+='<div class="post-nav">'
    ordered=list(PROJECTS);position=ordered.index(number)
    if position>0:
        previous=ordered[position-1];body+=f'<a href="{post_id(previous)}.html">上一篇：{label(previous)} · {PROJECTS[previous]["title"]}</a>'
    if position<len(ordered)-1:
        following=ordered[position+1];body+=f'<a href="{post_id(following)}.html">下一篇：{label(following)} · {PROJECTS[following]["title"]}</a>'
    return body+'</div></article>'


def package(number):
    p=PROJECTS[number];target=DIST/'downloads'/(post_id(number)+'.zip');target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as archive:
        for folder in ['labs','data','.streamlit']:
            for path in (ROOT/folder).rglob('*'):
                if path.is_file() and '__pycache__' not in path.parts:archive.write(path,path.relative_to(ROOT))
        for path in (ROOT/'assignments').glob('*.py'):archive.write(path,path.relative_to(ROOT))
        for path in (ROOT/'assignments'/p['slug']).glob('*'):
            if path.is_file():archive.write(path,path.relative_to(ROOT))
        raw=(ROOT/'articles'/(post_id(number)+'.md')).read_text(encoding='utf-8')
        for image in BeautifulSoup(markdown.markdown(raw),'html.parser').select('img'):
            path=ROOT/image['src'].removeprefix('../');archive.write(path,path.relative_to(ROOT))
        for filename in OUTPUTS[number]+[post_id(number)+'-run.json']:
            path=ROOT/'outputs'/filename;assert path.is_file();archive.write(path,path.relative_to(ROOT))
        for path in [ROOT/'requirements.txt',ROOT/'run.py']:archive.write(path,path.relative_to(ROOT))


def main():
    # docs 完全由本脚本生成；删除前验证实际路径仍位于项目根目录。
    target=DIST.resolve();assert target.parent==ROOT.resolve() and target.name=='docs'
    if target.exists():shutil.rmtree(target)
    (DIST/'assets/runs').mkdir(parents=True);(DIST/'downloads').mkdir()
    shutil.copy2(ROOT/'site/assets/homework.css',DIST/'assets/style.css');shutil.copy2(ROOT/'site/assets/favicon.svg',DIST/'assets/favicon.svg')
    for number in PROJECTS:
        raw=(ROOT/'articles'/(post_id(number)+'.md')).read_text(encoding='utf-8')
        for image in BeautifulSoup(markdown.markdown(raw),'html.parser').select('img'):
            path=ROOT/image['src'].removeprefix('../');shutil.copy2(path,DIST/'assets/runs'/path.name)
    for number in PROJECTS:
        for name in OUTPUTS[number]:shutil.copy2(ROOT/'outputs'/name,DIST/'downloads'/name)
        package(number)
        write('articles/'+post_id(number)+'.html',shell(label(number)+'：'+PROJECTS[number]['title'],article(number),'../'))
    rows='';firstshots={1:'report-overview.jpg',2:'sales-dashboard.jpg',8:'koch-window.jpg',3:'grid-and-star.jpg',4:'container-slices.jpg',5:'text-wordcloud.jpg',6:'document-summary.jpg',7:'crawler-results.jpg'}
    for number,p in PROJECTS.items():
        version=asset_version(DIST/'assets/runs'/firstshots[number])
        rows+=f'<article class="post-preview"><a class="preview-title" href="articles/{post_id(number)}.html"><h2>{label(number)}：{p["title"]}</h2></a><div class="preview-body"><a href="articles/{post_id(number)}.html" tabindex="-1" aria-hidden="true"><img src="assets/runs/{firstshots[number]}?v={version}" alt="{label(number)}的程序实际运行截图" width="200" height="113"></a><div><p>{DESCRIPTIONS[number]}</p><p class="preview-meta">2026-12-11 · 洪耀东</p><a class="read" href="articles/{post_id(number)}.html">阅读全文</a><a class="git" href="{REPO}/tree/main/assignments/{p["slug"]}">项目源码</a></div></div></article>'
    write('index.html',shell('作业1至作业7',f'<h1 class="list-title">Python 课程作业</h1>{rows}'))
    write('404.html',shell('页面未找到','<article class="post"><h1>页面未找到</h1><p><a href="'+BASE+'">返回作业文章列表</a></p></article>',BASE))
    write('.nojekyll','');urls=[BASE]+[BASE+'articles/'+post_id(i)+'.html' for i in PROJECTS]
    write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+u+'</loc></url>' for u in urls)+'</urlset>')
    write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n')
    print('已构建：8篇正文，含两个独立的实验2及对应源码包与运行截图')


if __name__=='__main__':main()
