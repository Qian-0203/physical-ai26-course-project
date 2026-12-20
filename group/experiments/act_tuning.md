# ACT 實驗登記表（Policy B）

想做 ACT 實驗的人，**開始前先在下面的表上寫名字**，避免兩個人跑同一個設定。
跑完把結果填回同一列，並在 `log.md` 和 `group/README.md` 的進度日誌各留一筆。

## 規則

1. **一次只改一個參數**，其他都跟基準 `act_r12` 一樣，否則看不出是哪個參數造成的差異。
2. **資料都用 r12**（`Qian0203/cup_stacking_r12` @ `c151349`，公開），下載就能用，不用合併。
3. **評測都一樣**：開 temporal ensembling，seed 42，50 回合，`--num_envs 4`，跟基準的 **29/50** 比。
4. **差 4–5 回合以內可能只是誤差**：Qian 發現同一個 checkpoint、同一個 seed 跑兩次，50 回合裡有 20 回合結果不同（34 → 38）。連基準本身「預設 25 vs. TE 29」都還在誤差範圍內。看起來特別好的設定，再用 seed 43、44 各評測一次確認（跟看板 §3.5 一樣）。
5. 名稱照表上的寫，W&B 用 `group8_cup_stacking` 專案。

## 基準：`act_r12`

