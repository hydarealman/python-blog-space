from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
import openpyxl
from openpyxl.styles import Font, PatternFill
from .common import DATA, OUT, save_json

HEADERS=['订单号','日期','销售员','产品','数量','单价','地区']


def sample_rows():
    rows=[[f'O{i:02}','2026-11-05','林同学','笔记本',i,8.5,'东区'] for i in range(1,9)]
    return rows+[
        ['O01','2026/11/05',' 林同学 ','笔记本','1','8.50','东区'],
        ['O09','2026-11-31','林同学','笔记本',2,8.5,'东区'],
        ['O10','2026-11-05','','笔记本',2,8.5,'东区'],
        ['O11','2026-11-05','林同学','笔记本',0,8.5,'东区'],
        ['O12','2026-11-05','林同学','笔记本',2,-1,'东区'],
        ['O13','2026-11-05','林同学','笔记本','两个',8.5,'东区'],
        ['O02','2026-11-05','林同学','笔记本',99,8.5,'东区'],
        ['O14','2026-12-01','林同学','签字笔',3,2,'西区']]


def normalize(row):
    if len(row)!=7:raise ValueError('字段数错误')
    order,date,seller,product,qty,price,region=row
    if any(v is None or not str(v).strip() for v in (order,date,seller,product,region)):
        raise ValueError('必填字段缺失')
    parsed=datetime.strptime(str(date).strip().replace('/','-'),'%Y-%m-%d').date()
    try:q,p=Decimal(str(qty)),Decimal(str(price))
    except InvalidOperation:raise ValueError('数量或单价不是数字') from None
    if not q.is_finite() or not p.is_finite() or q<=0 or q!=q.to_integral_value() or p<=0:
        raise ValueError('数量必须为正整数，单价必须为有限正数')
    return (str(order).strip(),parsed.isoformat(),str(seller).strip(),str(product).strip(),int(q),p,str(region).strip())


def clean(rows):
    candidates=[];issues=[];seen=set();by_order=defaultdict(set)
    for line,row in enumerate(rows,2):
        try:n=normalize(row)
        except (ValueError,TypeError) as exc:issues.append([line,str(exc),str(row)]);continue
        if n in seen:issues.append([line,'规范化后完全重复',str(row)]);continue
        seen.add(n);candidates.append((line,n));by_order[n[0]].add(n)
    valid=[]
    for line,n in candidates:
        if len(by_order[n[0]])>1:issues.append([line,'同订单号内容冲突，相关记录全部隔离',str(n)])
        else:valid.append(n)
    return valid,issues


def run(month='2026-11', source=None):
    datetime.strptime(month+'-01','%Y-%m-%d')
    if source is None:
        source=DATA/'sales-input.xlsx'; wb=openpyxl.Workbook();ws=wb.active;ws.title='销售记录';ws.append(HEADERS)
        for row in sample_rows():ws.append(row)
        wb.save(source)
    wb=openpyxl.load_workbook(source,data_only=True);ws=wb.active
    header=[c.value for c in ws[1]]
    if set(HEADERS)-set(header):raise ValueError('输入表缺少必要字段')
    rows=[[r[header.index(h)] for h in HEADERS] for r in ws.iter_rows(min_row=2,values_only=True)]
    valid,issues=clean(rows);selected=[r for r in valid if r[1].startswith(month)]
    book=openpyxl.Workbook();detail=book.active;detail.title='有效明细';detail.append(HEADERS+['金额'])
    for r in valid:detail.append(list(r)+[r[4]*r[5]])
    summary=book.create_sheet('月度统计');summary.append(['统计月份','有效订单数','销售总额']);total=sum((r[4]*r[5] for r in selected),Decimal(0));summary.append([month,len(selected),total])
    bad=book.create_sheet('异常说明');bad.append(['原始行号','原因','原始内容'])
    for issue in sorted(issues):bad.append(issue)
    for sheet in book:
        sheet.freeze_panes='A2';sheet.auto_filter.ref=sheet.dimensions
        for c in sheet[1]:c.font=Font(color='FFFFFF',bold=True);c.fill=PatternFill('solid',fgColor='2161ED')
        for col in sheet.columns:sheet.column_dimensions[col[0].column_letter].width=min(65,max(15,max(len(str(c.value or '')) for c in col)+2))
    book.save(OUT/'sales-report.xlsx')
    result={'input_rows':len(rows),'valid_rows_all_months':len(valid),'issue_rows':len(issues),'month':month,'monthly_orders':len(selected),'monthly_revenue':float(total),'issues':[{'row':r,'reason':reason} for r,reason,_ in sorted(issues)]}
    save_json('excel-report',result);return result
