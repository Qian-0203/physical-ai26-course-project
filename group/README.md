# Group 8 — Cup Stacking 專案總覽

> 交大 Physical AI 課程專案「Robot Learning from Evaluation Feedback」，清大衛星課程第 8 組（Entry Level）。
> 這份是全組共用的進度看板：**誰都可以改，改完記得在下面「進度日誌」留一筆**。

| | |
|---|---|
| 任務 | **Cup Stacking**：機械手臂把藍色杯子疊到粉紅色杯子上 |
| 成功條件 | 藍杯落在粉杯 x、y 各 ±5 cm 內；每回合 20 秒 |
| 我們要做的 | 收示範資料 → 驗證資料品質 → 訓練策略 → 模擬器評測 → 依評測結果改資料，再跑一輪 |
| 繳交 | 報告 PDF + 投影片，**12/21（一）12:00 前**上傳 NTU COOL |
| 現場報告 | **12/22（二）09:00–12:00**，C.L. Liu Building 128 室（5 分鐘，抽 2 人上台 + 每人個別問答） |
| 網頁版進度 | https://claude.ai/artifact/MNtzNyA9i4NpzVKc8yyfw8 |

---

## 0. 一分鐘看懂現在在哪（12/17）

- **最好的模型**：Diffusion Policy `dp_r12`（r1 + r2，369 筆）**35/50（70%）**。第三輪 `dp_r123b`（加了 r3 共 538 筆）34–38/50，和 dp_r12 差不多。
- **重要發現**：同一個 checkpoint、同一個 seed 跑兩次，50 次裡有 20 次結果不同（34 → 38）。一次 50 回合的成功率大約有 ±4 的誤差，比較模型時要記得。
- **正在跑**：從 dp_r12 接著 fine-tune（`dp_r12ft`，12/17 早上出結果）；Victor 在做 ACT、Kevin 在做 GR00T。
- **還缺的東西**：看下面第 2 節「還缺什麼」，**沒有負責人的請認領**。

---

## 1. 分工

> 認領方式：把「待認領」改成你的名字，然後在進度日誌寫一筆。報告要寫每個人的工作和貢獻比例（加起來 100%），現場每個人都會被個別提問，所以**每個人都要有一塊自己能講清楚的東西**。

| 角色 | 負責人 | 做什麼 | 對應報告章節 | 狀態 |
|---|---|---|---|---|
| Team leader | Qian | 統籌進度、繳交 | §6 Work Distribution | 🟡 |
| Pipeline & compute | Qian（gpu01） | 收資料、容器、Hugging Face 上傳 | §2 Data Collection | 🟡 |
| Policy A：Diffusion Policy | Qian | 三輪訓練、fine-tune、W&B loss curve | §3 Policy Training | 🟡 |
| Policy B：ACT | **Victor** | 訓練 ACT，用同樣的評測跑 50 次，和 DP 比較 | §3 / §4 比較 | 🟡 |
| Policy C：GR00T | **Kevin** | 訓練 GR00T，用同樣的評測跑 50 次，和 DP 比較 | §3 / §4 比較 | 🟡 |
| Data verification | 待認領 | 對 r12、r3 跑 verify、產生覆蓋率圖 | §4 Data Quality | ⬜ |
| Evaluation & failure analysis | 待認領 | compare 報告、看失敗影片分類、截圖 | §4 Policy Results | ⬜ |
| Report & slides editor | 待認領 | 整合報告與投影片 | 全篇 + 投影片 | ⬜ |

---

## 2. 還缺什麼（組員請從這裡挑）

> 做完把狀態改成 ✅，並在進度日誌寫一筆。⬜ 未開始　🟡 進行中　✅ 完成　⚠️ 卡住（在備註寫原因）
> **12/19 晚上**所有結果要寫進 `experiments/log.md`；**12/20** 完成報告初稿並彩排；**12/21 12:00** 繳交。

