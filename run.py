"""python run.py all；或 python run.py geometry / text / crawler 等。"""
import argparse
import importlib
import json
import platform
from datetime import datetime
from zoneinfo import ZoneInfo
from labs.common import OUT, save_json

MODULES={'basics':'basics','geometry':'geometry','pi':'statistics','containers':'containers',
         'text':'text_analysis','dashboard':'dashboard','excel':'excel_report','agent':'doc_agent','crawler':'crawler'}


def main():
    parser=argparse.ArgumentParser(description='Python 课程实验：数据、图形与自动化')
    parser.add_argument('lab',choices=['all','turtle']+list(MODULES),nargs='?',default='all')
    parser.add_argument('--mode',choices=['koch','trajectory','squares'],default='koch')
    parser.add_argument('--auto-close',type=int,help='Turtle 窗口自动关闭毫秒数，用于环境验证')
    args=parser.parse_args()
    if args.lab=='turtle':
        from labs.geometry import show_turtle
        show_turtle(args.mode,args.auto_close);print('Turtle 窗口已完成绘制并退出');return
    results={}
    for name in MODULES if args.lab=='all' else [args.lab]:
        results[name]=importlib.import_module('labs.'+MODULES[name]).run()
        print(f'[PASS] {name}: 已保存至 outputs/')
    record={'executed_at':datetime.now(ZoneInfo('Asia/Shanghai')).isoformat(),'python':platform.python_version(),'results':results}
    save_json('run-'+args.lab,record)
    print(json.dumps({'completed':list(results),'python':record['python']},ensure_ascii=False))


if __name__=='__main__':main()
