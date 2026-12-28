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
<div class="intro">我們用 Stanford SNAP 的 Super User 紀錄，共 1,443,339 筆互動，分別測試單欄索引、複合索引與提前彙總，看看它們對三種查詢各有多少幫助。</div>
<h2>研究摘要</h2>
<p>會員查自己的歷史回答、讀取最近留言，或者看全站排行榜，這三種查詢要處理的資料量差別很大。我們為每一種各寫了原始版和最佳化版，先確認兩版的輸出一模一樣，再用七次量測的中位數比較耗時。取中位數是因為單次計時容易被其他行程干擾，看中間那一次比較穩。</p>
{table("""查詢任務|原始時間|最佳化後|耗時減少
會員歷史回答|9.511 ms|0.459 ms|95.17%
最近 20 筆問題留言|11.615 ms|0.006 ms|99.95%
活躍會員排行榜|235.374 ms|175.737 ms|25.34%""")}
<p>最近留言的改善幅度最大，因為索引本身的順序就符合頁面要的排序，讀滿 20 筆就可以停下來。排行榜的改善比例最小，但它每次執行本來就最久，所以單次省下的時間反而是最多的，大約 59.6 毫秒。</p>
<div class="members"><b>國立中山大學資訊管理學系　｜　第五組</b><br>公開研究紀錄　 ·　 PostgreSQL 15.14　 ·　 Stanford SNAP Super User</div>
<div class="video">專案說明影片　 /　 {vid}</div>''','cover')
page('01　 /　 資料來源與設計','資料集與三張表','''
<p>情境沿用第一個專案的社群討論平台，資料則換成 Stanford SNAP 公開的 Super User 問答紀錄 [1]。時間範圍從 2008 年 8 月到 2016 年 3 月，獨立匯入本機的 PostgreSQL，沒有用到原系統的會員資料。</p>
<h2>迷你世界裡有什麼</h2>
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
<p>每張表匯完都用 COUNT(*) 對一次來源筆數，對不上就整筆交易 rollback。三張表合計 1,443,339 筆全部通過。最後跑 ANALYZE 更新統計資訊，讓規劃器有正確的估算可以參考。</p>
<h2>量測條件</h2>'''+table('''項目|實驗條件
資料庫|本機 PostgreSQL 15.14，資料庫名稱 project2
控制設定|work_mem = 64 MB，關閉 JIT 與平行查詢
執行順序|先原始版，再最佳化版。各版先輸出結果、暖身一次，再量測七次
比較指標|取七次 Execution Time 的中位數，合計 42 次正式量測''')+'''
<pre>EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON)
SELECT src, dst, ts FROM answers WHERE src = 8672;</pre>
<p>TIMING OFF 只關掉各節點的計時，整體的 Execution Time 仍會記錄，我們比的就是這個數字。它不含查詢規劃、建立索引、網路傳輸與畫面呈現的時間。</p>
<aside>每一組都比對過兩版的完整 CSV，逐位元組相同。第一組另外排序再比，因為原始版沒有 ORDER BY，輸出順序本來就不保證一致，這個排序不計入計時。</aside>''')
details=[
{
 'title':'用單欄索引找會員的回答',
 'lead':'會員 8672 總共發了 4,022 筆回答，大約佔回答表的 0.94%。這條查詢要把他的回答對象和時間全部列出來，沒有指定排序也沒有筆數上限，原始版只能整張表掃過去。',
 'sql':'''SELECT src, dst, ts FROM answers WHERE src = 8672;
