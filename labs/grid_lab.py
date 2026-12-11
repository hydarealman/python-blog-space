from .geometry import grid, read_trajectory, draw_path
from .common import DATA,OUT,plt,save_fig,save_json


def run():
    cases=[]
    for n,width,height in [(4,4,2),(2,4,2),(3,2,1)]:
        text=grid(n,width,height);lines=text.splitlines()
        cases.append({'n':n,'width':width,'height':height,'lines':len(lines),'columns':len(lines[0]),'text':text})
    (OUT/'grid.txt').write_text(cases[0]['text'],encoding='utf-8')
    fig,axs=plt.subplots(1,2,figsize=(13,6))
    axs[0].axis('off');axs[0].text(.03,.5,cases[0]['text'],fontfamily='DejaVu Sans Mono',fontsize=17,va='center',color='#172c47');axs[0].set_title('函数输出：4×4 田字格')
    pen=read_trajectory(DATA/'trajectory.txt');draw_path(axs[1],pen);axs[1].set_title('文件输入：五角星轨迹')
    save_fig(fig,'grid-trajectory')
    result={'cases':cases,'trajectory_segments':len(pen.segments),'trajectory_end':[pen.x,pen.y]}
    save_json('grid-lab',result);return result