| # | 要做的事 | 報告章節 | 負責 | 狀態 | 怎麼做 / 需要什麼 |
|---|---|---|---|---|---|
| 1 | ACT 結果：訓練 + rollout（seed 42、50 次）+ loss curve | §3 §4 | Victor | 🟡 | 評測一定要用 `eval/cup_stacking_eval.py`、seed 42、50 次，才能和 DP 比；資料集用公開的 `cup_stacking_r12`；成功率和 HF hash 寫進 `experiments/log.md` |
| 2 | GR00T 結果：同上 | §3 §4 | Kevin | 🟡 | 同上；16–24 GB GPU 要加 `--policy.tune_diffusion_model=false`（見 `docs/lerobot_training.md` §4） |
| 3 | 對 r12、r3 跑 verify，產生覆蓋率圖 | §4 Data Quality | 待認領 | ⬜ | 照 `docs/data_verification.md`；資料集從 HF 下載（r1、r12、r3 都公開）；圖在 `stores/<name>/figures/` |
| 4 | compare：資料覆蓋範圍內 vs 外的成功率 | §4 Data Quality | 待認領 | ⬜ | 需要 rollout 的 `.jsonl`（在 gpu01 的 `outputs/rollout/`，跟 Qian 拿）；指令見 `docs/rollout.md` §5.8 |
| 5 | 看失敗影片、分類失敗原因、截圖 | §4 Policy Results | 待認領 | ⬜ | dp_r123b 50 支影片在 gpu01 `outputs/rollout_video/`（16 MB，跟 Qian 拿）；先看兩次都失敗的 ep02、ep03、ep39、ep48 |
| 6 | LeRobot 資料集視覺化截圖 | §2 | 待認領 | ⬜ | 照 `docs/lerobot_dataset_visualizer.md`，公開資料集可以直接在網頁上看 |
| 7 | W&B loss curve 截圖（每個模型） | §4 Policy Results | 各模型負責人 | ⬜ | W&B project `group8_cup_stacking` |
| 8 | 最好的 checkpoint 上傳 HF（報告必附） | §7 | Qian | ⬜ | 等 fine-tune 結果決定上傳哪一個 |
| 9 | 最後的模型多跑幾個 seed（例如 42、43、44）取平均 | §4 | Qian | ⬜ | 因為單次 50 回合誤差約 ±4 |
| 10 | 報告初稿 §1 任務、§2 資料、§5 討論；投影片 | 全篇 | 待認領 | ⬜ | 大綱與檢查清單在 `report/outline.md`；數字都在 `experiments/log.md` |
| 11 | 每個人寫自己的部分 + 貢獻比例 | §6 | 全員 | ⬜ | 12/20 前 |

---

## 3. 時程

| 日期 | 項目 | 負責 | 狀態 | 備註 |
|---|---|---|---|---|
| 12/12 | Fork 課程 repo、設定 gpu01 環境 | Pipeline | ✅ | |
| 12/13 | Pilot 50 次 + 失敗分析 | Pipeline | ✅ | 細節見 `experiments/log.md` |
| 12/13–14 | 第一輪收資料 `cup_stacking_r1` + 寫 `my_specs/` + verify | Pipeline / Data verification | ✅ | 125 筆，HF @ `8e0a504`；三軸都未達標 |
| 12/14 | 第一輪訓練 + rollout（`dp_r1`） | Policy A / Evaluation | ✅ | **2/50（4%）** |
| 12/15 | 第二輪：補到評測範圍 `cup_stacking_r2`，合併訓練 `dp_r12` | Pipeline / Policy A | ✅ | 244 筆；合併 369 筆；**35/50（70%）** |
| 12/16 | 第三輪：補藍杯遠端 + 暖光 `cup_stacking_r3`，合併訓練 `dp_r123b` | Pipeline / Policy A | ✅ | 169 筆，HF @ `8a0be84`；合併 538 筆；**34/50、重跑 38/50** |
| 12/17 | 找原因：checkpoint 比較、失敗影片、fine-tune `dp_r12ft` | Policy A / Evaluation | 🟡 | 60k 17/50、80k 30/50；fine-tune 早上出結果 |
| 12/17–19 | ACT、GR00T 訓練與評測 | Victor / Kevin | 🟡 | |
| 12/19 | 所有結果寫進 `experiments/log.md` | 全員 | ⬜ | |
| 12/20 | 報告、投影片完成，全員彩排 | 全員 | ⬜ | |
| 12/21 | 繳交（12:00 前） | Team leader | ⬜ | |
| 12/22 | 現場報告 | 全員 | ⬜ | |

### 最新數字

