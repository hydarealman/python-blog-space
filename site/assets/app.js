'use strict';
const $ = (s, root=document) => root.querySelector(s);
const $$ = (s, root=document) => [...root.querySelectorAll(s)];
const search = $('#article-search');
if(search){
  let category='全部';
  const filter=()=>{
    let count=0;const q=search.value.trim().toLocaleLowerCase();
    $$('.entry').forEach(entry=>{const show=(category==='全部'||entry.dataset.category===category)&&entry.textContent.toLocaleLowerCase().includes(q);entry.hidden=!show;if(show)count++;});
    $('#article-count').textContent=`显示 ${count} / 12 篇实验手记`;
    $('#article-empty').hidden=count!==0;
  };
  search.addEventListener('input',filter);
  $$('.filters button').forEach(button=>button.addEventListener('click',()=>{
    category=button.textContent;$$('.filters button').forEach(b=>{b.classList.toggle('selected',b===button);b.setAttribute('aria-pressed',String(b===button));});filter();
  }));
}
const dialog=$('#image-dialog');
if(dialog){
  $$('.imgbutton').forEach(button=>button.addEventListener('click',()=>{const img=$('img',button);$('#zoom-image').src=img.src;$('#zoom-image').alt=img.alt;dialog.showModal();}));
  $('#close-image').addEventListener('click',()=>dialog.close());
  dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close();});
}
const dashboard=$('#sales-dashboard');
if(dashboard){
  const data=JSON.parse($('#sales-json').textContent);
  let filtered=[];
  const money=n=>n.toLocaleString('zh-CN',{minimumFractionDigits:2,maximumFractionDigits:2});
  const update=()=>{
    const store=$('#store').value,category=$('#category').value,start=$('#start').value,end=$('#end').value;
    const invalid=Boolean(start&&end&&start>end);
    filtered=invalid?[]:data.filter(r=>(!store||r.store===store)&&(!category||r.category===category)&&(!start||r.date>=start)&&(!end||r.date<=end));
    const revenue=filtered.reduce((s,r)=>s+r.revenue,0),profit=filtered.reduce((s,r)=>s+r.profit,0),units=filtered.reduce((s,r)=>s+r.quantity,0);
    $('#k-revenue').textContent='¥'+money(revenue);$('#k-orders').textContent=filtered.length;
    $('#k-profit').textContent='¥'+money(profit);$('#k-margin').textContent=(revenue?100*profit/revenue:0).toFixed(2)+'%';
    $('#k-units').textContent=units+' 件商品';
    $('#filter-status').textContent=invalid?'开始日期晚于结束日期，请调整日期区间。':`当前 ${filtered.length} / ${data.length} 笔订单 · ${store||'全部门店'} · ${category||'全部品类'} · 教学模拟数据`;
    const days=Array.from({length:30},(_,i)=>`2026-11-${String(i+1).padStart(2,'0')}`);
    const amounts=days.map(day=>filtered.filter(r=>r.date===day).reduce((s,r)=>s+r.revenue,0));
    const max=Math.max(1,...amounts)*1.18, W=620,H=225,left=44,top=15,bottom=190,right=606;
    const coords=amounts.map((v,i)=>[left+i*(right-left)/29,bottom-v/max*(bottom-top)]);
    const points=coords.map(p=>p.join(',')).join(' ');
    let grid='';
    for(let i=0;i<4;i++){const y=bottom-i*(bottom-top)/3;grid+=`<line x1="${left}" x2="${right}" y1="${y}" y2="${y}" stroke="#dfe6ef" stroke-dasharray="4 5"/><text x="${left-7}" y="${y+4}" text-anchor="end" fill="#63748b" font-size="12">${Math.round(max*i/3)}</text>`;}
    $('#trend-chart').innerHTML=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="11月每日销售额趋势图，金额单位元"><title>11月每日销售额，详细数据见下方订单表</title>${grid}<polygon points="${left},${bottom} ${points} ${right},${bottom}" fill="#245eea" opacity="0.08"/><polyline points="${points}" fill="none" stroke="#245eea" stroke-width="2.5"/>${[1,5,10,15,20,25,30].map(d=>`<text x="${left+(d-1)*(right-left)/29}" y="217" text-anchor="middle" fill="#63748b" font-size="12">${d}日</text>`).join('')}</svg>`;
    const categories=['文具','饮品','食品'];const values=categories.map(c=>filtered.filter(r=>r.category===c).reduce((s,r)=>s+r.revenue,0));
    const colors=['#245eea','#0e9d90','#f08b35'];
    $('#category-chart').innerHTML=categories.map((c,i)=>`<div class="barrow"><div class="barlabel"><span>${c}</span><span>¥${money(values[i])}</span></div><div class="bartrack"><div class="barfill" style="width:${100*values[i]/Math.max(1,...values)}%;background:${colors[i]}"></div></div></div>`).join('');
    const body=$('#sales-body');body.replaceChildren();
    for(const r of filtered.slice(0,20)){
      const tr=document.createElement('tr');
      for(const value of [r.id,r.date,r.store,r.category,r.product,r.quantity,money(r.revenue),money(r.profit)]){const td=document.createElement('td');td.textContent=value;tr.append(td);}body.append(tr);
    }
    $('#table-info').textContent=filtered.length?`展示前 ${Math.min(20,filtered.length)} 条，共 ${filtered.length} 条；可导出全部筛选结果。`:'没有符合条件的订单。';
    $('#export').disabled=invalid;
  };
  $$('.controlbar select,.controlbar input').forEach(input=>input.addEventListener('change',update));
  $('#reset').addEventListener('click',()=>{$('#store').value='';$('#category').value='';$('#start').value='2026-11-01';$('#end').value='2026-11-30';update();});
  $('#export').addEventListener('click',()=>{
    const fields=['id','date','store','category','product','quantity','price','cost','revenue','profit'];
    const quote=value=>'"'+String(value).replaceAll('"','""')+'"';
    const csv='\ufeff'+[fields,...filtered.map(r=>fields.map(f=>r[f]))].map(row=>row.map(quote).join(',')).join('\r\n');
    const url=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='校园便利店-筛选结果.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  });update();
}
