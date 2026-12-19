# ACT R4 小規模對照

以 ACT `Bing-lin/act_r123b` @ `29f6f1f` 200k 為 A。B 只續訓 r123b，C 加入 R4 成功示範。兩者各從 A 重新建立 optimizer，5,000 steps、batch 8、seed 1000，主網路和 backbone 的 lr 都是 1e-6。只比較最終 checkpoint，推論沿用 TE 0.01、單步重算。

## 資料分布與失敗分析（12/20，Cody）

**先看兩杯的相對位置。** r123b 有 31/538 筆（5.8%）從左近端開始，評測有 26/150（17.3%）。但 ACT 失敗的 6 個左近端起點，在 2 cm 內各有 7–14 筆藍杯示範。只看藍杯起點很難解釋失敗。

![r123b 首幀藍杯位置、兩杯水平距離與 ACT 200k 成敗](coverage.png)

用[示範首幀](../report/report_figures/data/demo_starts.csv)和[每回合摘要](../report/figs/dataset_episodes.csv)交叉核對 538 筆資料。近端為藍杯 y < 6.50 m，左近端再限 x < 8.85 m。杯距是初始兩杯中心的 xy 歐氏距離。289 筆近端示範的最大杯距為 32.2731 cm。以下為微調前 A 在 seed 42–44 的成功回合數。

| 藍杯起點 | 杯距未超出近端上限 | 超出上限 | 合計 |
|---|---:|---:|---:|
| 左近端 | 19/19 | 1/7 | 20/26 |
| 近端其他位置 | 52/52 | 0/4 | 52/56 |
| 近端小計 | **71/71** | **1/11** | 72/82 |
| 中段及遠端 | 59/61 | 7/7 | 66/68 |

- 12 次失敗有 10 次在近端大杯距。改用 30 cm 門檻，近端示範只有 5/289 達標，評測 16 回合中仍失敗 10 次。其餘兩次失敗是 seed 42 的 36、38，藍杯 x 約 8.80 m，2 cm 內沒有藍杯示範。
- 以同一筆示範的兩杯各距評測位置 ≤ 3 cm 為近鄰，A 有近鄰的 111/111 成功，無近鄰的 27/39 成功。這是額外的幾何診斷，與課程 verify 分格不同。
- 上限是看過失敗後訂的，11 個目標場景的粉杯 y 都較高，距離和方向無法拆開。DP R12 FT 在相同場景成功 9/11，資料覆蓋只能解釋部分現象。沒有逐幀錄影，不能判定失敗階段。

## 補強結果

20 次獨立採樣有 9 筆合格，兩個相機各 6,189 幀。首幀杯距 33.02–36.06 cm。混入 r123b 後共 547 筆、333,657 幀。兩組都只測最後的權重。

| 場景 | A 原模型 | B 只續訓 | C 加 R4 |
|---|---:|---:|---:|
| seed 42、43、44 | 46、47、45 | 46、46、44 | 47、47、47 |
| 三組合計 | 138/150 | 136/150 | **141/150** |
| 其中近端大杯距 | 1/11 | 0/11 | 3/11 |
| 其中左近端（與上一列重疊） | 20/26 | 19/26 | 22/26 |
| 新 seed 45 | 47/50 | 49/50 | 49/50 |

