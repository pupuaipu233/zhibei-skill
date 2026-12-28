# 指北 · 大创选题助手

**有一个想法，第一次见导师该带什么去？** 在 Codex 里跟 `$zhibei` 聊聊。它帮你找相似立项、比较现有做法，把你自己的取舍和一周内能做的验证整理成一页纸。

[安装](#安装)　·　[完整对话与检索结果](examples/conversation-walkthrough.zh-CN.md)　·　[预览 PDF](examples/medication-reminder-brief.pdf)　·　[数据来源](references/data-sources.md)　·　[30 个桌面模拟与复审记录](references/simulated-student-review.md)

## 从一句创意开始

> **我**　`$zhibei 我想给独居老人做一个智能药箱。`
>
> **指北**　最近发生了什么具体的事，让你想到要给独居老人做一个智能药箱？
>
> **我**　还没有访谈渠道。我想先不做硬件，用空盒和纸卡模拟。北邮有没有类似项目？现成的提醒软件能做到哪一步？
>
> **指北**　北邮有一项《面向老年人的智能药箱产品设计》，编号 [202513015](https://jwbs.bupt.edu.cn/info/1012/1271.htm)。题名看不出它怎样处理提醒后的确认。[MedTimer](https://github.com/Futsch1/medTimer) 已支持确认、关闭提醒和查历史。**点了确认，能证明事情做过了吗？**

这周可以先试一个小实验。取出纸片后，一次另在纸上打勾，一次把纸片放进「已完成」格。在取出和记录之间模拟一次打断。回来后，遮住操作脚本，看能否只靠桌面分清已做、未做和无法判断。

**下面是实际生成的讨论单。** 对话根据两次 Codex 演练节选整理。学生输入是模拟情境，实验还没做，也没有访谈或招募老人。

[![一页导师讨论单，展示校内先例、软件替代、学生选择、纸卡实验与导师问题](examples/mentor-discussion-preview.png)](examples/medication-reminder-brief.pdf)

[放大看图](examples/mentor-discussion-preview.png)　·　[打印版 PDF](examples/medication-reminder-brief.pdf)　·　[HTML 文件，下载后用浏览器打开](examples/medication-reminder-brief.html)

## 安装

需要能调用模型的 **Codex**。本地检索和出单使用 **Python 3.10+**，无需额外的模型 API Key 或 Python 运行库。

**最省事的方式**　在 Codex 里发送下面这句话，安装后重新打开 Codex 会话。

```text
请从 https://github.com/pupuaipu233/zhibei-skill 安装仓库根目录的 Skill，安装名为 zhibei。请检查 Python 版本，安装后用“智能药箱”试查北邮名单。
```

<details>
<summary>手动安装或更新（已安装 Git）</summary>

Windows PowerShell

```powershell
$root = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME ".codex" }
$skill = Join-Path $root "skills/zhibei"
git clone https://github.com/pupuaipu233/zhibei-skill.git "$skill"
py -3 "$skill/scripts/search_cases.py" "智能药箱" --source bupt_2025 --limit 1
```

macOS / Linux

```bash
skill="${CODEX_HOME:-$HOME/.codex}/skills/zhibei"
git clone https://github.com/pupuaipu233/zhibei-skill.git "$skill"
python3 "$skill/scripts/search_cases.py" "智能药箱" --source bupt_2025 --limit 1
```

应能看到编号 `202513015`。Git 安装后更新时，沿用上面的路径变量运行 `git -C "$skill" pull --ff-only`。如果用 [ZIP 安装包](https://github.com/pupuaipu233/zhibei-skill/archive/refs/heads/main.zip)，解压后将包含 SKILL.md 的目录命名为 zhibei，放入 Codex 的 skills 目录。

</details>

## 装好后怎么聊

| 现在的进度 | 直接发给 Codex |
| --- | --- |
| 只有一个想法 | `$zhibei 我想给听障同学做课堂字幕，但还没想清楚。` |
| 想先查查有没有人做过 | `$zhibei 只查北邮有没有做过高校双创智能助手。给我题名、编号和出处。` |
| 已有取舍 | `$zhibei 我决定先比较两种纸卡记录方法。按刚才的讨论出一页导师讨论单。` |
| 一周后回来 | `$zhibei 打开我附上的上次讨论单。两种纸卡都漏记了，帮我看原先的判断哪里需要改。` |

出单时，指北会从对话整理材料，在当前项目的 `zhibei-output/` 下生成 HTML，打开后可以打印为横向 A4 或另存 PDF。没做的选择会写成「待定」。指北不自动保存咨询历史，下次请主动提供旧单。请勿贴入个人病历、联系方式或未公开申报书。

## 10,083 条记录从哪里来

| 公开名录 | 记录行数 | 可以查什么 |
| --- | ---: | --- |
| [北邮 2025 年大创](https://jwbs.bupt.edu.cn/info/1012/1271.htm) | 534 | 项目编号、题名、类型、学院 |
| [中国国际大学生创新大赛 2024](https://www.moe.gov.cn/srcsite/A08/s7056/202504/t20250418_1187857.html) | 4,640 | 五个赛道的题名、学校、奖级或入围情况 |
| [中国国际大学生创新大赛 2025](https://www.moe.gov.cn/srcsite/A08/s7056/202602/t20260227_1429516.html) | 4,909 | 含萌芽赛道 180 条入围记录 |

**统计单位是名录行**，跨奖项可能重复。题名能帮助发现先例，无法衡量用户需求、立项通过率或产品效果。[11 份 CSV](data/source/) 汇成 JSONL，再生成本地 SQLite 索引。离线可查题名，和 AI 对话仍需模型服务。

联网脚本只检索 GitHub 和 Hacker News。其他热点和众筹按选题另查，需回到原文核对。下一轮优先收集同学查漏的具体题目，再补相邻年份的校内名单。

[核对附件与重建数据库](references/data-sources.md)　·　[为什么由学生做决定](references/origin-and-research.md)　·　[Skill 工作方式](SKILL.md)　·　[源码许可](LICENSE)
