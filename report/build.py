from pathlib import Path
import base64,html,sys
video=html.escape(sys.argv[1],quote=True) if len(sys.argv)>1 else ''
pages=[]
def page(topic,title,body,extra=''):
 pages.append(f'''<section class="{extra}"><header>國立中山大學　資訊管理學系　 /　 MIS512 <span>資料庫系統　 ·　 第五組</span></header><main><label>{topic}</label><h1>{title}</h1>{body}</main><footer>PROJECT 2　　社群問答平台的查詢最佳化 <span>{len(pages)+1:02}　/　14</span></footer></section>''')
def pic(n):
 return '<img src="data:image/png;base64,'+base64.b64encode(Path('figures/'+n+'.png').read_bytes()).decode()+'">'
def table(data):
 return '<table>'+''.join('<tr>'+''.join('<td>'+c+'</td>' for c in line.split('|'))+'</tr>' for line in data.splitlines())+'</table>'
vid=f'<a href="{video}">{video}</a>' if video else '待補 YouTube 連結'
page('PROJECT 2　 /　 第五組專案報告','社群問答平台的查詢最佳化<br>與 PostgreSQL 效能分析',f'''
<div class="intro">我們以 Stanford SNAP 的 1,443,339 筆 Super User 互動紀錄，測試單欄索引、複合索引與提前彙總對查詢時間的影響。</div>
<h2>研究摘要</h2>
<p>會員查看歷史回答、讀取最近留言或瀏覽全站排行榜時，資料庫要處理的資料量不同。我們比較每種查詢在最佳化前後的耗時，並確認兩版輸出一致。為了降低單次計時波動的影響，我們將七次執行時間由短到長排列，取第四個數值作為中位數。</p>
{table("""查詢任務|原始時間|最佳化後|耗時減少
會員歷史回答|9.511 ms|0.459 ms|95.17%
最近 20 筆問題留言|11.615 ms|0.006 ms|99.95%
活躍會員排行榜|235.374 ms|175.737 ms|25.34%""")}
<p>以上為即時查詢。第 10–13 頁另測試預先儲存排行榜。加索引後讀取只需 0.004 毫秒，但刷新一次需 164.466 毫秒，適合多人共用同一份排名。</p>
<div class="members"><b>國立中山大學資訊管理學系　｜　第五組</b><br>公開研究紀錄　 ·　 PostgreSQL 15.14　 ·　 Stanford SNAP Super User</div>
<div class="video">專案說明影片　 /　 {vid}</div>''','cover')
page('01　 /　 資料來源與設計','資料集與三張表','''
<p>情境沿用第一個專案的社群討論平台，資料則換成 Stanford SNAP 公開的 Super User 問答紀錄 [1]。時間範圍從 2008 年 8 月到 2016 年 3 月，獨立匯入本機的 PostgreSQL，沒有用到原系統的會員資料。</p>
<h2>迷你世界與互動關係</h2>
<p>會員可以回答問題，也可以在問題或回答底下留言，同一個人可能同時是回答者也是留言者。例如甲回答了乙的問題，丙又在甲的回答底下留言，就會分別記成甲到乙、丙到甲兩筆互動。</p>'''+table('''資料表|原始檔代碼|互動對象|筆數
answers|a2q|回答者 → 提問者|430,033
question_comments|c2q|留言者 → 提問者|479,067
answer_comments|c2a|留言者 → 回答者|534,239''')+'''
<h2>三張表共用的欄位</h2>'''+table('''欄位|型別|定義
src|INTEGER|發起互動的會員 ID
dst|INTEGER|收到互動的問題或回答作者 ID
ts|BIGINT|事件發生的 Unix 時間戳，單位為秒''')+'''
<p>三個欄位都不能是 NULL。原始資料沒有事件編號，同一會員在同一秒對同一作者互動兩次是有可能的，所以沒有設唯一鍵，每一列都保留。要統計會員的活動量時，就用 src 跨表加總。</p>
<aside>資料只有互動關係，沒有文章 ID 也沒有內文。所以排行榜算的是會員發出的回答與留言次數，沒辦法拿來判斷文章品質、按讚數或單篇文章的熱門程度。</aside>''')
page('02　 /　 匯入與量測','匯入流程與量測方式',r'''
<h2>把壓縮檔讀進 PostgreSQL</h2>
<p>先下載三份 sx-superuser-*.txt.gz，確認壓縮檔完整並記下 SHA-256。匯入時在同一個交易裡建立三張表，用 gzip 解壓縮，把空格分隔的數值串流給 psql 讀。以下以回答表為例。</p>
<pre>CREATE TABLE answers (
  src int NOT NULL, dst int NOT NULL, ts bigint NOT NULL
);
\copy answers FROM PROGRAM 'gzip -dc raw/sx-superuser-a2q.txt.gz' WITH (DELIMITER ' ')
ANALYZE answers;</pre>
<p>每張表匯入後，我們用 COUNT(*) 核對來源筆數，若有差異便回復整筆交易。三張表共 1,443,339 筆，筆數均相符。ANALYZE 會更新統計資訊，供規劃器估算查詢成本。</p>
<h2>量測條件</h2>'''+table('''項目|實驗條件
資料庫|本機 PostgreSQL 15.14，資料庫名稱 project2
控制設定|work_mem = 64 MB，關閉 JIT 與平行查詢
執行順序|先原始版，再最佳化版。各版先輸出結果、暖身一次，再量測七次
比較指標|取七次 Execution Time 的中位數，首批 42 次，延伸實驗另測 28 次''')+'''
<pre>EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON)
SELECT src, dst, ts FROM answers WHERE src = 8672;</pre>
<p>TIMING OFF 只關掉各節點的計時，整體的 Execution Time 仍會記錄，我們比的就是這個數字。它不含查詢規劃、建立索引、網路傳輸與畫面呈現的時間。</p>
<aside>每一組都比對過兩版的完整 CSV，逐位元組相同。第一組另外排序再比，因為原始版沒有 ORDER BY，輸出順序本來就不保證一致，這個排序不計入計時。</aside>''')
details=[
{
 'title':'用單欄索引找會員的回答',
 'lead':'我們選擇回答次數最多的會員 8672，觀察活躍會員調閱完整紀錄時的查詢成本。這位會員有 4,022 筆回答，約占全表 0.94%。查詢列出所有回答對象和時間，不限制筆數或順序。',
 'sql':'''SELECT src, dst, ts FROM answers WHERE src = 8672;
-- 建立索引後，重跑相同查詢
CREATE INDEX p2_answers_src ON answers(src);''',
 'h':'索引如何減少不必要的資料掃描',
 'a':'原始版逐列檢查 430,033 筆，其中 426,011 筆被篩除。加上 B-tree 索引後，Bitmap Index Scan 先挑出符合條件的列位置，Bitmap Heap Scan 再依資料頁位置讀取 dst 和 ts。',
 'b':'中位數那一輪的共享緩衝區命中次數從 2,325 降到 1,493。由於索引只包含 src，仍需回表讀取其他欄位。若查詢涵蓋大部分資料，索引定位與回表的成本可能抵銷效益。'
},
{
 'title':'用複合索引取最近 20 筆留言',
 'lead':'會員 83283 在問題下的留言數居全站之首，共 22,244 筆。為了模擬個人頁面，我們只取最新 20 筆，同秒的留言依對方會員編號升冪排列。',
 'sql':'''SELECT src, dst, ts FROM question_comments
WHERE src = 83283 ORDER BY ts DESC, dst LIMIT 20;
CREATE INDEX p2_comments_recent
  ON question_comments(src, ts DESC, dst);''',
 'h':'讓索引順序直接對上顯示順序',
 'a':'原始版掃描 479,067 列，用 top-N heapsort 從符合條件的 22,244 列裡挑出前 20 列。複合索引 (src, ts DESC, dst) 一次把篩選、時間降冪和同秒排序都處理掉，讀到 20 列就停，執行計畫裡也不再出現 Sort 節點。',
 'b':'中位數那一輪的共享緩衝區命中次數從 2,590 降到 5。計畫顯示是 Index Only Scan，不過還是做了 20 次 Heap Fetch 確認資料可見性。這個優勢建立在 LIMIT 20 上面，如果拿掉 LIMIT，提早停止的好處也跟著消失。'
},
{
 'title':'先把留言彙總再合併',
 'lead':'排行榜只納入既回答過問題、又留過言的會員，每次互動算一分，總分相同時依 src 由小到大取前 20 名。',
 'sql':'''-- a 是每位會員的回答數，c 是兩種留言的明細
-- 原版先 JOIN，再依 src 與回答數分組
FROM a JOIN c USING (src) GROUP BY src, a.n
-- 改寫版先依會員計算留言數
FROM a JOIN (SELECT src, count(*) AS n FROM c GROUP BY src) b
USING (src)''',
 'h':'差別在 JOIN 的中間結果變小了',
 'a':'原始版先統計每位會員的回答次數，再與留言明細逐筆 JOIN，中間結果有 838,831 列，最後才分組統計。改寫版先把 1,013,306 筆留言彙總成 103,340 位會員，再跟 97,806 位回答者合併，直接得到 41,665 位符合資格的人。',
 'b':'兩版皆掃描三張表，共享緩衝區命中次數同為 7,803。提前彙總減少了 JOIN 的工作量，仍需讀取全部資料。兩版第一名均為會員 83283，共 26,996 次互動。'
}]
for i,d in enumerate(details,1):
 page(f'0{i+2}　 /　 實驗 {i}　 ·　 完整執行畫面見第 {i+6} 頁',d['title'],f"<p>{d['lead']}</p><pre>{d['sql']}</pre>"+pic(f'q{i}_compare')+f"<h2>{d['h']}</h2><p>{d['a']}</p><p>{d['b']}</p>",'experiment')
