"""Optional verification of competition CSVs against the ten local official attachments."""
import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

from rebuild_collection import SOURCES, EXPECTED_FILE_ROWS, read_csv


def norm(s):
    """去掉 PDF 抽取产生的多余空白（中英文内部空格规范化）。"""
    s = s.replace("\u00a0", " ").replace("\ufeff", "")
    # 中文之间的空格是抽取噪声；英文单词间空格保留为单空格
    s = re.sub(
        "(?<=[\u4e00-\u9fff\u3000-\u303f\uff0c\u3001\u3002\uff1b\uff1a\uff08\uff09\u2014\u201c\u201d\u2018\u2019])\\s+"
        "(?=[\u4e00-\u9fff\u3000-\u303f\uff0c\u3001\u3002\uff1b\uff1a\uff08\uff09\u2014\u201c\u201d\u2018\u2019])",
        "", s)
    s = re.sub(r"\s{2,}", " ", s)
    return s.strip()

CJK = re.compile(r"[\u4e00-\u9fff]")

def join_spans(spans):
    """把一个单元格内的 span（含换行碎片）按阅读顺序拼回文本。

    spans: [(x0, x1, yb, text)]，yb 为基线（bbox 底部）。
    先按基线聚类成视觉行（中西文混排时同一行的基线相差 <5pt，换行相差
    >10pt），行内按 x 排序；同一行内按 span 间真实水平间距决定是否补空格，
    跨行时中文直接连接、英文补空格（如 RMIT / University）。
    """
    if not spans:
        return ""
    spans = sorted(spans, key=lambda s: s[2])
    lines = []
    for s in spans:
        if lines and s[2] - lines[-1][0][2] <= 5.0:
            lines[-1].append(s)
        else:
            lines.append([s])
    out = ""
    prev_x1 = None
    for ln in lines:
        ln.sort(key=lambda s: s[0])
        first_of_line = True
        for x0, x1, yb, t in ln:
            t = t.strip()
            if not t:
                continue
            if not out:
                out = t
            elif first_of_line:
                # 跨行：中文断行直接连接，英文断行补空格
                a, b = out[-1], t[0]
                out += (" " if (re.match(r"[A-Za-z0-9)%]", a) and re.match(r"[A-Za-z0-9(]", b)) else "") + t
            else:
                # 同一行：按 span 间真实水平间距补空格
                gap = x0 - (prev_x1 if prev_x1 is not None else x0)
                out += (" " if gap >= 1.2 else "") + t
            first_of_line = False
            prev_x1 = x1
    return norm(out)

# ---------------------------------------------------------------- PDF 解析
def collect_rules(page):
    """从矢量图形里收集横线与竖线（含细矩形边），返回 (hlist, vlist)。
    hlist: [(y, x0, x1)]  vlist: [(x, y0, y1)]（PDF 坐标，y 向下）"""
    hs, vs = [], []
    for g in page.get_drawings():
        for it in g["items"]:
            if it[0] == "l":
                a, b = it[1], it[2]
                if abs(a.y - b.y) < 0.6:
                    hs.append(((a.y + b.y) / 2.0, min(a.x, b.x), max(a.x, b.x)))
                elif abs(a.x - b.x) < 0.6:
                    vs.append(((a.x + b.x) / 2.0, min(a.y, b.y), max(a.y, b.y)))
            elif it[0] == "re":
                r = it[1]
                if r.height < 2.5 and r.width > 3:
                    hs.append(((r.y0 + r.y1) / 2.0, r.x0, r.x1))
                elif r.width < 2.5 and r.height > 3:
                    vs.append(((r.x0 + r.x1) / 2.0, r.y0, r.y1))
    # 合并重叠
    def merge(vals, key_idx, tol):
        vals.sort(key=lambda v: v[key_idx])
        out = []
        for v in vals:
            if out and abs(v[key_idx] - out[-1][key_idx]) < tol:
                # 同一条线：合并跨度
                base = out[-1]
                if key_idx == 0:  # h: (y, x0, x1)
                    m = (base[0], min(base[1], v[1]), max(base[2], v[2]))
                else:             # v: (x, y0, y1)
                    m = (base[0], min(base[1], v[1]), max(base[2], v[2]))
                out[-1] = m
            else:
                out.append(v)
        return out
    return merge(hs, 0, 2.0), merge(vs, 0, 2.0)

LEVEL_PAT = re.compile(
    r"^(冠军|亚军|季军|金奖|银奖|铜奖|一等奖|二等奖|三等奖|创新潜力奖|入围总决赛|优胜奖)"
    r"([（(][^）)]*[）)])?$"
)

