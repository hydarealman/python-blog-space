"""离线生成教学数据与统计结果，静态网页读取同一份数据进行筛选。"""
import random
from .common import DATA, COLORS, plt, save_fig, save_json, save_csv


def sales_data():
    rng=random.Random(2026)
    products=[('笔记本','文具',8.5,5),('签字笔','文具',2,1),('矿泉水','饮品',2,1.1),('果汁','饮品',5,3),('面包','食品',6,4),('饼干','食品',7.5,4.5)]
    rows=[]
    for i in range(180):
        name,category,price,cost=rng.choice(products);quantity=rng.randint(1,8)
        rows.append({'id':f'S{i+1:04}','date':f'2026-11-{rng.randint(1,30):02}','store':rng.choice(['东区店','西区店']),
                     'product':name,'category':category,'quantity':quantity,'price':price,'cost':cost,'revenue':round(quantity*price,2),'profit':round(quantity*(price-cost),2)})
    return rows


def summarize(rows):
    revenue=round(sum(r['revenue'] for r in rows),2);profit=round(sum(r['profit'] for r in rows),2)
    return {'orders':len(rows),'units':sum(r['quantity'] for r in rows),'revenue':revenue,'profit':profit,'margin':profit/revenue if revenue else 0}


def run():
    rows=sales_data();summary=summarize(rows)
    save_csv('sales-data',rows);save_json('sales-data',rows);save_json('dashboard',summary)
    from collections import defaultdict
    daily=defaultdict(float);cats=defaultdict(float);stores=defaultdict(float)
    for r in rows:daily[r['date']]+=r['revenue'];cats[r['category']]+=r['revenue'];stores[r['store']]+=r['revenue']
    fig,axs=plt.subplots(1,3,figsize=(15,5),gridspec_kw={'width_ratios':[2,1,1]})
    dates=sorted(daily);axs[0].plot(range(1,31),[daily[d] for d in dates],c=COLORS[0]);axs[0].fill_between(range(1,31),[daily[d] for d in dates],alpha=.1,color=COLORS[0]);axs[0].set_title('11 月每日销售额');axs[0].set_xlabel('日');axs[0].set_ylabel('元')
    axs[1].bar(list(cats),list(cats.values()),color=COLORS[:3]);axs[1].set_title('品类销售额')
    axs[2].pie(list(stores.values()),labels=list(stores),autopct='%1.1f%%',colors=COLORS[:2],wedgeprops={'width':.4});axs[2].set_title('门店贡献')
    fig.suptitle(f'校园便利店 · 模拟数据   |   {summary["orders"]} 笔订单   ¥{summary["revenue"]:,.2f}',fontsize=18);fig.tight_layout();save_fig(fig,'dashboard')
    # 补充第一位同学博客中的学生成绩主题，独立记录统计口径。
    rng=random.Random(42);students=[{'id':f'P{i+1:03}','class':'一班' if i<12 else '二班','math':rng.randint(45,100),'python':rng.randint(50,100),'english':rng.randint(50,100)} for i in range(24)]
    averages={subject:sum(s[subject] for s in students)/len(students) for subject in ['math','python','english']}
    fig,ax=plt.subplots(figsize=(9,4));ax.bar(['数学','Python','英语'],averages.values(),color=COLORS[:3]);ax.set_ylim(0,100);ax.set_ylabel('平均分');ax.set_title('学生成绩概览 · 24 条模拟有效记录')
    for i,value in enumerate(averages.values()):ax.text(i,value+1,f'{value:.2f}',ha='center')
    save_fig(fig,'student-dashboard');save_csv('student-data',students);save_json('student-dashboard',{'count':len(students),'averages':averages})
    return summary
