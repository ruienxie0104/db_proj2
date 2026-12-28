from pathlib import Path
import base64,html,sys
video=html.escape(sys.argv[1],quote=True) if len(sys.argv)>1 else ''
pages=[]
def page(topic,title,body,extra=''):
 pages.append(f'''<section class="{extra}"><header>國立中山大學　資訊管理學系　 /　 MIS512 <span>資料庫系統　 ·　 第五組</span></header><main><label>{topic}</label><h1>{title}</h1>{body}</main><footer>PROJECT 2　　社群問答平台的查詢最佳化 <span>{len(pages)+1:02}　/　10</span></footer></section>''')
def pic(n):
 return '<img src="data:image/png;base64,'+base64.b64encode(Path('figures/'+n+'.png').read_bytes()).decode()+'">'
def table(data):
 return '<table>'+''.join('<tr>'+''.join('<td>'+c+'</td>' for c in line.split('|'))+'</tr>' for line in data.splitlines())+'</table>'
vid=f'<a href="{video}">{video}</a>' if video else '待補 YouTube 連結'
page('PROJECT 2　 /　 第五組專案報告','社群問答平台的查詢最佳化<br>與 PostgreSQL 效能分析',f'''
<div class="intro">以 Super User 的 1,443,339 筆互動紀錄，比較單欄索引、複合索引與提前彙總對三種查詢的影響。</div>
<h2>研究摘要</h2>
<p>當會員要找自己的歷史回答、讀取最近留言，或查看全站排行榜時，資料庫需要處理的資料量各不相同。我們對每種查詢比較兩個版本，核對完整輸出，再以七次量測的中位數評估效能。</p>
{table("""查詢任務|原始時間|最佳化後|耗時減少
會員歷史回答|9.511 ms|0.459 ms|95.17%
最近 20 筆問題留言|11.615 ms|0.006 ms|99.95%
活躍會員排行榜|235.374 ms|175.737 ms|25.34%""")}
<p>最近留言的相對改善最大，因為索引能按時間順序提供資料，讀滿 20 筆即可停止。排行榜仍須讀取三張表的全部資料，改善比例較小，單次卻省下最多時間，約 59.6 毫秒。</p>
<div class="members"><b>國立中山大學資訊管理學系　｜　第五組</b><br>公開研究紀錄　 ·　 PostgreSQL 15.14　 ·　 Stanford SNAP Super User</div>
<div class="video">專案說明影片　 /　 {vid}</div>''','cover')
page('01　 /　 資料來源與設計','一筆互動代表什麼？','''
<p>本研究延續第一個專案的社群討論情境，改用 Stanford SNAP 公開的 Super User 問答平台紀錄 [1]。資料涵蓋 2008 年 8 月至 2016 年 3 月，獨立匯入本機資料庫，未使用原系統的會員資料。</p>
<h2>迷你世界與資料表</h2>
<p>會員可以回答問題，也能在問題或回答下留言。同一人可同時擔任回答者與留言者。例如甲回答乙的問題，丙再對甲的回答留言，便會分別記下甲到乙、丙到甲的兩次互動。</p>'''+table('''資料表|原始檔代碼|互動對象|筆數
answers|a2q|回答者 → 提問者|430,033
question_comments|c2q|留言者 → 提問者|479,067
answer_comments|c2a|留言者 → 回答者|534,239''')+'''
<h2>三張表共用的欄位</h2>'''+table('''欄位|型別|定義
src|INTEGER|發起互動的會員 ID
dst|INTEGER|收到互動的問題或回答作者 ID
ts|BIGINT|事件發生的 Unix 時間戳，單位為秒''')+'''
<p>三欄皆不可為空。原始資料沒有事件編號，相同會員在同一秒對同一作者的互動可能重複出現，因此保留每列，不將三欄設為唯一鍵。跨表以 src 統計同一會員的活動。</p>
<aside>資料沒有文章 ID 或內文。排行榜衡量會員發出的回答與留言次數，無法用來判斷文章品質、獲讚次數或單篇文章的熱度。</aside>''')
page('02　 /　 匯入與量測','如何確保比較的是同一個問題？',r'''
<h2>從壓縮檔匯入 PostgreSQL</h2>
<p>下載三份 sx-superuser-*.txt.gz，檢查壓縮檔並記錄 SHA-256。以 psql 在同一交易建立三張表，透過 gzip 解壓後直接讀取空格分隔的三個數值。以下以回答表為例。</p>
<pre>CREATE TABLE answers (
  src int NOT NULL, dst int NOT NULL, ts bigint NOT NULL
);
\copy answers FROM PROGRAM 'gzip -dc raw/sx-superuser-a2q.txt.gz' WITH (DELIMITER ' ')
ANALYZE answers;</pre>
<p>每張表匯入後都以 COUNT(*) 核對來源筆數，若不符便中止交易。三張表共 1,443,339 筆，均通過檢查。ANALYZE 更新統計資訊，讓規劃器估算查詢成本。</p>
<h2>量測設定與順序</h2>'''+table('''項目|實驗條件
資料庫|本機 PostgreSQL 15.14，資料庫名稱 project2
控制設定|work_mem = 64 MB，關閉 JIT 與平行查詢
執行順序|先原始版，再最佳化版。各版先輸出結果、暖身一次，再量測七次
比較指標|取七次 Execution Time 的中位數，合計 42 次正式量測''')+'''
<pre>EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON)
SELECT src, dst, ts FROM answers WHERE src = 8672;</pre>
<p>TIMING OFF 關閉各節點計時，仍記錄整體執行時間。比較不含查詢規劃、建立索引、網路傳輸及畫面呈現時間。加速倍數為原始時間除以最佳化後時間。</p>
<aside>每組都將兩個版本的完整 CSV 逐位元組比對，結果一致。第一組另行排序以消除輸出順序差異，驗證排序不計入效能。第二、三組直接比較含排序的輸出。</aside>''')
details=[
('單欄索引如何找到會員的回答？','會員 8672 共發出 4,022 筆回答，占回答表約 0.94%。查詢要列出這位會員的所有回答對象與時間，沒有指定排序或筆數上限。','''SELECT src, dst, ts FROM answers WHERE src = 8672;
-- 建立索引後，重跑相同查詢
CREATE INDEX p2_answers_src ON answers(src);''','從全表掃描到分批讀取資料頁','原版逐列檢查 430,033 筆回答，排除 426,011 筆。建立 B-tree 索引後，Bitmap Index Scan 先找出符合條件的列位置，Bitmap Heap Scan 再依資料頁讀取 dst、ts 等欄位。','中位數輪次的共享緩衝區命中次數由 2,325 降至 1,493。即使符合的列不到 1%，仍散布在多個資料頁。若條件涵蓋大多數會員，索引定位與回表的成本可能抵銷效益。'),
('如何快速取得最近 20 筆留言？','會員 83283 在問題下共有 22,244 筆留言。個人頁只顯示最近 20 筆，同秒事件再依對方會員編號由小到大排列。','''SELECT src, dst, ts FROM question_comments
WHERE src = 83283 ORDER BY ts DESC, dst LIMIT 20;
CREATE INDEX p2_comments_recent
  ON question_comments(src, ts DESC, dst);''','讓索引順序符合頁面顯示順序','原版掃描 479,067 列，透過 top-N heapsort 從符合條件的 22,244 列選出前 20 列。複合索引先定位 src，再按 ts 降冪、dst 升冪讀取。取得 20 列即可停止，計畫中不再需要 Sort。','中位數輪次的共享緩衝區命中次數由 2,590 降至 5。雖然計畫為 Index Only Scan，仍有 20 次 Heap Fetches 以確認可見性。若移除 LIMIT，提早停止的優勢也會消失。'),
('如何減少排行榜的合併成本？','只納入既回答過問題、又留過言的會員。兩種留言以 UNION ALL 合併，每次互動計一分，總分相同時按 src 升冪取前 20 名。','''-- a 是每位會員的回答數，c 是兩種留言的明細
-- 原版先 JOIN，再依 src 與回答數分組
FROM a JOIN c USING (src) GROUP BY src, a.n
-- 改寫版先依會員計算留言數
FROM a JOIN (SELECT src, count(*) AS n FROM c GROUP BY src) b
USING (src)''','先把每個會員的留言縮成一列','原版先計算每人回答數，與留言明細合併後產生 838,831 列。改寫版先將 1,013,306 筆留言彙總成 103,340 列，再與 97,806 位回答者合併，直接得到 41,665 位符合資格的會員。','兩版都保留前兩組索引，實際計畫皆掃描三張表，共享緩衝區命中次數同為 7,803。第一名皆為會員 83283，回答 340 次、留言 26,656 次，合計 26,996 次。')]
for i,(title,lead,sql,h,a,b) in enumerate(details,1):
 page(f'0{i+2}　 /　 實驗 {i}　 ·　 完整執行畫面見第 {i+6} 頁',title,f'<p>{lead}</p><pre>{sql}</pre>'+pic(f'q{i}_compare')+f'<h2>{h}</h2><p>{a}</p><p>{b}</p>','experiment')
