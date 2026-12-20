# 報告用圖（Jerry）

**這個資料夾的五張圖、英文圖說和繪圖程式由 Jerry 製作**（使用 Claude Code 協助）。
圖裡的資料集、模型和評測結果是組員做的，來源列在下面。

| 圖 | 內容 | 建議放在 | 資料來源 |
|---|---|---|---|
| `fig1_success_rate` | 各模型、各輪資料的成功率 | §4 Policy results | DP：Qian；ACT：Victor（原始模型）、Cody（多 seed、R4、R5）（數字取自 `group/experiments/log.md` 和 HF 的 rollout log） |
| `fig2_coverage` | 三輪收資料後的覆蓋率 | §4 Data Quality | 資料集：Qian |
| `fig3_success_by_position` | 藍杯起始位置與成敗，fine-tune 前後 | §4 Policy results | `dp_r12`、`dp_r12ft` 的 rollout log：Qian |
| `fig4_demonstration` | 一筆示範的過程（r3 episode 95） | §2 Data Collection | 資料集：Qian |
| `fig5_rollout_success_failure` | `dp_r12ft` 成功與失敗各一回合 | §4 Policy results | rollout 影片：Qian |

- 圖在 `figures/`：LaTeX 用 PDF，Word 用 PNG。圖寬 6.5 吋，請以 100% 大小插入，字級才會維持 9 pt 和 8 pt。
- 英文圖說在 [`captions_EN.md`](captions_EN.md)。
- 要更新圖 1（例如加入 GR00T），在 `data/success_rates.csv` 加一列，再執行 `python make_figures.py`（需要 matplotlib、numpy、Pillow 和 Arial 字型）。
- 圖 4 取自資料集影片，不是 LeRobot visualizer 的截圖；[R5 報告](../act_r5.md)另附官方 visualizer 截圖、十組首跑與補錄結果。
