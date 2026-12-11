from pathlib import Path
import csv
import json
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
OUT = ROOT / 'outputs'
OUT.mkdir(exist_ok=True)
FONTS = [Path('C:/Windows/Fonts/msyh.ttc'), Path('/usr/share/fonts/truetype/wqy/wqy-microhei.ttc')]
FONT = next((p for p in FONTS if p.exists()), None)
if FONT:
    font_manager.fontManager.addfont(str(FONT))
    plt.rcParams['font.family'] = font_manager.FontProperties(fname=str(FONT)).get_name()
plt.rcParams.update({'axes.unicode_minus': False, 'figure.facecolor': '#f5f8fc',
                     'axes.facecolor': '#f5f8fc', 'axes.spines.top': False,
                     'axes.spines.right': False, 'font.size': 11})
COLORS = ['#2161ed', '#12a594', '#f08b35', '#9b67da', '#e45b78']


def save_json(name, value):
    (OUT / f'{name}.json').write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def save_csv(name, rows, fields=None):
    rows = list(rows)
    fields = fields or (list(rows[0]) if rows else [])
    with (OUT / f'{name}.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def save_fig(fig, name):
    fig.savefig(OUT / f'{name}.png', dpi=160, bbox_inches='tight')
    plt.close(fig)
