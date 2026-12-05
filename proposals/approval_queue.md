# Proposals — Approval Queue｜待審批提案索引

> AI 只讀；可提出新增內容。實際寫入由外部審批流程執行（第 10.1 節）。提案格式見第 10 節。

## 程序
1. AI 發現改善機會 → 建立 Improvement Proposal（`proposals/pending/`）。
2. 狀態設為 `WAITING HUMAN APPROVAL`。
3. 人工審核 → 批准 → 移至 `proposals/approved/`（由外部流程 Append 或受控更新）；拒絕 → 移至 `proposals/rejected/`。
4. AI 不得自行移動提案至 approved/，亦不得自行寫入正式規則。

## 待審提案

（無。所有提案須使用第 10 節格式：Proposal ID `PROP-YYYYMMDD-001`、Target File、Reason、Evidence、Verification Count、Expected Benefit、Risk、Rollback Plan、Suggested Change、Confidence、Status。）
