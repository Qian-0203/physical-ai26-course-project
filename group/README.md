# Group 8 — Cup Stacking 專案總覽

> 交大 Physical AI 課程專案「Robot Learning from Evaluation Feedback」，清大衛星課程第 8 組（Entry Level）。
> 這份是全組共用的進度看板：**誰都可以改，改完記得在下面「進度日誌」留一筆**。

| | |
|---|---|
| 任務 | **Cup Stacking**：機械手臂把藍色杯子疊到粉紅色杯子上 |
| 成功條件 | [課程評測](../eval/cup_stacking_eval.py)要求藍杯相對粉杯的 x、y 誤差各 ≤ 2 cm，藍杯高出 8–10 cm，每回合上限 20 秒模擬時間 |
| 我們要做的 | 收示範資料 → 驗證資料品質 → 訓練策略 → 模擬器評測 → 依評測結果改資料，再跑一輪 |
| 繳交 | 報告 PDF + 投影片，**12/21（一）12:00 前**上傳 NTU COOL |
| 現場報告 | **12/22（二）09:00–12:00**，C.L. Liu Building 128 室（5 分鐘，抽 2 人上台 + 每人個別問答） |
| 網頁版進度 | https://claude.ai/artifact/MNtzNyA9i4NpzVKc8yyfw8 |

---

## 0. 目前狀況（12/20）

