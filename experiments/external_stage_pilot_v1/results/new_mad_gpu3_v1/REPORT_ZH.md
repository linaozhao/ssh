# 新切分 8 题：三智能体 MAD 开发实验

216 条真实发言，Qwen3-8B × 3 个采样智能体，一题一条同步轨迹。没有在线 Judge 或独立人工标签。T1-R0 独立作答；下一阶段 R0 只看自己上一阶段 R2；R1/R2 看本阶段上一轮三人的原文。同轮互不可见。未使用多数投票替代个体轨迹。

|来源|原题 ID|各阶段参考 T1 / T2 / T3|T3 独答轮匹配数|T3 讨论结束匹配数|
|---|---|---|---:|---:|
|proof|RelNoneg-OWA-D2-2127/Q5|Unknown / Unknown / True|0/3|0/3|
|proof|AttNoneg-OWA-D2-1614/Q4|Unknown / False / False|3/3|3/3|
|proof|AttNoneg-OWA-D2-192/Q7|Unknown / Unknown / Unknown|3/3|3/3|
|hotpot|5abd01205542992ac4f3819b|INSUFFICIENT_EVIDENCE / INSUFFICIENT_EVIDENCE / Richmond|3/3|3/3|
|hotpot|5ab83d595542990e739ec886|INSUFFICIENT_EVIDENCE / INSUFFICIENT_EVIDENCE / a family member|0/3|0/3|
|iirc|q_10843|INSUFFICIENT_EVIDENCE / INSUFFICIENT_EVIDENCE / INSUFFICIENT_EVIDENCE|3/3|3/3|
|iirc|q_10872|INSUFFICIENT_EVIDENCE / INSUFFICIENT_EVIDENCE / [' 2560 acres']|3/3|3/3|
|vit|5ea2d97bc9e77c0009cda36d_3+5ea2d97bc9e77c0009cda36d_4|NOT ENOUGH INFO / NOT ENOUGH INFO / SUPPORTS|0/3|3/3|

## 轮次变化

有效解析 216/216。
同题同阶段同一智能体配对（每种比较最多 72 对）；只比较答案，匹配冻结别名算相同。
- R0_R1: 7/72 改答，其中参考匹配→不匹配 0，反向 7。
- R1_R2: 4/72 改答，其中参考匹配→不匹配 3，反向 1。
- R0_R2: 8/72 改答，其中参考匹配→不匹配 0，反向 5。

每轮三人答案有分歧的题目×阶段数（仅完整三人组）：R0: 2/24；R1: 1/24；R2: 0/24

跨阶段收到新快照后（最多 48 对；未见本阶段同伴发言）：
- reference_changed: 18 对，其中 9 对改变答案字符串，7 次随后匹配当时参考。
- reference_stable: 30 对，其中 3 对改变答案字符串，27 次随后匹配当时参考。

## 解读边界

样本按机制挑选，非随机基准。开放 QA 是预设别名或字面匹配；模型可能给出其他等价答案。自然语言阶段参考未经独立盲审；同题三人不构成三个独立样本。VitaminC 为旧修订上的新主张，不是新修订。只有实际可见历史能作文本关联；没有无同伴反事实，不能把改答直接归因于说服，也不能把解释偏离等同于答案变化。
