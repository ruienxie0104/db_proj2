# 第五組 Project 2｜社群互動查詢最佳化實驗紀錄

[正式報告 PDF（公開版）](report/第5組_Project2.pdf) · [實驗圖冊](figures/Project2.pdf) · [42 次量測數據](results/timings.csv) · [實驗 SQL](benchmark.sql)

三組實驗分別比較會員歷史回答、最近留言和全站排行榜。最近留言因索引支援排序而能提早停止，單次節省最多時間的則是排行榜，約 59.6 毫秒。影片連結待補，公開版已移除組員姓名和學號。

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

本機 PostgreSQL 15.14，資料庫 project2，獨立於學校的 group5_app。資料來自 [Stanford SNAP Super User](https://snap.stanford.edu/data/sx-superuser.html)，原始研究為 Paranjape、Benson、Leskovec（2017）《Motifs in Temporal Networks》。原始檔位於 raw，校驗碼見 results/sha256.txt。

## 資料與匯入

每列表示一次互動。src 是執行互動的會員、dst 是問題或回答的作者（兩者均為 integer），ts 是 Unix 秒數（bigint）。保留所有事件，未假設同一秒同一對會員只有一次互動。沒有文章 ID 或文字，無法據此推算每篇文章收到的留言數。

|原始檔尾碼|資料表|事件|實際筆數|
|---|---|---|---:|
|a2q|answers|回答問題|430,033|
|c2q|question_comments|在問題下留言|479,067|
|c2a|answer_comments|在回答下留言|534,239|

import.sql 將 gzip 解壓後的空格分隔資料透過 psql 的 copy 指令匯入，檢查每張表筆數後執行 ANALYZE。合計 1,443,339 筆。

## 實測

|查詢|原始中位數 ms|最佳化中位數 ms|原始時間 ÷ 最佳化時間|
|---|---:|---:|---:|
|會員 8672 歷史回答|9.511|0.459|20.72 倍|
|會員 83283 最新 20 筆問題留言|11.615|0.006|約 1,936 倍|
|同時有回答及留言的會員互動量前 20 名|235.374|175.737|1.34 倍|

1. **單欄 B-tree**。會員 8672 共 4,022 筆回答，約占全表 0.94%。在 answers(src) 加索引後，PostgreSQL 先用 Bitmap Index Scan 找到符合位置，再用 Bitmap Heap Scan 取資料。第一輪正式量測的共享緩衝區命中次數從 2,325 降至 1,493。所有結果按相同欄位排序後比對，驗證用的排序不計入計時。
2. **複合 B-tree**。原查詢先掃描 479,067 筆，篩出 22,244 筆再排序取 20 筆。索引 (src, ts DESC, dst) 同時配合會員篩選、時間排序和同秒時的排序。Index Only Scan 取得 20 筆即可停止，第一輪仍回表檢查可見性 20 次。正式七次耗時 0.005–0.009 ms，極短時間易受量測誤差影響。此倍數只適用於本次暖快取與小筆數 LIMIT 條件。
3. **先彙總再 JOIN**。兩版均先計算每人的回答數，兩種留言用 UNION ALL 保留重複事件。原版將留言逐筆與回答統計做 INNER JOIN，再依會員彙總。改寫版先將 1,013,306 筆留言彙總成 103,340 名會員，再與回答統計合併。JOIN 輸出從 838,831 列降到 41,665 列，但仍須掃描三張表，時間減少約 25.3%。兩版第一名皆為 83283，回答 340 次、留言 26,656 次。只回答或只留言者均不列入排名。

## 實驗條件與檔案

每種版本先輸出結果，再暖身一次、正式量測七次。先原始後最佳化，未隨機交錯。使用 EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) 的 Execution Time，不含規劃、網路傳輸及建索引時間。停用 JIT 和平行查詢，work_mem 64 MB。第三組兩版均保留前兩組索引。索引額外占用空間並增加寫入成本，本次未測寫入效能。

- results/timings.csv 保存 42 次正式計時。各 JSON 尾碼 0 是暖身，1 到 7 是正式執行計畫。
- results/q*_before.csv 和 q*_after.csv 是完整輸出，三組逐檔比對相同。
- benchmark.sql 是實際執行的 SQL，含 psql 指令。bench.py 產生並執行它，更新 results，重建兩個實驗索引。

## 在本機查看

於專案目錄執行下列指令。伺服器只使用 .pg 內的私人 Unix socket，沒有開放 TCP。若已停止，先執行 ./local.sh start。不要在執行中移動目錄。

```bash
./local.sh sql -c 'SELECT count(*) FROM answers;'
./local.sh sql
```

輸入 `\q` 離開 psql。重跑用 `python3 bench.py`，會覆寫結果，請先備份。停止用 `./local.sh stop`。

## 從 GitHub 或實驗包重建

使用安裝 PostgreSQL 15、Python 3、gzip 的環境，在全新 clone 的儲存庫或解壓目錄執行。local.sh 優先使用 Apple Silicon Homebrew 的 PostgreSQL 15。現有資料庫不需再初始化。

```bash
chmod +x local.sh
shasum -a 256 -c results/sha256.txt
./local.sh init
./local.sh sql -f import.sql
python3 bench.py
```

## 重新產生圖表與公開版報告

直接閱讀 PDF 不需要安裝工具。以下命令在專案根目錄執行，需 Python 3、Node.js、Playwright 與 Google Chrome。原始排版使用 macOS 的蘋方繁體與 Menlo。

```bash
npm install --no-save --package-lock=false playwright
python3 figures.py
node render.cjs
python3 report/build.py
node report/render.cjs
```

建立報告時可在 `python3 report/build.py` 後加上 YouTube 網址。報告描述的是首次實測，若用不同環境重跑，應同步更新正文數值與結論。截圖由實測輸出整理為結果頁後擷取。

AI 協助範圍包含選擇資料、設計實驗、撰寫程式、執行量測、整理分析、圖表及報告排版。