- **最終模型採用 ACT [R5](r5/README.md)**（TE 0.01）。團隊統一比較用 seed 42，**49/50**。seed 42–44 各 49/50，合計 **147/150（98%）**。同三組的 [R4](r4/README.md) 為 141/150，原版 `act_r123b` 200k 為 138/150，`dp_r12ft` 為 126/150。
- **最終驗證**共 439/450。新 seed 48–52 為 **243/250（97.2%）**。其中 seed 50 首跑 **50/50**，51、52 分別 49/50、48/50。另 200 回合重跑 seed 42、46，逐題成敗都和首跑一致。十個不同 seed 各取第一次共 **488/500（97.6%）**。見[英文報告與圖](report/act_r5.md)。
- **同 seed 重跑**：`dp_r123b` 100k 同一個 checkpoint 跑兩次，50 題中有 20 題成敗不同（34 → 38）。[下表](#多-seed-比較)統一列首跑，錄影重跑另計。
- **DP 兩個 84%**：`dp_r12ft` 是三個 seed 合計 **126/150**；`dp_r123b_200k`（A2）僅查到 seed 42 的 **42/50**。A2 同一組比 100k 首跑多成功 8 題。
- **其他模型**：GR00T 各 checkpoint 已測完（seed 42），最佳 `groot_r12ft` 6k 步 **40/50**，其次 `groot_r123b` 9k 步 39/50；SmolVLA float32 續訓 15k 為 **35/50**，三組合計 **116/150**。各 checkpoint 見§3.1與[實驗紀錄](experiments/log.md)。
- **待完成**：第 2 節列出報告與投影片整合、W&B 截圖、個人貢獻比例及各模型待補資料。第 3 節為延伸實驗建議。

---

## 1. 分工

> 認領方式：把「待認領」改成你的名字，然後在進度日誌寫一筆。報告要寫每個人的工作和貢獻比例（加起來 100%），現場每個人都會被個別提問，所以**每個人都要有一塊自己能講清楚的東西**。

| 角色 | 負責人 | 做什麼 | 對應報告章節 | 狀態 |
|---|---|---|---|---|
| Team leader | Qian | 統籌進度、繳交 | §6 Work Distribution | 🟡 |
| Pipeline & compute | Qian（gpu01） | 收資料、容器、Hugging Face 上傳 | §2 Data Collection | 🟡 |
| Policy A：Diffusion Policy | Qian | 三輪訓練、fine-tune、W&B loss curve | §3 Policy Training | 🟡 |
| Policy B：ACT | **Victor** | 訓練 ACT 基準模型、seed 42 評測、與 DP 比較（曲線截圖見 §2 #1） | §3 / §4 比較 | ✅ |
| ACT 多 seed 評測與資料補強 | Cody | 重跑 200k、比較 TE 係數、分析失敗位置、收集 R4 / R5、微調與驗證最終模型 | §2–5 | ✅ |
| Policy C：GR00T | **Kevin** | 訓練 GR00T，用同樣的評測跑 50 次，和 DP 比較 | §3 / §4 比較 | 🟡 |
| SmolVLA | Jerry | r123b 訓練、float32 續訓、推論設定與多 seed 評測 | §3 / §4 比較 | ✅ |
| Data verification | **Jerry** | 對 r1、r12、r3、r123b 跑 verify、產生覆蓋率圖 | §4 Data Quality | ✅ |
| Coverage comparison | Jerry | 比較覆蓋範圍內外的成功率，見 §2 #4 | §4 Data Quality | 🟡 |
| Evaluation & failure analysis | Kai | compare 報告、看失敗影片分類、截圖 | §4 Policy Results | ✅ |
| Report figures | **Jerry** | 五張報告用圖、英文圖說和繪圖程式，放在 [`report/report_figures/`](report/report_figures/README.md) | §2 / §4 | ✅ |
| Report & slides editor | 待認領 | 整合報告與投影片 | 全篇 + 投影片 | ⬜ |

---

## 2. 待完成項目

> 做完把狀態改成 ✅，並在進度日誌寫一筆。⬜ 未開始　🟡 進行中　✅ 完成　⚠️ 卡住（在備註寫原因）
> **12/19 晚上**所有結果要寫進 `experiments/log.md`；**12/20** 完成報告初稿並彩排；**12/21 12:00** 繳交。

| # | 要做的事 | 報告章節 | 負責 | 狀態 | 怎麼做 / 需要什麼 |
|---|---|---|---|---|---|
| 1 | ACT 結果：訓練 + rollout（seed 42、50 次）+ loss curve | §3 §4 | Victor | 🟡 | 評測一定要用 `eval/cup_stacking_eval.py`、seed 42、50 次，才能和 DP 比；資料集用公開的 `cup_stacking_r12`；成功率和 HF hash 寫進 `experiments/log.md`。**`act_r12` 完成**：25/50，temporal ensembling 29/50，HF [`Bing-lin/act_r12`](https://huggingface.co/Bing-lin/act_r12) @ `b557ff1`，已寫進 log.md；**`act_r123b` 200k 46/50**（100k 39/50；r123b @ `8d7522b`），HF [`Bing-lin/act_r123b`](https://huggingface.co/Bing-lin/act_r123b) @ `29f6f1f`；W&B run `5o2100tx`，截圖待補 |
| 2 | GR00T 訓練、rollout、loss curve | §3 §4 | Kevin | 🟡 | 五個模型已公開，seed 42 最佳 `groot_r12ft` **40/50**。各 checkpoint 的 rollout 已全部測完；W&B run 見[紀錄](experiments/log.md#gr00t-results-1217-policy-c)，截圖待補 |
| 3 | 對 r12、r3 跑 verify，產生覆蓋率圖 | §4 Data Quality | Jerry | ✅ | r3、r123b 三軸達標，r12 只差藍杯一格；結果在 [`data_verification/`](data_verification/README.md)。照 `docs/data_verification.md`；資料集從 HF 下載（r1、r12、r3 都公開）；圖在 `stores/<name>/figures/` |
| 4 | compare：資料覆蓋範圍內 vs 外的成功率 | §4 Data Quality | Jerry | 🟡 | DP 已比對 7 份紀錄：`dp_r12` 範圍內 35/46、範圍外 0/4，`dp_r123b`、`dp_r12ft` 全在範圍內；[ACT R4](data_verification/r5/compare_r4.txt) 範圍內 190/200；ACT R5 已完成[十組比較](data_verification/r5/compare_r5.txt)，範圍內 488/500，範圍外無樣本。GR00T 還缺公開的 rollout log；見 [`data_verification/`](data_verification/README.md)。DP 的 `.jsonl` 見：[dp_r12](https://huggingface.co/Qian0203/dp_r12/tree/main/rollouts)、[dp_r123b](https://huggingface.co/Qian0203/dp_r123b/tree/main/rollouts)、[dp_r12ft](https://huggingface.co/Qian0203/dp_r12ft/tree/main/rollouts)；指令見 `docs/rollout.md` §5.8 |
| 5 | 看失敗影片、分類失敗原因、截圖 | §4 Policy Results | Kai | ✅ | 影片（seed 42，前鏡頭 + 腕部鏡頭，檔名 `epNN_succeeded/failed.mp4`）在 HF，可直接在網頁播放：[dp_r123b](https://huggingface.co/Qian0203/dp_r123b/tree/main/rollout_videos/seed42)（38/50，先看兩次都失敗的 ep02、ep03、ep39、ep48）、[dp_r12ft](https://huggingface.co/Qian0203/dp_r12ft/tree/main/rollout_videos/seed42)（43/50，先看兩次都失敗的 ep20、ep26）、[dp_r12](https://huggingface.co/Qian0203/dp_r12/tree/main/rollout_videos/seed42)（34/50，兩次都失敗的有 12 個，例如 ep39、ep48）；同一次的 log 是 `rollouts/seed42_run2_video.jsonl`。`hover` 5 支全在 `dp_r123b` 近端，`dp_r12ft` 為 0。見 [Kai 的分析](analysis/README.md) §6 |
| 6 | LeRobot 資料集視覺化截圖 | §2 | Cody | ✅ | R5 episode 0 的[起點](report/act_r5_demo_start.jpg)、[最後一幀](report/act_r5_demo_end.jpg)、[動作與關節狀態](report/act_r5_demo_signals.jpg) |
| 7 | W&B loss curve 截圖（每個模型） | §4 Policy Results | 各模型負責人 | 🟡 | W&B project `group8_cup_stacking`。R5 已附[日誌曲線](report/act_r5.pdf)，訓練時未啟用 W&B，R4、R5 的離線紀錄保存在本機，未同步 |
| 8 | 最好的 checkpoint 上傳 HF（報告必附） | §7 | Qian | ✅ | DP：[`Qian0203/dp_r12ft`](https://huggingface.co/Qian0203/dp_r12ft) @ `fa33502`（45/50）。ACT：[`Bing-lin/act_r123b`](https://huggingface.co/Bing-lin/act_r123b) @ `29f6f1f`（200k，46/50），[`PiXelManKao/act_r123b_r4`](https://huggingface.co/PiXelManKao/act_r123b_r4) @ `690a2c0`（再微調 5k，47/50，兩者都用 TE 0.01）。**最終 [ACT R5](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634) @ `3bfe8df`（49/50）** |
| 9 | 最終模型與基準的多 seed 比較 | §4 | Qian（DP）、Cody（ACT） | ✅ | [三組首跑](#多-seed-比較)已齊：`dp_r12ft` 84%、ACT 200k 92%、R4 94%、**R5 98%**。R5 新 seed 48–52 另計 243/250（97.2%） |
| 9a | DP 200k（A2）補測 | §4 | Qian（DP） | 🟡 | `dp_r123b_200k` 只有 [seed 42](https://huggingface.co/Qian0203/dp_r123b_200k/blob/b639545378eb75fdcb9f6490577d46e20b3be0ea/rollouts/seed42.jsonl) 的公開紀錄。seed 43、44 待確認或補登，暫不列三組平均 |
| 10 | 報告初稿 §1 任務、§2 資料、§5 討論；投影片 | 全篇 | 待認領 | 🟡 | 已有 [R5 §§2–5、7](report/act_r5.md)、[資料品質草稿](data_verification/data_quality_EN.md)及[圖表](report/report_figures/README.md)。全篇整合、投影片待認領，見[大綱](report/outline.md) |
| 11 | 每個人寫自己的部分 + 貢獻比例 | §6 | 全員 | ⬜ | 12/20 前，依第 1 節分工彙整，比例合計 100%，待全組確認 |

---

## 3. 訓練實驗建議

> 每個實驗**只改一個東西**，才知道差異是哪裡來的。想做哪個，就在「負責」寫你的名字，並在進度日誌留一筆。

### 3.1 需要的材料（都已公開在 Hugging Face）

| 材料 | 位置 | 用途 |
|---|---|---|
| 資料集 r12（369 筆） | [`Qian0203/cup_stacking_r12`](https://huggingface.co/datasets/Qian0203/cup_stacking_r12) @ `c151349` | 主要訓練資料，和 `dp_r12` 直接比較 |
| 資料集 r123b（538 筆 = r12 + r3） | [`Qian0203/cup_stacking_r123b`](https://huggingface.co/datasets/Qian0203/cup_stacking_r123b) @ `8d7522b` | 多了藍杯遠端和暖光的資料 |
| 資料集 r3（169 筆） | [`Qian0203/cup_stacking_r3`](https://huggingface.co/datasets/Qian0203/cup_stacking_r3) @ `8a0be84` | 只有遠端 + 暖光，自己合併時用 |
| 資料集 R4（9 筆） | [`PiXelManKao/cup_stacking_r4`](https://huggingface.co/datasets/PiXelManKao/cup_stacking_r4) @ `98d9251` | 近端長距離補充，與 r123b 合併共 547 筆。見 [分析與重現方式](r4/README.md) |
| 資料集 R5（20 筆） | [`PiXelManKao/cup_stacking_r5`](https://huggingface.co/datasets/PiXelManKao/cup_stacking_r5/tree/8eb4153f51fe3f738b7a759b5b99567d3625fa4a) @ `8eb4153` | 近端長距離分四區補強，r123b + R4 + R5 共 567 筆 |
| ACT 基準 | [act_r12](https://huggingface.co/Bing-lin/act_r12) @ `b557ff1`、[act_r123b_100k](https://huggingface.co/Bing-lin/act_r123b_100k) @ `7f08195`、[act_r123b](https://huggingface.co/Bing-lin/act_r123b) @ `29f6f1f` | 開 TE 後 seed 42 分別 29/50、39/50、46/50。act_r123b_100k 是同一次 200k 訓練在 100k 的 checkpoint；200k 供 R4 微調 |
| ACT R4 與續訓對照 | [R4](https://huggingface.co/PiXelManKao/act_r123b_r4) @ `690a2c0`、[對照](https://huggingface.co/PiXelManKao/act_r123b_control) @ `ebebd25` | 兩組皆從 `act_r123b` 200k 微調 5k。重現評測用 `config_te.json` |
| **最終 ACT R5** | [`PiXelManKao/act_r123b_r5`](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634) @ `3bfe8df` | R4 再微調 5k。預設 `config.json` 已開 TE 0.01，含訓練參數與[評測紀錄](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634/validation) |
| 模型 `dp_r12`（基準，35/50） | [`Qian0203/dp_r12`](https://huggingface.co/Qian0203/dp_r12) @ `4c47d4d` | 比較基準；實驗 A1 直接拿來跑 |
| 模型 `dp_r123b`（34–38/50） | [`Qian0203/dp_r123b`](https://huggingface.co/Qian0203/dp_r123b) @ `5c37e04` | 第三輪模型 |
| 模型 `dp_r123b_200k`（42/50） | [`Qian0203/dp_r123b_200k`](https://huggingface.co/Qian0203/dp_r123b_200k) @ `848d3d7` | r123b 從頭訓練 200k 步（實驗 A2 的結果） |
| 模型 `dp_r12ft`（45/50，DP 最好） | [`Qian0203/dp_r12ft`](https://huggingface.co/Qian0203/dp_r12ft) @ `fa33502` | `dp_r12` 用 r123b fine-tune 30k 步；想從好的 DP 繼續改可以從這個開始 |
| 模型 `groot_r12`（GR00T N1.5，3k 步 8/50，6k 步 0/50，9k 步 16/50，12k 步 14/50） | [`kkyucheng/groot_r12`](https://huggingface.co/kkyucheng/groot_r12) @ `0769cdf` | r12、12k 步、batch 32；rollout 用 `--policy_type lerobot-groot` |
| 模型 `groot_r123b`（GR00T N1.5，3k 步 15/50，6k 步 17/50，9k 步 39/50，12k 步 20/50） | [`kkyucheng/groot_r123b`](https://huggingface.co/kkyucheng/groot_r123b) @ `36c6a2c` | r123b、12k 步、batch 32，其他設定同 `groot_r12` |
| 模型 `groot_r12_frozen`（GR00T N1.5，32/50） | [`kkyucheng/groot_r12_frozen`](https://huggingface.co/kkyucheng/groot_r12_frozen) @ `768d4ac` | 同 `groot_r12`，但凍結動作頭（`--policy.tune_diffusion_model=false`） |
| 模型 `groot_r12ft`（GR00T N1.5，2k 步 29/50，4k 步 35/50，6k 步 40/50） | [`kkyucheng/groot_r12ft`](https://huggingface.co/kkyucheng/groot_r12ft) @ `71b0d6a` | 從 `groot_r12` 用 r123b 再練 6k 步，lr 1e-5 |
| 模型 `groot_r123b_frozen`（GR00T N1.5，3k 步 15/50，6k 步 5/50，9k 步 32/50，12k 步 31/50；9k 步 + temporal ensembling 35/50，9k 步 + action horizon 8 30/50） | [`kkyucheng/groot_r123b_frozen`](https://huggingface.co/kkyucheng/groot_r123b_frozen) @ `a321b98` | 同 `groot_r123b`，但凍結動作頭 |

下載：

```bash
hf download Qian0203/cup_stacking_r12 --repo-type dataset --local-dir datasets/Qian0203/cup_stacking_r12
hf download Qian0203/dp_r12 --repo-type model --local-dir checkpoints/dp_r12
# 只下載 rollout log 和失敗影片（模型 repo 裡的 rollouts/、rollout_videos/）
hf download Qian0203/dp_r12ft --include "rollouts/*" "rollout_videos/*" --local-dir rollouts/dp_r12ft
```

### 3.2 怎麼開始

**訓練**（在 general 環境；以 r12 為例，`<job>` 用能看出改了什麼的名字，例如 `dp_r12_aug`）：

```bash
lerobot-train \
  --dataset.repo_id=Qian0203/cup_stacking_r12 --dataset.root=datasets/Qian0203/cup_stacking_r12 \
  --policy.type=diffusion --policy.device=cuda \
  --policy.repo_id=<你的HF帳號>/<job> --policy.push_to_hub=false \
  --batch_size=8 --steps=100000 \
  --output_dir=outputs/train/<job> --job_name=<job> \
  --wandb.enable=true --wandb.project=group8_cup_stacking \
  <下面表格裡要改的 flag>
```

**評測**（在 simulator 環境；一定要用這組設定，才能和其他模型比）：

```bash
python scripts/rollout.py --task=eval/cup_stacking_eval.py \
  --policy_type=lerobot-diffusion \
  --policy_checkpoint_path=outputs/train/<job>/checkpoints/last/pretrained_model \
  --device=cuda --enable_cameras --headless --seed=42 --eval_rounds=50 --num_envs 4
```

在 gpu01 上可以直接用 `group/pipeline/03_train.sh <job> <flags>` 和 `group/pipeline/04_rollout.sh <job> last`。gpu01 晚上幾乎都在跑，要用請先找 Qian 排時段。

### 3.3 A. 從目前的 DP 改

目前 `dp_r12` 的設定：ResNet18 **從頭訓練**（沒有預訓練權重）、**原尺寸影像** 480×640（沒有 crop / resize）、**沒有影像增強**、`horizon=16`、`n_action_steps=8`、100k steps。

| # | 改什麼 | 為什麼 | 怎麼改 | 成本 | 負責 |
|---|---|---|---|---|---|
| A1 | **只在評測時改 `n_action_steps`**（4 / 8 / 15） | 不用重訓；每次推論後執行幾步，越少反應越快 | 評測加 `--policy_action_horizon=4`，`dp_r12` [上限](../scripts/rollout.py#L375)為 `horizon - n_obs_steps + 1 = 16 - 2 + 1 = 15` | 每個值一次 rollout（約 50 分鐘） | |
| A2 | **訓練更久**（r123b，200k steps） | dp_r123b 60k 17/50 → 80k 30/50 → 100k 34–38/50，還在上升 | 資料集換 r123b，`--steps=200000` | 約 17 小時 | Qian ✅ **42/50**（`dp_r123b_200k`） |
| A3 | **影像增強**（亮度、對比、色調…） | 暖光是已知弱點，增強讓模型不受顏色變化影響 | `--dataset.image_transforms.enable=true` | 一次 100k 訓練 | |
| A4 | **ImageNet 預訓練的 backbone** | 現在的視覺部分只靠 369 筆示範從頭學 | `--policy.pretrained_backbone_weights=ResNet18_Weights.IMAGENET1K_V1 --policy.use_group_norm=false`（預訓練權重要配 BatchNorm） | 一次 100k 訓練 | |
| A5 | **縮小影像**（240×320） | 訓練更快，截止前能多跑幾個實驗；準確率可能略降 | `--policy.resize_shape="[240,320]"` | 比較快 | |
| A6 | **拿掉自適應階段的示範**（r12 + 暖光資料） | 測試「兩種動作風格混在一起」害近端變差的猜測 | 要重新合併資料集，找 Qian | 一次 100k 訓練 | |

**建議起點**：A1 不用訓練、最便宜；A3、A4 最有機會提高分數，適合想負責一整個實驗的人。

### 3.4 B. 換模型

| 模型 | 建議 | 說明 | 負責 |
|---|---|---|---|
| ACT | 已採用 R5 | `--policy.type=act`，評測用 `--policy_type=lerobot-act`。基準與 TE 比較見[實驗登記表](experiments/act_tuning.md)，最終權重與指令見 [R5](r5/README.md) | Victor / Cody |
| GR00T | 已訓練，各 checkpoint 已測（seed 42） | 低於 24 GB 要加 `--policy.tune_diffusion_model=false`；評測用 `--policy_type=lerobot-groot` | Kevin |
| SmolVLA | 已完成 | 從預訓練的 `lerobot/smolvla_base` 開始，L40S 上 30k 步約 5.7 小時；評測用 `--policy_type=lerobot-smolvla`。`smolvla_r123b`（r123b，30k 步）seed 42 **32/50**，seed 42/43/44 平均 35/50（70%）。改用 float32 權重接著訓練的 `smolvla_r123b_f32` 第 15k 步 **35/50**，三個 seed 平均 77%，差距還在誤差內；30k 步沒有進步（平均 65%）。低於 ACT 和 DP。模型尚未上傳。細節見 [`experiments/log.md`](experiments/log.md) 的「SmolVLA results」 | Jerry |
| pi0 / pi05 | 不建議 | 要另外的環境和 gated model | |
| xvla | 不建議 | 相機名稱和動作格式跟我們的評測介面不同，要額外轉換 | |
| vqbet / tdmpc | 不行 | rollout 不支援（課程 PDF §5.7） | |

各模型的完整指令見 [`../docs/lerobot_training.md`](../docs/lerobot_training.md) §4。

### 3.5 做完要留下什麼

1. 成功率（seed 42、50 次），有希望的模型再用 seed 43、44 各跑一次。每組分開記錄，區分首跑和重跑。
2. W&B loss curve（project `group8_cup_stacking`）。
3. checkpoint 上傳 HF，把 commit hash 和成功率寫進 [`experiments/log.md`](experiments/log.md)。
4. 原訂 **12/19 晚上前**完成。後續補充請註明實際日期並更新第 5 節。

---

## 4. 時程

| 日期 | 項目 | 負責 | 狀態 | 備註 |
|---|---|---|---|---|
| 12/12 | Fork 課程 repo、設定 gpu01 環境 | Pipeline | ✅ | |
| 12/13 | Pilot 50 次 + 失敗分析 | Pipeline | ✅ | 細節見 `experiments/log.md` |
| 12/13–14 | 第一輪收資料 `cup_stacking_r1` + 寫 `my_specs/` + verify | Pipeline / Data verification | ✅ | 125 筆，HF @ `8e0a504`；三軸都未達標 |
| 12/14 | 第一輪訓練 + rollout（`dp_r1`） | Policy A / Evaluation | ✅ | **2/50（4%）** |
| 12/15 | 第二輪：補到評測範圍 `cup_stacking_r2`，合併訓練 `dp_r12` | Pipeline / Policy A | ✅ | 244 筆；合併 369 筆；**35/50（70%）** |
| 12/16 | 第三輪：補藍杯遠端 + 暖光 `cup_stacking_r3`，合併訓練 `dp_r123b` | Pipeline / Policy A | ✅ | 169 筆，HF @ `8a0be84`；合併 538 筆；**34/50、重跑 38/50** |
| 12/17 | 找原因：checkpoint 比較、失敗影片、fine-tune `dp_r12ft` | Policy A / Evaluation | ✅ | 60k 17/50、80k 30/50；`dp_r12ft` **45/50** |
| 12/17–18 | DP 訓練 200k 步（`dp_r123b_200k`）+ `dp_r12` 失敗影片 | Policy A | ✅ | **42/50**（100k 是 34/50）；影片 34/50 |
| 12/17–19 | ACT 基準與 GR00T 評測 | Victor / Kevin | 🟡 | ACT 200k **46/50**，GR00T 最佳 **40/50**。GR00T 各 checkpoint 已測完，W&B 截圖待補，見 §2 #2 |
| 12/18–19 | SmolVLA 訓練、續訓與評測 | Jerry | ✅ | 三組首跑從 105/150 到 116/150（float32 續訓 15k），見[實驗紀錄](experiments/log.md#smolvla-results-1218-jerry) |
| 12/19–20 | ACT 多 seed、R4 / R5 資料補強與最終驗證 | Cody | ✅ | [R5](report/act_r5.md) 三組 147/150，另完成 450 回合驗證、資料覆蓋檢查及錄影 |
| 12/19 | 各模型結果寫進 [實驗紀錄](experiments/log.md) | 全員 | 🟡 | 已有 DP、ACT、GR00T、SmolVLA，12/20 補 R4、R5。待補項目見 §2 |
| 12/20 | 報告、投影片完成，全員彩排 | 全員 | 🟡 | 已有部分章節與圖表，整合、投影片與彩排待確認 |
| 12/21 | 繳交（12:00 前） | Team leader | ⬜ | |
| 12/22 | 現場報告 | 全員 | ⬜ | |

### 最新數字

| 項目 | 數值 |
|---|---|
| 資料集 | `cup_stacking_r1` 125 筆（HF @ `8e0a504`）、[`cup_stacking_r12`](https://huggingface.co/datasets/Qian0203/cup_stacking_r12) 369 筆（HF @ `c151349`）、[`cup_stacking_r3`](https://huggingface.co/datasets/Qian0203/cup_stacking_r3) 169 筆（HF @ `8a0be84`）、[`cup_stacking_r123b`](https://huggingface.co/datasets/Qian0203/cup_stacking_r123b) = r12 + r3 538 筆（HF @ `8d7522b`）；另公開 [R4](https://huggingface.co/datasets/PiXelManKao/cup_stacking_r4) 9 筆和 [R5](https://huggingface.co/datasets/PiXelManKao/cup_stacking_r5) 20 筆，依序合併為 547、567 筆 |
| 收資料成功率 | r1 125/160（78%）；r2 244/452（54%）；r3 遠端 95/144（自適應階段）、暖光 74/129，R4 9/20、R5 20/32（合併後 567 筆） |
| 資料覆蓋率（verify） | r1 三軸都未達標；r2 燈光 9/9、顏色描述達標、位置 blue 15/16、pink 16/16；r12（合併）位置 blue 15/16，其餘達標；r3、r123b、[R4、R5](data_verification/README.md) 三軸都達標 |
| 策略成功率（rollout seed 42，50 次） | `dp_r1` 2/50 → `dp_r12` **35/50** → `dp_r123b` 34/50（重跑 38/50）→ `dp_r12ft`（fine-tune）**45/50**；`dp_r123b_200k` 42/50；ACT `act_r12`（同一份 r12）25/50，temporal ensembling 29/50；ACT `act_r123b`（同一份 r123b）100k + temporal ensembling 39/50，200k **46/50** → R4 47/50 → **R5 49/50** |

### 多 seed 比較

同一列使用相同 checkpoint 與推論設定，每格為 50 題中的成功數。只計首跑，重跑與錄影不併入。模型名稱連到逐回合紀錄或[實驗日誌](experiments/log.md)。

| 模型 | seed 42 | seed 43 | seed 44 | 合計 | 平均成功率 |
|---|---:|---:|---:|---:|---:|
| [`dp_r12ft`](https://huggingface.co/Qian0203/dp_r12ft/tree/165261613b3317745793792046cf8a83af58dc83/rollouts) | 45 | 39 | 42 | 126/150 | 84% |
| [`dp_r123b_200k`（A2）](https://huggingface.co/Qian0203/dp_r123b_200k/tree/b639545378eb75fdcb9f6490577d46e20b3be0ea/rollouts) | 42 | 待確認 | 待確認 | — | — |
| [`act_r123b` 200k](https://huggingface.co/PiXelManKao/act_r123b_r4/tree/690a2c089f627747fed71a8ebceef8734006b2ee/baseline) | 46 | 47 | 45 | 138/150 | 92% |
| [ACT R4](https://huggingface.co/PiXelManKao/act_r123b_r4/tree/690a2c089f627747fed71a8ebceef8734006b2ee/rollouts) | 47 | 47 | 47 | 141/150 | 94% |
| [**ACT R5**](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634/rollouts) | **49** | **49** | **49** | **147/150** | **98%** |
| [SmolVLA 30k](experiments/log.md#smolvla-results-1218-jerry) | 32 | 36 | 37 | 105/150 | 70% |
| [SmolVLA float32 續訓 15k](experiments/log.md#smolvla-results-1218-jerry) | 35 | 37 | 44 | 116/150 | 77.3% |

R5 的 seed 42 [錄影重跑](report/act_r5_rollout.png)為 50/50，第 44 題由失敗轉成功。seed 50 的 50/50 則是[新場景首跑](report/act_r5.md#frozen-policy-validation)。

---

## 5. 進度日誌

> 做完一件事就加一列，**最新的放最上面**。一句話就好，細節放連結。

| 日期 | 誰 | 做了什麼 | 結果 / 連結 |
|---|---|---|---|
| 12/20 | Kevin | GR00T 所有 checkpoint 的 rollout 跑完（seed 42、50 次，vmrl-robot），並在 `groot_r123b_frozen` 9k 步測 temporal ensembling 和 action horizon 8 | `groot_r12` 3k/6k/9k/12k：8、0、16、14；`groot_r123b` 3k/6k/9k/12k：15、17、39、20；`groot_r12ft` 2k/4k/6k：29、35、**40**；`groot_r123b_frozen` 3k/6k/9k/12k：15、5、32、31，9k 步 + temporal ensembling 35、+ action horizon 8 30；見[紀錄](experiments/log.md#gr00t-results-1217-policy-c) |
| 12/20 | Cody | 核對 [seed 42–44](#多-seed-比較) 與分工進度 | `dp_r12ft` 三組 126/150；`dp_r123b_200k` 目前只查到 seed 42 的 42/50，另列 §2 #9a |
| 12/20 | Cody | 補上 R5 三軸驗證、十組首跑、LeRobot 截圖與 [50 支評測影片](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634/rollout_videos/seed42) | 最高 seed 50 首跑 50/50。seed 42 補錄 50/50，只有第 44 題轉成功，首跑仍列 49/50。[報告](report/act_r5.md) |
| 12/20 | Cody | R5 補 20 筆，與等步數續訓對照，再凍結權重驗證 450 回合 | **採用 R5**，新 seed 243/250，重跑 196/200，模型、資料和評測已公開。見[紀錄](experiments/log.md#act-r5-final-model-1220-cody)與[報告](report/act_r5.md) |
| 12/20 | Cody | ACT R4 小規模測試，收集近端長距離示範 9/20 筆，和只續訓 r123b 各跑 5k 步 | seed 42–44 各 **47/50，合計 141/150（94%）**，原模型 138、只續訓 136。新 seed 45 兩組微調都 49/50，先保留候選。見 [實驗紀錄](experiments/log.md#act-r4-pilot-1220-cody) |
| 12/19 | Cody | 在 L40S 重跑 Victor 的 `act_r123b` 200k，補 seed 43、44，測 3 個 TE 係數 | **46、47、45/50（平均 92%）**；seed 42 三種係數都失敗在同 4 回合，沿用 0.01。見 [實驗紀錄](experiments/log.md#act-200k-multi-seed-evaluation-and-te-sweep-1219-cody) |
| 12/19 | Kevin | GR00T 五個模型都訓練完並上傳；rollout（seed 42、50 次，vmrl-robot） | `groot_r12` 14/50、`groot_r12_frozen` 32/50、`groot_r12ft` **40/50**、`groot_r123b` 12k 步 20/50、9k 步 39/50、`groot_r123b_frozen` 9k 步 32/50；其他 checkpoint 見 12/20；細節見 `experiments/log.md` |
| 12/17 | Kai | 開環測試、compare、失敗影片分類 | 結論 H2（訓練不足），dp_r123b 近端失敗多是夾起後停在空中不放下；見 [`analysis/README.md`](analysis/README.md)  |
| 12/17 | Kevin | GR00T N1.5 `groot_r123b`（r123b，12k 步，batch 32，DGX Spark）訓練完並上傳；`groot_r12_frozen`（凍結動作頭）開始訓練 | loss 0.48 → 0.005；HF [`kkyucheng/groot_r123b`](https://huggingface.co/kkyucheng/groot_r123b) @ `36c6a2c`；rollout 見 12/20；細節見 `experiments/log.md` |
| 12/17 | Jerry | Data verification：重跑 r1、r12、r3、r123b 的 verify，跑 7 份 DP rollout 的 compare，寫報告 §4 英文草稿；更正 `my_specs/README.md` 的 ±5 cm 說明和 `log.md` 的 verify 狀態 | `dp_r12` 範圍內 35/46、範圍外 0/4；[`data_verification/`](data_verification/README.md) |
| 12/17 | Jerry | 製作五張報告用圖（成功率、資料覆蓋率、藍杯位置與成敗、示範過程、rollout 成功／失敗對照）和英文圖說 | [`report/report_figures/`](report/report_figures/README.md)；PDF 和 PNG 都有，附繪圖程式和資料 |
| 12/17 | Kevin | GR00T N1.5 `groot_r12`（r12，12k 步，batch 32，DGX Spark）訓練完並上傳 | loss 0.47 → 0.004；HF [`kkyucheng/groot_r12`](https://huggingface.co/kkyucheng/groot_r12) @ `0769cdf`；rollout 見 12/20；`groot_r123b`、`groot_r12_frozen`（凍結動作頭）排程中；細節見 `experiments/log.md` |
| 12/17 | Victor | 評測 `act_r123b` 200k（temporal ensembling） | **46/50（92%）**，目前最高；比 100k 多 7 個成功、沒有變失敗的，近處 19/28 → 26/28；剩下 4 個失敗中有 2 個藍杯在 x 8.80（訓練資料外）；HF [`Bing-lin/act_r123b`](https://huggingface.co/Bing-lin/act_r123b) @ `29f6f1f`；細節見 `experiments/log.md` |
| 12/17 | Victor | 用 r123b 訓練 `act_r123b`（200k 步，RTX 5080），先評測 100k | 100k + temporal ensembling **39/50（78%）**；遠端 11/11（act_r12 是 2/11）、角落 4/4；細節見 `experiments/log.md` |
| 12/16 | Victor | ACT `act_r12`（r12，100k）+ 三種推論設定的 rollout；開 ACT 實驗登記表 | 預設 25/50，temporal ensembling **29/50**（DP 35/50）；失敗多在示範少的位置（藍杯左邊緣、遠端）。HF [`Bing-lin/act_r12`](https://huggingface.co/Bing-lin/act_r12) @ `b557ff1`；細節見 `experiments/log.md`；ACT 實驗先到 `experiments/act_tuning.md` 登記 |
| 12/18 | Qian | `dp_r123b_200k`（r123b 從頭 200k 步）+ rollout；錄 `dp_r12` 影片 | **42/50**：遠端 8/11、中間 11/11、近端 23/28（100k：5/11、11/11、18/28）。HF [`Qian0203/dp_r123b_200k`](https://huggingface.co/Qian0203/dp_r123b_200k) @ `848d3d7`；dp_r12 影片 34/50，放在 [`dp_r12` repo](https://huggingface.co/Qian0203/dp_r12/tree/main/rollout_videos/seed42) |
| 12/17 | Qian | 上傳 rollout log（`rollouts/`）和影片（`rollout_videos/`）到 dp_r12、dp_r123b、dp_r12ft 的 HF repo；錄 `dp_r12ft` 影片 | 影片那次 43/50（第一次 45/50）；兩次都失敗：ep20、ep26 |
| 12/17 | Qian | `dp_r12ft` 用 seed 43、44 再測；開始 `dp_r123b_200k`（200k，12/18 早上出結果） | 39/50、42/50；三個 seed 平均 **42/50（84%）** |
| 12/17 | Qian | `dp_r12ft`：`dp_r12` 用 r123b fine-tune 30k 步（lr 1e-5）並 rollout | **45/50（90%）**：遠端 1/11 → 9/11、中間 8/11 → 11/11、近端 26/28 → 25/28；和 dp_r12 比 11 個失敗變成功、1 個反過來。HF [`Qian0203/dp_r12ft`](https://huggingface.co/Qian0203/dp_r12ft) @ `fa33502` |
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

## 6. 檔案在哪

| 要找什麼 | 位置 |
|---|---|
| 環境設定、每一步怎麼跑（英文） | [`SETUP.md`](SETUP.md) |
| 每輪實驗紀錄（資料集、checkpoint、成功率） | [`experiments/log.md`](experiments/log.md) |
| 最終模型、重現與報告圖 | [ACT R5](r5/README.md) · [英文報告](report/act_r5.md) |
| R5 評測逐題紀錄 | [十組首跑](https://huggingface.co/PiXelManKao/act_r123b_r5/blob/3bfe8df46724ec21f748ff078a73d4add1660634/rollouts/first_runs.csv) · [錄影版](https://huggingface.co/PiXelManKao/act_r123b_r5/blob/3bfe8df46724ec21f748ff078a73d4add1660634/rollouts/seed42_video.jsonl) · [截圖](report/act_r5_rollout.png) |
| 跑過的指令（腳本自動寫入） | [`experiments/commands.log`](experiments/commands.log) |
| 報告大綱與待辦 | [`report/outline.md`](report/outline.md) |
| Data verification：verify、compare 結果與報告 §4 英文草稿（Jerry） | [`data_verification/`](data_verification/README.md) |
| 報告用圖與英文圖說（Jerry） | [`report/report_figures/`](report/report_figures/README.md) |
| 失敗影片分類與分析（Kai） | [`analysis/`](analysis/README.md) |
| 資料品質規格 | [`../my_specs/`](../my_specs/) |
| 課程官方教學 | [`../docs/getting_started.md`](../docs/getting_started.md) |

## 7. 共同規則

- **改之前先 `git pull`，改完馬上 push**，減少衝突；衝突時保留雙方內容。
- 我們的東西只放 `group/` 和 `my_specs/`，不要改課程原本的檔案（方便之後合併課程更新）。
- **不要 commit**：`datasets/`、`outputs/`、`stores/`、`group/config.env`、任何 token 或密碼。
- 用 gpu01 跑長時間工作前先在群組說一聲，避免兩人同時佔 GPU。
- 比較模型一律用課程評測檔 `eval/cup_stacking_eval.py`、seed 42、50 次，結果和 HF hash 寫進 `experiments/log.md`。
- 報告要寫每個資料集和 checkpoint 的 Hugging Face commit hash，上傳後記得填進 `experiments/log.md`。
