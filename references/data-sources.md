# 10,083 条名录记录如何核对

索引只收录一所学校一年的校内大创，以及两届全国赛事的项目名单。它适合找值得进一步了解的题目。获奖名单不含全体申请人，不能拿来计算通过率。相似题名也不能证明功能重合、用户需求或效果。

## 来源与口径

| 来源 | 收录行数 | 核对方式 |
| --- | ---: | --- |
| [北京邮电大学教务部门，2025 年立项结果，网页发布于 2025-10-23](https://jwbs.bupt.edu.cn/info/1012/1271.htm) | 534 | [名单附件](https://jwbs.bupt.edu.cn/system/_content/download.jsp?urltype=news.DownloadAttachUrl&owner=2140751614&wbfileid=17477719) 含补立项。只取编号、题名、类型和学院。含创新训练 515 项、创业训练 16 项、创业实践 3 项。 |
| [教育部，教高函〔2025〕2号，2024 届](https://www.moe.gov.cn/srcsite/A08/s7056/202504/t20250418_1187857.html) | 4,640 | 含 410 条入围总决赛记录，分布在高教、红旅、职教、萌芽赛道。 |
| [教育部，教高函〔2026〕1号，2025 届](https://www.moe.gov.cn/srcsite/A08/s7056/202602/t20260227_1429516.html) | 4,909 | 通知的 4,729 项另加萌芽赛道 180 条入围记录。 |

全国赛 CSV 整理于 2026-12-14。2026-12-28 复核时，从教育部和全国大学生创业服务网重新获取下表 10 份正式附件，按四个字段逐行比较，9,549 行与仓库一致。北邮附件直链本次返回网页，使用此前保存的原版 Excel 重新提取 534 行，与脱敏 CSV 一致。网页和附件可能更新，复核其他版本时要记录差异。

| 赛道 | 2024 原件 | 行数 | 2025 原件 | 行数 |
| --- | --- | ---: | --- | ---: |
| 高教主赛道 | [`moe_2024_gjs.pdf`](https://www.moe.gov.cn/srcsite/A08/s7056/202504/W020250902544273269100.pdf) | 2,531 | [`moe_2025_gjs.pdf`](https://www.moe.gov.cn/srcsite/A08/s7056/202602/W020261215618052139487.pdf) | 2,706 |
| 红旅 | [`moe_2024_hlz.pdf`](https://www.moe.gov.cn/srcsite/A08/s7056/202504/W020250418329167384153.pdf) | 721 | [`moe_2025_hlz.pdf`](https://www.moe.gov.cn/srcsite/A08/s7056/202602/W020260509374465017926.pdf) | 662 |
| 职教 | [`cx2024_zhijiao.docx`](https://cy.ncss.cn/picture?path=4xdyo999p3civ5q5&name=%E9%99%84%E4%BB%B63+%E4%B8%AD%E5%9B%BD%E5%9B%BD%E9%99%85%E5%A4%A7%E5%AD%A6%E7%94%9F%E5%88%9B%E6%96%B0%E5%A4%A7%E8%B5%9B%EF%BC%882024%EF%BC%89%E8%81%8C%E6%95%99%E8%B5%9B%E9%81%93%E8%8E%B7%E5%A5%96%E5%90%8D%E5%8D%95.docx) | 739 | [`cx2025_zhijiao.pdf`](https://cy.ncss.cn/picture?path=jcnt0h3sxpu49hyc&name=%E9%99%84%E4%BB%B63+%E4%B8%AD%E5%9B%BD%E5%9B%BD%E9%99%85%E5%A4%A7%E5%AD%A6%E7%94%9F%E5%88%9B%E6%96%B0%E5%A4%A7%E8%B5%9B%EF%BC%882025%EF%BC%89%E8%81%8C%E6%95%99%E8%B5%9B%E9%81%93%E8%8E%B7%E5%A5%96%E5%90%8D%E5%8D%95.pdf) | 681 |
| 产业命题 / 产业 | [`moe_2024_cytm.pdf`](https://www.moe.gov.cn/srcsite/A08/s7056/202504/W020250902544273281627.pdf) | 449 | [`moe_2025_cy.pdf`](https://www.moe.gov.cn/srcsite/A08/s7056/202602/W020260804327237681876.pdf) | 660 |
| 萌芽 | [`cx2024_mengya.docx`](https://cy.ncss.cn/picture?path=d7hou6dgh8r00e5k&name=%E9%99%84%E4%BB%B65+%E4%B8%AD%E5%9B%BD%E5%9B%BD%E9%99%85%E5%A4%A7%E5%AD%A6%E7%94%9F%E5%88%9B%E6%96%B0%E5%A4%A7%E8%B5%9B%EF%BC%882024%EF%BC%89%E8%90%8C%E8%8A%BD%E8%B5%9B%E9%81%93%E8%8E%B7%E5%A5%96%E5%90%8D%E5%8D%95.docx) | 200 | [`cx2025_mengya.pdf`](https://cy.ncss.cn/picture?path=1hlui7j3b1j9spox&name=%E9%99%84%E4%BB%B65+%E4%B8%AD%E5%9B%BD%E5%9B%BD%E9%99%85%E5%A4%A7%E5%AD%A6%E7%94%9F%E5%88%9B%E6%96%B0%E5%A4%A7%E8%B5%9B%EF%BC%882025%EF%BC%89%E8%90%8C%E8%8A%BD%E8%B5%9B%E9%81%93%E8%8E%B7%E5%A5%96%E5%90%8D%E5%8D%95.pdf) | 200 |

2024 年高教主赛道原件第 243 页在 2401 和 2403 之间印作 2042，提取器会报告两次序号跳变。保留该行，不用原序号作唯一键。跨赛道、奖级或年份不按题名去重。PDF 跨行和外文空格可能有提取误差，引用前请再核原件。

## 从搜索结果查回来源

1. 运行 `py -3 scripts/search_cases.py "智能药箱" --source bupt_2025 --json`。每条命中附带公告链接 `source_url`、命中词和是否原词匹配。标为「原词命中」的是完整查询短语出现在题名中；「具体主题线索」是原词未出现、但命中具体同义主题词。校园、训练、学习、工具等宽词不会单独作为可用线索展示。
2. 北邮用项目编号查[四列脱敏表](../data/source/bupt_2025_projects_redacted.csv)。例如 202513015 对应《面向老年人的智能药箱产品设计》。全国赛的 ID 由 CSV 文件名和从 1 开始的数据行号组成，表头不计。它是本库定位符，正式引用时请给出赛事、赛道、奖级、学校和原题。
3. [11 份 CSV](../data/source/) 汇成 [JSONL](../data/projects.jsonl)，再写入 [SQLite](../data/precedents.sqlite3) 的 projects 表，主键是 source 和 id。赛事 CSV 保留地区用于回查，索引只保留题名、赛道、学校、奖级和定位字段。仓库不收录人员列、申报书或咨询档案。

## 复建与核查

在仓库根目录执行，macOS / Linux 把 `py -3` 换成 `python3`。普通检索和从 CSV 重建均只需标准库。

```powershell
py -3 scripts/rebuild_collection.py
py -3 -m unittest discover -s tests -v
```

仅缺 SQLite 时运行 `py -3 scripts/build_index.py`。重建检查每份表的记录数，测试逐行对比 CSV 转换结果、JSONL 和 SQLite。测试不会调用外部服务。

<details>
<summary>可选，从官方附件重新提取</summary>

把上表十份附件下载到仓库外的 originals 文件夹，使用表内文件名。八份 PDF 按表格线和文字坐标还原单元格，两份 Word 附件按表格读取。以下额外依赖只用于复核原件。

```powershell
py -3 -m pip install pymupdf python-docx openpyxl
py -3 scripts/verify_attachments.py ../originals
py -3 scripts/redact_campus_source.py --input ../originals/bupt.xlsx --output ../originals/bupt.csv
```

全国赛核查脚本逐表比较四列，差异返回非零状态。可加 `--export ../extracted` 输出到空目录。北邮原件含学生信息，若可通过校方页面取得，请保存在仓库外并命名为 bupt.xlsx，仅对比四列结果。不要提交原件。

</details>

## 还要采集吗

优先补校内覆盖面。记录匿名检索词、期望命中的公开题名和前几条结果。若已收录却没命中，先改分词和别名。例如不同说法可能指向同一先例。当前「用药提醒」会关联「智能药箱」题名；不会用任意双字片段凑出候选。若库内没有目标记录，再查新年度和相邻年份的官方名单，逐批核对来源、字段和行数。只有汇总数字时不补造题名。

`scripts/live_search.py` 只查 GitHub 仓库与 Hacker News 讨论。热点和众筹按具体问题另查原帖、项目承诺和交付更新。无法访问就标未核实。第三方热榜和众筹整库均未装入 SQLite。

[MIT 许可](../LICENSE)适用于本仓库原创说明、脚本和模板。名录与第三方网页保留各自权利和来源，引用时请保留原始出处。