-- 建立索引後，重跑相同查詢
CREATE INDEX p2_answers_src ON answers(src);''',
 'h':'索引省下的多半是白讀',
 'a':'原始版逐列檢查 430,033 筆，其中 426,011 筆不符合條件，讀了也用不到。加上 B-tree 索引後，Bitmap Index Scan 先挑出符合條件的列位置，Bitmap Heap Scan 再照著資料頁去拿 dst 和 ts。',
 'b':'中位數那一輪的共享緩衝區命中次數從 2,325 降到 1,493。符合條件的列雖然不到 1%，但還是散在很多不同的資料頁上，所以仍然得回表。若查詢條件的會員涵蓋大多數人，索引定位加上回表的成本就會把好處抵銷掉。'
},
{
 'title':'用複合索引取最近 20 筆留言',
 'lead':'會員 83283 在問題底下留了 22,244 筆留言。個人頁只顯示最近 20 筆，同一秒發生的事件再依對方會員編號由小到大排。原始版得先掃完整張表、篩出符合的列，再排序取前 20 筆。',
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
 'a':'原始版先算出每人回答了幾個問題，再跟留言明細逐筆 JOIN，中間結果有 838,831 列，最後才分組統計。改寫版先把 1,013,306 筆留言彙總成 103,340 位會員，再跟 97,806 位回答者合併，直接得到 41,665 位符合資格的人。',
 'b':'兩版的執行計畫其實都還是掃三張表，前兩組建的索引也留著，共享緩衝區命中次數同為 7,803，差別只在 JOIN 的中間結果變小。兩版第一名都是會員 83283，回答 340 次、留言 26,656 次。'
}]
for i,d in enumerate(details,1):
 page(f'0{i+2}　 /　 實驗 {i}　 ·　 完整執行畫面見第 {i+6} 頁',d['title'],f"<p>{d['lead']}</p><pre>{d['sql']}</pre>"+pic(f'q{i}_compare')+f"<h2>{d['h']}</h2><p>{d['a']}</p><p>{d['b']}</p>",'experiment')
for i,title in enumerate(['會員歷史回答','最近 20 筆問題留言','活躍會員排行榜'],1):
 page(f'附錄　 /　 實驗 {i}',title+'的執行結果',pic(f'q{i}_before')+pic(f'q{i}_after')+'<small>上圖為原始版，下圖為最佳化版。畫面由實測 JSON 執行計畫與 CSV 結果整理，顯示中位數輪次及前六列。</small>','evidence')
page('06　 /　 討論與結論','三種最佳化的取捨','''
<p>如果使用者很常翻最新留言，配合排序的複合索引效果最好。如果是每天批次跑一次排行榜，提前彙總雖然比例上只快四分之一，但省下的絕對時間最多。</p>'''+table('''查詢|每次節省時間|主要原因
歷史回答|9.052 ms|透過會員索引縮小搜尋範圍
最近留言|11.609 ms|依序取滿 20 列便停止
活躍排行榜|59.637 ms|減少 JOIN 後的中間結果''')+'''
<h2>對系統設計的意義</h2>
<p>用這次的中位數估算，跑一次改寫後的排行榜所省下的時間，大約等於五次最近留言查詢的改善量。實務上要先做哪一項，還是得看流量和可接受的等待時間。新增索引會佔用儲存空間，每次寫入也要維護索引，這兩項成本這次沒有量測。</p>
<h2>還沒解答的部分</h2>
<p>我們只挑了活躍會員、固定查詢條件，而且是先跑原始版再跑最佳化版。六個代表性計畫的 Shared Read Blocks 都是零，代表資料幾乎都在快取裡，結果主要反映暖快取的狀況。第二組最佳化後只要幾微秒，這個倍數並不適合直接拿去推估網站的回應時間。第三組兩版的七次計時範圍有重疊，差距不算非常明確。</p>
<p>之後可以改成兩版交錯執行，換不同活躍度的會員、不同 LIMIT 大小，以及多人同時查詢的情況來測，會比較清楚改善到底穩不穩定。</p>
<h2>資料與實驗依據</h2>
<p class="ref">[1] Stanford SNAP. <a href="https://snap.stanford.edu/data/sx-superuser.html">Super User temporal network</a>. Paranjape, A., Benson, A. R., &amp; Leskovec, J. (2017). Motifs in Temporal Networks. WSDM.</p>
<p class="ref">[2] 第五組實驗紀錄。import.sql、benchmark.sql、results/timings.csv 及各輪 JSON 執行計畫。第 7–9 頁列出對應檔名。</p>
<aside><b>AI 使用說明</b>　資料集選擇、查詢與索引設計、匯入與量測程式、輸出核對、執行計畫分析、圖表製作與報告排版，都有使用 ChatGPT／Codex 協助。所有計時數字均取自本機 PostgreSQL 的實際執行紀錄。</aside>''')
css="""@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;background:#eee;font:16px/1.65 'Helvetica Neue','PingFang TC',sans-serif;color:#183448;font-variant-numeric:tabular-nums}section{width:210mm;height:296.9mm;background:white;margin:0 auto 16px;padding:40px 57px;position:relative;break-after:page}header,footer{font-size:13px;letter-spacing:.5px;color:#456175}header{border-top:4px solid #15384d;padding-top:10px;margin-bottom:28px}span{float:right}footer{position:absolute;bottom:30px;left:57px;right:57px;padding-top:9px;border-top:1px solid #a9c1c7}label,b,a{color:#007466;font-weight:650}label{font-size:15px}h1{font-size:30px;margin:6px 0 18px;line-height:1.3}h2{font-size:20px;margin:22px 0 6px}p{margin:8px 0 12px;text-align:justify}table{border-collapse:collapse;width:100%;font-size:15px;margin:13px 0 18px}td{border-bottom:1px solid #c9d8dd;padding:8px 10px}tr:first-child{background:#16384d;color:white}tr:nth-child(odd):not(:first-child){background:#f1f6f6}aside,.video{border-left:4px solid #008476;background:#e9f5f2;padding:13px 16px;margin-top:20px;font-size:15px}pre{background:#132e43;color:white;font:13px/1.5 Menlo,monospace;padding:14px;white-space:pre-wrap;overflow-wrap:anywhere}img{width:100%;display:block;border:1px solid #d7e2e3}small,.ref{font-size:14px}.cover label{display:block;margin-top:62px}.cover h1{font-size:43px;margin:14px 0 22px}.intro{font-size:20px;color:#007466;margin-bottom:35px}.members{margin-top:34px;line-height:2}.cover td:not(:first-child){text-align:right}.experiment p{font-size:15.5px}.experiment h2{margin-top:14px}.evidence header{margin-bottom:12px}.evidence h1{font-size:24px;margin:0 0 8px}.evidence img{width:97%;margin:0 auto 9px}.evidence small{font-size:12px}section:last-child p{line-height:1.55;margin:6px 0 8px}section:last-child h2{margin-top:14px}section:last-child aside{margin-top:12px}section:nth-child(3) pre{font-size:12px}@media print{section{margin:0}body{background:white}}"""
Path('report/index.html').write_text('<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>第5組 Project 2｜社群問答平台的查詢最佳化</title><style>'+css+'</style>'+''.join(pages)+'</html>')
