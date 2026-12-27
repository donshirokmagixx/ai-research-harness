# 科研工作流与字段约定

一个研究问题对应一个独立目录，多个实验用 studies 下的不同子目录。项目只包含计划、必要的证据副本和可追溯引用。源仓、模型、训练环境及历史聊天留在原地。没有常驻进程和自动联网。角色是职责划分，默认在当前会话完成单项非独立工作。

## 目录与命令

|位置|用途|
|---|---|
|project.json、AGENTS.md|项目身份、源仓定位和常驻规则|
|.codex/agents、.agents/skills/research-gates|九份角色配置和五个按阶段读取的工作流|
|inbox/templates.json、inbox/|每次复制其中一个对象，填写后另存，如 P1.json。未用的条件字段可删|
|records/|按序号追加的 JSON 登记簿。每项含唯一 ID、UTC、前项及本项摘要。按 kind 形成文献库、假设表、失败记录、决策、经验、主张及修订史|
|papers/、evidence/|获准的原文摘记、推导、分析输出、失败日志等不可变副本|
|studies/|每个实验的计划、锁、配置、原始日志、成功运行和预算账本|
|tasks/|包的本地回执，含所用 ID、父会话标签和包摘要。原始包放在工作区外|
|manuscripts/、reviews/|分版保存的稿件和独立复核原始答复|

切到工作区后可在当前 PowerShell 使用以下短命令。函数不修改系统配置。

~~~powershell
function Invoke-ResearchLab { python -I -X utf8 .\lab.py @args }
Invoke-ResearchLab status
Invoke-ResearchLab record P1.json
Invoke-ResearchLab matrix
Invoke-ResearchLab check
~~~

ID 使用英文字母开头的 ASCII 字母、数字、短横线或下划线，不超过 64 位。记录统一 UTF-8。字段通常为非空文本，数组、布尔、区间见模板。record 参数相对 inbox。一次由一名负责人写入。提交失败退出非零，修正输入重试。status 和 matrix 核对记录链，不重读日志。check、record 和 pack 还会重验绑定文件及已归档运行。check 成功只证明已登记对象的相应检查通过，空库也能通过。检查不提供防恶意重写或删除末尾记录的保证。关键节点另行备份 head 及目录快照。错误记录用新 ID 追加勘误和 decision 说明取代关系，原文件不得覆盖。

## A · Literature Evidence Gate

候选例，可保存为 inbox/P1.json。

~~~json
{"kind":"paper","id":"P1","title":"Deep Reinforcement Learning at the Edge of the Statistical Precipice","source":"https://arxiv.org/abs/2108.13264","access":"abstract","question":"任务汇总指标是否会影响对算法排名的判断？"}
~~~

用 search 记录数据库、检索式、时间、筛选覆盖、停止理由。按 DOI 或主 arXiv 号去重。metadata、abstract、partial 仅用于排序和问题线索，禁止作为事实证据。正式阅读后用新 ID 如 P1v2 登记 full，并在 source 记录具体版本和原 ID。原文保留论文版本、页码、小节、公式号、图表号及对应含义；缺相应对象时明确“原文未提供”及核查范围，不能用摘要补齐。

full 补齐 method、formula、figures、experiment、conclusion，写清作者结论和真正成立的条件。另填 mechanism、conditions、contribution、baseline、limitation、reuse。matrix 比较研究问题、机制、条件、贡献。先考虑同协议复现、迁移、消融、失效边界和成本；与已有方法重合时收窄创新表述。来源缺口不等于新颖性证据。核心卡以 records 为准，配对工具的 papers.json 仅是早期精简格式，可留空，该工具会提示待补。两者不自动同步。

## B · Hypothesis Lifecycle

~~~json
{"kind":"hypothesis","id":"H0","topic":"Latency","state":"PROPOSED","statement":"在相同感知延迟下，学习残差能降低预测误差","scope":"仅限模拟器开发场景"}
~~~

沿用 topic 和 statement，按新 ID 追加状态。改变命题另开 topic。scope 说明人群、平台、工况、数据和限制。

|状态|登记依据与允许后继|
|---|---|
|PROPOSED|保留未经检验的想法。明确 prediction 和 falsifier 后到 TESTABLE|
|TESTABLE|可进入 PILOT 研究周期，证据暂缺也可到 INCONCLUSIVE|
|PILOT|周期内逐级开展实验。可到 INCONCLUSIVE，或凭本轮正式结果与作者决定到 SUPPORTED 或 CONTRADICTED|
|INCONCLUSIVE|写 reason，区分训练不足、实现错误、样本不足与效应不明。可回 TESTABLE 或重新进入 PILOT|
|SUPPORTED、CONTRADICTED|写 result 阶段 ID、verification 独立复核 ID、approval 决策 ID、reason 和 scope。可以回 TESTABLE 或 INCONCLUSIVE|