- 模型：[`Bing-lin/act_r12`](https://huggingface.co/Bing-lin/act_r12) @ `b557ff1`（公開，第 100k 步）
- 訓練：r12，100k 步，batch 8，`chunk_size=100`、`n_action_steps=100`，其他是 LeRobot 預設（lr 1e-5、ImageNet ResNet-18、VAE 開、kl_weight 10、seed 1000）
- 失敗分析：見 `log.md` 的「ACT results」

## 登記表

狀態：⬜ 待認領　🟡 進行中　✅ 完成

| 名稱 | 只改這個 | 要訓練？ | 負責 | 機器 | 狀態 | 成功率（TE，seed 42 / 50） | 連結 |
|---|---|---|---|---|---|---|---|
| `act_r12` | 基準 | 是 | Victor | RTX 5080 | ✅ | 預設 25/50；TE **29/50** | HF `Bing-lin/act_r12` @ `b557ff1`；W&B `3deem3wa` |
| `act_r12` 推論 25 步 | `--policy_action_horizon=25`（評測時） | 否 | Victor | RTX 5080 | ✅ | 21/50（不開 TE） | |
| `act_r123b` | 資料換成 r123b（HF @ `8d7522b`），200k 步 | 是 | Victor | RTX 5080 | ✅ | 100k：39/50；200k：**46/50** | jsonl 100k `20261217-015110`、200k `20261217-042427`；W&B `5o2100tx`；HF `Bing-lin/act_r123b` @ `29f6f1f` |
| `act_chunk50` | `--policy.chunk_size=50 --policy.n_action_steps=50` | 是 | 待認領 | | ⬜ | | |
| `act_novae` | `--policy.use_vae=false` | 是 | 待認領 | | ⬜ | | |
| `act_lr3e-5` | `--policy.optimizer_lr=3e-5` | 是 | 待認領 | | ⬜ | | |
| `act_aug` | `--dataset.image_transforms.enable=true` | 是 | 待認領 | | ⬜ | | |
| `act_r12` 其他 seed | 評測時 `--seed=43`、`44`（TE） | 否 | 待認領 | | ⬜ | | |
| `act_r123b` 200k 其他 seed | TE 0.01，補 seed 43、44 | 否 | Cody | L40S | ✅ | 重跑 **46/50** | seed 43、44：47/50、45/50；三組 **138/150**。HF `Bing-lin/act_r123b` @ `29f6f1f` |
| `act_r123b` 200k TE 係數 | 只改 `temporal_ensemble_coeff`，固定 `n_action_steps=1` | 否 | Cody | L40S | ✅ | 0.005、0.01、0.02 都是 **46/50** | 逐回合成敗相同，保留 0.01。見 [log.md](log.md#act-200k-multi-seed-evaluation-and-te-sweep-1219-cody) |
| `act_r123b` 200k 續訓對照 | r123b，lr 1e-6，5k 步 | 是 | Cody | L40S | ✅ | 46/50 | seed 43、44、45 各 46、44、49/50。見 [log.md](log.md#act-r4-pilot-1220-cody) |
| `act_r123b` 200k R4 小規模微調 | 和續訓對照相比只多 9 筆近端長距離示範 | 是 | Cody | L40S | ✅ | **47/50** | seed 43、44、45 各 47、47、49/50。見 [log.md](log.md#act-r4-pilot-1220-cody) |
| R4 續訓對照 D | R4 原 547 筆，lr 1e-6，再練 5k 步 | 是 | Cody | L40S | ✅ | 48/50 | 五組 238/250。[紀錄](log.md#act-r5-final-model-1220-cody) |
| **R5 最終模型 E** | 和 D 相比只多 20 筆分區示範 | 是 | Cody | L40S | ✅ | **49/50** | 五組 245/250，凍結後新五組 243/250。[HF](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634) @ `3bfe8df` · [重現](../r5/README.md) |

想試表上沒有的設定，自己加一列再開始。

各個設定想回答的問題：

- `act_chunk50`：每次預測 0.8 秒、而不是 1.7 秒，靠近杯子時會不會比較準？
- `act_novae`：狀態機的示範很一致，ACT 的 VAE 還有沒有用？
- `act_lr3e-5`：學習率調高 3 倍，同樣 100k 步能不能學得更好？
- `act_aug`：訓練時隨機改變亮度和顏色，能不能改善暖光下的失敗？
- 其他 seed：基準的 29/50 有多穩定？TE 到底有沒有比預設好？這是判斷其他設定「有沒有真的變好」的依據。

## 怎麼跑

時間參考：RTX 5080 訓練 100k 步約 2 小時 20 分、評測約 20 分鐘；RTX 5060 Ti 大約是兩倍。

### 0. 環境

照 `docs/getting_started.md` 裝好 `make install-gen` 和 `make install-sim`。
**RTX 50 系列（5060 Ti、5080）**要把 `.venv` 的 torch 換成 `2.7.0+cu128`，並在 `group/config.env` 加 `export UV_NO_SYNC=1`，不然 GPU 用不了。

### 1. 下載 r12

```bash
source .venv/bin/activate
hf download Qian0203/cup_stacking_r12 --repo-type dataset --revision c151349 \
  --local-dir datasets/Qian0203/cup_stacking_r12
```

### 2. `group/config.env`

```bash
HF_USER=Qian0203
TASK=cup_stacking
DATASET_NAME=cup_stacking_r12
POLICY=act
BATCH_SIZE=8
ROLLOUT_SEED=42
EVAL_ROUNDS=50
```

### 3. 訓練（以 `act_chunk50` 為例）

```bash
setsid nohup group/pipeline/03_train.sh act_chunk50 \
  --policy.chunk_size=50 --policy.n_action_steps=50 \
  --policy.push_to_hub=false --wandb.project=group8_cup_stacking \
  > group/logs/act_chunk50.train.log 2>&1 &
tail -f group/logs/act_chunk50.train.log   # Ctrl+C 只是離開查看，不會停掉訓練
```

其他設定：保留 `--policy.chunk_size=100 --policy.n_action_steps=100`，再加上表上「只改這個」那一欄的參數。
`setsid nohup ... &` 讓訓練在背景獨立跑，關掉終端機也不會停。

### 4. 開啟 temporal ensembling（不用重新訓練）

```bash
python group/diag/enable_te.py act_chunk50
```

會產生 `outputs/train/act_chunk50_te/`：權重一樣，只改設定檔。

### 5. 評測

```bash
source scripts/sim_env.sh
group/pipeline/04_rollout.sh act_chunk50_te last --num_envs 4 > group/logs/act_chunk50_te.rollout.log 2>&1
grep "Final success rate" group/logs/act_chunk50_te.rollout.log
```

逐回合結果在 `outputs/rollout/` 最新的 `.jsonl`。

### 6. 回報

- 這張表：狀態改 ✅，填成功率
- `log.md`：加一列，寫資料版本、設定、成功率、jsonl 檔名
- 有比基準好的模型，上傳 HF 並記下 commit hash（報告要附）