| 項目 | 數值 |
|---|---|
| 資料集 | `cup_stacking_r1` 125 筆（HF @ `8e0a504`）、[`cup_stacking_r12`](https://huggingface.co/datasets/Qian0203/cup_stacking_r12) 369 筆（HF @ `c151349`）、[`cup_stacking_r3`](https://huggingface.co/datasets/Qian0203/cup_stacking_r3) 169 筆（HF @ `8a0be84`），都公開；`cup_stacking_r123b` = r12 + r3（538 筆，未上傳） |
| 收資料成功率 | r1 125/160（78%）；r2 244/452（54%）；r3 遠端 95/144（自適應階段）、暖光 74/129 |
| 資料覆蓋率（verify） | r1 三軸都未達標；r2 燈光 9/9、顏色描述達標、位置 blue 15/16、pink 16/16；r3 未跑 |
| 策略成功率（rollout seed 42，50 次） | `dp_r1` 2/50 → `dp_r12` **35/50** → `dp_r123b` 34/50（重跑 38/50） |

---

## 4. 進度日誌

> 做完一件事就加一列，**最新的放最上面**。一句話就好，細節放連結。

| 日期 | 誰 | 做了什麼 | 結果 / 連結 |
|---|---|---|---|
| 12/17 | Qian | dp_r123b checkpoint 比較 + 失敗影片；開始 fine-tune `dp_r12ft` | 60k 17/50、80k 30/50、last 重跑 38/50（第一次 34/50，同 seed 有 20 回合結果不同） |
| 12/16 | Qian | 第三輪：收 `cup_stacking_r3`（遠端 95 + 暖光 74），合併 538 筆訓練 `dp_r123b` | **34/50**；遠端 1/11 → 5/11，近端 26/28 → 18/28；[HF](https://huggingface.co/datasets/Qian0203/cup_stacking_r3) @ `8a0be84`；細節見 `experiments/log.md` |
| 12/16 | Qian | 上傳 `cup_stacking_r12`（公開）；規劃第三輪：補藍杯遠邊 + 暖光 | [HF](https://huggingface.co/datasets/Qian0203/cup_stacking_r12) @ `c151349`；計畫見 `experiments/log.md` |
| 12/15 | Qian | r1 + r2 合併訓練 `dp_r12` 並 rollout | **35/50（70%）**，第一輪是 2/50；失敗集中在 r2 沒收到的藍杯角落（0/4） |
| 12/14 | Qian | 合併助教的 damping / seed 修正，重跑第一輪 rollout | 舊結果 3/50 作廢；資料與模型不用重做 |
| 12/14 | Qian | 第二輪收資料 `cup_stacking_r2` | 244 筆（452 次，54%） |
| 12/13 | Qian | 第一輪 DP 訓練 + rollout | 舊版 rollout 成功的都是兩杯在資料範圍 3 cm 內 → 第二輪擴大範圍 |
| 12/13 | Qian | 寫 my_specs（以評測範圍為標準）並 verify 第一輪 | 位置 6/16、4/16 格，燈光 2/9 格，顏色描述 3/10 → 第二輪要補 |
| 12/13 | Qian | 第一輪收資料並上傳 | 125 筆，HF @ `8e0a504` |
| 12/13 | Qian | 試擴大範圍 + 改 state machine，沒比原版好，改回原始設定 | [實驗紀錄](experiments/log.md) |
| 12/12 | Qian | 建好 gpu01 環境 | smoke test 成功 |

---

## 5. 檔案在哪

| 要找什麼 | 位置 |
|---|---|
| 環境設定、每一步怎麼跑（英文） | [`SETUP.md`](SETUP.md) |
| 每輪實驗紀錄（資料集、checkpoint、成功率） | [`experiments/log.md`](experiments/log.md) |
| 跑過的指令（腳本自動寫入） | [`experiments/commands.log`](experiments/commands.log) |
| 報告大綱與待辦 | [`report/outline.md`](report/outline.md) |
| 資料品質規格 | [`../my_specs/`](../my_specs/) |
| 課程官方教學 | [`../docs/getting_started.md`](../docs/getting_started.md) |

## 6. 共同規則

- **改之前先 `git pull`，改完馬上 push**，減少衝突；衝突時保留雙方內容。
- 我們的東西只放 `group/` 和 `my_specs/`，不要改課程原本的檔案（方便之後合併課程更新）。
- **不要 commit**：`datasets/`、`outputs/`、`stores/`、`group/config.env`、任何 token 或密碼。
- 用 gpu01 跑長時間工作前先在群組說一聲，避免兩人同時佔 GPU。
- 比較模型一律用課程評測檔 `eval/cup_stacking_eval.py`、seed 42、50 次，結果和 HF hash 寫進 `experiments/log.md`。
- 報告要寫每個資料集和 checkpoint 的 Hugging Face commit hash，上傳後記得填進 `experiments/log.md`。
