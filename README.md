# AI Research Harness v1.0

个人 AI 科研工作流，面向计算机视觉、强化学习、无人机导航和具身智能。用文献证据、实验协议和独立复核记录研究过程。研究方向和最终结论由作者决定。

## 日常调研

已安装个人技能时，直接在 Codex 新会话里说下面这句即可，无需建目录。

> 用 $ai-research-harness 调研【主题】，核对原文，给我结论、出处和争议点。没有拿到全文的单独列出。

## 创建一个长期课题

需要 Python 3.11 或更高版本。核心工具只使用标准库。克隆后在仓库根目录运行以下命令，目标目录应当尚不存在。

~~~powershell
python -I -X utf8 Research-Lab/lab.py new ../Nav-Lab
python -I -X utf8 ../Nav-Lab/lab.py check
~~~

如果已有代码仓库，改用下面的初始化命令。将示例路径换成实际项目路径。

~~~powershell
python -I -X utf8 Research-Lab/lab.py new ../DroneRL-Lab --source ../DroneRL
~~~

在 Codex 中打开新建的研究目录。源仓路径仅用于定位。模板仓库不保存课题的 project.json、论文、实验日志或会话。

> 使用 $research-gates。先读 AGENTS.md 和当前研究状态，围绕【问题】推进【阶段】。列出证据、未知和下一步，只执行已授权的工作。

## 目录

|入口|用途|
|---|---|
|[使用说明](Research-Lab/README.md) · [工作流手册](Research-Lab/workflow.md)|全文证据、假设生命周期、实验有效性、主张审计、论文修订|
|[九个角色](Research-Lab/.codex/agents) · [项目技能](Research-Lab/.agents/skills/research-gates/SKILL.md)|按需分工与最小上下文交接|
|[个人技能](ai-research-harness/SKILL.md)|可选。复制 ai-research-harness 到个人 .agents/skills 目录。已有同名技能时先比对版本|
|[工具选型与来源](选型与来源.md)|候选工具、许可、依赖与版本快照|
|[项目验收](workflow-tests.txt) · [配对实验验收](verification.txt)|合成数据的离线测试记录|

## 复验

在仓库根目录使用全新测试目录。测试包含模拟的作者确认、独立会话回执和故意触发的拒绝用例，不代表真实模型评审或真实科研结果。

~~~powershell
python -I -X utf8 Research-Lab/selftest.py ../lab-test
python -I -X utf8 verify.py ../paired-test
~~~

写作和审稿使用不同的新会话。交接包限制传递的字段，不能隔离同一账户的系统权限。预算依赖填报。实验检查器适用于双臂配对设计，其他设计请单独制定统计方案。

## 第三方材料

单篇阅读卡取自 [UCL-ERL/skills](https://github.com/UCL-ERL/skills/tree/2a98a75131f0db31aeda167407dd93e19dca4f2e)，保留[原 MIT 许可证](Research-Lab/tools/UCL-LICENSE.txt)。
