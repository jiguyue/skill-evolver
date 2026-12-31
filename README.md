# 技能进化者 Skill Evolver — 技能进化者 Skill Evolver

一个专门检查其他 skill 是否过时、并提出有证据更新的 skill。

Skills go stale. Prices change, links die, UIs move, and the facts a skill
hard-codes quietly stop being true. 技能进化者 Skill Evolver audits a skill in three
layers, reports what drifted with evidence, and only edits after you approve.

## 它检查什么 / What it checks

- **事实层 Facts** — 写死的价格、额度、链接、模型名、版本号，逐条联网核对官方来源；查死链接和幻觉引用。
- **流程层 Workflow** — 操作步骤还走不走得通，提到的工具和页面是否还存在，能实测就实测。
- **原则层 Principles** — 判断标准是否和你的现状冲突，只在有明确反例时才动。
- **结构健康 Structure** — 内部矛盾、重复规则、补丁堆积、格式问题、安全风险、体积和闲置。

## 它怎么更新 / How it updates

1. 先出体检报告：结论（健康 / 有小毛病 / 需要大修）+ 每条问题的原文、现状、证据和改法。
2. 附 diff 预览，你批准后才写入。
3. 改前自动备份，易变事实改成「使用时现查」，每次改动记入 CHANGELOG。
4. 改后验证，并对比改前改后体积，防止 skill 只增不减。
5. 它也能检查自己，同一套标准，不套娃。

## 安装 / Install

把 `skills/skill-evolver/` 复制到你的 agent 的 skills 目录即可，
例如 Muse 的 `~/.claude/skills/`，或 Muse 的
`~/workspace/custom-skills/`。

Copy `skills/skill-evolver/` into your agent's skills directory,
for example `~/.claude/skills/` for Muse, or
`~/workspace/custom-skills/` for Muse.

## 使用 / Usage

对你的 agent 说：「帮我检查一下某某 skill 是否过时」。

Ask your agent: "Check whether the X skill is outdated."

## 说明 / Notes

- 体检全程默认只读，不运行被检查 skill 里的脚本。
- 拿不准的改动先问人，宁可标注待核实，也不把猜测写成事实。
- SKILL.md 中的工具名以 Muse 为例，换到其他 agent 时按对应工具替换即可。

## License

MIT
