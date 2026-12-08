#!/usr/bin/env python3
"""Build the ES1022Y study site into a single, self-contained HTML shell.

All prose lives in ``src/unit-*.html`` and ``src/formulas.html``; all course
metadata lives in ``course.py``.  The generated site keeps its images in
``assets/slides`` so the HTML itself stays light and the 300+ original slides
load lazily only when a lecture gallery is opened.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

import course

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT = ROOT / "index.html"

ARTICLE_RE = re.compile(r'<article class="lecture" id="(l\d+)">(.*?)</article>', re.S)
TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")

SLIDE_ICON = (
    '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="3" y="4" width="18" height="14" rx="2"></rect>'
    '<path d="M8 21h8M12 18v3M8 9h8M8 13h5"></path></svg>'
)
ARROW_ICON = (
    '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M5 12h14M13 6l6 6-6 6"></path></svg>'
)
UP_ICON = (
    '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M12 19V5M6 11l6-6 6 6"></path></svg>'
)


def strip_tags(value: str) -> str:
    return html.unescape(TAG_RE.sub(" ", value))


def search_text(*parts: str) -> str:
    return WS_RE.sub(" ", strip_tags(" ".join(parts))).strip().lower()


def load_manifest() -> dict[str, dict[str, object]]:
    path = ROOT / "assets" / "slides-manifest.json"
    return json.loads(path.read_text(encoding="utf-8"))


def build_nav() -> str:
    rows: list[str] = []
    for unit in course.UNITS:
        lecture_rows = []
        for lecture in unit["lectures"]:
            lecture_rows.append(
                '<a class="nav-lecture" href="#{id}" data-lecture="{id}" '
                'data-search="{search}"><span class="lnum">L{num}</span>'
                '<span>{title}</span></a>'.format(
                    id=lecture["id"],
                    num=lecture["num"],
                    title=html.escape(lecture["short"]),
                    search=html.escape(
                        search_text(
                            lecture["title"],
                            lecture["en"],
                            lecture["subtitle"],
                            lecture["book"],
                            " ".join(lecture["objectives"]),
                        ),
                        quote=True,
                    ),
                )
            )
        rows.append(
            '<div class="nav-unit open" data-unit="{uid}">'
            '<button class="unit-toggle" type="button" aria-expanded="true">'
            '<span class="unum">{num}</span>'
            '<span class="utitle">{title}<em>{range} · {count} lectures</em></span>'
            '<svg class="unit-chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            '<path d="m6 9 6 6 6-6"/></svg></button>'
            '<div class="nav-lectures"><div class="nav-lectures-inner">{links}</div></div>'
            "</div>".format(
                uid=unit["id"],
                num=unit["num"],
                title=html.escape(unit["title"]),
                range=unit["range"],
                count=len(unit["lectures"]),
                links="".join(lecture_rows),
            )
        )
    return "\n".join(rows)


def build_rail() -> str:
    rows: list[str] = []
    for unit in course.UNITS:
        rows.append(
            '<div class="rail-unit-label">Unit {num} · {range}</div>'.format(
                num=unit["num"], range=unit["range"]
            )
        )
        for lecture in unit["lectures"]:
            rows.append(
                '<a class="rail-link" href="#{id}" data-lecture="{id}">'
                '<span class="rn">L{num}</span><span>{title}</span></a>'.format(
                    id=lecture["id"],
                    num=lecture["num"],
                    title=html.escape(lecture["short"]),
                )
            )
    return "\n".join(rows)


def build_unit_map() -> str:
    rows = []
    for unit in course.UNITS:
        rows.append(
            '<a class="unit-map-row" href="#{uid}">'
            '<span class="um-num">{num}</span>'
            '<span><span class="um-title">{title}</span><br>'
            '<span class="um-sub">{cn} · {count} lectures</span></span>'
            '<span class="um-range">{range}</span></a>'.format(
                uid=unit["id"],
                num=unit["num"],
                title=html.escape(unit["title"]),
                cn=html.escape(unit["cn"]),
                count=len(unit["lectures"]),
                range=unit["range"],
            )
        )
    return "\n".join(rows)


def build_header(unit: dict, lecture: dict, slides: int) -> str:
    objectives = "".join(f"<li>{html.escape(o)}</li>" for o in lecture["objectives"])
    return (
        '<header class="lecture-head">'
        '<div class="lecture-badge"><small>Lecture</small><b>{num}</b></div>'
        '<div>'
        '<p class="lecture-eyebrow">Unit {unum} · {utitle}</p>'
        '<h3 id="{lid}-title">{title}<span class="en">{en}</span></h3>'
        '<p class="lecture-sub">{subtitle}</p>'
        '<div class="meta-row">'
        '<span class="meta-chip">{book}</span>'
        '<span class="meta-chip">{slides} slides</span>'
        '<span class="meta-chip">3 s.f.</span>'
        "</div></div></header>"
        '<div class="objectives"><span class="obj-label">本讲目标<br>Objectives</span>'
        f"<ul>{objectives}</ul></div>"
    ).format(
        num=lecture["num"],
        unum=unit["num"],
        utitle=html.escape(unit["title"]),
        lid=lecture["id"],
        title=html.escape(lecture["title"]),
        en=html.escape(lecture["en"]),
        subtitle=html.escape(lecture["subtitle"]),
        book=html.escape(lecture["book"]),
        slides=slides,
        objectives=objectives,
    )


def build_footer(unit: dict, lecture: dict, slides: int, prev: dict | None, nxt: dict | None) -> str:
    if prev:
        prev_html = (
            '<a class="prev" href="#{id}"><span class="p-dir">← Previous</span>'
            '<span class="p-title">L{num} · {title}</span></a>'
        ).format(id=prev["id"], num=prev["num"], title=html.escape(prev["short"]))
    else:
        prev_html = (
            '<a class="prev" href="#top"><span class="p-dir">← Course home</span>'
            '<span class="p-title">返回课程首页</span></a>'
        )
    if nxt:
        next_html = (
            '<a class="next" href="#{id}"><span class="p-dir">Next →</span>'
            '<span class="p-title">L{num} · {title}</span></a>'
        ).format(id=nxt["id"], num=nxt["num"], title=html.escape(nxt["short"]))
    else:
        next_html = (
            '<a class="next" href="#formulas"><span class="p-dir">Next →</span>'
            '<span class="p-title">公式速查</span></a>'
        )
    return (
        '<footer class="lecture-foot">'
        '<button class="slides-btn" type="button" data-lecture="{lid}" data-count="{count}" '
        'data-num="{num}" data-title="{title}">{icon}<span>原始课件</span>'
        '<span class="count">{count}</span></button>'
        '<a class="mini-top" href="#top">回到顶部 ↑</a>'
        "</footer>"
        '<nav class="pager" aria-label="讲次导航">{prev}{next}</nav>'
    ).format(
        lid=lecture["id"],
        count=slides,
        num=lecture["num"],
        title=html.escape(lecture["title"]),
        icon=SLIDE_ICON,
        prev=prev_html,
        next=next_html,
    )


def render_articles(unit: dict, raw: str, manifest: dict) -> str:
    ordered = unit["lectures"]
    lookup = {lec["id"]: i for i, lec in enumerate(course.LECTURES)}
    found = {m.group(1): m.group(2) for m in ARTICLE_RE.finditer(raw)}
    missing = [lec["id"] for lec in ordered if lec["id"] not in found]
    if missing:
        raise ValueError(f"Missing articles in {unit['id']}: {missing}")

    def repl(match: re.Match) -> str:
        lid = match.group(1)
        inner = match.group(2).strip()
        lecture = next(lec for lec in ordered if lec["id"] == lid)
        slides = int(manifest[lid]["count"])
        prev = course.LECTURES[lookup[lid] - 1] if lookup[lid] > 0 else None
        nxt = course.LECTURES[lookup[lid] + 1] if lookup[lid] + 1 < len(course.LECTURES) else None
        haystack = search_text(
            lecture["title"],
            lecture["en"],
            lecture["subtitle"],
            lecture["book"],
            unit["title"],
            " ".join(lecture["objectives"]),
            inner,
        )
        return (
            '<article class="lecture" id="{lid}" data-num="{num}" data-short="{short}" '
            'data-title="{title}" data-unit="{uid}" data-search="{search}">'
            "{header}{inner}{footer}</article>"
        ).format(
            lid=lid,
            num=lecture["num"],
            short=html.escape(lecture["short"]),
            title=html.escape(lecture["title"]),
            uid=unit["id"],
            search=html.escape(haystack, quote=True),
            header=build_header(unit, lecture, slides),
            inner=inner,
            footer=build_footer(unit, lecture, slides, prev, nxt),
        )

    return ARTICLE_RE.sub(repl, raw)


def build_units(manifest: dict) -> str:
    chunks = []
    for unit in course.UNITS:
        path = SRC / f"unit-{int(unit['num'])}.html"
        raw = path.read_text(encoding="utf-8")
        content = render_articles(unit, raw, manifest)
        topics = "".join(f'<span class="topic-chip">{html.escape(t)}</span>' for t in unit["topics"])
        chunks.append(
            '<section class="unit" id="{uid}" data-num="{num}">'
            '<header class="unit-head" data-num="{num}">'
            '<div class="unit-kicker"><span>Unit {num}</span> {range}</div>'
            '<h2>{title}<span class="unit-cn">{cn}</span></h2>'
            '<p class="unit-desc">{desc}</p>'
            '<div class="topic-row">{topics}</div>'
            "</header>{content}</section>".format(
                uid=unit["id"],
                num=unit["num"],
                range=unit["range"],
                title=html.escape(unit["title"]),
                cn=html.escape(unit["cn"]),
                desc=html.escape(unit["desc"]),
                topics=topics,
                content=content,
            )
        )
    return "\n\n".join(chunks)


def hero_art() -> str:
    return """
