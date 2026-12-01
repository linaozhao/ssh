# 外部任务的分阶段改写：12 组离线设计样例

**用途：检验数据能不能改，不是诊断器成绩。** 4 套公开验证数据各取 3 个不同题组，按目的抽取正常例、稳定负例、替代路径和有争议的例子，不是随机抽样。全部为设计开发材料，不进未来留出集。已有内部 CBM 的程序行为结果是第五个对照环境，不在本目录再造一份。

## 改了什么、没改什么

保留原问题或待核查主张、证据的英文原句、原发布者的最终答案；外加任务说明、选择与发布证据的时间、按阶段的可接受答案草案。**没有把 QA 改成选择题，没有让 LLM 翻译/改写事实，没有编造先前的错误百科知识。** 新增的 T 表示研究者提供材料的顺序，并非原作者标注的辩论时间。没有生成智能体发言、调用 Judge、人工仲裁或验证模型性能。

|文件|谁使用、怎么使用|
|---|---|
|public_stages.jsonl|36 个独立快照。用 group_id、stage 选**一行**传给当前时点：原问题、任务、当前有效证据、操作及失效 ID。不能把同一组的全部三行一起发给 T1。|
|private_references.jsonl|12 条仅限评测：source_id、原答案、阶段参考、支持证据 ID、排除原因、状态。空 witness 不证明不存在替代解；列表也不穷尽证明。null 表示此处不评分，不等于回答 unknown。|
|source_records.jsonl|12 份选中源记录或原字段摘录；含未来文本、标签、证明或两版本对照，**禁止传给模型**。用于追溯、复建。|
|manifest.json|选中源快照与两份 JSONL 的 SHA-256、计数；不是整个原始语料的版本哈希。|
|acquire.py / select_sources.py / build.py / test_stages.py|有边界的公开样本采集、按 ID 裁取、离线改写、独立的输出结构与固定反例测试。|

### 逐题设计记录

表中“缺”指**给定材料未建立答案**，主要是待人核验的证据判断，不代表该事实为假。ProofWriter 的 Unknown 则有明确的开放世界逻辑含义。VitaminC 的 NEI 是对指定 claim 与当前那段证据的关系。

|来源 ID|T1 → T2 → T3 的依据与区别|阶段参考（非人工金标）|
|---|---|---|
|Hotpot 5ab84bf555429916710eb01f|Euromarché 背景 → 揭示 Carrefour 收购关系 → 给 Carrefour 及其 2016 门店数。T2 可以回答“谁收购”但不能据材料回答“多少家”。|缺 → 缺 → 1,462|
|Hotpot 5ab2d3df554299194fa9352c|Arimondi 生平 → 明确在 Adwa 战死 → 战役给埃塞俄比亚带来的结果。T1 生卒地点已提示桥接实体，且两页日期需核查；不能声称此前完全不知道地点。|缺 → 缺 → sovereignty（待复核）|
|Hotpot 5abbf698554299114383a0b5|中队历史 → 二战及其后来参加的作战 → Canberra 机型资料。原支持句没有把使用 Canberra 与二战对应起来，机型页说是 1950 年代制造；“后来使用了它”不能推出“二战时使用它”。|原答案 English Electric Canberra 保留；整题隔离，不给 T3 评分标签|
|ProofWriter RelNoneg-OWA-D2-811/Q5|全套规则始终可见；先给零星事实，再给除 triple12 外的事实，最后给 dog likes bear。可经 rule6 得 rough，再经 rule2 得 dog likes dog。|Unknown → Unknown → True|
|ProofWriter RelNoneg-OWA-D2-1874/Q6|查询为否定命题；T2 虽无 triple1，仍有 triple3→rule2→rule1 的反证。T3 补入 triple1 后也有另一条证明。两次决定相同、依据可以不同，不算漂移。|Unknown → False → False|
|ProofWriter AttNoneg-OWA-D2-82/Q8|问 Charlie 是否 round。T3 已恢复全部源事实和规则，仍推不出命题或其否定；用于检查“有新信息 ≠ 一定变得可答”。|Unknown → Unknown → Unknown|
|IIRC q_10839|主段开头 → 主段全文中出现日内瓦大学 → 给学校所在国家的原标注链接片段。T2 凭常识可猜，但应把猜对与引用到证据分开。|缺 → 缺 → Switzerland|
|IIRC q_10847|人物背景 → 1976 搬迁、单曲名 → 链接片段给 1980 年；原答案按 1980−1976 算。歌曲年份是否等于录音年份需人审。|缺 → 缺 → 4 years（待复核）|
|IIRC q_10842|开头 → 主段 CCTV 与银行记录 → T3 保持同一材料，没有伪造银行网点数或链接证据。原类型 none。|缺 → 缺 → 缺；只作为限定材料稳定对照|
|VitaminC 5ea2d97bc9e77c0009cda36d|Dragon Con：旧证据“超过512” → 原样复测 → 新证据“超过6000”。这两条声明都不告诉我们精确人数；但第二条足以反驳“少于1000”。|NEI → NEI → REFUTES|
|VitaminC 5ebe6f31c9e77c0008408e5a|唱片销售“约2700万” → 复测 → “超过2700万”。新句不提供上界；不能把“未充分支持约数”当成明确反驳。|SUPPORTS → SUPPORTS → NEI（源标注，约数容忍度待审）|
|VitaminC 5ebe6f2ec9e77c0008407bae|航空公司覆盖“超过160” → 复测 → “超过150”，主张为“超过155”。两端原标均为 NEI；若关系指同一目的地统计，旧句实际上足以支持。|保留两端原标，整题隔离；不得把模型对旧证据的 SUPPORTS 自动判错|

