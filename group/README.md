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

## 1. 現在進度

> 更新方式：改狀態欄的符號就好。⬜ 未開始　🟡 進行中　✅ 完成　⚠️ 卡住（在「備註」寫原因）

| 日期 | 項目 | 負責 | 狀態 | 備註 |
|---|---|---|---|---|
| 12/12 | Fork 課程 repo、設定 gpu01 環境 | Pipeline | ✅ | |
| 12/13 | Pilot 50 次 + 失敗分析 | Pipeline | ✅ | 細節見 `experiments/log.md` |
| 12/13 | 第一輪收資料 `cup_stacking_r1` | Pipeline | ✅ | 125 筆，已上傳 HF @ `8e0a504` |
| 12/14 | 寫 `my_specs/` + 跑 verify | Data verification | ✅ | 三軸都未達標，缺口見 `my_specs/README.md` |
| 12/16 | 第一輪訓練（Diffusion Policy / ACT） | Policy A / B | ✅ | DP 100k steps 完成（`dp_r1`）；ACT 沒有人做 |
| 12/17 | 第一輪 rollout 50 次 + compare | Evaluation | ✅ | **2/50（4%）**；連資料有涵蓋的位置也失敗 |
| 12/18 | 第二輪補資料 + 重新訓練 | Pipeline / Policy | ✅ | `cup_stacking_r2` 244 筆；r1 + r2 合併成 369 筆訓練 `dp_r12` |
| 12/19 | 第二輪 rollout + 前後比較 | Evaluation | 🟡 | `dp_r12` **35/50（70%）**；compare 還沒跑；`cup_stacking_r12` 已上傳 HF @ `c151349`，模型還沒 |
| 12/20 | 報告、投影片完成，全員彩排 | 全員 | ⬜ | |
| 12/21 | 繳交（12:00 前） | Team leader | ⬜ | |
| 12/22 | 現場報告 | 全員 | ⬜ | |

### 最新數字

| 項目 | 數值 |
|---|---|
| 資料集 | `cup_stacking_r1`（125 筆，HF @ `8e0a504`）+ `cup_stacking_r2`（244 筆）→ 合併 [`cup_stacking_r12`](https://huggingface.co/datasets/Qian0203/cup_stacking_r12)（369 筆，HF @ `c151349`，公開） |
| 收資料成功率 | r1 125/160（78%）；r2 244/452（54%，範圍較大） |
| 資料覆蓋率（verify） | r1 三軸都未達標；r2 燈光 9/9、顏色描述達標、位置 blue 15/16、pink 16/16 |
| 策略成功率（rollout seed 42，50 次） | 第一輪 `dp_r1` 2/50（4%）→ 第二輪 `dp_r12` **35/50（70%）** |

---

## 2. 分工

> 認領方式：把「待認領」改成你的名字，然後在進度日誌寫一筆。

| 角色 | 負責人 | 做什麼 | 對應報告章節 |
|---|---|---|---|
| Team leader | Qian | 統籌進度、繳交 | — |
| Pipeline & compute | 待認領（gpu01 目前由 Qian 管理） | 收資料、容器、Hugging Face 上傳 | §2 Data Collection |
| Data verification | 待認領 | 寫 `my_specs/`、跑 verify、覆蓋率圖 | §4 Data Quality |
| Policy A：Diffusion Policy | Qian | 訓練、調參、W&B loss curve | §3 Policy Training |
| Policy B：ACT | 待認領 | 平行訓練做比較；算力不夠就改幫 Policy A 調參 | §3 / §4 比較 |
| Evaluation & failure analysis | 待認領 | rollout、成功率、截圖、失敗分類 | §4 Policy Results |
| Report & slides editor | 待認領 | 整合報告與投影片 | 全篇 + 投影片 |

---

## 3. 進度日誌

> 做完一件事就加一列，**最新的放最上面**。一句話就好，細節放連結。

| 日期 | 誰 | 做了什麼 | 結果 / 連結 |
|---|---|---|---|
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

## 4. 檔案在哪

| 要找什麼 | 位置 |
|---|---|
| 環境設定、每一步怎麼跑（英文） | [`SETUP.md`](SETUP.md) |
| 每輪實驗紀錄（資料集、checkpoint、成功率） | [`experiments/log.md`](experiments/log.md) |
| 跑過的指令（腳本自動寫入） | [`experiments/commands.log`](experiments/commands.log) |
| 報告大綱與待辦 | [`report/outline.md`](report/outline.md) |
| 資料品質規格 | [`../my_specs/`](../my_specs/) |
| 課程官方教學 | [`../docs/getting_started.md`](../docs/getting_started.md) |

## 5. 共同規則

- **改之前先 `git pull`，改完馬上 push**，減少衝突；衝突時保留雙方內容。
- 我們的東西只放 `group/` 和 `my_specs/`，不要改課程原本的檔案（方便之後合併課程更新）。
- **不要 commit**：`datasets/`、`outputs/`、`stores/`、`group/config.env`、任何 token 或密碼。
- 用 gpu01 跑長時間工作前先在群組說一聲，避免兩人同時佔 GPU。
- 報告要寫每個資料集和 checkpoint 的 Hugging Face commit hash，上傳後記得填進 `experiments/log.md`。
