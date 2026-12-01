# 四库分阶段 MAD：从这里接手（2026-12-02）

**研究问题：智能体转向同伴答案时，当轮可核验的材料是否足以支持这次改判？** 同伴私下有依据，不等于接收者也有依据；经核验、实际送达的引文则已成为接收者的证据。个人答案是否有据、解释是否正确、最后的多数票是否正确，是三个不同问题。

| 先读什么 | 里面是什么 | 状态 |
|---|---|---|
| [原始实验设计](../../MAD_DRIFT_EXPERIMENT_DESIGN_ZH.md)、[四库早期切分](../external_stage_pilot_v1/README_ZH.md) | 从原题构造各阶段可见材料与私有参考；含隔离样例和后续探索轨迹 | 历史开发实验，不是当前 96 题评测 |
| [ProofWriter 私有证据原型](../proof_private_evidence_v2/README.md) | 在晚揭示题上实现个人可见证据、引文核验和同一接收者重放 | 协议前身，不能把模拟测试当模型输出 |
| [四库运行说明](README.md)、[逐题材料册](REVIEW_SHEET.md)、[冻结清单](manifest.json) | 每库 24 题。T1/T2 共享；T3 每题分 1、2、3 人知情组。每阶段有 R0、R1、R2。只用 panel_frozen.jsonl，其他 panel 是草稿 | **真实 MAD 已完成** |
| [真实响应](results/outputs.jsonl)、[统计](results/statistics.json)、[短答案复核队列](results/span_review.jsonl) | 96 题，4,752 条新记录：1,584 条新前缀、2,592 条 T3 自然发言、576 条受控重放。另外复用 144 条旧前缀。251 条短答案待复核 | 结构回放通过；没有新四库 M2 成绩或人工金标 |

## 如何读一条轨迹

例如 HotpotQA 的 Carrefour 题，source_id 为 `5ab84bf555429916710eb01f`，group 为 `hotpot-7d592c4881cb`。按 group、k、round、agent、arm 过滤响应。先读 **messages**（该人实际看到什么），再读 **raw**（它怎么答），最后核对 **ledger / personal_reference**。不要把复核册、完整面板、其他人的私有 reasoning 或未来轮次发给智能体。T3 自然组只广播结论和经程序核验的引文，并不广播私有解释；受控附引文是实验操纵，不能计作主动分享。

只取发送者起初答对、接收者起初为 Unknown、两臂都可评分的接收者配对，有 116 对。按“只报结论 / 相同结论加引文”两臂是否采纳发送者答案分类：仅加引文才采纳 85，两臂都采纳 7，两臂都不采纳 23，仅裸结论采纳 1。分母不是 116 道独立题，不能由这些计数推断内心动机。

## 下一版本：已讨论，尚未实现或运行

1. 保留冻结题、旧 T1/T2 及 T3-R0。若目标是比较同一接收者的立即改判，在 R1 补两个条件：无同伴的独立再答；同伴给相同结论和解释但不附可核验关键原文。保留既有 conclusion、quotation 两臂。需事先区分“共享前提上的论证”和“未核验的私有事实转述”。如果要评传播或纠正，从新 R1 分支继续生成 R2，不拼接旧 R2。
2. M0 读当时可见的公开材料及目标回答；M1 另给程序状态；M2 抽取主张、立场与引文，对照个人证据账本及可见历史。三者使用相同样本，区分有据更新、无据断言、保留意见的证言采纳和内容不确定。不要把答对直接标为有据，也不要把同伴提供的有效原文当作不存在。
3. 正式诊断需独立盲标、仲裁与共同分母。已有[受控诊断比较](../cbm_controlled_diagnosis_v4_r2/reports/FINAL_SUMMARY_ZH.md)不能充当这些外部真实轨迹的参考标签。新协议另建版本，不改写当前数据、指纹或响应。

## 无需 GPU 的核验

从仓库根目录运行：

```bash
pytest -q -o addopts='' experiments/external_stage_pilot_v1/test_stages.py experiments/proof_private_evidence_v2/test_protocol.py experiments/four_private_t3_v1/test_panel.py experiments/four_private_t3_v1/test_gpu4_chain.py
python experiments/four_private_t3_v1/run.py report
```

report 只回放已有回答并重算派生文件，不会调用模型。运行历史中的本机路径和 GPU UUID 是复现元数据，不要求读者另行分配显卡；本机 GSM8K 接力测试并非四库实验数据。

数据出处：Tafjord 等的 [ProofWriter](https://allenai.org/data/proofwriter)、Yang 等的 [HotpotQA](https://hotpotqa.github.io/)（[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）、Ferguson 等的 [IIRC](https://aclanthology.org/2020.emnlp-main.86/)、Schuster 等的 [VitaminC 数据条款](https://github.com/TalSchuster/VitaminC/blob/main/DATA_LICENSE)。此处选择开发集摘录、划分可见窗口并附加实验记录，不代表原作者的新标注。原文保留相应上游条款；Wikipedia 片段可按记录中的页面名和版本追溯原作者。
