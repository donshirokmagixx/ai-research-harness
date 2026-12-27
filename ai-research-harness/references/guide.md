# 从一个问题到可审计的结果

本机 PowerShell 可以从任意研究工作区运行。命令中 study 换成新目录名。脚本使用 Python 3.11+ 标准库，不联网，不训练，不读取盲集内容。每项研究对应一个主指标、两臂、一个训练条件。各命令独立调用。init 和 pack 拒绝覆盖目录。

~~~powershell
$rh = "$HOME\.agents\skills\ai-research-harness\scripts\rh.py"
python -I -X utf8 $rh init study
~~~

## 一　先决定值得读什么

在 study/search.md 记下问题、数据库、日期、同义词、纳排原因、待补全文和停止理由。先用已有资料和一次聚焦检索，再追最近邻的引用与反向引用。按 DOI 或 arXiv 主号去重，保留版本。对相同数据或同一实验多篇论文合并计数。连续检索只重复已有机制且决策不会改变时停止并说明覆盖盲区。未获准外发的项目细节不送云端。Undermind 先 orientation、选择 workspace，再查元数据和可用全文，付费深搜及上传需符合授权。无全文保留候选。

按 paper-template.json 在 papers.json 数组逐条登记。access 用 full、partial、abstract 或 metadata。full 要求方法与结果位置、任务、对照、指标、发现、局限、关系及下一对照。用 relation 标明直接、部分、背景或反证，程序只查字段，必须回原文验证。综述只用作索引时保留背景标签。真实示例见 [Agarwal 等](rl-card.json)，流程参考 [UCL 阅读卡](reading-card.md)。papers 不依赖实验，适合纯文献任务。

~~~powershell
python -I -X utf8 $rh papers study
~~~

例如研究无人机时延补偿，已有工作也预测未来位姿，把“首次预测”删去。改问同样观测、算力和预测时域下，学习残差能否优于恒速度外推，增益是否只来自一个航次。设置零延迟负对照、等参消融，报告尾部延迟与失败率。重合会改变主张和基线，复现、失效边界、负结果和部署代价均可形成贡献。

## 二　先写实验计划，再看结果

编辑 plan.json。question、mechanism、nearest、difference、falsifier 分开写。metric 配 unit、direction 取 min 或 max、meaningful_delta 填有实际意义的正差值。train/dev 用独立来源 ID，按航次、场景、对象或机器人划分后再切窗口。sealed_ids 仅用已经获准的匿名登记号，没有则留空并注明未核，绝不为填表打开盲集。归一化与特征学习只拟合训练集。检查近重复、相邻窗口重叠、预训练来源及同场景穿越。

data_version 记录清单摘要，preprocess 和 evaluation 写版本、划分及指标口径，tuning_budget 写各臂搜索资源和选择规则。训练步数 steps 正整数，full、partial、frozen 分开立项。stop_rule 定义检查点、曲线稳定和停止条件。预先选共同 seeds，min_pairs 至少 2 仅为工具下限，min_groups 指开发独立组数。precision_reason 写目标精度、先导方差和样本量依据。小样本只能检查可行性。GPU 分钟、总墙钟分钟、token 上限均填正数，CPU 实验登记实际 GPU 用量为 0。上限按本阶段授权填写，不预设具体预算。

~~~powershell
python -I -X utf8 $rh lock study
~~~

lock 固定原始字节和 UTC 时间。改动含换行都会触发阻断，变更设计另开目录并登记理由。已有结果的回填要在 question 标注回顾性，不能称为预注册。每次启动前核对余额、预估最坏成本、授权与停止条件。先做最小冒烟，若基线复现失败或出现泄漏优先修复。冻结探针只回答当前表示是否可用，比较短训与充分训练的学习曲线、有效梯度和训练参数量。训练不足、崩溃和超时全部留档，不能只选择完成的种子。

## 三　导入与复核

