import json,csv,statistics,re,html
from pathlib import Path
R=Path('results')
D=Path('figures');D.mkdir(exist_ok=True)
sql=Path('benchmark.sql').read_text()
times=list(csv.DictReader(open(R/'timings.csv')))
css="""
*{box-sizing:border-box}body{margin:0;background:#ddd;color:#142e41;font:20px 'Helvetica Neue','PingFang TC',sans-serif;font-variant-numeric:tabular-nums}
section{width:1280px;height:800px;margin:0 auto 20px;background:#fafbf9;padding:40px 56px;position:relative;break-after:page}
header,footer,.line{display:flex;align-items:center;justify-content:space-between}
header,footer{color:#476174;font-size:17px;letter-spacing:.5px}header{border-top:4px solid #173952;padding-top:13px;font-weight:600}footer{position:absolute;bottom:26px;left:56px;right:56px;border-top:1px solid #bac9ce;padding-top:12px;font-size:16px}
h1{font-size:38px;line-height:1.24;margin:22px 0 10px}p{margin:0;color:#445d6d;line-height:1.55}
b{color:#007563}strong{font-size:32px}small{font-size:17px;color:#506878}
.grid{display:grid;grid-template-columns:1.13fr 1fr;gap:26px;margin-top:20px}
pre{font:17px/1.47 Menlo,monospace;white-space:pre-wrap;color:#ecf6ff;background:#132e43;padding:16px 20px;margin:16px 0 0;border-radius:7px}
table{width:100%;border-collapse:collapse;text-align:right;font:18px/1.25 Menlo,monospace;margin-top:10px}th,td{padding:8px 9px;border-bottom:1px solid #d8e1e5}th{background:#e6edef;color:#37556a}
.plan{font:16px/1.48 Menlo,monospace;margin-top:12px}.plan div{white-space:pre;border-bottom:1px solid #dde6e9}
.plan span{float:right;color:#007563}
.note{padding:16px 20px;background:#e5f3ef;border-left:5px solid #00836c;line-height:1.5;margin-top:22px}
.row{margin-top:24px;border-top:1px solid #bccbd2;padding-top:14px}
.bar{display:grid;grid-template-columns:100px 1fr 170px;align-items:center;gap:18px;margin-top:13px}
.track{height:18px;background:#e5ebee}.bar label{text-align:right;font-weight:600}
@media print{section{margin:0}body{background:white}@page{size:1280px 800px;margin:0}}
"""
pages=[]
def page(key,topic,content,source):
 pages.append(f'<section id="{key}"><header><span>MIS512　 /　 第五組　 ＋　 社群互動資料庫</span><span>{topic}　 ·　 {len(pages)+1:02} / 15</span></header>{content}<footer><span>{source}</span><span>PostgreSQL 15.14　 /　 Execution Time (ms)</span></footer></section>')
titles=['會員 8672 的歷史回答','會員 83283 最新的 20 筆問題留言','回答與留言總數前 20 名']
notes=['單欄索引讓 PostgreSQL 先定位 4,022 筆回答，再讀取相關資料頁。這位會員的回答約占全表 0.94%。','複合索引符合篩選條件和排序，取得 20 筆後就能停止。最佳化後僅需 5–9 微秒，倍數容易受計時誤差影響。','先統計每人的留言數，讓 JOIN 輸出從 838,831 列減至 41,665 列。兩版仍需掃描三張表，因此整體時間只減少約四分之一。']
actions=[['全表掃描','建立單欄索引'],['掃描後排序','建立複合索引'],['逐筆合併留言再統計','先彙總留言再合併']]
def bars(a,b):
 s=''
 for name,v,color in [('最佳化前',a,'#506e92'),('最佳化後',b,'#008570')]:
  s+=f'<div class="bar">{name}<div class="track"><div style="background:{color};height:100%;width:{100*v/a}%"></div></div><label>{v:.3f} ms</label></div>'
 return s
summary='<h1>三種查詢的執行時間比較</h1><p>每版量測 7 次，取中位數。每組橫條從零開始，以該組原始時間為滿格，請在同組內比較長度。</p>'
for i,t in enumerate(titles):
 a,b=[float(x['median_ms']) for x in times[2*i:2*i+2]]
 summary+=f'<div class="row"><div class="line"><span>0{i+1}　{t}　 ·　{actions[i][1]}</span><b>耗時減少 {100*(1-b/a):.2f}%</b></div>{bars(a,b)}</div>'
page('overview','實驗總覽',summary+'<p style="margin-top:24px;font-size:17px">第二組最佳化後為 0.006 ms，橫條短於一個像素。所有查詢均已核對結果相同。</p>','Stanford SNAP Super User　 ·　 1,443,339 筆互動　 /　 results/timings.csv')
def tree(p,d=0):
 name=p['Node Type']
 if name=='Aggregate':name=p['Strategy']+' Aggregate'
 if 'Relation Name' in p:name+=' · '+p['Relation Name']
 return '<div><span>'+format(p['Actual Rows'],',')+'</span>'+'  '*d+name+'</div>'+''.join(tree(c,d+1) for c in p.get('Plans',[]))
def table(rows):
 return '<table>'+''.join('<tr>'+''.join(f'<{tag}>{v}</{tag}>' for v in row)+'</tr>' for tag,row in [('th',rows[0])]+[('td',r) for r in rows[1:]])+'</table>'