<svg viewBox="0 0 420 380" role="img" aria-label="工程静力学示意：三维坐标、力矢量、力矩与平衡">
  <defs>
    <marker id="heroA" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--accent)"/></marker>
    <marker id="heroO" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--accent-2)"/></marker>
    <marker id="heroT" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--accent-3)"/></marker>
    <pattern id="heroGrid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M28 0H0V28" fill="none" stroke="var(--line)" stroke-width=".7" opacity=".55"/>
    </pattern>
  </defs>
  <rect x="24" y="26" width="372" height="330" rx="22" fill="url(#heroGrid)" stroke="var(--line)"/>
  <circle cx="200" cy="202" r="126" fill="none" stroke="var(--line)" stroke-dasharray="3 7"/>
  <circle cx="200" cy="202" r="74" fill="none" stroke="var(--line)" opacity=".7"/>
  <line x1="82" y1="202" x2="344" y2="202" stroke="var(--muted)" stroke-width="1" opacity=".55"/>
  <line x1="200" y1="82" x2="200" y2="320" stroke="var(--muted)" stroke-width="1" opacity=".55"/>
  <line x1="200" y1="202" x2="314" y2="108" stroke="var(--accent)" stroke-width="2.4" marker-end="url(#heroA)"/>
  <line x1="200" y1="202" x2="118" y2="270" stroke="var(--accent-2)" stroke-width="2.2" marker-end="url(#heroO)"/>
  <line x1="200" y1="202" x2="164" y2="104" stroke="var(--accent-3)" stroke-width="1.8" marker-end="url(#heroT)"/>
  <line x1="200" y1="202" x2="314" y2="202" stroke="var(--accent)" stroke-width="1" stroke-dasharray="4 5" opacity=".45"/>
  <line x1="314" y1="202" x2="314" y2="108" stroke="var(--accent)" stroke-width="1" stroke-dasharray="4 5" opacity=".45"/>
  <line x1="200" y1="202" x2="118" y2="202" stroke="var(--accent-2)" stroke-width="1" stroke-dasharray="4 5" opacity=".45"/>
  <line x1="118" y1="202" x2="118" y2="270" stroke="var(--accent-2)" stroke-width="1" stroke-dasharray="4 5" opacity=".45"/>
  <path d="M 200 202 A 90 90 0 0 1 275 143" fill="none" stroke="var(--accent-2)" stroke-width="1.8"/>
  <path d="M 275 143 l -6 -9 l 12 1" fill="none" stroke="var(--accent-2)" stroke-width="1.5"/>
  <text x="252" y="121" fill="var(--accent-2)" font-size="11" font-weight="600">M = r × F</text>
  <text x="318" y="102" fill="var(--accent)" font-size="11" font-weight="600">F</text>
  <text x="104" y="285" fill="var(--accent-2)" font-size="11" font-weight="600">F₂</text>
  <text x="150" y="98" fill="var(--accent-3)" font-size="11" font-weight="600">r</text>
  <text x="202" y="92" fill="var(--muted)" font-size="9" letter-spacing=".08em">z</text>
  <text x="348" y="206" fill="var(--muted)" font-size="9" letter-spacing=".08em">x</text>
  <text x="88" y="198" fill="var(--muted)" font-size="9" letter-spacing=".08em">y</text>
  <text x="58" y="42" fill="var(--faint)" font-size="8" letter-spacing=".15em">ES1022Y · STATICS</text>
  <text x="58" y="338" fill="var(--faint)" font-size="8" letter-spacing=".15em">FORCE · MOMENT · EQUILIBRIUM</text>
  <circle cx="200" cy="202" r="3.5" fill="var(--ink)"/>
  <text x="188" y="222" fill="var(--muted)" font-size="9">O</text>
