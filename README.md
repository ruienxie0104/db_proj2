# 第五組 Project 2｜社群問答平台的 PostgreSQL 查詢最佳化

**[閱讀 14 頁報告](report/第5組_Project2.pdf)　·　[看實驗圖冊](figures/Project2.pdf)　·　[首批計時](results/timings.csv)　·　[四種排行榜策略](#mv)　·　[下載完整專案](Project2-MV.zip)**

我們用 **144 萬筆真實社群互動**，測試三個常見功能能快多少。先讓查詢回傳相同的結果，再比較加索引或改寫 SQL 後的執行時間。三組查詢的完整輸出都已核對一致。

| 使用者想做什麼？ | 我們改了什麼？ | 原始 → 最佳化（毫秒） | 每次省下 |
|---|---|---:|---:|
| [查自己的全部回答](#q1) | 按會員編號建立索引 | 9.511 → 0.459 | 9.052 ms |
| [看最近 20 筆留言](#q2) | 讓索引順序符合顯示順序 | 11.615 → 0.006 | 11.609 ms |
| [看全站活躍會員前 20 名](#q3) | 先算每人留言數，再合併資料 | 235.374 → 175.737 | 59.637 ms |

**[實驗三延伸：排行榜要不要預先計算？](#mv)**　同批重測中，即時計算需 144.571 ms，讀取加索引的實體化檢視表只需 0.004 ms，但刷新一次需 164.466 ms。若允許資料延遲，在本次條件下，每次刷新後至少讀兩次才划算。

[四版比較圖](figures/mv_compare.png) · [延伸 28 次量測](results/mv/times.csv)

**首批即時查詢哪個改善最大？** 如果看比例，最近留言的耗時減少了 99.95%，因為讀滿 20 筆就能停。如果看單次節省的時間，排行榜省下約 60 毫秒，相當於查五次最近留言省下的時間。實際要先改哪一項，還得看使用頻率。

> **組員先看這裡**

> 準備報告可直接看 PDF，不用安裝軟體、連學校資料庫或取得 Project 1 程式碼。公開版已移除姓名與學號，繳交時請使用組內具名版。**影片連結仍待補**，請將 8 分鐘內的說明影片上傳至 YouTube，確認連結可觀看後放入繳交版 PDF。

## 我該從哪裡看？

| 想了解的內容 | 報告頁碼 | 對應資料 |
|---|---|---|
| 題目、資料來源、三張表如何關聯 | 1–2 | [資料說明](#data) |
| 如何匯入、如何確保比較公平 | 3 | [匯入 SQL](import.sql) · [量測方法](#method) |
| 三個實驗各改了什麼、為什麼變快 | 4–6 | [實驗一](#q1) · [實驗二](#q2) · [實驗三](#q3) |
| 最佳化前後的 SQL、執行計畫與查詢結果 | 7–9 | [完整圖冊](figures/Project2.pdf) · [單張圖片](figures/) |
| 實體化檢視表與更新成本 | 10–13 | [延伸實驗](#mv) |
| 怎麼解釋結果、有哪些限制 | 14 | [報告常見問題](#questions) |
| 想在自己電腦上重跑 | — | [從零重建](#run) · [檔案對照](#files) |

![三組查詢執行時間中位數，各組以原始時間為滿格](figures/overview.png)

每組橫條以該組原始耗時為滿格，長度只適合在同組內比較。第二組最佳化後的橫條短於一個像素，實測時間仍有 0.006 毫秒。

<a id="data"></a>
## 從 Project 1 的社群情境到這次的資料

Project 1 做的是社群討論與聊天室系統。這次沿用「會員發言和互動」的情境，改用 [Stanford SNAP 的 Super User 公開資料](https://snap.stanford.edu/data/sx-superuser.html)，獨立匯入本機 PostgreSQL。資料涵蓋 2008 年 8 月至 2016 年 3 月，沒有使用原系統的會員資料。

假設小明回答小華的問題，小美又在小明的回答下留言。第一筆記在 `answers`，方向是小明 → 小華。第二筆記在 `answer_comments`，方向是小美 → 小明。每一列都代表一次互動。

| 原始檔 | PostgreSQL 資料表 | 誰對誰互動 | 筆數 |
|---|---|---|---:|
| [a2q](raw/sx-superuser-a2q.txt.gz) | `answers` | 回答者 → 提問者 | 430,033 |
| [c2q](raw/sx-superuser-c2q.txt.gz) | `question_comments` | 留言者 → 提問者 | 479,067 |
| [c2a](raw/sx-superuser-c2a.txt.gz) | `answer_comments` | 留言者 → 回答作者 | 534,239 |
| | **合計** | | **1,443,339** |

三張表的 `src` 和 `dst` 都是整數會員 ID，分別代表發起互動的人、收到互動的作者。`ts` 是 Unix 時間戳，單位為秒，型別為 BIGINT。三欄皆不可為空。由於同一對會員在同一秒可能互動多次，保留所有列。

資料沒有文章 ID 或內文，所以可以計算一位會員**回答了幾次**，無法確認他回答了幾個不同問題。排行榜也只能衡量活動量，不能反映回答品質。

<a id="q1"></a>
## 實驗一｜找出一位會員的所有回答

我們選了回答次數最多的會員 8672。他的 4,022 筆回答只占全表約 0.94%，適合觀察搜尋少數符合條件的紀錄時，索引能省下多少工作。

```sql
SELECT src, dst, ts FROM answers WHERE src = 8672;

-- 建立索引後，再執行上方相同的 SELECT
CREATE INDEX p2_answers_src ON answers(src);
```

原版逐列掃描 430,033 筆回答，排除其中 426,011 筆。加上單欄 B-tree 索引後，PostgreSQL 先用 `Bitmap Index Scan` 找出符合條件的位置，再用 `Bitmap Heap Scan` 到資料頁讀取對象與時間。

**耗時減少 95.17%。** 索引只存會員編號，仍要回表讀取其他欄位。若查詢涵蓋大半張表，這種做法未必划算。

[前後比較](figures/q1_compare.png) · [原始計畫](figures/q1_before.png) · [最佳化計畫](figures/q1_after.png) · [完整輸出](results/q1_after.csv)

<a id="q2"></a>
## 實驗二｜只看最近 20 筆問題留言

會員 83283 在問題下留下 22,244 筆留言，為全站最多。個人頁只要顯示最新 20 筆，時間相同時再按對方的會員編號排序。

```sql
SELECT src, dst, ts FROM question_comments
WHERE src = 83283
ORDER BY ts DESC, dst
LIMIT 20;

-- 複合索引依序對應會員、時間與同秒時的排序
CREATE INDEX p2_comments_recent ON question_comments(src, ts DESC, dst);
```

原版掃描 479,067 列，再用 `top-N heapsort` 從符合條件的留言中挑出前 20 筆。複合索引讓資料庫直接按需要的順序讀取，執行計畫中的 Sort 因此消失。中位數輪次雖採用 `Index Only Scan`，仍回表 20 次確認資料可見性。

**耗時減少 99.95%。** 關鍵在於排序與 LIMIT 搭配。若改成匯出這位會員的全部留言，就無法在第 20 筆停止。

[前後比較](figures/q2_compare.png) · [原始計畫](figures/q2_before.png) · [最佳化計畫](figures/q2_after.png) · [完整輸出](results/q2_after.csv)

<a id="q3"></a>
## 實驗三｜計算全站活躍會員前 20 名

只計入**回答過問題且留過言**的會員。每次回答或留言算一分，同分時依會員編號由小到大排序。兩種留言用 `UNION ALL` 合併，保留每次互動。

| 處理步驟 | 原版 | 改寫版 |
|---|---|---|
| 回答紀錄 | 先算出 97,806 位會員的回答次數 | 相同 |
| 留言紀錄 | 直接使用 1,013,306 筆留言 | 先彙總成 103,340 位會員的留言次數 |
| INNER JOIN 輸出 | 838,831 列，還要按會員分組 | 41,665 列，每位符合資格的會員一列 |
| 最後排名 | 依總分取前 20 名 | 相同 |

<details>
<summary>展開查看改寫後的完整 SQL</summary>

```sql
WITH a AS (
  SELECT src, count(*) AS n FROM answers GROUP BY src
), c AS (
  SELECT src FROM question_comments
  UNION ALL
  SELECT src FROM answer_comments
)
SELECT src, a.n AS answers, b.n AS comments, a.n + b.n AS total
FROM a
JOIN (SELECT src, count(*) AS n FROM c GROUP BY src) b USING (src)
ORDER BY total DESC, src
LIMIT 20;
```

</details>

**耗時減少 25.34%。** JOIN 的中間結果縮小約 95%，但兩版仍須讀取三張表。兩版第一名都是會員 83283，回答 340 次、留言 26,656 次，合計 26,996 次。

[前後比較](figures/q3_compare.png) · [原始計畫](figures/q3_before.png) · [最佳化計畫](figures/q3_after.png) · [完整排行榜前 20 名](results/q3_after.csv)

<a id="mv"></a>
## 實驗三延伸｜先算好排行榜，什麼時候才划算？

[四版比較圖](figures/mv_compare.png) · [查詢時間](results/mv/times.csv) · [建置與刷新](results/mv/costs.csv) · [儲存空間](results/mv/checks.csv) · [完整 SQL](mv.sql)

這次在同一個交易內依序重測 A、B、C、D，使用同一份資料快照。每版暖身一次、正式跑七次，共新增 28 次量測。為避免混用不同批次的時間，請以本表的 A、B 比較 C、D。點選策略可看該版執行畫面。

|策略|查詢中位數|刷新中位數|額外總空間|
|---|---:|---:|---:|
|[A 原始 JOIN](figures/mv_A.png)|189.181 ms|不需要|無持久化結果|
|[B 提前彙總](figures/mv_B.png)|144.571 ms|不需要|無持久化結果|
|[C Materialized View](figures/mv_C.png)|1.495 ms|161.027 ms|2.40 MiB|
|[D Materialized View 加索引](figures/mv_D.png)|0.004 ms|164.466 ms|3.67 MiB|

C 將 B 的完整統計存成 41,665 列，建置一次花 136.686 ms。D 再花 21.591 ms 建立排序索引，取滿 20 名便停止。四版輸出與首批的前 20 名逐位元組相同。D 的純查詢只花 3–5 微秒，不能當作使用者等待時間。

**刷新有成本。** 以中位數估算，檢視表建好後每個週期查一次，D 含刷新共 164.470 ms，比 B 慢。查兩次則為 164.474 ms，低於 B 的 289.142 ms。這是單機暖快取下的估算，未包含建置和鎖定等待。

**結果會過期。** 測試新增一筆留言後，[即時總分](results/mv/live.txt)變成 26,997，[尚未刷新](results/mv/stale.txt)仍是 26,996，[完整刷新後](results/mv/fresh.txt)才追上。需要最新資料時選 B，允許延遲且重複讀取時再考慮 D。

**重跑方式**　先依下方步驟啟動資料庫、匯入並執行 `python3 bench.py`，再執行 [`python3 mv.py`](mv.py)。這會覆寫 `results/mv/`，保留原始三組結果。測試交易最後回滾，不永久建立檢視表，也不保留模擬留言。重跑後需同步更新報告與圖表中的固定敘述。

<a id="method"></a>
## 首批實驗如何量測與核對結果？

- **環境**　PostgreSQL 15.14，`work_mem = 64MB`，停用 JIT 與平行查詢。第三組兩版均保留前兩組的索引。
- **順序**　每組先跑原版，再跑最佳化版。各版先匯出結果、暖身一次，再正式執行七次。總共 3 × 2 × 7 = 42 次正式量測。
- **計時**　取 `EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON)` 的 Execution Time。將七次耗時從小到大排列，取第四個值。時間不含查詢規劃、建索引、網路傳輸和網頁顯示。
- **正確性**　逐檔比對最佳化前後的 CSV，三組皆相同。第一組沒有指定順序，另行排序後比對，這段排序不計入耗時。

想驗證某個數字，可以從 [timings.csv](results/timings.csv) 的 `q1_after` 找到中位數 0.459 ms，再開啟[第五輪 JSON](results/q1_after_5.json)，搜尋 `Execution Time`。各 JSON 尾碼 `_0` 代表暖身，`_1` 到 `_7` 才是正式量測。

<a id="questions"></a>
## 報告時可能被問到的問題

**第二組快了約 1,936 倍，網站也會快這麼多嗎？**

不能這樣推算。最佳化後的七次執行只花 5–9 微秒，微小波動就會影響倍數。這次資料已在快取中，且只取 20 筆，也沒有量測網路與畫面載入時間。

**第三組兩版耗時有重疊，怎麼判斷改善？**

改寫後七次中有六次比原版最快的 213.094 ms 還短，中位數也下降 25.34%。這支持本次環境下有改善。想確認穩定性，可以增加次數，交錯執行兩版，減少固定順序的影響。

**為什麼不把所有欄位都加上索引？**

索引占空間，新增或修改資料時也要維護。這次只測讀取，而且挑了特別活躍的會員。若要決定正式系統的索引配置，還應測一般會員、不同 LIMIT、寫入成本及多人並行的情況。

<a id="run"></a>
## 想自己重跑實驗

<details>
<summary>第一次執行：下載、建立本機資料庫、匯入與量測</summary>

以下使用 macOS 終端機，需要 Git、Bash、PostgreSQL 15、Python 3、gzip 和 shasum。程式會優先使用 Apple Silicon Homebrew 的 PostgreSQL 15，其餘環境請確認 PATH 可找到 `initdb`、`pg_ctl`、`createdb` 和 `psql`。

建議使用全新目錄。重跑會更新 `benchmark.sql` 和 `results/`，並重建兩個實驗索引。GitHub 上的原始紀錄可供比對。

```bash
git clone https://github.com/ruienxie0104/db_proj2.git
cd db_proj2
chmod +x local.sh
shasum -a 256 -c results/sha256.txt
./local.sh init
./local.sh sql -f import.sql
python3 bench.py
python3 mv.py
```

校驗時三個檔案都應顯示 OK。匯入腳本透過 gzip 解壓，再用 psql 的 `\copy` 匯入，逐表核對筆數並執行 ANALYZE。匯入完成後可以檢查總筆數，預期為 1,443,339。

```bash
./local.sh sql -c 'SELECT (SELECT count(*) FROM answers) + (SELECT count(*) FROM question_comments) + (SELECT count(*) FROM answer_comments) AS total;'
```

資料庫名為 `project2`，透過專案內 `.pg/` 的 Unix socket 連線，未開放 TCP。請勿在資料庫運行時移動專案目錄。若用 Windows，請在支援 Bash 與 Unix socket 的環境操作，例如 WSL，並備妥上述工具。

</details>

<details>
<summary>已經匯入過：啟動、查詢、重跑與關閉</summary>

只在伺服器已停止時執行 `./local.sh start`。不必再次 init 或匯入。若遇到「relation already exists」，先查看現有的表。

```bash
./local.sh sql -c '\dt'
./local.sh sql
```

在 psql 貼上實驗中的 SELECT 即可查看輸出。已跑過 `bench.py` 時索引已存在，不需再貼 CREATE INDEX。輸入 `\q` 離開 psql，回到終端機後可執行以下命令。

```bash
python3 bench.py
python3 mv.py
./local.sh stop
```

</details>

<details>
<summary>重新製作圖表、PDF 與更新影片連結</summary>

除了 Python 3，還需要 Node.js、Playwright 及 Google Chrome。原版使用 macOS 的蘋方繁體與 Menlo 字型。從儲存庫根目錄依序執行。

```bash
npm install --no-save --package-lock=false playwright
python3 figures.py
node render.cjs
python3 report/build.py
node report/render.cjs
```

若要加入影片，請在 `python3 report/build.py` 後加上以引號包住的 YouTube 網址，再執行最後一行。此處產生的是**匿名公開版**。更新前請確認影片適合公開分享。

圖表與報告包含首次實驗的固定說明。換環境重跑後，請同步核對圖表註解、執行計畫、正文數字和結論。實驗畫面由真實 JSON 與 CSV 整理成結果頁後擷取。

</details>

<a id="files"></a>
## 檔案對照

| 位置 | 內容 |
|---|---|
| [report/](report/) | 公開報告、可離線閱讀的 HTML、產生報告的程式 |
| [figures/](figures/) | 15 張 PNG、圖冊 PDF、結果頁 HTML |
| [raw/](raw/) · [校驗碼](results/sha256.txt) | Stanford 原始資料與 SHA-256 |
| [results/](results/) | 10 份查詢輸出、80 份執行計畫（70 次正式量測、10 次暖身）及計時表 |
| [local.sh](local.sh) · [import.sql](import.sql) | 管理本機 PostgreSQL、建表與匯入 |
| [bench.py](bench.py) · [benchmark.sql](benchmark.sql) | 自動執行量測、核對兩版輸出、保存執行計畫 |
| [mv.py](mv.py) · [mv.sql](mv.sql) | 同批次比較四種策略、測試刷新成本與資料一致性 |
| [figures.py](figures.py) · [render.cjs](render.cjs) | 從結果產生圖表與圖冊 |
| [實驗包](project2-experiments.zip) · [圖表包](Project2-figures.zip) | 分開下載實驗程式與資料，或圖表與量測結果。兩包都包含實驗三延伸內容 |

**資料引用**　[Stanford SNAP, Super User temporal network](https://snap.stanford.edu/data/sx-superuser.html)。Paranjape, A., Benson, A. R., & Leskovec, J. (2017). *Motifs in Temporal Networks*. WSDM.

**AI 使用說明**　使用 ChatGPT／Codex 協助選擇資料、設計實驗、撰寫及執行程式、核對結果、分析執行計畫、製作圖表、撰寫及潤飾報告。
