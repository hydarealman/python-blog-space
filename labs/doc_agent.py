"""确定性的本地文档处理流程：读取、分词、审查、抽取、验证。"""
import html
import math
import random
import re
from .common import DATA, OUT, save_json
from .text_analysis import word_counts


def summarize(text, limit=2):
    body=re.sub(r'^\s*#+[^\n]*$', '', text, flags=re.MULTILINE)
    sentences=[s.strip() for s in re.split(r'(?<=[。！？])',body) if s.strip()]
    counts=word_counts(text)
    ranked=sorted(enumerate(sentences),key=lambda pair:sum(n for w,n in counts.items() if w in pair[1])/max(len(pair[1]),1),reverse=True)[:limit]
    return [sentence for _,sentence in sorted(ranked)]


def inspect_document(path):
    text=path.read_text(encoding='utf-8-sig')
    if not text.strip():raise ValueError('空文档')
    counts=word_counts(text)
    return {'file':path.name,'characters':len(text),'keywords':counts.most_common(5),'summary':summarize(text),
            'review':{'has_asset_id':'资产编号' in text,'has_responsible_role':'设备管理员' in text,
                      'recommendation':'补充资产编号字段' if '资产编号' not in text else '保留资产编号以便追溯'}}


def run(folder=None):
    folder=folder or DATA/'docs'
    reports=[];errors=[]
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() not in ('.txt','.md') or not path.is_file():continue
        try:reports.append(inspect_document(path))
        except (UnicodeError,OSError,ValueError) as exc:errors.append({'file':path.name,'error':str(exc)})
    # 从本批语料的 token 多重集中有放回抽取 5 次，检查是否命中最高频词。
    combined=word_counts('\n'.join(p.read_text(encoding='utf-8-sig') for p in sorted(folder.iterdir()) if p.name in {r['file'] for r in reports}))
    pool=list(combined.elements());rng=random.Random(2026)
    if pool:
        key,count=combined.most_common(1)[0]; theoretical=1-(1-count/len(pool))**5
        empirical=sum(key in rng.choices(pool,k=5) for _ in range(10000))/10000
    else:key=None;theoretical=empirical=None
    result={'mode':'本地规则审查与抽取式摘要（未调用大模型）','reports':reports,'errors':errors,
            'monte_carlo':{'keyword':key,'draws':5,'trials':10000,'theoretical':theoretical,'empirical':empirical}}
    save_json('doc-agent',result)
    body=''.join('<article><h2>'+html.escape(r['file'])+'</h2><p>'+html.escape(' '.join(r['summary']))+'</p><p>'+html.escape(r['review']['recommendation'])+'</p></article>' for r in reports)
    (OUT/'doc-agent.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>本地文档审查结果</title><style>body{max-width:900px;margin:60px auto;font:18px/1.9 system-ui;background:#f5f8fc;color:#152944;padding:24px}article{background:white;padding:24px;margin:20px 0;border:1px solid #dae3ef}</style><h1>设备文档审查与摘要</h1><p>自编教学语料 · 规则审查 · 抽取式摘要</p>'+body+'</html>',encoding='utf-8')
    return result
