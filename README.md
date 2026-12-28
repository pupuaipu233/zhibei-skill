# 指北

**指北**是一个面向高校双创选题阶段的 Codex Skill。它调查已有立项、产品与替代办法，记录证据边界，帮助学生亲自选择并缩小下一步。AI 提供研究与追问，学生保留决定权。

## 安装

运行需要 Codex 与可用的模型访问。仓库、检索脚本、离线项目标题库与报告模板不要求另外配置模型 API Key。

**Windows PowerShell**

```powershell
$skillRoot = Join-Path $HOME ".codex\skills\zhibei"
git clone https://github.com/pupuaipu233/zhibei-skill.git $skillRoot
```

**macOS / Linux**

```bash
git clone https://github.com/pupuaipu233/zhibei-skill.git "$HOME/.codex/skills/zhibei"
```

重新载入 Codex 后，在对话里运行 `$zhibei 帮我查一下这个想法`。更新时运行 `git -C "$HOME/.codex/skills/zhibei" pull`。安装后每次对话仍需 Codex 能调用模型。

## 本地试用

需要 Python 3.10 或更新版本，不需要 pip 安装运行时依赖。

```powershell
py -3 scripts/search_cases.py "智能药箱" --source bupt_2025
py -3 scripts/search_cases.py "智能药箱"
py -3 scripts/live_search.py "medication reminder open source"
py -3 scripts/create_brief.py --input examples/medication-reminder.json --output output/导师讨论单.html
```

打开 HTML 后，可使用浏览器“打印”或“另存为 PDF”。联网搜索只用于发现线索。GitHub 限流与网络状况会影响结果。搜索失败时会如实显示不可用，不会编造来源。

## 文件结构

```text
zhibei-skill/
├── SKILL.md
├── agents/openai.yaml
├── data/          离线数据与 SQLite 检索索引
├── scripts/       数据构建、本地/在线检索与简报生成
├── references/    来源记录和项目设计依据
├── examples/      桌面调查演练
└── tests/         本地数据和检索验证
```

## 现场演示

打开 [`examples/medication-reminder-brief.html`](examples/medication-reminder-brief.html) 可查看一个完整的导师讨论单。它是引用已核查公开材料的**桌面研究演练**，没有真实服务对象、访谈或用户验证。示范时可用 `$zhibei` 重新调查“给独居老人做智能药箱”，展示本地先例、AI 如何暴露问题边界，以及最后怎样把决定留给提问者。

打印结果为 A4 横向单页，手机上自动改排版。

## 资料范围

离线索引包含 534 条北邮 2025 年学生创新项目和 9,549 条 2024—2025 年中国国际大学生创新大赛获奖名录记录。仓库仅提取项目编号、名称、类别、学院或学校、年份及奖级等字段，不含北邮附件中的学生姓名。数据出处、方法边界与第三方资料许可说明见 [`references/data-sources.md`](references/data-sources.md)。主理人的真实决策复盘、设计约束与研究边界另见 [`references/origin-and-research.md`](references/origin-and-research.md)。

在线检索脚本提供 GitHub 仓库搜索与 Hacker News 讨论搜索。它们用于发现线索。报告的每一条实质主张仍需回到原始页面核对。

## 开发与核查

```powershell
py -3 scripts/build_index.py
py -3 -m unittest discover -s tests -v
py -3 scripts/search_cases.py "双创选题" --source bupt_2025
py -3 -m compileall -q scripts tests
```

源码按照 MIT License 提供。引用名录、平台内容和外部资料各自保留来源与适用边界。详见 [`LICENSE`](LICENSE) 与 [`references/data-sources.md`](references/data-sources.md)。
