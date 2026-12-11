"""真实 Python 运算的 Streamlit 界面，不读取博客 HTML。"""
from datetime import date
import json
import tempfile
import shutil
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from assignments.registry import PROJECTS
from assignments.runner import execute
from labs.common import DATA,OUT


def read(name):return json.loads((OUT/(name+'.json')).read_text(encoding='utf-8'))


def excel_view():
    result=read('excel-report');a,b,c,d=st.columns(4)
    a.metric('输入记录',result['input_rows']);b.metric('有效记录',result['valid_rows_all_months'])
    c.metric('异常记录',result['issue_rows']);d.metric('11月销售额',f'¥{result["monthly_revenue"]:.2f}')
    st.subheader('Excel 清洗后的有效明细')
    st.dataframe(pd.read_excel(OUT/'sales-report.xlsx',sheet_name='有效明细'),hide_index=True,width='stretch')
    st.subheader('异常记录与处理原因')
    st.dataframe(pd.DataFrame(result['issues']).rename(columns={'row':'输入行号','reason':'原因'}),hide_index=True,width='stretch')
    st.download_button('下载生成的 Excel 报表',(OUT/'sales-report.xlsx').read_bytes(),file_name='sales-report.xlsx')
    st.subheader('基础练习结果')
    basic=read('basics');a,b,c=st.columns(3);a.metric('1!＋…＋10!',basic['factorial_sum_10']);b.metric('不重复三位数',len(basic['three_digit_numbers']));c.metric('BMI',basic['bmi'])
    st.code('三位数：'+', '.join(map(str,basic['three_digit_numbers']))+'\n固定种子随机数：'+str(basic['seeded_numbers']),language='text')
    st.subheader('随机投点估计圆周率');st.image(str(OUT/'monte-carlo.png'),width='stretch')


def fractal_view():
    from labs.geometry import snowflake,draw_path
    from labs.fractals import sierpinski
    from labs.common import plt
    from matplotlib.collections import PolyCollection
    order=st.slider('递归阶数',0,5,3)
    pen=snowflake(order);triangles=sierpinski(order)
    a,b,c=st.columns(3);a.metric('科赫雪花线段数',len(pen.segments));b.metric('三角形个数',len(triangles));c.metric('谢尔宾斯基面积比例',f'{(3/4)**order:.4f}')
    fig,axs=plt.subplots(1,2,figsize=(12,5));draw_path(axs[0],pen);axs[0].set_title(f'{order} 阶科赫雪花')
    axs[1].add_collection(PolyCollection(triangles,facecolors='#245eea',edgecolors='none'));axs[1].autoscale();axs[1].set_aspect('equal');axs[1].axis('off');axs[1].set_title(f'{order} 阶谢尔宾斯基三角形')
    st.pyplot(fig);plt.close(fig)
    st.dataframe(pd.DataFrame(read('fractals')),hide_index=True,width='stretch')