def parse_pdf(path):
    """解析带表格线 PDF → [(奖级, 序号, 项目名称, 地区, 学校)], anomalies"""
    import pymupdf

    doc = pymupdf.open(path)
    records, anomalies = [], []
    level = None
    colmap = None            # {'name':idx,'region':idx,'school':idx}（按列序号）
    last_num = defaultdict(int)   # 前缀 -> 最后序号数值（连续性校验）
    last_prefix = None
    line_texts = set()       # 每页视觉行文本（用于字段回验）

    for pno in range(len(doc)):
        page = doc[pno]
        hs, vs = collect_rules(page)
        hys = sorted(set(h for h, _, _ in hs))
        # 行带：相邻横线之间；过滤过矮（过高的真行保留，上限放宽到 500pt 防呆）
        bands = []
        for i in range(len(hys) - 1):
            y0, y1 = hys[i], hys[i + 1]
            if 8 <= (y1 - y0) <= 500:
                bands.append((y0, y1))
        spans = []
        for blk in page.get_text("dict")["blocks"]:
            for ln in blk.get("lines", []):
                for sp in ln["spans"]:
                    t = sp["text"].strip()
                    if t:
                        x0, y0, x1, y1 = sp["bbox"]
                        yc = (y0 + y1) / 2.0
                        xc = (x0 + x1) / 2.0
                        # 页脚过滤：'—' 与页码（页面底部、水平居中）
                        if yc > page.rect.height - 68 and abs(xc - page.rect.width / 2) < 100:
                            if t == "—" or t.isdigit():
                                continue
                        # 第 3 元素存基线（bbox 底部 y1）：同一视觉行基线一致
                        spans.append((yc, xc, y1, x0, x1, t))
        # 视觉行文本（同基线聚类，行内按 x 拼）→ 字段回验基准
        spans.sort(key=lambda s: (s[2], s[0]))
        cur, cur_y = [], None
        for s in spans:
            if cur and s[2] - cur_y > 5.0:
                line_texts.add(norm("".join(x[5] for x in sorted(cur, key=lambda q: q[0]))))
                cur, cur_y = [], None
            if not cur:
                cur_y = s[2]
            cur.append(s)
        if cur:
            line_texts.add(norm("".join(x[5] for x in sorted(cur, key=lambda q: q[0]))))
        # 奖级标题：不在任何行带内的整行文本
        in_band = lambda yc: any(b[0] < yc < b[1] for b in bands)
        lines_out = defaultdict(list)
        for yc, xc, y0, x0, x1, t in spans:
            if not in_band(yc):
                lines_out[round(yc / 3)].append((xc, yc, t))
        for key in sorted(lines_out):
            parts = sorted(lines_out[key])
            text = norm("".join(p[2] for p in parts))
            m = LEVEL_PAT.match(text)
            if m:
                level = text
        # 行带 → 单元格
        for bidx, (by0, by1) in enumerate(bands):
            yc_mid = (by0 + by1) / 2.0
            # 本行带生效的竖线（覆盖行带中线，或跨度覆盖行带大部分）
            act = [v for v in vs if v[1] - 2 <= yc_mid <= v[2] + 2]
            xs = sorted(set(v[0] for v in act))
            xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > 3]
            cell_spans = defaultdict(list)
            for yc, xc, yb, x0, x1, t in spans:
                if by0 < yc < by1:
                    idx = 0
                    for i, x in enumerate(xs):
                        if xc >= x:
                            idx = i + 1
                    # 用基线（bbox 底部）做行分组：中西文混排时字形大小不同、
                    # y 中心会漂移，但同一视觉行的基线几乎一致
                    cell_spans[idx].append((x0, x1, yb, t))
            if not cell_spans:
                continue
            cells = {}
            for idx in cell_spans:
                sps = sorted(cell_spans[idx], key=lambda s: (s[2], s[0]))
                cells[idx] = join_spans([(s[0], s[1], s[2], s[3]) for s in sps])
            first = cells.get(min(cells), "") if cells else ""
            vals = [cells.get(i, "") for i in range(max(cells) + 1)] if cells else []
            band_text = norm("".join(vals))
            # 奖级标题也可能落在两表之间的"行带"里
            if LEVEL_PAT.match(band_text):
                level = band_text
                continue
            # 纯括注标签行（如"（国际参赛项目）"）：既非标题也非数据
            if re.fullmatch(r"[（(][^）)]*[）)]", band_text):
                continue
            if any(v == "序号" for v in vals):
                colmap = {}
                for i, v in enumerate(vals):
                    if v in ("参赛项目", "参赛命题"):
                        colmap["name"] = i
                    elif v in ("省（区、市）", "国家（地区）"):
                        colmap["region"] = i
                    elif v == "学校":
                        colmap["school"] = i
                continue
            # 数据行
            m = re.match(r"^([A-Z]?)(\d{1,4})$", first)
            if not m:
                if any(CJK.search(v) for v in vals if v):
                    anomalies.append((pno + 1, "NO_SEQ", first, vals[:4]))
                continue
            prefix, num = m.group(1), int(m.group(2))
            # 序号连续性校验（前缀切换时重置）
            if last_prefix != prefix:
                last_prefix = prefix
            else:
                expect = last_num[prefix] + 1
                if num != expect:
                    anomalies.append((pno + 1, "SEQ_JUMP", f"{prefix}{num}", f"expected {prefix}{expect}"))
            last_num[prefix] = num
            if level is None:
                anomalies.append((pno + 1, "NO_LEVEL", first, vals[:4]))
                lvl = "?"
            else:
                lvl = level
            def get(k):
                return cells.get(colmap[k], "") if colmap and k in colmap else cells.get({"name": 1, "region": 2, "school": 3}[k], "")
            rec = (lvl, get("name"), get("region"), get("school"))
            records.append((prefix + str(num), rec))
    # 字段回验：地区/学校值（去空格）必须能由文件内的视觉行文本拼出——
    # 整值是某行子串，或可贪心切成若干片段、每段各是某行的子串（跨行单元格）。
    # 行间以 \n 连接成 blob，片段不可能跨行伪命中。
    blob = "\n".join(re.sub(r"\s+", "", lt) for lt in line_texts if lt)
    memo = {}
    def verifiable(v):
        if v in memo:
            return memo[v]
        i, n, ok = 0, len(v), True
        while i < n:
            for j in range(n, i, -1):
                if v[i:j] in blob:
                    i = j
                    break
            else:
                ok = False
                break
        memo[v] = ok
        return ok
    for seq, (lvl, name, region, school) in records:
        for field, val in (("region", region), ("school", school)):
            v = re.sub(r"\s+", "", val)
            if v and not verifiable(v):
                anomalies.append(("VERIFY", seq, field, val))
    doc.close()
    return records, anomalies

