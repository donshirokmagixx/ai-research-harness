# Research Lab · AI Research Harness v1.0

**从 GitHub 克隆后，先按下方命令创建课题，再在 Codex 打开新目录。** 已含九个按需使用的角色、一个项目技能和本地记录工具。每个课题各建一份。要求 Python 3.11+。可离线使用，所有命令在本文件所在目录运行。

## 在其他项目使用

例如已有源码 E:\Projects\Nav。下面命令仅在目录存在时使用，把路径替换为你的真实路径。第二个参数为希望创建的全新研究目录。源码和工作区互为独立目录。

~~~powershell
python -I -X utf8 .\lab.py new "E:\Research\Nav-Lab" --source "E:\Projects\Nav"
Set-Location "E:\Research\Nav-Lab"
python -I -X utf8 .\lab.py check
~~~

还没有代码时省略 --source。无需 Git 初始化，无需 pip。new 只复制固定名单中的工具、文档和配置，生成新项目 ID，不读取源码内容，不复制原课题的记录、论文、任务包、记忆或会话。不会合并到已有目录。若研究工作区已存在，直接打开继续，不要重复 new。已有科研资料可按授权逐项登记，并保留原件。

在 Codex 打开新建的 Nav-Lab 目录，发这一句即可。

> 使用 $research-gates。先读 AGENTS.md 和项目状态，围绕【问题】做【本阶段】。只读获准材料，登记证据和未知，说明最小下一步，不训练、不外发。

若项目角色或技能没有自动显示，直接指定“按当前目录 AGENTS.md、.agents/skills/research-gates/SKILL.md 和对应 .codex/agents 文件执行”。不要为触发发现而更改全局信任或权限。源码路径只用于定位，跨目录权限、源仓约定和用户授权仍适用。

## 日常入口

|工作|指令或文件|
|---|---|
|恢复现场|python -I -X utf8 lab.py status|
|查看全文证据矩阵|python -I -X utf8 lab.py matrix|
|登记新记录|从 [模板](inbox/templates.json) 取一个对象，另存 inbox/P1.json，再运行 python -I -X utf8 lab.py record P1.json|
|检查记录及工件|python -I -X utf8 lab.py check|
|阶段、证据、作者确认、上下文交接|[工作流手册](workflow.md)|
|复现双臂实验|[原配对实验说明](tools/paired-guide.md)，当前项目优先按工作流手册调用 tools/rh.py|
|只查原文示例|[已核论文示例](tools/rl-card.json)，属原工具精简格式，升级为核心卡前须补齐字段|

**一次只做当前阶段。** 例如“只登记候选和缺失全文”“把这个想法记成 PROPOSED，不替我选方向”“检查这批运行的训练充分性和漏报失败”“先给中文故事大纲，等我确认后再写正文”。

## 安装与回滚

本目录就是安装单元。当前版本不会改原项目、全局配置、模型权重和 DSH。复制或恢复时保留隐藏目录 .agents 和 .codex。停用时关闭会话，把整个独立工作区归档，另存外部交接包和重要记录。若要撤回之前安装的个人 ai-research-harness，可将其单独移出用户 .agents/skills，项目仍可用本地脚本。无需卸载其他技能。不要删除唯一一份实验材料。
