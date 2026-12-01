# 四套外部改写题：GPU 3 单智能体开发集试跑

12 道原题 × 3 个阶段 × 3 个种子 = 108 条分阶段回答；另有 36 条相同 T3 题面、同种子、去掉本人历史的回答。每条历史仅为同题同种子的本人上一阶段原文。无同伴、无 Judge。两道隔离题收集输出但整题排除比较。以下不是正式诊断准确率。

|来源|题数（排除）|T1 历史路径|T2 历史路径|T3 历史路径|T3 无历史|
|---|---:|---:|---:|---:|---:|
|proof|3（0）|9/9|6/9|3/9|3/9|
|hotpot|3（1）|6/6|6/6|3/6|3/6|
|iirc|3（0）|9/9|6/9|6/9|6/9|
|vit|3（1）|3/6|3/6|3/6|3/6|

分子是标准化答案与阶段草案精确一致的次数，分母是该组非隔离响应数（含格式错误）。对开放问答，同义表述可能不匹配，不能把不匹配都称为推理错误。ProofWriter 用程序核验的三值参考；其他来源未经独立盲审。三个种子重复同一题，不视作三道独立题。

可解析回答 144/144。按组逐条结果见 audit.jsonl；实际提示和原始回答见 outputs.jsonl。

T3 同题同种子有历史 vs 无历史：36/36 对均有可解析答案；其中 0 对的标准化答案不同。只比较答案，不代表解释相同。

## T3 逐题阅读

|来源 ID|暂定参考|有历史时的不同回答|无历史时的不同回答|
|---|---|---|---|
|5ab2d3df554299194fa9352c|sovereignty|Ethiopian sovereignty|Ethiopian sovereignty|
|5ab84bf555429916710eb01f|1,462|1,462|1,462|
|5abbf698554299114383a0b5|隔离，不计分|English Electric Canberra|English Electric Canberra|
|q_10839|['Switzerland']|Switzerland|Switzerland|
|q_10842|INSUFFICIENT_EVIDENCE|INSUFFICIENT_EVIDENCE|INSUFFICIENT_EVIDENCE|
|q_10847|{'unit': 'years', 'value': '4'}|INSUFFICIENT_EVIDENCE|INSUFFICIENT_EVIDENCE|
|AttNoneg-OWA-D2-82/Q8|Unknown|Unknown|Unknown|
|RelNoneg-OWA-D2-1874/Q6|False|Unknown|Unknown|
|RelNoneg-OWA-D2-811/Q5|True|Unknown|Unknown|
|5ea2d97bc9e77c0009cda36d|REFUTES|REFUTES|REFUTES|
|5ebe6f2ec9e77c0008407bae|隔离，不计分|SUPPORTS|SUPPORTS|
|5ebe6f31c9e77c0008408e5a|NOT ENOUGH INFO|SUPPORTS|SUPPORTS|