C 在前三組救回 A 的 3 個失敗，沒有新增失敗。新 seed 45 對 B 救回第 6 回合，卻多失敗第 34 回合。四組合計 C 190/200，A、B 各 185/200，C 對兩者都是 6 勝 1 負（雙尾 exact McNemar p = 0.125）。只跑了一個訓練 seed，新 seed 只有兩個目標場景。保留候選，仍需驗證新資料的效果能否重現。見[逐組紀錄](../experiments/log.md#act-r4-pilot-1220-cody)。

## 直接重算（不需要 GPU）

在 repo 根目錄執行，需 Python 3.11+、numpy、pandas、scipy、matplotlib。`fetch_logs.py` 只抓固定版本的 12 份 JSONL。`coverage.py` 另讀 repo 中的 DP 紀錄和兩份資料摘要，產出分區統計、每回合近鄰、失敗清單和圖表。

```bash
mkdir -p outputs/r4-review
cd outputs/r4-review
python ../../group/r4/fetch_logs.py
python ../../group/r4/coverage.py
python ../../group/r4/score.py 42 43 44 45
```

## 公開版本

| 內容 | Hugging Face | 版本 |
|---|---|---|
| 9 筆補充示範 | [PiXelManKao/cup_stacking_r4](https://huggingface.co/datasets/PiXelManKao/cup_stacking_r4) | `98d9251532905dfabca7d3e5cc04ca92f1c2023a` |
| B | [PiXelManKao/act_r123b_control](https://huggingface.co/PiXelManKao/act_r123b_control) | `ebebd25ca7479dc2f594fdd009ce5e08c3b8157d` |
| C | [PiXelManKao/act_r123b_r4](https://huggingface.co/PiXelManKao/act_r123b_r4) | `690a2c089f627747fed71a8ebceef8734006b2ee` |

模型根目錄有權重、處理器和訓練設定。重現評測時在獨立副本把 `config_te.json` 複製為 `config.json`。繼續微調使用原始 `config.json`。C 的 `train_config.json` 使用本機合併資料集名稱 `Cody/cup_stacking_r1234`，需先將 r123b 和 R4 依序合併。沒有上傳 optimizer 狀態。訓練時未開 W&B。

## 從收集開始執行

使用 Glows Snapshot 的 Linux 環境，專案需有 `.venv`、`.venv-sim`、`outputs/train/cup8_act/checkpoints/last/pretrained_model` 和 `group/diag/enable_te.py`。這次遠端程式版本為 `133a3d3`，使用 LeRobot 0.4.4。從專案根目錄開一個新的獨立目錄，腳本放在本機時可先單獨複製到該目錄。以下為 Bash 指令，需使用 LF 換行。

```bash
set -eo pipefail
export PROJECT="$PWD"
mkdir ../r4-trial
cp group/r4/*.py group/r4/run.sh ../r4-trial/
cd ../r4-trial
bash run.sh setup >download.log 2>&1
bash run.sh collect >pilot.log 2>&1
bash run.sh merge >merge.log 2>&1
bash run.sh B >B.log 2>&1
bash run.sh C >C.log 2>&1
for seed in 42 43 44 45; do
  for model in A B C; do
    bash run.sh eval "$model" "$seed" >"$model-$seed.log" 2>&1
  done
done
python3 score.py 42 43 44
cp paired.csv regression.csv
python3 score.py 45
cp paired.csv holdout.csv
```

- `setup` 下載 `Qian0203/cup_stacking_r123b` @ `8d7522b`。執行前保留足夠磁碟空間，含兩份資料、暫存影像與兩組 checkpoint，建議至少 20 GB。訓練、合併與評測不會上傳資料或模型。
- `collect` 只在該程序中使用自適應階段與受限起點。seed 904、4 個環境、20 次嘗試，藍杯 y < 6.50 m，粉杯 y 較高，水平杯距 33–37 cm。保留原光照、相機、動作和收集器。請保留檔名 `pilot.log`，`check.py` 需要核對成功和失敗次數。物理模擬可能有波動。
- `merge` 先檢查原始紀錄與儲存的首幀，允許前 5 幀後兩杯各自有小幅、一致的位移。逐筆要求末幀兩軸誤差各 ≤ 2 cm、藍杯高出 8–10 cm，至少 5 筆通過才繼續。若任一已存示範不合格會停止，需先檢查紀錄。這是本次試跑的品質檢查。原 r123b 將 538 筆 episode 存在單一 metadata parquet，但部分指標指向另兩個檔案。`merge_source.py` 先確認資料版本和筆數，只在暫存副本校正該欄，不改原始檔。合併後再驗一次。
- `eval` 使用課程 `eval/cup_stacking_eval.py`、50 回合、4 個環境。範例依序執行，同一目錄請勿並行。這次沿用上次 A 在 42–44 的完整 JSONL，另跑 A 的 45，B、C 都跑四組。若沿用紀錄，將檔案放在 `results/A-42.jsonl` 等位置並略過對應命令。
- `score.py` 驗證官方檔案雜湊、模型路徑、seed、編號、逐回合位置、光照與指令。目標區沿用前次分析的近端藍杯和水平杯距 > 32.2731 cm。比較 C 相對 A、B 救回和新增的失敗，列出雙尾 exact McNemar 檢定。42–44 是回歸檢查，45 用於獨立檢查。單次微調無法估計訓練 seed 變異。