PILOT 表示进入实验周期，不代表已通过先导实验。不得把一次失效解释为整个研究方向被否定。区间还允许有价值的改进时，未检出效果通常不足以支持否定。

## C · Experiment Validity Gate

每级使用独立 study，绑定同一轮 PILOT 记录。各级 pass 表示这一级检查完成，不要求候选赢过基线。

|顺序|最低人工核查|
|---|---|
|correctness|坐标系、单位、张量形状、指标手算、固定输入、负对照|
|learnability|小批过拟合、梯度、训练参数清单、学习曲线与强基线复现|
|pilot|独立组数、方差、候选失效、预计消耗和正式样本量依据|
|formal|冻结协议、公平调参、独立评估、预设效应、区间及全部失败|
|generalization|事先界定的新场景、平台或分布，逐组结果、失效边界和迁移成本|

~~~powershell
python -I -X utf8 lab.py study S1
# 填写 studies/S1/plan.json。锁定后先登记 protocol，获准后才执行。
python -I -X utf8 tools/rh.py lock studies/S1
python -I -X utf8 lab.py record Protocol1.json
# 每个成功运行单独导入。示例文件名按实际替换。
python -I -X utf8 tools/rh.py add studies/S1 studies/S1/b1.json
python -I -X utf8 tools/rh.py audit studies/S1
~~~

计划及运行字段见 [配对手册](tools/paired-guide.md)。项目使用 lab.py pack 和本手册的主张审查流程，不用早期的四角色 pack。protocol 填 hyp、stage、study、预期效应 effect、控制变量 controls、独立性 independence、不确定性方案 uncertainty、调参和检查点选择 selection、失败处理 failure_rule。计划另含基线、主指标、步骤、共同种子、分组、预算和停止规则。已有结果回填必须 retrospective=true，不得升级为正式证据。不要改同一份锁定方案来补救失败。

每次异常、失败、取消和超时追加 failure，protocol、arm、seed 用字符串，file 指向 evidence/ 下独立日志，记理由、代价、教训与重试。用 lesson 补记长期经验。不要给缺失分数补零。成功运行按组和种子去重，重跑用新 study 保留旧记录。使用 usage.json 的 other_gpu_minutes 补记调参和失败成本。训练前检查余额，达到上限或失败标准即停止。不要因预算耗尽删除已获结果。

用 evidence 保存独立的分析报告文件，origin=experiment。stage 绑定 protocol、evidence 数组、全部 failure_ids 和 failures 解释。outcome 选 pass、fail 或 uncertain。pass 需至少一对结果，leakage、fairness、evaluation 均写 checked 前须真正检查。正式与泛化阶段还要求完整配对、独立组数、充分训练、training=adequate、已核用量、independent_set、interval_method 和数值 low/high。按预注册分析估计区间，记录单位和置信水平。报告保留阶段统计、全部运行指纹和限制。冻结或部分训练只支持本条件观察。不得用相邻帧冒充独立航次。独立评估集由人核查，不能直接把开发集改名充当测试集。盲集只能按授权处理。

这是双臂、单主指标、同训练步数与共同种子的专用检查器。纯理论、单元测试或不满足该设计的实验单独用 evidence 保存原始依据及局限；不可虚构另一臂或种子以通过检查。更复杂的研究需按实际设计另做统计分析。

## D · Claim-Evidence Audit

claim 的 category 取 fact 事实、hypothesis 假设、plan 计划、speculation 推测、observation 条件观察、conclusion 正式结论。每条写 text 和 scope。事实、观察及正式结论必须有 refs 数组。核心主张逐句追溯到 full 卡、含定位的推导或外部原始证据、归档的实验阶段。evidence 的 origin 可为 theory、external、experiment、other；必须有 file、locator、scope。针对自己实验的正式结论必须经 stage，不得用 external 绕过。verification 只是复核意见，不是直接事实来源。

conclusion 需 counterevidence、approval。每条实验阶段引用还需 verifications 映射，例如 {"R4":"V4"}。先在阶段封存后按相应协议导出 verifier 包，回收新会话原始报告再登记 verification。协调者逐项对比复算结果，分歧未解时保持 observation 或 INCONCLUSIVE。完整列出无收益、反向、失败、缺失和未复现的结果。不要只引用最佳种子。

用 decision 记录研究方向、确认和放弃理由。模型建议只允许 authority=suggestion。作者确认仅据本人明确回复登记 authority=author、choice=approve、subject 和 receipt，后者写可回查的确认日期和原话位置，不记录私人聊天全文。假设终态和正式主张先给作者展示拟用 ID、精确文本、适用范围和反证，再将决定指向该 ID。论文主线的 subject 用已登记的 story ID。脚本校验字段和引用，不能鉴别身份或代签。

## E · Academic Narrative Writing

