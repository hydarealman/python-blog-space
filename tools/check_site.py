"""验证所有本地 HTML 资源、页面及锚点，适用于项目 Pages 子路径。"""
from pathlib import Path
from urllib.parse import unquote, urlsplit
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]/'docs'
errors=[];links=0;pages=list(ROOT.rglob('*.html'))
for page in pages:
    soup=BeautifulSoup(page.read_text(encoding='utf-8'),'html.parser')
    if not soup.title:errors.append(f'{page.name}: 缺少标题')
    for node in soup.select('[href],[src]'):
        url=node.get('href') or node.get('src');parts=urlsplit(url)
        if parts.scheme or parts.netloc or url.startswith('data:'):continue
        links+=1
        dest=(page.parent/unquote(parts.path)).resolve() if parts.path else page
        if dest.is_dir():dest=dest/'index.html'
        if not dest.exists():errors.append(f'{page.relative_to(ROOT)}: 不存在 {url}');continue
        if parts.fragment and dest.suffix=='.html':
            target=BeautifulSoup(dest.read_text(encoding='utf-8'),'html.parser')
            if target.find(id=unquote(parts.fragment)) is None:errors.append(f'{page.name}: 锚点不存在 {url}')
print(f'Checked {len(pages)} HTML pages, {links} local links/assets, {len(errors)} errors')
for error in errors:print(error)
raise SystemExit(bool(errors))
