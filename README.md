# 第五組 Project 2｜社群互動查詢最佳化實驗紀錄

[正式報告 PDF（公開版）](report/第5組_Project2.pdf) · [實驗圖冊](figures/Project2.pdf) · [42 次量測數據](results/timings.csv) · [實驗 SQL](benchmark.sql)

我們做了三組實驗，分別處理會員歷史回答、最近留言和全站排行榜這三種查詢。最近留言因為索引順序剛好對上頁面排序，能提早停止；單次省下最多時間的則是排行榜，大約 59.6 毫秒。影片連結待補，公開版已移除組員姓名和學號。

![三組實驗的中位數比較，各組獨立刻度](figures/overview.png)

## 專案導覽

| 位置 | 內容 |
| --- | --- |
| [report](report/) | 十頁 A4 報告、離線 HTML 與公開版產生程式 |
| [figures](figures/) | 總覽、三張比較圖、六張實測結果頁截圖及 PDF 圖冊 |
| [raw](raw/) | 三份 Stanford 原始壓縮檔 |
| [results](results/) | 48 份 JSON 計畫（含暖身）、六份結果 CSV、時間與校驗碼 |
| [local.sh](local.sh) · [import.sql](import.sql) · [bench.py](bench.py) | 管理本機資料庫、匯入與自動化量測 |
| [實驗包](project2-experiments.zip) · [圖表包](Project2-figures.zip) | 初次實驗的獨立下載版本，最新版說明以本頁為準 |

## 資料來源

實驗跑在本機的 PostgreSQL 15.14 上，資料庫名稱 project2，獨立於學校的 group5_app，兩邊沒有共用資料。資料來自 [Stanford SNAP Super User](https://snap.stanford.edu/data/sx-superuser.html)，原始研究是 Paranjape、Benson、Leskovec（2017）的《Motifs in Temporal Networks》。原始檔放在 raw，校驗碼在 results/sha256.txt。

## 資料與匯入

每列代表一次互動。src 是執行互動的會員，dst 是問題或回答的作者，兩個都是 integer，ts 是 Unix 秒數（bigint）。我們保留所有事件，沒有假設同一秒、同一對會員只會互動一次。這份資料沒有文章 ID，也沒有文字，所以無法推算單一文章收到幾則留言。

|原始檔尾碼|資料表|事件|實際筆數|
|---|---|---|---:|
|a2q|answers|回答問題|430,033|
|c2q|question_comments|在問題下留言|479,067|
|c2a|answer_comments|在回答下留言|534,239|

import.sql 用 gzip 解壓縮，再讓 psql 的 copy 指令讀取空格分隔的資料，匯完檢查每張表的筆數，最後執行 ANALYZE。三張表合計 1,443,339 筆。

## 實測

|查詢|原始中位數 ms|最佳化中位數 ms|原始時間 ÷ 最佳化時間|
|---|---:|---:|---:|
|會員 8672 歷史回答|9.511|0.459|20.72 倍|
|會員 83283 最新 20 筆問題留言|11.615|0.006|約 1,936 倍|
|同時有回答及留言的會員互動量前 20 名|235.374|175.737|1.34 倍|

1. **單欄 B-tree**。會員 8672 有 4,022 筆回答，約占全表 0.94%。在 answers(src) 加索引後，PostgreSQL 先用 Bitmap Index Scan 找到符合的列，再用 Bitmap Heap Scan 取資料。第一輪正式量測的共享緩衝區命中次數從 2,325 降到 1,493。比對結果時所有輸出都按相同欄位排序，這段排序不計入計時。
2. **複合 B-tree**。原查詢掃描 479,067 筆，篩出 22,244 筆後排序取前 20 筆。索引 (src, ts DESC, dst) 同時配合會員篩選、時間排序和同秒時的排序。Index Only Scan 讀到 20 筆就停，不過第一輪仍回表檢查可見性 20 次。正式七次的耗時落在 0.005–0.009 ms，這麼短的時間很容易受量測誤差影響。這個倍數只適用於暖快取加上小筆數 LIMIT 的情況。
3. **先彙總再 JOIN**。兩版都先計算每人的回答數，兩種留言用 UNION ALL 保留重複事件。原版把留言逐筆跟回答統計做 INNER JOIN，再依會員彙總。改寫版先把 1,013,306 筆留言彙總成 103,340 名會員，再跟回答統計合併。JOIN 輸出從 838,831 列降到 41,665 列，但兩版都還是得掃三張表，時間大約少 25.3%。兩版第一名都是 83283，回答 340 次、留言 26,656 次。只回答或只留言的人不列入排名。

## 實驗條件與檔案

每個版本先輸出結果，再暖身一次、正式量測七次。順序是先原始後最佳化，沒有隨機交錯。計時取 EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) 的 Execution Time，不含規劃、網路傳輸和建立索引的時間。JIT 和平行查詢都關掉，work_mem 設 64 MB。第三組兩版都保留前兩組建的索引。索引會額外佔用空間並增加寫入成本，這次沒有測寫入效能。

- results/timings.csv 保存 42 次正式計時。JSON 檔尾碼 0 是暖身，1 到 7 是正式執行計畫。
- results/q*_before.csv 和 q*_after.csv 是完整輸出，三組都逐檔比對過，結果相同。
- benchmark.sql 是實際執行的 SQL，含 psql 指令。bench.py 負責產生並執行它、更新 results，以及重建兩個實驗索引。

## 在本機查看

在專案目錄執行下列指令。伺服器只用 .pg 內的私人 Unix socket，沒有開放 TCP。如果已經停了，先執行 ./local.sh start。執行期間不要移動目錄。

```bash
./local.sh sql -c 'SELECT count(*) FROM answers;'
./local.sh sql
```

輸入 `\q` 離開 psql。要重跑用 `python3 bench.py`，它會覆寫結果，請先備份。停止用 `./local.sh stop`。

## 從 GitHub 或實驗包重建

需要 PostgreSQL 15、Python 3 和 gzip。在全新 clone 的儲存庫或解壓後的目錄執行。local.sh 會優先找 Apple Silicon Homebrew 的 PostgreSQL 15。如果資料庫已經存在，不需要重新初始化。

```bash
chmod +x local.sh
shasum -a 256 -c results/sha256.txt
./local.sh init
./local.sh sql -f import.sql
python3 bench.py
```

## 重新產生圖表與公開版報告

只是要看 PDF 的話不需要安裝這些工具。下面的指令在專案根目錄執行，需要 Python 3、Node.js、Playwright 和 Google Chrome。原本的排版用的是 macOS 的蘋方繁體和 Menlo。

```bash
npm install --no-save --package-lock=false playwright
python3 figures.py
node render.cjs
python3 report/build.py
node report/render.cjs
```

建立報告時可以在 `python3 report/build.py` 後面加上 YouTube 網址。報告記錄的是第一次實測的結果，如果換環境重跑，正文的數值和結論要一起更新。截圖是把實測輸出整理成結果頁之後再擷取的。

AI 協助的範圍包括選擇資料、設計實驗、撰寫程式、執行量測、整理分析、製作圖表以及報告排版。