for i,t in enumerate(titles):
 pair=times[2*i:2*i+2]
 a,b=[float(x['median_ms']) for x in pair]
 datasets=[(R/(x['case']+'.csv')).read_bytes() for x in pair]
 assert datasets[0]==datasets[1]
 runs=[[f'{float(x[str(k)]):.3f}' for k in range(1,8)] for x in pair]
 tab=table([['ms']+list(range(1,8))]+[['Before']+runs[0],['After']+runs[1]])
 page(f'q{i+1}_compare',f'實驗 0{i+1}　 /　 比較圖',f'<h1>{t}</h1><p>{actions[i][0]}　→　{actions[i][1]}</p><div class="row"><div class="line"><strong>執行時間中位數</strong><strong><b>加速 {a/b:,.2f} 倍</b></strong></div>{bars(a,b)}</div><div class="row">逐次量測　<small>單位為毫秒，欄位 1–7 代表正式量測輪次</small>{tab}</div><div class="note">{notes[i]}</div>','results/timings.csv　 ·　 暖身 1 次，正式 7 次　 /　 JIT 與平行查詢關閉')
 for j,x in enumerate(pair):
  name=x['case'];vals=[float(y) for y in runs[j]]
  m=statistics.median(vals);k=vals.index(m)+1
  assert m==float(x['median_ms'])
  for z,v in enumerate(vals,1):
   assert json.loads((R/f'{name}_{z}.json').read_text())[0]['Execution Time']==v
  p=json.loads((R/f'{name}_{k}.json').read_text())[0]['Plan']
  rows=list(csv.reader(open(R/f'{name}.csv')))
  assert len(rows)-1==p['Actual Rows']
  q=sql.split(f'\\o results/{name}_{k}.json')[1].split('FORMAT JSON) ')[1].split('\\o')[0].strip()
  if i<2 and j:q=re.findall('CREATE INDEX .*?;',sql)[i]+'\n'+q
  if i==2:q=q.replace(' ORDER BY','\nORDER BY')
  state=['最佳化前','最佳化後'][j]
  body=f'<div class="line"><h1>{t}</h1><strong><b>{m:.3f} ms</b></strong></div><p>{state}　 /　 {actions[i][j]}　 ·　 第 {k} 輪為中位數　 ·　 回傳 {len(rows)-1:,} 列</p><pre>{html.escape(q)}</pre>'
  body+=f'<div class="grid"><div>執行計畫　<small>節點與實際輸出列數</small><div class="plan">{tree(p)}</div><p style="font-size:16px;margin-top:10px">共享緩衝區命中 {p["Shared Hit Blocks"]:,} 次　 ·　 讀取 {p["Shared Read Blocks"]:,} 塊</p></div><div>查詢結果　<small>CSV 前 6 列，兩版完整結果相同</small>{table(rows[:7])}</div></div>'
  if i<2:body+='<div class="note">src 為互動者，dst 為收到互動的作者，ts 為 Unix 秒數。'+('此處依欄位排序展示，排序只用於核對結果。' if i==0 else '同秒的留言依 dst 由小到大排列。')+'</div>'
  page(name,f'實驗 0{i+1}　 /　 結果檢視',body,f'results/{name}_{k}.json　 +　 {name}.csv')
mv=R/'mv'
rows=list(csv.DictReader(open(mv/'times.csv')))
names=['逐筆合併','提前彙總','實體化檢視表','檢視表加索引']
body='<h1>排行榜前 20 名：即時計算與預先計算</h1><p>同一批次重測四種策略。每列為七次正式量測，單位為毫秒。最後一欄是中位數。</p>'
body+=table([['策略',*range(1,8),'中位數']]+[[r['case']]+[f'{float(v):.3f}' for v in list(r.values())[1:]] for r in rows])
for i,r in enumerate(rows):
 m=float(r['median_ms'])
 body+=f'<div class="bar" style="grid-template-columns:220px 1fr 160px">{r["case"]}　{names[i]}<div class="track"><div style="height:100%;background:#008570;width:{100*m/float(rows[0]["median_ms"])}%"></div></div><label>{m:.3f} ms</label></div>'
body+='<div class="note">D 只需依索引讀取 20 列，橫條短於一個像素。以上僅計查詢時間，未含更新資料的成本。<br>若希望新留言出現在排名中，D 每次完整刷新另需 164.466 ms（七次中位數）。</div>'
page('mv_compare','實驗 03　 /　 延伸比較',body,'results/mv/times.csv　 ·　 28 次正式量測')
for i in range(4):
 r=rows[i];k=r['case'];j=next(z for z in range(1,8) if r[str(z)]==r['median_ms'])
 p=json.loads((mv/f'{k}_{j}.json').read_text())[0]['Plan']
 q=Path('mv.sql').read_text().split(f'{k}_{j}.json')[1].split('FORMAT JSON) ')[1].split(';')[0]
 if k=='D':q='CREATE INDEX p2_order ON p2_rank(total DESC,src);\n'+q
 body=f'<h1>{k}　{names[i]}　 /　 {float(r["median_ms"]):.3f} ms</h1><p>第 {j} 輪為中位數　 ·　 四版前 20 名逐列相符</p><pre>{q};</pre>'
 body+=f'<div class="grid"><div>執行節點與輸出列數<div class="plan">{tree(p)}</div></div><div>前六名{table(list(csv.reader(open(mv/(k+".csv"))))[:7])}</div></div>'
 page('mv_'+k,'實驗 03　 /　 延伸量測',body,f'results/mv/{k}_{j}.json　 ·　 {k}.csv')
(D/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>第五組｜實驗比較與查詢結果</title><style>'+css+'</style>'+''.join(pages))
