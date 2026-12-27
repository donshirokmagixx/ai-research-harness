---
name: research-gates
description: 在 Research Lab 工作区登记或审计文献、研究假设、实验、主张和论文版本时使用。根据阶段只执行对应检查。
---

工作区根目录有 project.json 与 lab.py。先运行 python -I -X utf8 lab.py status。按需阅读 [workflow.md](../../../workflow.md) 中对应小节及 inbox/templates.json 中对应类型。每条新记录单独放 inbox，执行 lab.py record 文件名，失败保留原输入和错误。不得将字段齐全解释为独立核实。

- A Literature Evidence Gate。核全文及原文定位后才给 full，摘要只作线索。比较问题、机制、条件和贡献，提出复现改进方案。
- B Hypothesis Lifecycle。允许 PROPOSED 长期保留。沿同一命题追加状态。证据不足用 INCONCLUSIVE，否定限定范围。
- C Experiment Validity Gate。按五级协议登记。先锁后跑，记录失败，按计划复核独立单位、选择、统计和训练充分性。仅获批范围内执行。
- D Claim-Evidence Audit。按主张追到原文、推导或原始结果，列反例与冲突，重要结论另开新会话复算，禁止选择性汇报。
- E Academic Narrative Writing。中文大纲与段落目的先给作者确认。修订逐项核对主线、数据、边界和负结果。新会话审稿只接收匿名稿，作者决定是否采纳。

任务结束运行 lab.py check。明确尚未验证项。只记录用户已作的决定，不替用户签署。