for i,title in enumerate(['會員歷史回答','最近 20 筆問題留言','活躍會員排行榜'],1):
 page(f'附錄　 /　 實驗 {i}',title+'的執行結果',pic(f'q{i}_before')+pic(f'q{i}_after')+'<small>上圖為原始版，下圖為最佳化版。畫面由實測 JSON 執行計畫與 CSV 結果整理，顯示中位數輪次及前六列。</small>','evidence')
page('05　 /　 實驗三延伸','排行榜需要每次都重新計算嗎？','''
<p>如果許多會員在同一段時間查看排行榜，我們可以先把 B 版的完整排名資料存成實體化檢視表（Materialized View），讓多次查詢共用一次計算結果。為避免跨批次比較，我們在同一交易中重新量測 A、B，再測 C、D。每版暖身一次並正式執行七次。</p>
<pre>CREATE MATERIALIZED VIEW p2_rank AS
WITH a AS (SELECT src, count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL
      SELECT src FROM answer_comments)
SELECT src, a.n AS answers, b.n AS comments, a.n+b.n AS total
FROM a JOIN (SELECT src, count(*) AS n FROM c GROUP BY src) b
USING (src);</pre>'''+pic('mv_compare')+'''
<p>C 讀取 41,665 列會員統計再排序。D 在相同資料上增加 (total DESC, src) 索引，讀滿 20 列即可停止。四版完整輸出相同。D 的七次計時僅 3–5 微秒，容易受計時精度影響，不宜用倍數推估網站速度。</p>''','experiment')
page('05　 /　 實驗三延伸','省下的查詢時間，能抵銷刷新成本嗎？','''
<p>我們用 clock_timestamp() 量測建置和一般完整刷新的時間，並以 pg_total_relation_size 記錄含索引的總空間。建立時間各測一次，刷新時間取七次中位數。這些成本都未計入前頁的查詢時間。</p>'''+table('''策略|一次性建置|每次刷新|總空間
C　實體化檢視表|136.686 ms|161.027 ms|2.40 MiB
D　另加排序索引|另需 21.591 ms|164.466 ms|3.67 MiB''')+'''
<h2>同一份排名要讀幾次？</h2>
<p>假設檢視表已建好，每個更新週期刷新一次。以中位數粗估，B 每次即時計算需 144.571 ms，D 的週期成本約為 164.466 ms 加上每次讀取 0.004 ms。</p>'''+table('''每次刷新期間的查詢數|B　即時計算|D　含一次刷新
1 次|144.571 ms|164.470 ms
2 次|289.142 ms|164.474 ms
10 次|1,445.710 ms|164.506 ms''')+'''
<p>在這組資料下，每個週期至少讀兩次，D 的估計總耗時才低於 B。這是以單次量測推算的成本，未包含首次建置、多人競爭或刷新期間的等待。</p>
<h2>新增留言會立即改變排名嗎？</h2>
<p>我們在交易中替會員 83283 加入一筆測試留言。即時查詢的總分從 26,996 變成 26,997，檢視表仍顯示 26,996。執行下列指令後才同步為 26,997。測試結束後回滾交易，未保留測試留言或檢視表。</p>
<pre>REFRESH MATERIALIZED VIEW p2_rank;</pre>
<aside>若每次查詢都必須反映剛送出的留言，選 B。若允許短暫延遲，且每次更新後會有多人讀取，則可用 D，並在頁面標出最近更新時間。</aside>''')
for keys in ('AB','CD'):
 page('附錄　 /　 實驗三延伸','同批次執行結果　'+keys[0]+' 與 '+keys[1],''.join(pic('mv_'+k) for k in keys)+'<small>各圖顯示中位數輪次、查詢計畫及前六名。完整結果與執行計畫存於 results/mv。</small>','evidence')
