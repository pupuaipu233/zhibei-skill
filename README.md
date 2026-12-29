# 指北

给正在准备大创和双创项目的同学用的 Codex Skill。先查公开立项和现成做法，再把你自己想核实的问题带去跟导师讨论。

[![MIT License](https://img.shields.io/github/license/pupuaipu233/zhibei-skill)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/pupuaipu233/zhibei-skill)](https://github.com/pupuaipu233/zhibei-skill/releases/latest)
[![GitHub issues](https://img.shields.io/github/issues/pupuaipu233/zhibei-skill)](https://github.com/pupuaipu233/zhibei-skill/issues)

[安装 Skill](#安装) · [看完整演示](examples/conversation-walkthrough.zh-CN.md) · [下载讨论单](examples/medication-reminder-brief.pdf) · [反馈问题](https://github.com/pupuaipu233/zhibei-skill/issues/new/choose)

## 先看一次完整对话

从“我想做个智能药箱”开始，指北问了一个问题，接着查到北邮公开立项，跟现成的用药提醒软件核对之后，才和学生一起把想法缩成一周内能试的纸卡流程。

[![一页导师讨论单预览](examples/mentor-discussion-preview.png)](examples/medication-reminder-brief.pdf)

[看对话、搜索词和来源](examples/conversation-walkthrough.zh-CN.md) · [PDF](examples/medication-reminder-brief.pdf) · [HTML](examples/medication-reminder-brief.html)

这两段对话用的是桌面模拟。没有访谈老人，也没有测试真实用药。

## 安装

需要 [Codex](https://openai.com/codex/) 和 Python 3.10 或更新版本。复制下面这句话发给 Codex，安装完成后重新打开会话。

```text
请把 https://github.com/pupuaipu233/zhibei-skill 安装成 Codex Skill，名称叫 zhibei。完成后用“智能药箱”查一下北邮公开立项。
```

也可以在 [Releases](https://github.com/pupuaipu233/zhibei-skill/releases/latest) 下载 ZIP，解压后把包含 `SKILL.md` 的文件夹命名为 `zhibei`，放进 `$CODEX_HOME/skills/`。没有设置 `CODEX_HOME` 时，用 `~/.codex/skills/`。Windows 通常是 `%USERPROFILE%\.codex\skills\`。装好后重新打开 Codex 会话。

### 手动安装

已安装 Git 的话，在终端执行：

```powershell
$root = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME ".codex" }
$skill = Join-Path $root "skills/zhibei"
git clone https://github.com/pupuaipu233/zhibei-skill.git "$skill"
py -3 "$skill/scripts/search_cases.py" "智能药箱" --source bupt_2025 --limit 1
```

macOS 和 Linux 把 Python 命令换成 `python3`。

## 装好之后

在 Codex 里直接输入 `$zhibei`，说说你做到哪一步了。比如：

```text
$zhibei 我想给听障同学做课堂字幕，还不确定先查什么。
```

只有一句想法时，指北先问一个问题。想查有没有类似项目时，告诉它学校和关键词。已经决定了下一步，就让它按现有对话生成讨论单。HTML 会写入当前项目的 `zhibei-output/`，可以打印或另存成 PDF。

搜索结果会标明题名里的原词命中，或通过具体主题词找到的线索。没有找到时，说明的是“本地名录没有可用线索”，不是“没人做过”。项目标题不能证明功能相同，也不能说明需求成立。

## 名录

仓库附带 11 份 CSV、JSONL 和 SQLite 索引，共 **10,083 条名录记录**：

- 北邮 2025 年大创立项：534 行。
- 中国国际大学生创新大赛 2024：4,640 行。
- 中国国际大学生创新大赛 2025：4,909 行。

全国赛事按公开奖级和赛道名单计行，跨名单可能重复，不等于独立项目数或申报总量。来源链接、统计口径和重建步骤见[数据说明](references/data-sources.md)。

## 反馈

查到一条不相关的题名，或没找到你预期的公开记录，可以开一个 [Issue](https://github.com/pupuaipu233/zhibei-skill/issues/new/choose)，附上搜索词和来源范围。**别贴个人信息、访谈原文或未公开的申报材料。**

[讨论区](https://github.com/pupuaipu233/zhibei-skill/discussions)可以聊使用方法和下一步想查什么。

## 相关文件

[设计依据](references/origin-and-research.md) · [30 个桌面模拟及复审](references/simulated-student-review.md) · [讨论单字段](examples/medication-reminder.json) · [Skill 本文](SKILL.md) · [MIT 许可](LICENSE)
