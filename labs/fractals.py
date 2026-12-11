import math
from .geometry import snowflake,draw_path
from .common import plt,save_fig,save_json


def sierpinski(order,vertices=((0,0),(300,0),(150,150*math.sqrt(3)))):
    if not isinstance(order,int) or isinstance(order,bool) or not 0<=order<=7:raise ValueError('阶数应为 0～7 的整数')
    if order==0:return [vertices]
    a,b,c=vertices
    midpoint=lambda p,q:((p[0]+q[0])/2,(p[1]+q[1])/2)
    ab,bc,ca=midpoint(a,b),midpoint(b,c),midpoint(c,a)
    return sierpinski(order-1,(a,ab,ca))+sierpinski(order-1,(ab,b,bc))+sierpinski(order-1,(ca,bc,c))


def run():
    from matplotlib.collections import PolyCollection
    fig,axs=plt.subplots(2,5,figsize=(17,7));metrics=[]
    for n in range(5):
        pen=snowflake(n);draw_path(axs[0,n],pen);axs[0,n].set_title(f'科赫雪花 {n} 阶')
        triangles=sierpinski(n);ax=axs[1,n];ax.add_collection(PolyCollection(triangles,facecolors='#245eea',edgecolors='none'));ax.autoscale();ax.set_aspect('equal');ax.axis('off');ax.set_title(f'谢尔宾斯基 {n} 阶')
        area=math.sqrt(3)/4*300**2*(8/5-3/5*(4/9)**n)
        metrics.append({'order':n,'koch_segments':len(pen.segments),'koch_perimeter':900*(4/3)**n,'koch_area':area,'closure_error':math.hypot(pen.x,pen.y),'sierpinski_triangles':len(triangles),'sierpinski_area_ratio':(3/4)**n})
    fig.suptitle('递归实验：替换边与细分三角形',fontsize=20);fig.tight_layout();save_fig(fig,'fractals');save_json('fractals',metrics);return metrics
