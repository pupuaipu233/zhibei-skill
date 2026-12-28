# Local collection and evidence policy

The bundled `data/projects.jsonl` has 10,083 title-level rows.

| Group | Rows | Fields | Source |
| --- | ---: | --- | --- |
| Beijing University of Posts and Telecommunications, 2025 student innovation projects | 534 | Public project ID, title, category, college | [BUPT academic affairs 2025 notice](https://jwbs.bupt.edu.cn/info/1012/1271.htm) and the accompanying public list |
| China International College Students' Innovation Competition, 2024 award list | 4,640 | Project title, school, award, competition category | [Ministry of Education Notice 教高函〔2025〕2号 and attachments](https://www.moe.gov.cn/srcsite/A08/s7056/202504/t20250418_1187857.html) |
| China International College Students' Innovation Competition, 2025 award list | 4,909 | Project title, school, award, competition category | [Ministry of Education Notice 教高函〔2026〕1号 and attachments](https://www.moe.gov.cn/srcsite/A08/s7056/202602/t20260227_1429516.html) |

The competition row totals follow the ten source CSVs, not a deduplicated count of unique projects. They include multiple award entries and the 2025 budding track (whose 180 finalist awards are excluded from the notice's 4,729 national-award total). Treat award-list entries as competition records. They are not an acceptance-rate sample or demand measure. A shared project title does not establish a shared product or scope.

The original BUPT workbook includes student names. They were deliberately excluded from the repository. The repository also excludes applications, interview records, saved user sessions, the full 378,661-row Kickstarter archive, and third-party video transcripts.

## Interpreting a search

Search multiple phrasings of the task and its workaround. Read the underlying title and open the referenced primary source before stating what a precedent does. A title-only record supports the existence of a similarly named project. It cannot establish a feature list, implementation quality, user need, current availability, or outcome. Zero matches establish only that this local collection returned zero matches.

Live GitHub and Hacker News results are discovery leads. Open the repository or original discussion and check the date, maintenance, and licensing before citing or proposing reuse. If a service is unavailable, rate limited, or blocks access, state this in the brief and keep the evidence gap visible.

## Licenses and attribution

The repository's MIT license covers its original Skill instructions, scripts, and report template. It does not make sourced public-record facts or third-party websites the author's property. Retain source links, publication names, dates, and the limitations above when reusing the data. Do not redistribute full third-party datasets under this repository's code license.