for i,title in enumerate(['會員歷史回答','最近 20 筆問題留言','活躍會員排行榜'],1):
 page(f'附錄　 /　 實驗 {i}',title+'的執行結果',pic(f'q{i}_before')+pic(f'q{i}_after')+'<small>上圖為原始版，下圖為最佳化版。畫面由實測 JSON 執行計畫與 CSV 結果整理，顯示中位數輪次及前六列。</small>','evidence')
page('06　 /　 討論與結論','哪一種查詢最值得優先改善？','''
<p>若使用者頻繁瀏覽最新留言，配合排序的複合索引最能縮短查詢時間。若系統每天批次產生大量排行榜，提前彙總雖然相對增幅較小，卻能省下最多單次運算時間。</p>'''+table('''查詢|每次節省時間|主要原因
歷史回答|9.052 ms|透過會員索引縮小搜尋範圍
最近留言|11.609 ms|依序取滿 20 列便停止
活躍排行榜|59.637 ms|減少 JOIN 後的中間結果''')+'''
<h2>從實驗結果到系統設計</h2>
<p>以此次中位數估算，執行一次排行榜改寫所節省的時間，大約等於五次最近留言查詢的改善量。實際優先順序取決於流量與等待時間要求。新增索引還要占用儲存空間，每次寫入也要維護索引，這兩項成本尚未量測。</p>
<h2>解讀限制</h2>
<p>本次選取活躍會員、固定查詢條件，且先跑原版再跑最佳化版。六個代表性計畫的 Shared Read Blocks 均為零，結果主要反映暖快取。第二組最佳化後只需數微秒，不宜把倍數直接套用到網站回應時間。</p>
<p>第三組兩版的七次計時範圍有重疊。後續可交錯執行兩版，並比較不同會員活躍度、LIMIT 大小和多人同時存取時的表現，以確認改善是否穩定。</p>
<h2>資料與實驗依據</h2>
<p class="ref">[1] Stanford SNAP. <a href="https://snap.stanford.edu/data/sx-superuser.html">Super User temporal network</a>. Paranjape, A., Benson, A. R., &amp; Leskovec, J. (2017). Motifs in Temporal Networks. WSDM.</p>
<p class="ref">[2] 第五組實驗紀錄。import.sql、benchmark.sql、results/timings.csv 及各輪 JSON 執行計畫。第 7–9 頁列出對應檔名。</p>
<aside><b>AI 使用說明</b>　使用 ChatGPT／Codex 協助選擇資料集、設計查詢與索引、撰寫和執行匯入及量測程式、核對輸出、分析計畫、製作圖表與撰寫排版。所有計時均取自本機 PostgreSQL 的實際執行紀錄。</aside>''')
css="""@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;background:#eee;font:16px/1.65 'Helvetica Neue','PingFang TC',sans-serif;color:#183448;font-variant-numeric:tabular-nums}section{width:210mm;height:296.9mm;background:white;margin:0 auto 16px;padding:40px 57px;position:relative;break-after:page}header,footer{font-size:13px;letter-spacing:.5px;color:#456175}header{border-top:4px solid #15384d;padding-top:10px;margin-bottom:28px}span{float:right}footer{position:absolute;bottom:30px;left:57px;right:57px;padding-top:9px;border-top:1px solid #a9c1c7}label,b,a{color:#007466;font-weight:650}label{font-size:15px}h1{font-size:30px;margin:6px 0 18px;line-height:1.3}h2{font-size:20px;margin:22px 0 6px}p{margin:8px 0 12px;text-align:justify}table{border-collapse:collapse;width:100%;font-size:15px;margin:13px 0 18px}td{border-bottom:1px solid #c9d8dd;padding:8px 10px}tr:first-child{background:#16384d;color:white}tr:nth-child(odd):not(:first-child){background:#f1f6f6}aside,.video{border-left:4px solid #008476;background:#e9f5f2;padding:13px 16px;margin-top:20px;font-size:15px}pre{background:#132e43;color:white;font:13px/1.5 Menlo,monospace;padding:14px;white-space:pre-wrap;overflow-wrap:anywhere}img{width:100%;display:block;border:1px solid #d7e2e3}small,.ref{font-size:14px}.cover label{display:block;margin-top:62px}.cover h1{font-size:43px;margin:14px 0 22px}.intro{font-size:20px;color:#007466;margin-bottom:35px}.members{margin-top:34px;line-height:2}.cover td:not(:first-child){text-align:right}.experiment p{font-size:15.5px}.experiment h2{margin-top:14px}.evidence header{margin-bottom:12px}.evidence h1{font-size:24px;margin:0 0 8px}.evidence img{width:97%;margin:0 auto 9px}.evidence small{font-size:12px}section:last-child p{line-height:1.55;margin:6px 0 8px}section:last-child h2{margin-top:14px}section:last-child aside{margin-top:12px}section:nth-child(3) pre{font-size:12px}@media print{section{margin:0}body{background:white}}"""
Path('report/index.html').write_text('<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>第5組 Project 2｜社群問答平台的查詢最佳化</title><style>'+css+'</style>'+''.join(pages)+'</html>')
