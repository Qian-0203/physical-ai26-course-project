# Data verification（負責：Jerry）

報告 §4「Data Quality Analysis」要用的東西都在這裡。使用 Claude Code 協助。

| 檔案 | 內容 |
|---|---|
| [`data_quality_EN.md`](data_quality_EN.md) | 報告 §4 的英文草稿：規格與理由、verify 結果、每輪改了什麼、覆蓋範圍內外的成功率、資料夠不夠 |
| `compare/*.txt` | 官方 `store.py compare` 的完整輸出，一次 rollout 一份 |
| `figures/compare_r12_blue_cup.png` | `dp_r12`：左邊是藍杯每格的示範數，右邊是每格的 rollout 成功率 |
| `figures/verify_r1_*.png` | 第一輪的官方覆蓋率圖；r12、r3、r123b 的在 [`../report/figs/`](../report/figs/) |

三輪的覆蓋率整理成一張圖，是 [`report_figures`](../report/report_figures/README.md) 的圖 2。

## Verify 結果

| 資料集 | 筆數 | 藍杯 | 粉杯 | 燈光 | 用詞（name / color） | 結果 |
|---|---|---|---|---|---|---|
| r1 | 125 | 6/16 | 4/16 | 2/9 | 122 / 3 | 三軸都未達標 |
| r12 | 369 | 15/16 | 16/16 | 9/9 | 251 / 118 | 位置未達標：藍杯 x 8.80–8.85、y 6.53–6.58 那格是 0 筆 |
| r3 | 169 | 16/16 | 16/16 | 9/9 | 86 / 83 | 三軸達標 |
| r123b | 538 | 16/16 | 16/16 | 9/9 | 337 / 201 | 三軸達標 |
| [R4](r5/verify_r4.txt) | 547 | 16/16 | 16/16 | 9/9 | 342 / 205 | 三軸達標 |
| [R5](r5/verify_r5.txt) | 567 | 16/16 | 16/16 | 9/9 | 353 / 214 | 三軸達標 |

## Compare 結果（三軸合計）

| Rollout | 訓練資料 | 範圍內 | 範圍外 |
|---|---|---|---|
| [ACT R4，42–45](r5/compare_r4.txt) | r123b + R4 | 190/200 | 沒有 |
| [ACT R5，42–44、46–52](r5/compare_r5.txt) | r123b + R4 + R5 | 488/500 | 沒有 |
| `dp_r12` seed 42 | r12 | 35/46 | **0/4** |
| `dp_r123b` seed 42，兩次 | r123b | 34/50、38/50 | 沒有 |
| `dp_r12ft` seed 42，兩次 | r123b | 45/50、43/50 | 沒有 |
| `dp_r12ft` seed 43、44 | r123b | 39/50、42/50 | 沒有 |

- `dp_r12` 範圍外的 4 次都從藍杯那個空格開始（Fisher exact p = 0.006）。樣本只有 4 次，而且都在同一格，報告要寫明。
- `dp_r1` 沒有公開的 rollout log，數字取自 [`log.md`](../experiments/log.md)：只看位置是範圍內 0/5、範圍外 2/45；三軸合計沒有任何一次在範圍內。
- ACT 沒有公開的 rollout log，還沒跑 compare。

## 重跑

```bash
python scripts/store.py ingest --dataset datasets/Qian0203/cup_stacking_r12
python scripts/store.py verify --store stores/cup_stacking_r12 \
    --spec my_specs/object_pose.ttl my_specs/image_augmentation.ttl my_specs/object_property.ttl
python scripts/store.py compare --store stores/cup_stacking_r12 \
    --spec my_specs/object_pose.ttl my_specs/image_augmentation.ttl my_specs/object_property.ttl \
    --rollout-log group/report/report_figures/data/rollouts/dp_r12__seed42.jsonl
```

資料集版本：r1 `8e0a504`、r12 `c151349`、r3 `8a0be84`、r123b `8d7522b`。`dp_r123b` 和 `dp_r12ft` 的 compare 用 r123b 的 store。

## ACT 補充（12/20，Cody）

以原始合併資料、同三份 `my_specs/*.ttl` 和課程 `scripts/store.py` 執行 ingest、verify 和 compare。R4 用 `98d9251`，R5 再加 `8eb4153`。輸出僅將路徑改為相對路徑並整理行尾。R5 有 17 個藍杯與 9 個粉杯起點超出各自矩形，該杯不計入格數，三軸仍達標。這裡採預設驗證，未啟用將警告視為錯誤的 `--strict`。

R5 十組首跑都在三個指定軸的範圍內，沒有範圍外樣本可計算成功率。個別杯子的格子都有示範，不代表兩杯距離與方向的每種組合都有。R5 新 seed 近端長距離為 12/17，其餘 231/233。見[報告](../report/act_r5.md)與[驗證圖](r5/)。