</svg>
"""


def template(manifest: dict) -> str:
    css = (SRC / "style.css").read_text(encoding="utf-8")
    js = (SRC / "app.js").read_text(encoding="utf-8")
    nav = build_nav()
    rail = build_rail()
    unit_map = build_unit_map()
    units = build_units(manifest)
    formulas = (SRC / "formulas.html").read_text(encoding="utf-8")
    total_slides = sum(int(item["count"]) for item in manifest.values())
    total_lectures = len(course.LECTURES)

    hero_stats = (
        '<div class="hero-stats">'
        f'<div class="stat"><b>{total_lectures}</b><span>Lectures</span></div>'
        f'<div class="stat"><b>{total_slides}</b><span>Original slides</span></div>'
        '<div class="stat"><b>60%</b><span>Exams</span></div>'
        "</div>"
    )

    weights = [
        ("Class participation", 10, 10),
        ("Mastering assignments", 10, 10),
        ("Quizzes (best 3 of 4)", 20, 20),
        ("Mid-year exam", 30, 30),
        ("April final exam", 30, 30),
    ]
    weight_rows = "".join(
        '<div class="weight-row"><b>{name}</b>'
        '<span class="weight-bar"><i style="width:{pct}%"></i></span>'
        "<em>{pct}%</em></div>".format(name=html.escape(name), pct=pct)
        for name, pct, _ in weights
    )

    page = f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="ES1022Y Engineering Statics 完整学习网站：按 5 个单元、20 讲整理，含可收起目录、章节快速跳转、夜间模式与 367 张原始课件。">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f4f0e7">
<title>ES1022Y · Engineering Statics 学习手册</title>
<script>
(function () {{
  try {{
    var t = localStorage.getItem("es1022y-theme");
    if (!t) t = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    document.documentElement.dataset.theme = t;
    if (window.matchMedia("(min-width: 1025px)").matches && localStorage.getItem("es1022y-nav") === "closed") {{
      document.documentElement.classList.add("nav-collapsed");
    }}
  }} catch (e) {{ document.documentElement.dataset.theme = "light"; }}
}})();
</script>
<style>
{css}
</style>
</head>
<body>
<a class="skip-link" href="#main">跳到正文</a>
<div class="reading-progress" aria-hidden="true"><span id="progressBar"></span></div>

<aside class="sidebar" id="sidebar" aria-label="课程目录">
  <div class="sidebar-head">
    <div class="brand-mark" aria-hidden="true">ES</div>
    <div class="brand-copy">
      <strong>Engineering Statics</strong>
      <span>ES1022Y · Study Guide</span>
    </div>
    <button class="sidebar-close" id="sidebarClose" type="button" aria-label="关闭目录">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>
    </button>
  </div>

  <div class="sidebar-tools">
    <div class="toc-search-wrap">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.2-3.2"/></svg>
      <input id="tocSearch" type="search" placeholder="搜索讲次 / 概念…" autocomplete="off" aria-label="搜索目录">
      <button class="search-clear" id="searchClear" type="button" aria-label="清除搜索">×</button>
    </div>
    <div class="nav-meta">
      <span id="searchCount">{total_lectures} LECTURES</span>
      <button class="nav-collapse-all" id="collapseAll" type="button">全部收起</button>
    </div>
  </div>

  <nav class="sidebar-nav" id="toc" aria-label="章节目录">
    {nav}
    <p class="search-empty" id="searchEmpty">没有匹配的讲次。试试英文术语，例如 “moment” 或 “spring”。</p>
  </nav>

  <div class="sidebar-foot">
    <div class="row"><strong>5 units · {total_lectures} lectures</strong><span>2026 Fall</span></div>
    <div class="row"><span><kbd class="kbd">/</kbd> 搜索目录</span><a href="#formulas">公式速查</a></div>
  </div>
</aside>

<div class="overlay" id="overlay" aria-hidden="true"></div>

<div class="main-shell">
  <header class="topbar">
    <button class="icon-btn menu-btn" id="menuBtn" type="button" aria-controls="sidebar" aria-expanded="true" aria-label="收起或展开目录">
      <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>
    </button>
    <div class="crumb">
      <span class="crumb-root">ES1022Y</span>
      <span class="dot"></span>
      <span id="crumbUnit">Unit 01</span>
      <span class="dot"></span>
      <strong id="crumbLecture">L01 · 课程导览</strong>
    </div>
    <div class="top-actions">
      <a class="icon-btn formula-link" href="#formulas" title="公式速查" aria-label="跳到公式速查">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 5h16M4 12h10M4 19h7M17 10l3 3-3 3"/></svg>
        <span>公式</span>
      </a>
      <button class="icon-btn theme-btn" id="themeToggle" type="button" aria-pressed="false" aria-label="切换到夜间模式" title="夜间模式">
        <svg class="moon" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A8.5 8.5 0 1 1 11.2 3 6.6 6.6 0 0 0 21 12.8Z"/></svg>
        <svg class="sun" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
        <span class="label">夜间</span>
      </button>
    </div>
  </header>

  <div class="page">
    <main class="content" id="main">
      <section class="hero" id="top">
        <div class="hero-copy">
          <div class="eyebrow">Western Engineering · CEE · Fall 2026</div>
          <h1>Engineering Statics<span class="h1-cn">工程静力学 · 从受力图到平衡</span></h1>
          <p class="hero-lede">按课程顺序整理 20 讲：先把力写成矢量，再算力矩、画 FBD、列平衡方程，最后把复杂受力系统简化为一个合力。左边是可收起的目录，右边是随时可用的章节跳转。</p>
          <div class="hero-actions">
            <a class="btn btn-primary" href="#l01">从第 1 讲开始 {ARROW_ICON}</a>
            <a class="btn btn-ghost" href="#formulas">打开公式速查</a>
          </div>
          {hero_stats}
        </div>
        <div class="hero-art" aria-hidden="true">{hero_art()}</div>
      </section>

      <div class="essentials">
        <div class="panel">
          <h2>Assessment · 评分结构</h2>
          <p class="panel-sub">以 OWL 最新 course outline 为准 · 两次考试合计 60%</p>
          <div class="weight-list">{weight_rows}</div>
          <p class="small" style="margin:12px 0 0">考试为闭卷，仅允许 non-programmable calculator。通过课程需要 mid-year + final 加权平均 ≥ 50%，且 April final ≥ 40%。</p>
        </div>
        <div class="panel">
          <h2>Course at a glance</h2>
          <p class="panel-sub">Hibbeler, Engineering Mechanics: Statics, 15th ed.</p>
          <ul class="essential-list">
            <li><svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 5h16v14H4z"/><path d="M8 9h8M8 13h5"/></svg><span><b>5 个学习单元</b>按概念依赖重组，覆盖 L01–L20。</span></li>
            <li><svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 19V5M4 19h16"/><path d="m7 15 4-4 3 3 5-6"/></svg><span><b>{total_slides} 张原始课件</b>每讲页脚可打开，保留所有图与例题。</span></li>
            <li><svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 3"/></svg><span><b>3 位有效数字</b>课程统一精度；中间计算多留 1 位。</span></li>
            <li><svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 3v18M5 8l7-5 7 5"/></svg><span><b>先图后算</b>FBD 与几何关系决定 80% 的正确率。</span></li>
          </ul>
        </div>
      </div>

      <div class="howto">
        <div class="howto-card" data-step="1"><b>先读“图”</b><p>每讲的图和公式卡优先看，建立几何直觉，再读文字推导。</p></div>
        <div class="howto-card" data-step="2"><b>再做例题</b><p>遮住解答自己写一遍，重点检查力臂、符号和未知量计数。</p></div>
        <div class="howto-card" data-step="3"><b>最后回课件</b><p>页脚“原始课件”保留完整推导与教材例题，适合查漏补缺。</p></div>
      </div>

      <div class="panel unit-map-panel">
        <h2>Learning path · 5 个单元</h2>
        <p class="panel-sub">点击任意单元跳到对应章节；左侧目录可逐个展开 / 收起。</p>
        <div class="unit-map">{unit_map}</div>
      </div>

      {units}

      {formulas}

      <footer class="site-foot">
        <div class="foot-row">
          <div><strong>ES1022Y · Engineering Statics</strong><br>根据 2026 Fall 讲义与 Hibbeler 15th ed. 整理，供学习复习使用。</div>
          <div>非 Western University 官方材料 · 行政与评分细节以 OWL / course outline 为准<br>© <span id="year">2026</span> · Built for study</div>
        </div>
      </footer>
    </main>

    <aside class="rail" aria-label="快速跳转">
      <div class="rail-head"><b>快速跳转</b><span>JUMP</span></div>
      <div class="rail-tabs" role="tablist" aria-label="跳转类型">
        <button class="rail-tab active" type="button" data-tab="chapters" role="tab" aria-selected="true">全部章节</button>
        <button class="rail-tab" type="button" data-tab="sections" role="tab" aria-selected="false">本讲小节</button>
      </div>
      <div class="rail-panel" id="railChapters" role="tabpanel">
        {rail}
      </div>
      <div class="rail-panel" id="railSections" role="tabpanel" hidden></div>
      <div class="rail-foot"><a href="#top">↑ 回到顶部</a><span>20 lectures</span></div>
    </aside>
  </div>
</div>

<button class="jump-fab" id="jumpFab" type="button" aria-label="打开快速跳转">
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h10M4 18h7"/><path d="m17 14 3 3-3 3"/></svg>
  跳转
</button>

<dialog class="gallery-dialog" id="galleryDialog" aria-labelledby="galleryTitle">
  <div class="dialog-head">
    <div><h2 id="galleryTitle">原始课件</h2><p id="gallerySub"></p></div>
    <button class="dialog-close" type="button" aria-label="关闭课件">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>
    </button>
  </div>
  <div class="gallery-shell">
    <div class="gallery-main">
      <button class="gallery-nav prev" id="galleryPrev" type="button" aria-label="上一张">‹</button>
      <img id="galleryImage" src="" alt="">
      <button class="gallery-nav next" id="galleryNext" type="button" aria-label="下一张">›</button>
      <div class="gallery-caption" id="galleryCaption"></div>
    </div>
    <div class="gallery-thumbs" id="galleryThumbs"></div>
  </div>
</dialog>

<dialog class="jump-dialog" id="jumpDialog" aria-labelledby="jumpTitle">
  <div class="dialog-head">
    <div><h2 id="jumpTitle">快速跳转</h2><p>全部讲次 + 当前讲的小节</p></div>
    <button class="dialog-close" type="button" aria-label="关闭快速跳转" onclick="this.closest('dialog').close()">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>
    </button>
  </div>
  <div class="jump-body" id="jumpBody"></div>
</dialog>

<script>
{js}
</script>
</body>
</html>
"""
    return page


def main() -> None:
    manifest = load_manifest()
    html_text = template(manifest)
    OUT.write_text(html_text, encoding="utf-8")
    print(f"Wrote {OUT} ({len(html_text):,} chars)")
    print(f"Lectures: {len(course.LECTURES)} · slides: {sum(int(m['count']) for m in manifest.values())}")


if __name__ == "__main__":
    main()