page('06　 /　 討論與結論','即時查詢與定期更新的取捨','''
<p>在首批即時查詢中，複合索引讓最近留言查詢的耗時降幅最大。排行榜的耗時雖只減少約四分之一，單次卻省下近 60 毫秒，是三組中最多的。</p>'''+table('''查詢|每次節省時間|主要原因
歷史回答|9.052 ms|透過會員索引縮小搜尋範圍
最近留言|11.609 ms|依序取滿 20 列便停止
活躍排行榜|59.637 ms|減少 JOIN 後的中間結果''')+'''
<h2>對系統設計的意義</h2>
<p>用這次的中位數估算，跑一次改寫後的排行榜所省下的時間，大約等於五次最近留言查詢的改善量。若能接受排名延遲，延伸實驗顯示每次刷新後查詢兩次以上就值得考慮預先計算。新增索引會佔用儲存空間，每次寫入也要維護索引，這兩項成本這次沒有量測。</p>
<h2>實驗限制與後續驗證</h2>
<p>前兩組選用活躍會員，結果未必適用於一般會員。首批六個代表性計畫的 Shared Read Blocks 均為零，主要反映暖快取下的表現。第二組最佳化後僅需數微秒，不能直接用其加速倍數推估網站回應時間。</p>
<p>首批第三組的耗時中位數下降 25.34%。雖然兩版計時範圍有重疊，改寫後七次中有六次快於原版的最快紀錄（213.094 毫秒）。本次固定先跑原版，後續可交錯執行並增加量測次數，檢驗改善是否穩定。</p>
<h2>資料與實驗依據</h2>
<p class="ref">[1] Stanford SNAP. <a href="https://snap.stanford.edu/data/sx-superuser.html">Super User temporal network</a>. Paranjape, A., Benson, A. R., &amp; Leskovec, J. (2017). Motifs in Temporal Networks. WSDM.</p>
<p class="ref">[2] 第五組實驗紀錄。import.sql、benchmark.sql、results/timings.csv 及各輪 JSON 執行計畫。延伸量測見 mv.sql 與 results/mv。</p>
<aside><b>AI 工具使用說明</b>
<p>本專案於製作過程中使用 ChatGPT 與 Codex 作為輔助工具，協助搜尋適合的公開資料集、討論 SQL 查詢最佳化策略、撰寫及執行實驗程式，並協助整理執行結果、製作比較圖表及潤飾報告文字。</p>
<p>實驗過程中透過 AI 提供不同的最佳化建議，作為比較各種查詢方式的參考。報告中的效能數據皆來自本機 PostgreSQL 資料庫的實際執行紀錄。</p></aside>''')
css="""@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;background:#eee;font:16px/1.65 'Helvetica Neue','PingFang TC',sans-serif;color:#183448;font-variant-numeric:tabular-nums}section{width:210mm;height:296.9mm;background:white;margin:0 auto 16px;padding:40px 57px;position:relative;break-after:page}header,footer{font-size:13px;letter-spacing:.5px;color:#456175}header{border-top:4px solid #15384d;padding-top:10px;margin-bottom:28px}span{float:right}footer{position:absolute;bottom:30px;left:57px;right:57px;padding-top:9px;border-top:1px solid #a9c1c7}label,b,a{color:#007466;font-weight:650}label{font-size:15px}h1{font-size:30px;margin:6px 0 18px;line-height:1.3}h2{font-size:20px;margin:22px 0 6px}p{margin:8px 0 12px;text-align:justify}table{border-collapse:collapse;width:100%;font-size:15px;margin:13px 0 18px}td{border-bottom:1px solid #c9d8dd;padding:8px 10px}tr:first-child{background:#16384d;color:white}tr:nth-child(odd):not(:first-child){background:#f1f6f6}aside,.video{border-left:4px solid #008476;background:#e9f5f2;padding:13px 16px;margin-top:20px;font-size:15px}pre{background:#132e43;color:white;font:13px/1.5 Menlo,monospace;padding:14px;white-space:pre-wrap;overflow-wrap:anywhere}img{width:100%;display:block;border:1px solid #d7e2e3}small,.ref{font-size:14px}.cover label{display:block;margin-top:62px}.cover h1{font-size:43px;margin:14px 0 22px}.intro{font-size:20px;color:#007466;margin-bottom:35px}.members{margin-top:34px;line-height:2}.cover td:not(:first-child){text-align:right}.experiment p{line-height:1.5;font-size:15px}.experiment h2{margin-top:14px}.evidence header{margin-bottom:12px}.evidence h1{font-size:24px;margin:0 0 8px}.evidence img{width:97%;margin:0 auto 9px}.evidence small{font-size:12px}section:last-child p{line-height:1.55;margin:6px 0 8px}section:last-child h2{margin-top:14px}section:last-child aside{margin-top:10px;padding:9px 14px}section:last-child aside p{margin:4px 0;font-size:14px;line-height:1.45}section:last-child td{padding:5px 10px}section:last-child h2{margin-top:9px}section:last-child header{margin-bottom:16px}section:nth-child(3) pre{font-size:12px}section:nth-child(11) p{font-size:15px;line-height:1.5}section:nth-child(11) td{padding:6px 9px}section:nth-child(11) h2{margin-top:12px}@media print{section{margin:0}body{background:white}}"""
Path('report/index.html').write_text('<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>第5組 Project 2｜社群問答平台的查詢最佳化</title><style>'+css+'</style>'+''.join(pages)+'</html>')