# ---------------------------------------------------------------- DOCX 解析
def parse_docx(path):
    import docx as docxlib

    d = docxlib.Document(str(path))
    records, anomalies = [], []
    level = None
    colmap = None
    for t in d.tables:
        for r in t.rows:
            vals = [norm(c.text) for c in r.cells]
            if any(v == "序号" for v in vals):
                colmap = {}
                for i, v in enumerate(vals):
                    if v in ("参赛项目", "参赛命题"):
                        colmap["name"] = i
                    elif v in ("省（区、市）", "国家（地区）"):
                        colmap["region"] = i
                    elif v == "学校":
                        colmap["school"] = i
                continue
            first = vals[0]
            m = re.match(r"^([A-Z]?)(\d{1,4})$", first)
            if not m:
                if first and CJK.search(first):
                    lv = first
                    if LEVEL_PAT.match(lv) or "奖" in lv:
                        level = lv
                continue
            if colmap is None:
                anomalies.append(("?", "NO_HEADER", first, vals[:4]))
                continue
            rec = (level or "?", vals[colmap["name"]], vals[colmap["region"]], vals[colmap["school"]])
            records.append((first, rec))
    return records, anomalies

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Local folder with attachments named as in references/data-sources.md")
    parser.add_argument("--export", type=Path, help="Optional destination for newly extracted CSVs")
    args = parser.parse_args()
    files = {
        "2024_高教主赛道": "moe_2024_gjs.pdf", "2025_高教主赛道": "moe_2025_gjs.pdf",
        "2024_红旅赛道": "moe_2024_hlz.pdf", "2025_红旅赛道": "moe_2025_hlz.pdf",
        "2024_产业命题赛道": "moe_2024_cytm.pdf", "2025_产业赛道": "moe_2025_cy.pdf",
        "2024_职教赛道": "cx2024_zhijiao.docx", "2025_职教赛道": "cx2025_zhijiao.pdf",
        "2024_萌芽赛道": "cx2024_mengya.docx", "2025_萌芽赛道": "cx2025_mengya.pdf",
    }
    failed = False
    for group, filename in files.items():
        path = args.directory / filename
        csv_name = f"创新大赛{group}.csv"
        if not path.is_file():
            parser.error(f"Missing {path}")
        parsed, warnings = (parse_pdf if path.suffix == ".pdf" else parse_docx)(path)
        fields = ["奖级", "项目名称", "地区", "学校"]
        extracted = [dict(zip(fields, row, strict=True)) for _, row in parsed]
        expected = read_csv(SOURCES / csv_name)
        ok = len(extracted) == EXPECTED_FILE_ROWS[csv_name] and extracted == expected
        print(group, len(extracted), "OK" if ok else "DIFF", f"warnings={len(warnings)}")
        for warning in warnings[:5]:
            print("Check source:", warning[:2])
        failed |= not ok
        if args.export:
            args.export.mkdir(parents=True, exist_ok=True)
            destination = args.export / csv_name
            with destination.open("x", encoding="utf-8-sig", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerows(extracted)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