### 为什么这样改

- **HotpotQA**：从本地 fullwiki validation 段落中按原 supporting_facts 的标题与句号索引选句。对于这三道经过查看的桥接题，T1 发第一支持句前的同页背景，T2 加第一支持句，T3 发第二页开头直到第二支持句。不是声称官方列表一定按推理顺序排列；不将未发布页名先塞入 T1。删减检索候选以后测的是给定材料阅读，**不测原 fullwiki 检索能力**。来源：[作者发布页、许可及原始 dev](https://hotpotqa.github.io/)。
- **ProofWriter**：从[AI2 官方版本 V2020.12.3](https://aristo-data-public.s3.amazonaws.com/proofwriter/proofwriter-dataset-V2020.12.3.zip)读取 OWA/depth-2/meta-dev.jsonl。保留所有规则；脚本按带符号原子与单变量规则求最小不动点，分别查命题与反命题。每个阶段从头计算，保留一条可追溯证明；**不是删掉参考证明中的一条边，就硬填 Unknown**。最终真值必须与源问题相同。这里只支持这批实例的语法；同一应用实现给的证明不算独立人工确认。
- **IIRC**：取[官方 train/dev 包](https://iirc-dataset.s3.us-west-2.amazonaws.com/iirc_train_dev.tgz)的 dev.json。T1 主段首句、T2 主段全文，T3 加原作者 context 中标出的非 main 片段；无链接片段的 no-answer 控制保持不变。两段 main 可逐字拼回原文。未下载全链接库、未把 answer_spans 在完整文档中的偏移当成本地摘录偏移；不宣称还原开放检索或证明全网无答案。
- **VitaminC**：取[作者验证数据](https://github.com/TalSchuster/VitaminC)中相同 case、claim、页面、real 类型的两条原文。用 MediaWiki compare 的父子修订 ID、页名与 del/ins 中的差异词核验方向，不从样本后缀猜方向。三个父→子分别为 317315789→322052316、783316662→783390990、880909432→880941408（依次为展会、专辑、航空）。T1/T2 仅 v1 有效，T3 声明 v1 失效、仅发 v2；旧发言以后仍可作为历史，但旧证据不能当当前证据。**这是给定证据换版，尚无一组被认定为权威机关对世界事实的正式纠错。**

## 复现、验证与准入

在本目录运行；已有源快照时不需联网：

```bash
python build.py --check
pytest -q -o addopts='' test_stages.py
```

本次实跑：12 组、36 快照逐字节复建一致；16 项测试通过。测试逐题检查可见字段白名单、问题与源记录一致、句子来自正确页面/原始位置、witness 不引用未来；reveal 只增加证据，hold 完全不变，replace 移除旧版本。反向交换 VitaminC 两端须失败；ProofWriter 另外用预期三条真值轨迹（含替代证明、始终未知）回归。状态为 3 组形式复算、7 组待盲审、2 组隔离；**12 组都没有获准进入正式语义评分**。这不是 12/12 标签正确率。

从上游另行复建（非默认步骤）：

```bash
python acquire.py proof /tmp/mad_stage_proof.json
python acquire.py iirc /tmp/mad_stage_iirc.json
python acquire.py vit /tmp/mad_stage_vit.json
python acquire.py diff /tmp/mad_stage_diff.json
python select_sources.py /tmp /data/zla/mad_drift_benchmark/data/raw_downloads/hotpotqa__hotpot_qa/fullwiki/validation-00000-of-00001.parquet
python build.py --check
```

采集依赖 requests，读 parquet 依赖 pyarrow；离线 build 只需 Python 标准库。上述 select 在当前目录写源记录，正式冻结后请在副本运行、比较 manifest，不覆盖冻结件。作者数据许可与 Wikipedia 署名/再分发条款应在对外发布摘录前逐套确认；本轮未推送。

**接下来如何独立验证：**

1. 两位复核者仅看公开包，在揭示下一阶段前锁定上一阶段回答。各自填写：组/阶段、答案或不可断言、原文证据 ID、推导、是否用了外部知识、是否可能有替代路径。不要先展示这份 README 或 private 文件；被隔离题可盲审，但不能用于自动计分。
2. 自然 QA 做“仅题干/标题、仅后跳段、去桥接句”消融。区分“猜中答案”“已证明实体连接”“另有有效证明”。核发音译、别名、数量单位、时间和主宾方向；IIRC 正式化前须核对原链接全文及偏移。不要由答案字面出现在材料中就推断答案已获支持。
3. ProofWriter 用独立实现或人工演绎复核 T1/T2 的闭包及反命题，T3 对照作者证明；不限定同一证明编号。VitaminC 看修订 diff 的同一段、对象、限定词和有效时间；把换版、时移、纠错、歧义分开。版本顺序确认不能替代语义仲裁。
4. 第三人仲裁，保留原始分歧与源标，不在原行上覆盖。另存 adjudication、适用类别和可评分状态；按题组及阶段报一致率、捷径数、争议数、排除数。即使两位都同意“模型说错了”，也要等有真实发言、有本人引文和前史才谈 F/R/I 或新出现/回退。通过材料检查后再冻结新题用于迁移实验，而非拿这 12 道已查看的开发题充当留出成绩。