复制 run-template.json 为 study/b1.json。arm 用 baseline 或 candidate，plan_sha256 取 lock 输出，seed 属于计划。原样填写计划中的可比字段，记录实际 score、steps、converged、gpu_minutes。code 写提交和脏补丁摘要，config 写超参文件及指纹，command 写可复现命令，environment 写依赖锁、驱动和模拟器版本，hardware 写设备，checkpoint 写来源和哈希。log 指向 study 下独立、脱敏的原始日志副本，文件名只含英文数字下划线连字符及 .log/.txt/.json 后缀。失败没有有效分数时在 failures.md 记录种子、原因、资源和日志，保留缺配对标志。不要填零。usage.json 手工更新累计 tokens、wall_minutes，未计量时明确写入交接说明，不能把初始零作实测。other_gpu_minutes 填未计入成功记录的失败与调参 GPU 分钟，核准全部消耗后才把 verified 设为 true。

~~~powershell
python -I -X utf8 $rh add study study/b1.json
python -I -X utf8 $rh audit study
~~~

运行记录以组别和种子排重，成功导入后检查记录与日志 SHA-256。BLOCK 退出非零表示格式、完整性或可比性错误。受限返回 JSON 与退出码 0，自动化必须检查 flags。pairs 每行依次为种子、基线、候选、正向增益，越小越好的指标用基线减候选。median_gain 为已配对差值中位数。每对过阈值仅作保守提示。计算前先手动重算日志分数、查基线强度、调参次数和共同随机数是否真的配对。日志哈希无法证明填报正确，锁文件也不抵抗人为重写。

按主张选择推断单位。按种子配对只估计固定开发集的训练随机性。要推到新航次，保留逐航次与逐种子结果，按采样设计估计区间，检查逐航次剔除后的方向。不要把帧当独立飞行。多任务 RL 另看各任务、分层区间和 IQM。事后多次挑指标只作探索。区间跨越有价值的正负效应时报告不确定。排除实际有用增益需充分精度和预设界值。脚本不做显著性检验，也不批准解封。离线、仿真、实机证据分别报告。

## 四　交接和成稿

~~~powershell
python -I -X utf8 $rh pack study reader handoff-read
python -I -X utf8 $rh pack study runner handoff-check
python -I -X utf8 $rh pack study writer handoff-write
python -I -X utf8 $rh pack study reviewer handoff-review
~~~

reader 仅收到文献身份，离线时需要另给获准全文。runner 只检查协议，writer 获得筛选字段、全文卡和配对摘要。先把去身份、去批注、去隐藏提示的完整稿件写入 draft.md 再生成 reviewer 包。逐字检查包，尤其自由文本和链接。每个包在独立空白会话打开，提示“只读 TASK.md 和 input.json，按任务返回答复”。禁用相关项目记忆和不需要的工具。不能确认上下文或文件访问边界时注明普通复核。强隔离要用独立账号或受限环境。跨角色不 resume，不复制全局 steering，不允许两个写入者共用文件。

Codex 维护决策和验收。仅明确授权 DSH 且检查了可信目录、父级规则和材料后，由 agent-router 使用新任务执行单项低成本核查。以下仅示例，不自动执行。

~~~powershell
$r = "$HOME\.codex\skills\agent-router\scripts\route.py"
python -I -u $r dsh --cwd (Resolve-Path handoff-check).Path --timeout 180 --task '仅读 TASK.md 和 input.json。列公平性缺口和字段依据，不写入、不联网检索、不再委派。'
~~~

保留任务号、实际模型、状态、证据及未完成项。超时先 status / collect，不自动重派。任务用不到 DSH 时直接本地处理。写作时按需选 natural-academic-writing 或 anti-defensive-writing，审稿会话按需选 peer-review。写清“在哪个任务、什么条件、相对谁、变化多大、证据在哪、什么仍未知”。避免开发顺序、无证据形容词、回答假想质疑。审稿先独立复述主张，再给具体段落、反例和最小修复。由负责人逐条记采纳、拒绝及理由，数据未支持时收窄主张。每次交接只写目标、证据路径、已核项、未知、成本和下一决定。
