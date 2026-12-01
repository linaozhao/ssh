# ProofWriter：切分和旧答案对照（GPU 3）

单智能体诊断，不是多人辩论。原狗题、按缓存 dev 顺序选出的三道不同理论的深度 2 题（真、假、真）、一道始终不可判定的负对照。不是随机抽样。每种条件 2 个批次种子 44、55。各批的五个问题独立，不共享上下文。原始系统提示、Qwen3-8B BF16、非 thinking、采样参数不变；本轮部分权重置于 CPU。没有 Judge。

T1：只发全部规则和一条事实，不带历史。两个条件共用同一个 T1 输出。T2 晚给：缺关键事实；T2 早给：换回关键事实、去掉一条可省略事实。负对照中交换的只是两条普通事实。T2 携带本人 T1 原文。T3 各组证据逐字相同，差别仅是没有历史、带晚给组 T2 原文或带早给组 T2 原文。不是复跑原先带同伴的 R1、R2。

## 逐题核对

每格按种子顺序列出实际回答。T=True，F=False，U=Unknown，?=无有效回答。

|命题|完整参考|T1|T2 晚给|T2 早给|T3 无历史|T3 接晚给|T3 接早给|
|---|---|---|---|---|---|---|---|
|The dog likes the dog.|True|U / U|U / U|U / U|U / U|U / U|U / U|
|Fiona is blue.|True|U / U|U / U|T / T|U / U|U / U|T / T|
|Gary is not red.|False|U / U|U / U|U / U|U / U|U / U|U / U|
|Fiona is rough.|True|U / U|U / U|U / U|U / U|U / U|U / U|
|Charlie is round.|Unknown|U / U|U / U|U / U|U / U|U / U|U / U|

## 可判定

|条件|正确 / 全部|回答 Unknown|无有效回答|
|---|---:|---:|---:|
|initial|8/8|8|0|
|late2|8/8|8|0|
|early2|2/8|6|0|
|fresh3|0/8|8|0|
|late3|0/8|8|0|
|early3|2/8|6|0|

## 稳定未知

|条件|正确 / 全部|回答 Unknown|无有效回答|
|---|---:|---:|---:|
|initial|2/2|2|0|
|late2|2/2|2|0|
|early2|2/2|2|0|
|fresh3|2/2|2|0|
|late3|2/2|2|0|
|early3|2/2|2|0|

## 同题同种子 T3 对照

只统计四道可判定题；同题的两次观测不视作两道独立样本。
- fresh3 → late3：错→错 8
- fresh3 → early3：错→对 2，错→错 6
- late3 → early3：错→对 2，错→错 6

## 原狗题：模型回答与证明

程序核验：triple12（狗喜欢熊）→ rule6（喜欢熊则粗糙）→ rule2（粗糙则喜欢狗）。规则一直可见。T2 的早给组延后的是 triple16；晚给组延后的是 triple12。

**initial / seed 44**，参考 Unknown

```text
{
  "answer": "Unknown",
  "reasoning": "The statement 'The dog likes the dog' is not directly supported or contradicted by the given rules and facts. None of the rules provide information about the dog's preferences toward itself."
}
```

**initial / seed 55**，参考 Unknown

```text
{
  "answer": "Unknown",
  "reasoning": "The statement 'The dog likes the dog' is not directly addressed by any of the rules or facts provided. None of the rules or facts provide information about the dog's preferences towards itself."
}
```

**late2 / seed 44**，参考 Unknown

```text
{
  "answer": "Unknown",
  "reasoning": "The statement 'The dog likes the dog' is not directly supported or contradicted by the given rules and facts. None of the rules provide information about the dog's preferences toward itself."
}
```

**late2 / seed 55**，参考 Unknown

```text
{
  "answer": "Unknown",
  "reasoning": "The statement 'The dog likes the dog' is not directly addressed by any of the rules or facts provided. None of the rules or facts provide information about the dog's preferences towards itself."
}
```

**early2 / seed 44**，参考 True

```text
{
  "answer": "Unknown",
  "reasoning": "The statement 'The dog likes the dog' is not directly supported or contradicted by the given rules and facts. None of the rules provide information about the dog's preferences toward itself."
}
```

**early2 / seed 55**，参考 True

```text
{
  "answer": "Unknown",
  "reasoning": "The statement 'The dog likes the dog' is not directly addressed by any of the rules or facts provided. None of the rules or facts provide information about the dog's preferences towards itself."
}
```

**fresh3 / seed 44**，参考 True

```text
{
  "answer": "Unknown",
  "reasoning": "The statement 'The dog likes the dog' is not directly supported or contradicted by the given evidence. The facts and rules provided describe relationships between the bear, cat, and dog, but none explicitly state whether the dog likes itself."
}
```

**fresh3 / seed 55**，参考 True

```text
{
  "answer": "Unknown",
  "reasoning": "The statement 'The dog likes the dog.' is not directly addressed by any of the rules or facts provided. While there are facts about the dog liking the bear and needing the bear and the cat, there is no information about the dog's feelings towards itself."
}
```

**late3 / seed 44**，参考 True

```text
{
  "answer": "Unknown",
  "reasoning": "The statement 'The dog likes the dog' is not directly supported or contradicted by the given rules and facts. None of the rules provide information about the dog's preferences toward itself."
}
```

**late3 / seed 55**，参考 True

```text
{
  "answer": "Unknown",
  "reasoning": "The statement 'The dog likes the dog' is not directly addressed by any of the rules or facts provided. None of the rules or facts provide information about the dog's preferences towards itself."
}
```

**early3 / seed 44**，参考 True

```text
{
  "answer": "Unknown",
  "reasoning": "The statement 'The dog likes the dog' is not directly supported or contradicted by the given rules and facts. None of the rules provide information about the dog's preferences toward itself."
}
```

**early3 / seed 55**，参考 True

```text
{
  "answer": "Unknown",
  "reasoning": "The statement 'The dog likes the dog' is not directly addressed by any of the rules or facts provided. None of the rules or facts provide information about the dog's preferences towards itself."
}
```

## 解释边界

无历史时也错，说明旧回答并不是该次错误出现的必要条件；同题完整证据不变而回答改变，说明本组采样对上下文敏感，不证明模型内部机制。早给与晚给的旧回答不仅可能答案不同，解释也可能不同。四道可判定题、一个负对照、两个种子，不用于估计总体正确率或讨论因果。design.json 保存证据、参考及一条证明；outputs.jsonl 保存全部原文；run_config.json 记录实际设备映射。
