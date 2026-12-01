# Qwen3-8B：ProofWriter 原始完整题面小测

抽样框：官方 OWA/depth-2 开发集本地前 327 个理论。排除先前用过的理论，每题不同理论；按标签和可判定深度分层，各问一次。不是全量官方评测。
输入为原 theory 原顺序及原问题，复用之前的任务说明和 JSON 格式，不传阶段、历史或证明；权重和采样参数见 manifest.json。仅在 GPU 3、BF16、非 thinking，部分权重在 CPU。

|条件|正确 / 总数|预测 True|预测 False|预测 Unknown|不可解析|
|---|---:|---:|---:|---:|---:|
|全部|20/27|7|7|13|0|
|True|6/9|6|1|2|0|
|False|6/9|0|6|3|0|
|Unknown|8/9|1|0|8|0|
|可判定，深度 0|6/6|3|3|0|0|
|可判定，深度 1|4/6|1|4|1|0|
|可判定，深度 2|2/6|2|0|4|0|

严格 JSON 合规：27/27。主分数接受无歧义的 JSON 布尔答案；不可解析计不正确。Unknown 的原 QDep 不当作可证明深度。

## 逐题

|源 ID|问题|原标签|模型|
|---|---|---|---|
|RelNeg-OWA-D2-874/Q11|The squirrel is not green.|Unknown|True|
|AttNoneg-OWA-D2-634/Q5|Fiona is young.|True|True|
|RelNeg-OWA-D2-2051/Q7|The bear is not big.|Unknown|Unknown|
|AttNeg-OWA-D2-566/Q12|Dave is red.|Unknown|Unknown|
|RelNoneg-OWA-D2-243/Q4|The dog does not visit the tiger.|False|False|
|AttNoneg-OWA-D2-650/Q1|Harry is kind.|True|True|
|RelNeg-OWA-D2-240/Q11|The squirrel does not need the tiger.|Unknown|Unknown|
|RelNeg-OWA-D2-1650/Q1|The mouse does not chase the cat.|True|True|
|AttNeg-OWA-D2-717/Q8|Anne is cold.|Unknown|Unknown|
|AttNoneg-OWA-D2-102/Q5|Dave is rough.|True|True|
|RelNoneg-OWA-D2-1745/Q3|The bald eagle likes the bald eagle.|True|Unknown|
|AttNeg-OWA-D2-1815/Q8|Harry is smart.|Unknown|Unknown|
|AttNoneg-OWA-D2-209/Q3|Gary is white.|True|False|
|AttNoneg-OWA-D2-723/Q2|Harry is not big.|False|False|
|RelNoneg-OWA-D2-1794/Q4|The rabbit does not visit the lion.|False|False|
|RelNoneg-OWA-D2-1272/Q12|The dog chases the dog.|Unknown|Unknown|
|AttNoneg-OWA-D2-1576/Q5|Charlie is furry.|True|Unknown|
|RelNoneg-OWA-D2-639/Q8|The mouse visits the dog.|Unknown|Unknown|
|AttNoneg-OWA-D2-1715/Q4|Bob is not kind.|False|False|
|AttNeg-OWA-D2-644/Q6|Harry is not young.|False|Unknown|
|AttNeg-OWA-D2-2276/Q1|Bob is quiet.|True|True|
|RelNeg-OWA-D2-57/Q7|The cow does not visit the cow.|Unknown|Unknown|
|AttNoneg-OWA-D2-1387/Q3|Dave is quiet.|True|True|
|AttNoneg-OWA-D2-36/Q6|Erin is not furry.|False|Unknown|
|AttNeg-OWA-D2-738/Q2|Bob is not blue.|False|False|
|RelNeg-OWA-D2-897/Q2|The cat is not young.|False|False|
|AttNeg-OWA-D2-1690/Q6|Charlie is not quiet.|False|Unknown|
