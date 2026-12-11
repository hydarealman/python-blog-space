import hashlib
import importlib
import json
import platform
import time
from datetime import datetime
from zoneinfo import ZoneInfo
from labs.common import ROOT,OUT,save_json
from assignments.registry import PROJECTS


def execute(number):
    project=PROJECTS[number];started=datetime.now(ZoneInfo('Asia/Shanghai'));clock=time.perf_counter()
    result={}
    for module in project['modules']:
        result[module]=importlib.import_module('labs.'+module).run()
    record={'assignment':project.get('number',number),'project':project['slug'],'title':project['title'],'python':platform.python_version(),
            'started_at':started.isoformat(),'finished_at':datetime.now(ZoneInfo('Asia/Shanghai')).isoformat(),
            'duration_seconds':round(time.perf_counter()-clock,3),'status':'success',
            'source_sha256':{name:hashlib.sha256((ROOT/'labs'/name).read_bytes()).hexdigest() for name in project['sources']},'results':result}
    save_json(project.get('article_id',f'assignment-{number:02}')+'-run',record)
    return record


def command(number):
    record=execute(number)
    print(json.dumps(record,ensure_ascii=False,indent=2))
    return record
