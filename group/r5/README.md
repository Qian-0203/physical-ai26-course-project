# ACT R5 分區補強與最終驗證（12/20，Cody）

**採用 E 作為最終模型。** [權重與參數](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634) @ `3bfe8df` · [20 筆示範](https://huggingface.co/datasets/PiXelManKao/cup_stacking_r5/tree/8eb4153f51fe3f738b7a759b5b99567d3625fa4a) @ `8eb4153` · [實驗紀錄](../experiments/log.md#act-r5-final-model-1220-cody) · [英文報告與圖](../report/act_r5.md)

| 看什麼 | 樣本 | R5 成功回合 |
|---|---|---:|
| 團隊比較 | seed 42，R4 47/50、等步數續訓 48/50 | **49/50** |
| 首輪配對 | 42、43、44、46、47，各 49/50 | 245/250 |
| 泛化 | 48、49 各 48/50，**50 滿分 50/50**，51 為 49/50，52 為 48/50 | **243/250** |
| 穩定性 | 42、46 各重跑兩次，逐題成敗都與首跑一致 | 196/200 |
| 最後 450 回合 | 泛化加穩定性，共 350 個不同起點 | 439/450 |
| 十個 seed 各取首跑 | 首輪配對加泛化，共 500 個不同起點 | **488/500** |
| [額外補錄](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634/rollout_videos/seed42) | seed 42，與正式首跑相比第 44 題轉為成功，影片不併入以上統計 | 50/50 |

各列有重疊。最後 450 回合成功時平均 9.08 秒模擬時間，11 次失敗皆達 20 秒上限。L40S 同步產生動作每批平均 52.18 ms，p95 60.12 ms，未達即時 60 Hz。這是部署限制，課程評測以 20 秒模擬時間為限，沒有逐步推論延遲門檻。穩定性僅涵蓋固定權重和設定，沒有重訓多個 seed。

### 十個 seed 的首跑

| Seed | 42 | 43 | 44 | 46 | 47 | 48 | 49 | 50 | 51 | 52 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 成功回合（各 50） | 49 | 49 | 49 | 49 | 49 | 48 | 48 | **50** | 49 | 48 |
| 近端長距離成功數 | 1/2 | 3/4 | 4/5 | 5/5 | 4/5 | 1/3 | 3/4 | 1/1 | 3/4 | 4/5 |

[首跑明細](https://huggingface.co/PiXelManKao/act_r123b_r5/blob/3bfe8df46724ec21f748ff078a73d4add1660634/rollouts/first_runs.csv)的最高 100% 出現在 seed 50。該組只有 1 題近端長距離。51、52 合計 97/100，已計入泛化與十組首跑。seed 45 曾用於 R4 診斷。新 seed 都落在團隊三個指定軸的覆蓋範圍內，詳見[正式比較](../data_verification/r5/compare_r5.txt)。

## 為什麼再補資料

R4 在 42–45 的 10 次失敗中，8 次在近端大杯距。即使把 R4 示範算進去，其中 4 次仍沒有兩杯同時在 3 cm 內的近鄰。另 4 次已有近鄰。這次用小規模對照檢驗增加示範是否比延長訓練更有用。

## 設計

- C 為 R4 的最終權重（模型 SHA-256 前綴 `75f7cb39f3f5`），D 為只續訓 547 筆，E 在 547 筆上加新示範。D、E 各從 C 的原始訓練設定建立新 optimizer，5,000 步、batch 8、seed 1000、lr 1e-6（含 backbone）。訓練時關閉 W&B，每 100 步記錄一次 loss。公開版附兩組 CSV、D 的設定與 E 的完整推論檔，不含 optimizer 狀態。
- 採樣 seed 905，以四個環境分配四種杯距和方向，每組 8 次。採樣範圍見 `collect.py`。不讀評測座標。原本收集器檢查通過後再要求水平各軸 ≤ 2 cm 及高度差 8–10 cm。啟用自適應階段和五個影像寫入執行緒。存檔後重驗起點和最終位置。
- 評測固定 TE 0.01、每步重算、4 個環境、每組 50 回合。42–44 只作回歸比較。訓練完成前已決定使用 46、47 作為新場景，未用於本輪資料設計或挑選 checkpoint。用實際存檔的 R4 和 R5 示範比對近鄰，切點沿用 R4 的 32.2731 cm。
- 32 次嘗試各區保留 3、4、8、5 筆，共 20 筆、13,899 幀。實存杯距 32.77–37.96 cm。五組配對中，近端長距離（藍杯 y < 6.50 m 且起始水平杯距 > 32.2731 cm）從 D 的 10/21 提升至 E 的 17/21，其他場景兩者均為 228/229。新 seed 目標區仍僅 12/17，其餘 231/233。

## 先核對公開結果（不需要 GPU）

從 repo 根目錄執行。需 Bash、Python 3.10+、Hugging Face CLI，繪圖另需 Matplotlib。用新的暫存目錄，避免覆蓋已有結果。

```bash
set -eo pipefail
export PROJECT="$PWD"
export WORK="$(mktemp -d)"
export R5_MODEL="$WORK/model"
export REV=3bfe8df46724ec21f748ff078a73d4add1660634
hf download PiXelManKao/act_r123b_r5 --revision "$REV" --local-dir "$R5_MODEL" \
    --include 'validation/*' 'training/*'
cd "$R5_MODEL/validation/comparison"
python3 "$PROJECT/group/r5/score.py"
mkdir "$WORK/check"
cd "$WORK/check"
tar -xzf "$R5_MODEL/validation/final450.tar.gz"
python3 "$PROJECT/group/r5/final/analyze.py"
diff -u "$R5_MODEL/validation/summary.json" summary.json
# 選用，會重畫 group/report/act_r5.png
python3 "$PROJECT/group/r5/figure.py" "$R5_MODEL"
```

公開 JSONL 將 header 的 `eval_file` 改為相對路徑。壓縮檔附 9 組逐回合結果、75,409 筆批次計時、日誌節錄、原始執行檔雜湊和公開檔案清單。分析程式用一般模式執行，勿用 `python -O` 略過檢查。額外 70 筆診斷重跑不計分。

## 以公開模型重跑模擬

沿用上面的變數。Linux、LF 換行，專案已裝好 Isaac Sim 5.1.0、LeRobot 0.4.4 和課程環境。實驗使用課程專案 `133a3d3` 的評測與 rollout。根目錄的 `config.json` 已設定 chunk 100、單步重算、TE 0.01。發布時調整了 repo ID 與預訓練來源路徑，權重與推論參數維持原值。直接使用這份設定，訓練配置另存 `config_training.json`。

```bash
cd "$PROJECT"
hf download PiXelManKao/act_r123b_r5 --revision "$REV" --local-dir "$R5_MODEL" \
    --include 'config.json' 'train_config.json' 'policy_*.json' '*.safetensors'
echo "96d1f797e7a7fb7dfcca9c67c04d0230fa8ad2f7258925a923e5de79ca6cdbb3  $R5_MODEL/model.safetensors" | sha256sum -c -
source scripts/sim_env.sh
cd "$PROJECT"
python scripts/rollout.py --task=eval/cup_stacking_eval.py --policy_type=lerobot-act \
    --policy_checkpoint_path="$R5_MODEL" --device=cuda --enable_cameras --headless \
    --seed=42 --eval_rounds=50 --num_envs 4
```

### 補錄 seed 42（選用）

評測截圖用一組 50 回合即可涵蓋操作過程。錄影使用團隊的 `make_video.py`，每四個模擬步保留一幀，前視與腕部並排，15 fps。每個環境首次終止後停止取幀。另存結果，不加入首跑、450 回合或計時統計。沿用上方環境變數，若只需錄影可以略過上方單獨評測。 本次從啟動到結束 14 分 49 秒，錄影版和正式首跑有一題不同，請分開引用。

```bash
mkdir "$WORK/video"
cd "$WORK/video"
bash "$PROJECT/group/r5/record.sh"
```

只需要已錄製的畫面與資料時可直接下載，不用再開模擬器。重畫截圖需 OpenCV、Matplotlib 與 Arial。

```bash
hf download PiXelManKao/act_r123b_r5 --revision "$REV" --local-dir "$R5_MODEL" \
    --include 'rollouts/*' 'rollout_videos/*'
python3 "$PROJECT/group/r5/rollout_figure.py" "$R5_MODEL"
```

### 重跑最終驗證

以下為選用的完整 450 回合，原機約 2 小時 5 分。與單獨重跑 seed 42 無關。每組在獨立目錄啟動，`timed.py` 只在執行時插入計時，保留原判分與終止條件。比較基準沿用公開的首跑紀錄。

```bash
mkdir -p "$WORK/final/previous"
cd "$WORK/final"
cp "$PROJECT"/group/r5/final/{run.sh,timed.py,analyze.py} .
cp "$R5_MODEL"/validation/comparison/results/E-*.jsonl previous/
bash run.sh
python analyze.py
```

## 重新收集與訓練（選用）

要還原原資料，依序用 [r123b @ 8d7522b](https://huggingface.co/datasets/Qian0203/cup_stacking_r123b/tree/8d7522b03842839d0beb07cb2f014493c467840e)、[R4 @ 98d9251](https://huggingface.co/datasets/PiXelManKao/cup_stacking_r4/tree/98d9251532905dfabca7d3e5cc04ca92f1c2023a)、R5 @ `8eb4153`。先依 [R4 步驟](../r4/README.md) 用 `merge_source.py` 修正暫存副本的索引，合併成 547 筆，再以 `run.sh` 中的 `lerobot-edit-dataset` 合併 R5，得到 567 筆、347,556 幀。`Cody/cup_stacking_r12345` 是這份資料的本機別名。公開版只上傳新增資料，原 538 筆與 R4 各自保留原版本。

下列流程從已完成的 R4 工作目錄出發，需要已合併的 547 筆、C 的訓練與 TE 權重，以及 C 在 42–44 的評測檔。這會重新抽樣收集，模擬波動可能使結果與發布版不同。`check.py` 需要同一次收集的 `pilot.log`。

從 repo 根目錄執行，Linux、Bash、LF 換行。範例用序列執行避免同目錄的 rollout 紀錄混用。若另開獨立子目錄評測，可用 `bash queue.sh lane1 D-42 E-42` 之類的指令，勿重複同一模型與 seed。

```bash
set -eo pipefail
export PROJECT="$PWD"
export PREV="$(realpath ../r4)"
mkdir ../r5-trial
cp group/r5/*.py group/r5/*.sh ../r5-trial/
cd ../r5-trial
bash run.sh setup
cp "$PREV"/results/C-4{2,3,4}.jsonl results/
bash run.sh collect >pilot.log 2>&1
bash run.sh merge >merge.log 2>&1
bash run.sh D >D.log 2>&1
bash run.sh E >E.log 2>&1
for s in 46 47; do bash run.sh eval C "$s" >"C-$s.log" 2>&1; done
for s in 42 43 44 46 47; do
    for m in D E; do bash run.sh eval "$m" "$s" >"$m-$s.log" 2>&1; done
done
python3 score.py
```

`score.py` 驗證 eval 版本、模型、seed、編號、位置、光照與指令，產生 `paired.csv` 並列出三組結果及雙尾 exact McNemar 檢定。實驗紀錄與訓練資料不放進 Git。
