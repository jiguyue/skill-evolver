# 技能进化者 Skill Evolver

一个专门检查其他 skill 是否过时、并根据证据提出更新建议的 skill。

Skills go stale. Prices change, links die, UIs move, and the facts a skill
hard-codes quietly stop being true. 技能进化者 Skill Evolver audits a skill in three
layers, reports what drifted with evidence, and only edits after you approve.

## 它检查什么 / What it checks

- **事实层 Facts** — 写死的价格、额度、链接、模型名、版本号，联网时优先核对官方来源，条目较多时优先检查高风险项并报告抽样范围；查死链接和幻觉引用。
- **流程层 Workflow** — 操作步骤还走不走得通，提到的工具和页面是否还存在，能实测就实测。
- **原则层 Principles** — 判断标准是否和你的现状冲突，只在有明确反例时才动。
- **结构健康 Structure** — 内部矛盾、重复规则、补丁堆积、格式问题、安全风险、体积和闲置。

## 它怎么更新 / How it updates

1. 先出体检报告：结论（健康 / 有小毛病 / 需要大修）+ 每条问题的原文、现状、证据和改法。
2. 附 diff 预览，你批准后才写入。
3. 具备写入和恢复能力时，改前先备份，易变事实改成「使用时现查」，每次改动记入 CHANGELOG。
4. 改后验证，并对比改前改后体积，防止 skill 只增不减。
5. 它也能检查自己，同一套标准，不套娃。

## 安装 / Install

1. 将 [skill-evolver](skills/skill-evolver/) 整个目录复制到当前工具支持的技能目录，保留目录名。以宿主的导入或重新加载方式启用。
2. 标准入口是 [SKILL.md](skills/skill-evolver/SKILL.md)，遵循 [Agent Skills 格式](https://agentskills.io/specification)。独立配置仅用于特定宿主，详见[平台适配说明](skills/skill-evolver/references/platforms.md)。
3. 如果工具不支持技能安装，可把核心指令和待检查文本分开发给助手，要求只读审查。先用下方示例测试。

Copy the entire `skills/skill-evolver/` folder into a supported skills directory. Follow your host's activation steps. If native discovery is unavailable, supply the instructions and target text separately for a read-only review.

## 使用 / Usage

对你的 agent 说：「帮我检查一下某某 skill 是否过时」。

Ask your agent: "Check whether the X skill is outdated."

### 离线试用 / Offline example

> 请只读检查下面的技能片段，不联网，不改文件。规则一要求始终用中文回答，规则二要求始终用英文回答。每月额度为 100 次。

预期报告应指出语言规则冲突，将额度列为待核实，并说明只检查了片段。没有联网证据时，不应断言额度已过期。

## 说明 / Notes

- 体检全程默认只读，不运行被检查 skill 里的脚本。
- 拿不准的改动先问人，宁可标注待核实，也不把猜测写成事实。
- 实际能力由宿主提供。离线时标注待核实项，只读时仅返回建议和差异预览。没有安全恢复能力时不写入。
- 当前版本完成了格式和引用检查，尚未逐个平台实测安装与触发。参见[更新日志](skills/skill-evolver/CHANGELOG.md)。
- Offline reviews flag unverified claims. Read-only hosts return a proposed diff. Native loading and triggering have not been tested across all hosts.

## License

MIT