def dashboard_view():
    mode=st.radio('实验内容',['销售数据看板','学生成绩看板'],horizontal=True)
    if mode=='学生成绩看板':
        df=pd.read_csv(OUT/'student-data.csv');classroom=st.selectbox('班级',['全部','一班','二班'])
        if classroom!='全部':df=df[df['class']==classroom]
        means=df[['math','python','english']].mean();a,b,c=st.columns(3);a.metric('学生人数',len(df));b.metric('Python平均分',f'{means["python"]:.2f}');c.metric('Python及格率',f'{(df["python"]>=60).mean():.1%}')
        st.plotly_chart(px.bar(x=['数学','Python','英语'],y=means.to_list(),labels={'x':'科目','y':'平均分'},title='各科平均分'),width='stretch')
        st.dataframe(df,hide_index=True,width='stretch');return
    df=pd.DataFrame(read('sales-data'))
    a,b,c=st.columns([1,1,2]);store=a.selectbox('门店',['全部','东区店','西区店']);category=b.selectbox('品类',['全部','文具','饮品','食品'])
    span=c.date_input('统计日期区间',(date(2026,11,1),date(2026,11,30)))
    if store!='全部':df=df[df['store']==store]
    if category!='全部':df=df[df['category']==category]
    if len(span)!=2:st.info('请选择完整的起止日期');return
    df=df[(df['date']>=str(span[0]))&(df['date']<=str(span[1]))]
    revenue=df['revenue'].sum();profit=df['profit'].sum();a,b,c,d,e=st.columns(5)
    a.metric('销售额',f'¥{revenue:,.2f}');b.metric('订单数',len(df));c.metric('商品件数',int(df['quantity'].sum()));d.metric('毛利',f'¥{profit:,.2f}');e.metric('毛利率',f'{profit/revenue if revenue else 0:.2%}')
    if df.empty:st.info('当前筛选没有订单');return
    a,b=st.columns([1.6,1])
    a.plotly_chart(px.line(df.groupby('date',as_index=False)['revenue'].sum(),x='date',y='revenue',title='每日销售额',labels={'date':'日期','revenue':'销售额 / 元'}),width='stretch')
    b.plotly_chart(px.bar(df.groupby('category',as_index=False)['revenue'].sum(),x='category',y='revenue',title='品类销售额',labels={'category':'品类','revenue':'元'},color='category'),width='stretch')
    a,b=st.columns(2)
    a.plotly_chart(px.pie(df.groupby('store',as_index=False)['revenue'].sum(),names='store',values='revenue',hole=.45,title='门店销售额占比'),width='stretch')
    b.plotly_chart(px.bar(df.groupby(['store','category'],as_index=False)['revenue'].sum(),x='store',y='revenue',color='category',barmode='group',title='门店与品类对比'),width='stretch')
    st.subheader(f'筛选后订单明细（{len(df)} 条）');st.dataframe(df,hide_index=True,width='stretch')
    st.download_button('导出当前筛选 CSV',df.to_csv(index=False).encode('utf-8-sig'),file_name='filtered-sales.csv',mime='text/csv')


def grid_view():
    from labs.geometry import grid,read_trajectory,draw_path
    from labs.common import plt
    a,b,c=st.columns(3);n=a.number_input('每行小格数 N',1,12,4);w=b.number_input('格内宽度',1,10,4);h=c.number_input('格内高度',1,6,2)
    text=grid(n,w,h);a,b=st.columns([1,1]);a.subheader('函数实际返回的字符网格');a.code(text,language='text')
    a.write(f'输出 {len(text.splitlines())} 行，每行 {len(text.splitlines()[0])} 列')
    pen=read_trajectory(DATA/'trajectory.txt');fig,ax=plt.subplots(figsize=(6,5));draw_path(ax,pen);b.subheader('读取 data/trajectory.txt 的绘图结果');b.pyplot(fig);plt.close(fig)
    st.subheader('不同参数的输出核对');st.dataframe(pd.DataFrame([{k:v for k,v in r.items() if k!='text'} for r in read('grid-lab')['cases']]),hide_index=True,width='stretch')


def containers_view():
    r=read('containers');st.subheader('切片删除：按原列表位置确定删除下标')
    st.dataframe(pd.DataFrame([{k:str(v) for k,v in row.items()} for row in r['slice_experiments']]),hide_index=True,width='stretch')
    a,b=st.columns(2);a.subheader('遍历时删除的反例');a.code(f'原始列表 = [1, 2, 2, 3, 2]\n循环删除后 = {r["unsafe_delete"]}\n推导式过滤 = {r["safe_filter"]}',language='python')
    b.subheader('浅拷贝的对象关系');b.json(r['shallow_copy'])
    st.subheader('实际调用 hash() 的判定结果');st.dataframe(pd.DataFrame(r['hash_experiments']),hide_index=True,width='stretch')
    st.subheader('选课统计与保序去重');a,b=st.columns(2);a.json(r['course_statistics']);b.json(r['deduplication'])


