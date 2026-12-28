#!/usr/bin/env python3
"""Render a cited, printable A4 landscape mentor brief from structured JSON."""
from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path
from urllib.parse import urlparse


def text(value: object, fallback: str = "待与学生确认") -> str:
    string = str(value or "").strip()
    return html.escape(string if string else fallback, quote=True)


def source_item(item: object) -> str:
    if not isinstance(item, dict):
        return ""
    label = text(item.get("label") or item.get("title"), "待补充来源")
    url = str(item.get("url") or "").strip()
    host = urlparse(url).scheme.lower()
    date = text(item.get("date"), "")
    claim = text(item.get("supports") or item.get("finding"), "未补充这条来源实际支持的判断")
    safe_url = html.escape(url, quote=True) if host in {"https", "http"} else ""
    anchor = f'<a href="{safe_url}">{label}<span aria-hidden="true"> ↗</span></a>' if safe_url else label
    sub = " · ".join(filter(None, [date, claim]))
    return f'<li>{anchor}<p>{sub}</p></li>'


def render(data: dict) -> str:
    if not isinstance(data, dict):
        raise ValueError("Input must be a JSON object.")
    evidence = data.get("evidence") or []
    if not isinstance(evidence, list):
        raise ValueError("evidence must be an array.")
    evidence_markup = "".join(source_item(item) for item in evidence[:3]) or '<li><p>尚未加入可回查的来源</p></li>'
    questions = data.get("test") if isinstance(data.get("test"), dict) else {}
    wordmark = "指北 / 选题讨论"
    title = text(data.get("project"), "这次要研究的想法")
    status = str(data.get("status") or "桌面调查").strip()
    status_class = "live" if status == "真实服务记录" else "desk"
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>{title}｜指北导师讨论单</title>
<style>
@page{{size:A4 landscape;margin:0}}
:root{{--ink:#172b3a;--muted:#63717b;--line:#dce5e8;--teal:#147d78;--paper:#fff;--wash:#f4f7f6;--amber:#bd6537}}
*{{box-sizing:border-box}} body{{margin:0;background:#e8edeb;overflow-wrap:anywhere;color:var(--ink);font-family:"Aptos","Segoe UI","Microsoft YaHei UI","Noto Sans CJK SC",sans-serif;-webkit-font-smoothing:antialiased}}
.sheet{{width:297mm;min-height:210mm;margin:24px auto;background:var(--paper);padding:9mm 12mm 6mm;box-shadow:0 18px 60px #162e3922;display:flex;flex-direction:column;gap:6mm}}
.mast{{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid var(--line);padding-bottom:3mm}} .brand{{display:flex;align-items:center;gap:11px;font-size:14px;font-weight:650;letter-spacing:.035em}} .mark{{display:grid;place-items:center;flex:none;width:31px;height:31px;background:var(--teal);color:white;border-radius:50%;font-size:17px;font-weight:500}} .meta{{display:flex;align-items:center;gap:14px;color:var(--muted);font-size:12px}} .state{{display:flex;align-items:center;gap:7px;padding:7px 11px;background:#eef7f5;color:#24584f;border-radius:2px}}.state:before{{content:"";width:6px;height:6px;border-radius:50%;background:#45a386}}.state.desk:before{{background:var(--amber)}}
.hero{{display:grid;grid-template-columns:1.12fr .88fr;gap:12mm;align-items:end}} h1{{font-size:30px;line-height:1.25;letter-spacing:-.04em;font-weight:670;margin:0 0 9px;max-width:510px}}.subtitle{{font-size:14px;line-height:1.7;color:var(--muted);margin:0;max-width:560px}}.ask{{align-self:stretch;background:var(--ink);padding:5mm 6mm;color:#f7fbfa;display:flex;flex-direction:column;justify-content:center}}.kicker{{font-size:11px;letter-spacing:.1em;color:#9cbdba;margin-bottom:8px}}.question{{font-size:17px;line-height:1.55;font-weight:530}}
.grid{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:6mm;flex:1;min-height:0}}.block{{padding-top:3mm;border-top:2px solid var(--ink)}}h2{{font-size:14px;font-weight:690;margin:0 0 10px;display:flex;align-items:center;gap:7px}}.n{{font-size:11px;color:var(--teal);font-feature-settings:"tnum"}}.body{{font-size:13px;line-height:1.65;color:#273c49;white-space:pre-wrap}}.label{{font-size:11px;letter-spacing:.045em;color:var(--muted);margin:10px 0 4px}}.evidence{{list-style:none;margin:0;padding:0}}.evidence li{{padding:6px 0;border-bottom:1px solid var(--line)}}.evidence a{{color:var(--ink);font-size:12px;font-weight:620;text-decoration-color:#91aaa6;text-underline-offset:3px}}.evidence p{{margin:4px 0 0;color:var(--muted);font-size:11px;line-height:1.5}}.callout{{margin-top:8px;border-left:2px solid var(--amber);padding:5px 0 5px 10px;font-size:12px;line-height:1.5;color:#59433a}}.decision{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8mm;background:var(--wash);padding:3mm 4mm}}.decision .label{{margin:0 0 5px}}.decision p{{font-size:12px;line-height:1.6;margin:0;white-space:pre-wrap}}.footer{{display:flex;align-items:center;justify-content:space-between;border-top:1px solid var(--line);padding-top:2mm;color:var(--muted);font-size:11px}}.footer strong{{color:#34515c;font-weight:620}} .foot-note{{max-width:68%;text-align:right}}
@media screen and (max-width:1123px){{.sheet{{width:min(100%,730px);min-height:100svh;margin:0;padding:26px 22px;gap:24px}}.hero{{grid-template-columns:1fr;gap:18px}}h1{{font-size:25px}}.grid{{grid-template-columns:1fr;gap:18px}}.decision{{grid-template-columns:1fr;gap:14px}}.footer{{align-items:flex-start;gap:16px}}.foot-note{{max-width:52%}}}}
@media screen and (max-width:540px){{.mast,.meta{{flex-wrap:wrap;gap:10px}}.footer{{flex-direction:column}}.foot-note{{text-align:left;max-width:none}}}}
@media print{{body{{background:white}}.sheet{{margin:0;box-shadow:none}}*{{print-color-adjust:exact}}}}
</style></head><body><main class="sheet">
<header class="mast"><div class="brand"><span class="mark">北</span><span>{wordmark}</span></div><div class="meta"><span class="state {status_class}">{text(status)}</span><span>{text(data.get("date"), "日期待补")}</span></div></header>
<section class="hero"><div><h1>{title}</h1><p class="subtitle">{text(data.get("original_idea"), "请用学生自己的话记录最初的想法")}</p></div><div class="ask"><span class="kicker">关键问题</span><div class="question">{text(data.get("key_question"))}</div></div></section>
<section class="grid"><article class="block"><h2><span class="n">01</span> 问题与现实做法</h2><div class="label">在什么情境下，谁遇到了什么困难</div><div class="body">{text(data.get("problem"))}</div><div class="label">现在怎样解决，代价是什么</div><div class="body">{text(data.get("workaround"))}</div></article>
<article class="block"><h2><span class="n">02</span> 查到的线索与反证</h2><ul class="evidence">{evidence_markup}</ul><div class="callout"><strong>可能推翻这条路的观察</strong><br>{text(data.get("counterpoint"))}</div></article>
<article class="block"><h2><span class="n">03</span> 这一周验证什么</h2><div class="label">我的选择</div><div class="body">{text(data.get("decision"))}</div><div class="label">怎么判断，何时改变方向</div><div class="body">{text(questions.get("measure"))}<br>{text(questions.get("reversal"))}</div><div class="label">边界与停止条件</div><div class="body">{text(questions.get("limits"))}</div></article></section>
<section class="decision"><div><div class="label">7 天内的第一步</div><p>{text(questions.get("first_step"))}</p></div><div><div class="label">参与条件</div><p>{text(questions.get("access"))}</p></div><div><div class="label">留给导师的一个具体问题</div><p>{text(data.get("mentor_question"))}</p></div></section>
<footer class="footer"><strong>指北 · 调查提供线索，决定仍由学生作出</strong><span class="foot-note">同名项目的功能与效果，需查阅原始材料确认。</span></footer>
</main></body></html>'''


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="UTF-8 JSON file, or - for stdin")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read() if args.input == "-" else Path(args.input).read_bytes()
        data = json.loads(raw.decode("utf-8-sig"))
        document = render(data)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(document, encoding="utf-8", newline="\n")
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Cannot render mentor brief: {exc}", file=sys.stderr)
        return 2
    print(f"Wrote {args.output.resolve()} ({len(document)} UTF-8 characters). Open it in a browser, then print or save as PDF.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
