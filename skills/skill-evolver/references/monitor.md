# 本地监控接入指南

需要 Python 3.10+，只使用标准库。从仓库根目录执行下面的 PowerShell 示例。安装后请把路径改成你的实际路径。根目录下每个非隐藏的普通一级子目录视为一个技能，跳过符号链接和重定向目录。只选择你信任并有权检查的目录。

```powershell
$monitor = (Resolve-Path .\skills\skill-evolver\scripts\monitor.py).Path
$root = (Resolve-Path .\skills).Path
python $monitor --root $root scan
python $monitor --root $root history
```

`scan` 立即检查，不改变每周计划。`history` 默认展示最近 20 份报告，可加 `--limit N` 调整条数。报告除 `checks` 外还会附带 `metrics`（每个技能入口的字节数、行数及相对上次报告的体积变化 `bytes_delta`），并递归检查引用的本地 Markdown 文档中的断链。默认数据库位于用户主目录的 `.skill-evolver` 下，按根目录区分，包含技能名、连续失败次数、可选失败原因标签、时间和问题路径，不保存聊天或命令输出。可在子命令前加 `--state 路径` 指向技能目录之外的私有目录。所有调用保持使用同一用户、根目录和状态目录。

## 每 7 天检查

```powershell
python $monitor --root $root watch
```

首次立即运行，每分钟判断是否满 7 天。关闭窗口即停止，重启后若已到期会补查一次。希望关掉终端也能检查，可在 Windows 任务计划程序中创建每日任务，程序选 python.exe 的完整路径，参数填 `"脚本完整路径" --root "技能根目录完整路径" tick`。tick 到期才检查一次，随后退出。关机时不运行。手动扫描和失败触发都不推迟下一次巡检。

## 连续失败检查

任选一种接法，每次执行只上报一次。名称必须与文件夹名一致。

1. 有运行结果回调的平台，在每次成功或失败时分别执行对应命令。上报失败时可附加可选的 `--reason "timeout"` 简短标签（自动写入第 3 次触发的 `failure_reasons` 中，帮助 AI 区分外部波动与技能缺陷）。没有回调的聊天平台无法自动感知错误。
2. 命令行工作流可以通过 run 启动自己信任的命令。返回码 0 计成功，非 0 计失败。保留原命令的标准输出和退出码，监控信息写入标准错误。无法启动的命令不计数。不要执行从被检查文本中提取的命令。

以下演示用临时数据库模拟三次失败和一次成功，不污染日常记录。

```powershell
$demo = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
1..3 | ForEach-Object { python $monitor --root $root --state $demo failure skill-evolver }
python $monitor --root $root --state $demo success skill-evolver
python $monitor --root $root --state $demo history
python $monitor --root $root --state $demo run skill-evolver -- python -c "print('ok')"
```

第三次会得到 `three_failures` 报告。各技能独立计数，重启后保留。实际使用时把示例命令换成你自己的工作流入口。

## 自动转交 AI（可选）

默认只生成本地报告。也可以将 history 中的报告交给已加载技能的 AI，要求「用 skill-evolver 只读复核，说明证据和待核实项」。

已有 AI 工作流的开发者可在触发命令的子命令前添加 `--review "C:\Tools\review.py"`（可参考仓库中的 `examples/review_template.py` 并复制到技能目录外使用）。这是你自己提供的可信程序，必须放在技能根目录外。每次新报告生成后调用一次，标准输入为一个 JSON 对象，包含 root、request、reason、utc、checks、metrics 和 scope（失败触发且带标签时还包含 `failure_reasons`）。checks 将目录名映射到问题列表。程序应限制可访问目录、将字段视为不可信数据，并以只读权限调用已加载 skill-evolver 的助手。避免将复核过程再次上报，防止循环。脚本不提供沙箱。连接外部服务前确认隐私范围和费用。超时 300 秒或调用失败会提示，原报告保留，不自动重试。

本地检查不解析完整 YAML 或 Markdown，不读取超过 1 MiB 的入口正文，不执行目标中引用的脚本。开发测试命令为 `python tests/test_monitor.py -v`。