def text_view():
    r=read('text-analysis');a,b,c=st.columns(3);a.metric('输入文档',r['documents']);b.metric('有效词次数',r['tokens']);c.metric('不同词语',r['unique_words'])
    st.image(str(OUT/'text-analysis.png'),width='stretch')
    a,b=st.columns(2);a.subheader('矩形词云');a.image(str(OUT/'wordcloud-rectangle.png'),width='stretch');b.subheader('椭圆掩膜词云');b.image(str(OUT/'wordcloud.png'),width='stretch')
    a,b=st.columns(2);a.subheader('实际词频表');a.dataframe(pd.read_csv(OUT/'word-frequency.csv').head(15),hide_index=True,width='stretch');b.subheader('分词配置比较');b.json(r['segmentation'])
    st.download_button('下载完整词频 CSV',(OUT/'word-frequency.csv').read_bytes(),file_name='word-frequency.csv')


def agent_view():
    r=st.session_state.get('agent_fault_result') or read('doc-agent')
    a,b,c=st.columns(3);a.metric('处理成功',len(r['reports']));b.metric('跳过异常',len(r['errors']));c.metric('摘要句子',sum(len(x['summary']) for x in r['reports']))
    for item in r['reports']:
        with st.container(border=True):
            st.subheader(item['file']);st.write(' '.join(item['summary']));st.write('关键词：'+'、'.join(f'{w}（{n}）' for w,n in item['keywords']));st.write('审查建议：'+item['review']['recommendation'])
    if r['errors']:st.dataframe(pd.DataFrame(r['errors']),hide_index=True,width='stretch')
    sim=r['monte_carlo'];a,b=st.columns(2);a.metric('关键词命中理论概率',f'{sim["theoretical"]:.4%}');b.metric('10,000次模拟概率',f'{sim["empirical"]:.4%}')
    if st.button('运行空文件与错误编码测试'):
        from labs.doc_agent import run
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            for p in (DATA/'docs').glob('*.md'):shutil.copy2(p,folder/p.name)
            (folder/'empty.txt').write_text('');(folder/'bad-encoding.txt').write_bytes(b'\xff\xfe\xff')
            st.session_state['agent_fault_result']=run(folder)
        # 恢复正式输出，异常结果单独归档。
        from labs.common import save_json
        save_json('agent-fault-test',st.session_state['agent_fault_result']);run();st.rerun()


def crawler_view():
    r=read('crawler');a,b,c,d=st.columns(4);a.metric('抓取页面',3);b.metric('有效书目',len(r['books']));c.metric('HTTP 请求',len(r['requests']));d.metric('最小请求间隔','2 秒')
    st.subheader('实际抓取并导出的数据');st.dataframe(pd.DataFrame(r['books']),hide_index=True,width='stretch')
    st.subheader('HTTP 响应记录（含 robots.txt）');st.dataframe(pd.DataFrame(r['requests']),hide_index=True,width='stretch')
    st.subheader('去重、缺失与循环终止日志');st.code('\n'.join(r['events']),language='text')
    a,b=st.columns(2);a.download_button('下载抓取 CSV',(OUT/'books.csv').read_bytes(),file_name='books.csv');b.download_button('下载抓取 JSON',(OUT/'books.json').read_bytes(),file_name='books.json')


def render(number):
    if number not in PROJECTS:st.error('作业编号应为 1～7');st.stop()
    project=PROJECTS[number]
    label=project.get('label',f'作业{number}')
    st.set_page_config(page_title=f'{label} · {project["title"]}',layout='wide',initial_sidebar_state='collapsed')
    st.title(f'{label}：{project["title"]}')
    st.caption('Python 3.13 · 实际程序运行界面')
    key=f'run-{number}'
    if st.button(f'运行{label}',type='primary'):
        with st.spinner('正在执行 Python 计算并写入结果文件…'):
            st.session_state[key]=execute(number)
    if key not in st.session_state:
        st.info('点击运行按钮，执行本作业的 Python 程序。');return
    record=st.session_state[key]
    st.success(f'运行成功 · {record["finished_at"][:19].replace("T"," ")} · 耗时 {record["duration_seconds"]:.3f} 秒')
    {1:excel_view,2:dashboard_view,3:grid_view,4:containers_view,5:text_view,6:agent_view,7:crawler_view,8:fractal_view}[number]()
