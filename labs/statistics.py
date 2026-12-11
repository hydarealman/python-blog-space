import math
import random
from .common import COLORS, plt, save_fig, save_json


def estimate_pi(total=20000, seed=2026):
    if not isinstance(total, int) or isinstance(total, bool) or total < 1:
        raise ValueError('投点数必须为正整数')
    rng=random.Random(seed)
    points=[(rng.random(),rng.random()) for _ in range(total)]
    inside=[x*x+y*y<=1 for x,y in points]
    return points, inside, 4*sum(inside)/total


def run():
    points,inside,value=estimate_pi()
    fig,axs=plt.subplots(1,2,figsize=(13,5))
    for flag,color,label in [(True,COLORS[0],'圆内'),(False,COLORS[2],'圆外')]:
        chosen=[p for p,f in zip(points,inside) if f==flag]
        axs[0].scatter([p[0] for p in chosen],[p[1] for p in chosen],s=1,c=color,label=label,alpha=.5)
    theta=[i*math.pi/400 for i in range(201)]
    axs[0].plot([math.cos(t) for t in theta],[math.sin(t) for t in theta],c='#163250',lw=2)
    axs[0].set_aspect('equal'); axs[0].legend(markerscale=5);axs[0].set_title(f'20,000 个点 · π ≈ {value:.5f}')
    counts=[200,2000,20000]
    values=[estimate_pi(n)[2] for n in counts]
    axs[1].plot(counts,values,'o-',color=COLORS[0],label='固定种子估计值');axs[1].axhline(math.pi,c=COLORS[2],ls='--',label='math.pi')
    axs[1].set_xscale('log');axs[1].set_xlabel('投点数量（对数轴）');axs[1].set_title('同一随机序列的前缀比较');axs[1].legend()
    fig.tight_layout();save_fig(fig,'monte-carlo')
    result={'seed':2026,'samples':[{'n':n,'inside':sum(estimate_pi(n)[1]),'pi':v,'absolute_error':abs(v-math.pi)} for n,v in zip(counts,values)]}
    save_json('monte-carlo',result);return result
