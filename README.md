# Aaron Skills

这个仓库收录两套开发工作流。需要在写代码前逐步确认需求、设计和任务时，选 **engineering-workflow-matt**。已有明确目标，想直接修复问题、验证改动或单独做一次审查时，选 **poteto-dev**。

| Skill | 支持的客户端 | 适用场景 |
| --- | --- | --- |
| [engineering-workflow-matt](#engineering-workflow-matt) | Codex、Claude Code | 分阶段确认方案，保存进度，跨会话接续开发 |
| [poteto-dev](#poteto-dev) | Codex | 新功能、缺陷修复、重构、性能优化、UI 还原和专项检查 |

## 快速开始

在要开发的项目中打开客户端。下面的示例以项目级安装为例，在**目标项目根目录**运行。先将仓库克隆到独立目录，已有本地副本时直接将 `SKILLS` 设为其绝对路径。

```sh
SKILLS="$HOME/aaron-skill"
git clone https://github.com/minzhenyu/aaron-skill.git "$SKILLS"
```

**Codex** 可按需复制其中一个或两个 Skill。

```sh
mkdir -p .agents/skills
cp -R "$SKILLS/engineering-workflow-matt/codex/engineering-workflow-matt" .agents/skills/
cp -R "$SKILLS/poteto-dev" .agents/skills/
```

**Claude Code** 使用 Matt 工作流的 Claude 版本。

```sh
mkdir -p .claude/skills
cp -R "$SKILLS/engineering-workflow-matt/claude/engineering-workflow-matt" .claude/skills/
```

复制前检查目标目录是否已有同名 Skill，避免覆盖本地改动。保留整个 Skill 目录，运行时会用到其中的脚本和参考资料。打开新会话后，在聊天框内发送下方示例。项目级安装会向目标项目添加文件。

如果只想在 Codex 中试用一次，也可以直接指定入口文件。将示例路径换成本机的实际绝对路径。

```text
请读取 /path/to/aaron-skill/poteto-dev/SKILL.md，按其中的流程审查当前项目的未提交改动，只报告问题，不修改代码。
```

## engineering-workflow-matt

这套工作流把需求拆成六个阶段，适合需要记录决策、分次开发或交接的任务。脚本运行环境为 macOS 或 Linux，需安装 Python 3。

### 启动一个需求

在 Codex 中发送以下内容。用简短的小写英文 ID 标识需求，后续查询和修改都沿用这个 ID。

```text
$engineering-workflow-matt 开始 csv-export
给订单列表增加 CSV 导出。只导出当前筛选条件下用户有权限查看的订单。
请先确认导出范围、空结果处理和验收标准。
```

在 Claude Code 中用斜杠命令显式启动同一流程。

```text
/engineering-workflow-matt 开始 csv-export 给订单列表增加 CSV 导出，保留当前筛选和权限限制。
```

### 何时需要确认

| 阶段 | 主要工作 | 如何进入下一步 |
| --- | --- | --- |
| `spec` | 明确范围、验收条件和边界情况 | 用户确认规格 |
| `design` | 确定接口、数据流、方案取舍和回退办法 | 用户确认设计 |
| `tasks` | 拆分任务，给每项任务安排验证方法 | 用户确认后开始实现 |
| `tests` | 先写失败测试，再实现、重构和复测 | 检查通过后自动推进 |
| `review` | 审查变更、回归风险和验证证据 | 检查通过后自动推进 |
| `delivery` | 汇总验收结果、遗留风险和交付说明 | 用户确认后完成 |

看到待确认的文档后，可以回复「确认当前版本的设计」或指出需要修改的内容。单说「继续」只会恢复进度，不能代替阶段确认。工作流不会自动提交、推送、创建 PR 或部署。

### 查询、恢复和修改

以下每行都是一次独立的 Codex 请求。

```text
$engineering-workflow-matt 状态 csv-export
$engineering-workflow-matt 继续 csv-export
$engineering-workflow-matt 修改 csv-export，导出范围改为当前页，请重新检查受影响的阶段。
$engineering-workflow-matt 复盘 csv-export，列出返工原因和改进措施。
```

进度保存在目标项目的 `docs/workflows/csv-export/` 中，包括 `state.json` 和各阶段文档。切换客户端时使用同一工作树，同一时间只让一个客户端写入。

查看 [Codex 入口](engineering-workflow-matt/codex/engineering-workflow-matt/SKILL.md)、[Claude Code 入口](engineering-workflow-matt/claude/engineering-workflow-matt/SKILL.md) 和 [阶段检查清单](engineering-workflow-matt/codex/engineering-workflow-matt/references/gates.md)。

## poteto-dev

土豆姐开发流程可以从当前进度一直执行到本地验收，也可以只做指定阶段。日常开发直接用 `$poteto-dev` 调用，无需先执行 `setup`。

### 完整修复一个缺陷

```text
$poteto-dev 修复批量导入超时后重试导致的重复写入。
请先复现服务端已写入但客户端没收到响应的情况，再修复并用同一用例复测。
验收时核对最终记录数，确认正常导入和明确失败后的重试仍可用。
请列出实测结果和无法验证的部分。
```

流程会沿调用链调查原因，写出可观察的验收条件，再分步实现、验证和自审。验证时依次考虑代码库设计、静态分析、运行验证、文字规则和人工评审。例如，针对重复导入，既要检查服务端如何识别同一次操作，也要模拟并发重试并核对实际写入数量。

### 按需调用单个阶段

| 目标 | 可直接发送给 Codex 的请求 |
| --- | --- |
| 调查和设计 | `$poteto-dev plan 调查订单导出的调用链，比较同步和异步方案，只给方案，不改文件。` |
| 建立项目检查 | `$poteto-dev setup 为当前项目建立可重复执行的检查流程。` |
| 验证改动 | `$poteto-dev verify 只运行现有检查，分别报告通过、失败和未验证项。` |
| 代码审查 | `$poteto-dev review 只审查未提交改动，按严重程度列出位置、触发条件和影响。` |
| 准备交付 | `$poteto-dev ship 生成本地 PR 草稿，附验收证据和回退步骤。` |
| 复盘 | `$poteto-dev retro 分析本次回归为何漏检，给出防止复发的检查方法。` |

`review` 只报告问题。`ship` 默认生成本地草稿，提交、推送、创建 PR、合并和部署需要另行授权。

查看 [Skill 入口](poteto-dev/SKILL.md) 和 [批量导入完整示例](poteto-dev-开发使用说明.md)。示例中的桌面路径需要换成本机路径。包内参考资料的来源和许可见 [REVISION](poteto-dev/references/REVISION) 和 [LICENSE](poteto-dev/references/LICENSE)。
