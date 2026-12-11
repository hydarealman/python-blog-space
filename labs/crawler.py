"""仅抓取自建本地练习站；请求、解析、翻页与导出分开。"""
import functools
import json
import threading
import time
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urljoin, urlsplit, urldefrag
from urllib.robotparser import RobotFileParser
import requests
from bs4 import BeautifulSoup
from .common import DATA, save_json, save_csv


def parse_page(html, base):
    soup=BeautifulSoup(html,'html.parser');rows=[];issues=[]
    for card in soup.select('article.book'):
        title=card.select_one('h2 a')
        if title is None or not title.get_text(strip=True) or not title.get('href'):
            issues.append('书目缺少标题或链接，跳过');continue
        author=card.select_one('.author')
        url=urldefrag(urljoin(base,title['href']))[0]
        if urlsplit(url).scheme not in ('http','https'):
            issues.append('书目链接协议不支持，跳过');continue
        rows.append({'title':title.get_text(strip=True),'author':author.get_text(strip=True) if author else '未知作者','url':url})
    nxt=soup.select_one('a.next[href]')
    return rows,urljoin(base,nxt['href']) if nxt else None,issues


class BookCrawler:
    def __init__(self, start, delay=2, retries=3, timeout=10, max_pages=10):
        self.start=start;self.delay=max(2,delay);self.retries=retries;self.timeout=timeout;self.max_pages=max_pages
        self.origin=(urlsplit(start).scheme,urlsplit(start).netloc)
        self.session=requests.Session();self.session.headers['User-Agent']='PythonCourseLab/1.0 (local teaching crawler)'
        self.events=[];self.last_request=None
        self.request_log=[]

    def fetch(self,url):
        for attempt in range(self.retries+1):
            if self.last_request is not None:time.sleep(max(0,self.delay-(time.monotonic()-self.last_request)))
            self.last_request=time.monotonic()
            try:
                response=self.session.get(url,timeout=self.timeout,allow_redirects=False)
                self.request_log.append({'url':url,'status':response.status_code,'elapsed':round(time.monotonic()-self.last_request,4),'attempt':attempt+1})
                response.raise_for_status()
                if 300<=response.status_code<400:raise ValueError('练习爬虫不跟随重定向')
                response.encoding='utf-8';return response.text
            except (requests.ConnectionError,requests.Timeout):
                self.events.append(f'连接失败，尝试 {attempt+1}/{self.retries+1}')
                if attempt==self.retries:raise

    def crawl(self):
        robot_url=urljoin(self.start,'/robots.txt');robot=RobotFileParser();robot.set_url(robot_url)
        robot.parse(self.fetch(robot_url).splitlines())
        url=self.start;visited=set();seen=set();result=[]
        while url and len(visited)<self.max_pages:
            if url in visited:self.events.append('翻页形成循环，已终止');break
            if (urlsplit(url).scheme,urlsplit(url).netloc)!=self.origin:
                self.events.append('下一页跨域，已终止');break
            if not robot.can_fetch(self.session.headers['User-Agent'],url):self.events.append('robots.txt 禁止访问，已终止');break
            visited.add(url)
            rows,nxt,issues=parse_page(self.fetch(url),url);self.events.extend(issues)
            for row in rows:
                if row['url'] in seen:self.events.append('重复书目：'+row['title']);continue
                seen.add(row['url']);result.append(row)
            url=nxt
        self.events.append(f'处理 {len(visited)} 页，保留 {len(result)} 条书目')
        return result


def crawl_simple(url):
    """单页函数版：便于和职责分离后的类版本对比。"""
    response=requests.get(url,headers={'User-Agent':'PythonCourseLab/1.0'},timeout=10)
    response.raise_for_status();response.encoding='utf-8'
    return parse_page(response.text,url)[0]


def run():
    class QuietHandler(SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
    handler=functools.partial(QuietHandler,directory=str(DATA/'book-site'))
    server=ThreadingHTTPServer(('127.0.0.1',0),handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        base=f'http://127.0.0.1:{server.server_port}/'
        crawler=BookCrawler(base+'index.html');rows=crawler.crawl()
        # 端口每次运行不同：输出转换成稳定的相对地址，原始请求位置记录在日志中。
        for row in rows:row['url']=row['url'].removeprefix(base)
        save_csv('books',rows,fields=['title','author','url']);save_json('books',rows)
        result={'books':rows,'events':crawler.events,'requests':crawler.request_log,'source':'本地三页练习站','timeout':10,'extra_retries':3,'request_interval_seconds':2}
        save_json('crawler',result);return result
    finally:server.shutdown();server.server_close();thread.join()
