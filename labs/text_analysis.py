from collections import Counter
from functools import lru_cache
import re
import jieba
import numpy as np
from wordcloud import WordCloud
from .common import DATA, OUT, FONT, COLORS, plt, save_fig, save_csv, save_json


@lru_cache(maxsize=2)
def tokenizer(custom=True):
    segmenter=jieba.Tokenizer()
    if custom:
        with (DATA/'userdict.txt').open('rb') as dictionary:
            segmenter.load_userdict(dictionary)
    return segmenter


def word_counts(text, custom=True):
    stop=set((DATA/'stopwords.txt').read_text(encoding='utf-8').splitlines())
    # 用空格替换标点，保留原有词边界，不把两个句子粘合。
    clean=re.sub(r'[^\u4e00-\u9fff]+',' ',text)
    return Counter(w for w in tokenizer(custom).lcut(clean) if len(w)>1 and w not in stop and w.strip())


def run(text=None):
    if text is None:text='\n'.join(p.read_text(encoding='utf-8') for p in sorted((DATA/'docs').glob('*.md')))
    counts=word_counts(text)
    if not counts:raise ValueError('筛选后没有有效词语，请输入中文正文')
    ranked=sorted(counts.items(),key=lambda x:(-x[1],x[0]))
    save_csv('word-frequency',[{'词语':w,'词频':n} for w,n in ranked])
    fig,axs=plt.subplots(1,2,figsize=(14,6))
    top=ranked[:10][::-1];axs[0].barh([w for w,n in top],[n for w,n in top],color=COLORS[0]);axs[0].set_xlabel('出现次数');axs[0].set_title('教学文档 · Top 10 词频')
    if not FONT:raise RuntimeError('需要中文字体：Windows 微软雅黑或 Linux 文泉驿微米黑')
    WordCloud(font_path=str(FONT),width=1000,height=600,background_color='white',random_state=2026,colormap='winter',collocations=False).generate_from_frequencies(counts).to_file(str(OUT/'wordcloud-rectangle.png'))
    yy,xx=np.ogrid[-1:1:500j,-1:1:700j];mask=np.where(xx**2+yy**2>1,255,0).astype(np.uint8)
    wc=WordCloud(font_path=str(FONT),width=1000,height=700,background_color='#f5f8fc',random_state=2026,colormap='winter',mask=mask,collocations=False).generate_from_frequencies(counts)
    wc.to_file(str(OUT/'wordcloud.png'));axs[1].imshow(wc);axs[1].axis('off');axs[1].set_title('自定义词典 + 停用词 + 椭圆掩膜')
    fig.tight_layout();save_fig(fig,'text-analysis')
    sentence='发现预约冲突时，设备预约系统应提示可选时段。'
    result={'documents':3,'tokens':sum(counts.values()),'unique_words':len(counts),'top10':ranked[:10],
            'segmentation':{'default':tokenizer(False).lcut(sentence),'custom':tokenizer().lcut(sentence)},'dataset':'设备管理样例文档'}
    save_json('text-analysis',result);return result