1. 先把证据冲突和缺失列给作者。story 用中文写 question、gap、insight、mechanism、results，附 paragraphs 中文段落目的数组和 claims 有序 ID 数组。按科学问题展开，不按开发过程排列。无法解释的结果保留原意。
2. 作者确认 story 后才生成 writer 包。起草时每项主张就地标记，如 [[C1]]。量化差异写清对象、单位、样本、指标、对照和不确定性。把实现迭代留在日志，删除空泛术语、堆叠免责声明和无证据的领先表述。缺原文或原始结果时补证据，不能靠措辞补强。
3. 每版另存 manuscripts/v01.md 等。revision 绑定 story、approval、file 和相同的 claims 列表。逐段对比上一版，用 paragraph_check 说明段落作用与顺序，用 technical_check 核对数值、方向、引用、因果措辞和边界，用 changes 说明取舍。复查失败和反例未被删去才填 coverage=checked，一致才填 consistency=checked。脚本核对正文标记、版本摘要及批准关系，不判断语义。故事改变时新建 story 并重新请作者确认。
4. 作者自行核准匿名稿。reviewer 只接收去掉内部标记的稿件，保留文内正常引用。审稿结果保存 reviews/ 下不可变文件，review 写 task、独立 session、fresh=true、findings、severity、file。verification 类似但无需 severity。由作者对争议作决定，审稿员不直接改稿。逐条记录采纳或拒绝理由。

## 九个角色与交接

|角色键|逻辑角色|pack 所需 ID|输出|
|---|---|---|---|
|orchestrator|Research Orchestrator|无，仅登记摘要|优先级、范围、预算、验收条件|
|literature|Literature Agent|paper，可多项|核对原文和证据卡|
|ideation|Ideation Agent|paper，可多项|预测、替代解释与最小实验|
|designer|Experiment Designer|hypothesis，可多项|比较与停止标准|
|engineer|Experiment Engineer|protocol，可多项|复现和执行检查表|
|analyst|Evidence Analyst|单个 protocol|去标识数据重算和诊断|
|verifier|Independent Verifier|单个 protocol|不接收作者判断，独立复算|
|writer|Academic Writer|story 和对应该主线的 decision|正文与证据映射|
|reviewer|Independent Reviewer|一个 revision|匿名独立审稿|

~~~powershell
python -I -X utf8 lab.py pack verifier ..\V01 Protocol4 --session Coordinator01 --minutes 15 --tokens 5000
python -I -X utf8 lab.py pack writer ..\W01 Story1 AStory1 --session Coordinator01 --minutes 20 --tokens 6500
python -I -X utf8 lab.py pack reviewer ..\R01 Rev1 --session Coordinator01 --minutes 15 --tokens 5000
~~~

这些数值仅为命令示例。包目录必须全新，在研究区和源仓以外，最好另用无父级项目指令的中立目录。task.json 给出职责、允许动作、时间、Token 和交付标准，input.json 是字段白名单。内部 tasks 回执不要外发。先检查自由文本、身份线索、批注、隐藏提示、敏感文件名和引用。若有污染，重新脱敏和生成新包，不复用旧会话。

**独立操作顺序**：协调者导包 → 新开无作者记忆的会话，仅打开该包 → 输入“只读 task.json 与 input.json，按任务答复，缺证据明确说明” → 将原始回复存为独立文件 → 负责人登记回执、核对矛盾和成本。新会话标签使用不同的英文短 ID，禁止 resume、继承历史、复制作者辩护或打开原工作区。无法确认记忆与工具边界时仅记普通复核。目录隔离不提供权限沙箱；有保密需要时使用隔离账户或受限环境。项目 TOML 角色继承父级能力，独立审稿或重要验证不得仅靠同一对话内切换角色。

导出包默认只读、离线。文献检索、实验执行、读取原始日志另按用户授权在相应环境进行。纯测量包只能复算给出的 A/B 匿名分数和缺配对情况，不能证明原始日志真实或实现正确。重要任务在新环境另给最少脱敏原始材料和检查脚本并记录来源，必要时复现。若未完成原始复核，在 findings 明示。未经核验不得升级为已验证事实。

## 模型、开销与边界

默认沿用当前可用模型，避免依赖某个订阅、硬编码模型或修改配置。协调、检索、工程用 medium；假设、设计、分析、独立复核、写作与审稿用 high。简单计算由 Python 完成。先查已有 ID 和证据，只给能改变决策的任务预算。可按信息量选择更经济的可用模型做批量抽取；高风险结论用能力更强的可用模型并交作者裁决。任务书中数值是软预算，不自动调用模型、扣费或强制终止进程。

本机若明确授权 DSH，可用 agent-router 对经过脱敏的单项任务派发。按其说明检查目录、技能可见性、模型与回执，禁止递归、静默重试和跨角色续接。首次优先用于可独立复验的字段整理。授权后用当前可用模型执行；任务失败先查原任务状态。无需外派时本地运行。未重新验证可用性时，不应假定账户、额度或后端模型在线。
