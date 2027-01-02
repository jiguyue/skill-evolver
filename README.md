# 技能进化者 Skill Evolver

[![Tests](https://github.com/jiguyue/skill-evolver/actions/workflows/test.yml/badge.svg)](https://github.com/jiguyue/skill-evolver/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

一个专门检查其他 skill 是否过时、并根据证据提出更新建议的 skill。

Skills go stale. Prices change, links die, UIs move, and the facts a skill
hard-codes quietly stop being true. 技能进化者 Skill Evolver audits a skill in three
layers, reports what drifted with evidence, and only edits after you approve.

## 什么时候会起作用？ / Triggers

**安装后默认按需使用。** 想让它主动检查，可以选择下面的定时或失败触发，两者可以同时启用。

| 场景 | 触发条件 | 你会看到什么 |
| --- | --- | --- |
| 主动体检 | 对已加载技能的助手说「用 skill-evolver 检查我的前端设计技能」 | AI 按证据给出报告和修改预览 |
| 每周巡检 | 启动 `watch`，或让系统定期调用 `tick` | 首次立即检查指定目录下的技能，此后每满 7 天再查一次 |
| 连续失败 | 同一个技能连续上报 3 次失败 | 第 3 次立即检查该技能。第 4 次起不重复提醒，成功一次后重新计数 |
| 普通聊天、未接入的技能运行 | 没有上报结果 | 不会计数，也不会读取聊天记录 |

例如，视频技能连续失败 3 次时，脚本可能发现它引用的模板已经被移走。若检查结果为空，仍可能是平台额度或账号问题。**失败是排查线索，不能直接证明技能过时。**

自动模式默认在本地检查文件可读性、名称、描述、相对链接（含引用的子 Markdown）和体积变化，生成报告。联网核实、分析原因和提出改法由 AI 完成。可把报告交给助手，也可参考 [review_template.py](examples/review_template.py) [配置自动转交](skills/skill-evolver/references/monitor.md)。修改仍需批准。

Optional local monitor: weekly checks and a single alert on the third consecutive reported failure per skill. No AI calls by default. [Setup](skills/skill-evolver/references/monitor.md).

### 快速试用（Python 3.10+，仓库根目录）

```sh
python skills/skill-evolver/scripts/monitor.py --root skills scan
python skills/skill-evolver/scripts/monitor.py --root skills watch
```

想立刻看到“抓出问题”的效果，可以直接扫描仓库自带的[示例问题技能](examples/demo-skills/sample-video-skill/SKILL.md)并配合[复核适配器模板](examples/review_template.py)（dry-run）：

```sh
python skills/skill-evolver/scripts/monitor.py --root examples/demo-skills --review examples/review_template.py scan
```

输出会立刻标出 `missing reference: references/presets.md` 与递归发现的 `references/workflow.md: missing reference: missing-template.md`，并打印只读复核提示词。

第一行只查一次。第二行需要保持运行，按 Ctrl+C 停止。这里的 `skills` 仅指本仓库的示例目录，检查已安装技能时换成它们的父目录。**仅开启 watch 不会自动捕获失败**，请按[接入指南](skills/skill-evolver/references/monitor.md)配置执行结果上报。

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

### 体检报告示例 / Example audit output

````markdown
### 体检结论：有小毛病
- 检查范围：`my-video-skill/SKILL.md`（1,420 字节，核实 4 条高风险事实，跳过 0 条）

| 级别 | 位置 | 原文 | 现状与证据（含来源/日期） | 建议改法 |
| --- | --- | --- | --- | --- |
| P0 | 步骤 2 | `references/presets.md` | 本地文件不存在（静态检查，2026-12-31） | 补齐引用文件或删除失效链接 |
| P1 | 规则 3 | 始终用中文回答 / 始终用英文回答 | 同一文档内语言规则互相冲突 | 明确默认语言并删除重复规则 |

#### 待核实项
- 「每月免费额度 100 次」：当前为离线检查，未联网核对官方定价页，建议改为「使用时查阅官方定价」。

#### 修改预览（diff）
```diff
- 规则二：始终用英文回答。
- 每月免费额度为 100 次。
+ 额度与价格以官方文档实时说明为准，使用前先核对。
```
````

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
