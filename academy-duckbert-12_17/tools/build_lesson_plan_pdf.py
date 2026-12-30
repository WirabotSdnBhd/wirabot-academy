#!/usr/bin/env python3
"""Build build/lesson-plan.pdf from lesson-plan.md.

    python3 tools/build_lesson_plan_pdf.py [output.pdf]

Needs the `weasyprint` command (`uv tool install weasyprint`), the markdown-it-py
module, and the Inter and DejaVu fonts. Links to files in the repo are styled but
not clickable, because a relative link in a handed-out PDF would point nowhere.
"""
import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOURCE = ROOT / "lesson-plan.md"
BUILD = ROOT / "build"

CSS = """
@page {
  size: A4;
  margin: 20mm 19mm;
  @top-left { content: string(section, start); font: 600 9.87px Inter; letter-spacing: .07em;
              text-transform: uppercase; color: #5f6f76; white-space: nowrap;
              vertical-align: bottom; padding-bottom: 9.5px; }
  @top-right { content: "Duckbert · 4-hour robotics module"; font: 9.87px Inter; color: #93a1a6;
               white-space: nowrap; vertical-align: bottom; padding-bottom: 9.5px; }
  @bottom-center { content: counter(page) " / " counter(pages); font: 10.67px Inter; color: #5f6f76;
                   vertical-align: top; padding-top: 21px; }
  @bottom-right { content: "lesson-plan.md"; font: 9.33px Inter; color: #93a1a6;
                  vertical-align: top; padding-top: 21.5px; }
}
@page :first { @top-left { content: none; } @top-right { content: none; } @bottom-right { content: none; } }

html { font-family: Inter, "DejaVu Sans", sans-serif; font-size: 13.2px; line-height: 1.47; color: #1c2529; }
body { margin: 0; }
p { margin: 0 0 7px; orphans: 2; widows: 2; }
strong { font-weight: 700; }
a { color: inherit; text-decoration: none; border-bottom: .67px solid #b9c8cb; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: .87em; color: #1f4a50;
       background: #f4f6f7; padding: 0 3.4px; border-radius: 2px; white-space: nowrap; }
a code { font-size: .74em; }
a.codelink { border-bottom-color: #a9bcc0; }

/* title page */
.cover { border-bottom: 3px solid #0e5f66; padding-bottom: 18px; margin-bottom: 22px; }
.eyebrow { font-size: 14.4px; letter-spacing: .2em; text-transform: uppercase; color: #33454b;
           margin: 0 0 17.5px; white-space: nowrap; }
h1 { font-size: 33.33px; line-height: 1.12; margin: 0 0 17px; }
.lead { font-size: 14.4px; line-height: 1.48; color: #33454b; margin: 0 0 17.5px; }
ul.meta { display: flex; flex-wrap: wrap; list-style: none; margin: 0; padding: 0;
          font-size: 11.33px; line-height: 1.36; color: #5f6f76; }
ul.meta li { box-sizing: border-box; width: 50%; padding: 0 26px 6px 12px; position: relative; margin: 0; }
ul.meta li::before { content: ""; position: absolute; left: 0; top: 7px; width: 3.5px; height: 3.5px;
                     background: #9ec9cc; }

nav { break-after: page; }
.contents { font-size: 10.93px; font-weight: 700; letter-spacing: .09em; text-transform: uppercase;
            color: #0e5f66; margin: 0 0 11px; }
.toc { display: flex; align-items: flex-end; font-size: 12.27px; line-height: 22.4px; }
.toc a { border: 0; }
.toc .name { white-space: nowrap; }
.toc .dots { display: block; flex: 1; height: 15px; margin: 0 6px; border-bottom: .8px dotted #a9b9bd; }
.toc .page::before { content: target-counter(attr(data-href url), page); }
.toc .page { font-size: 11.41px; color: #5f6f76; }
.toc.sub { margin-left: 30.2px; font-size: 11.73px; color: #3c4f56; line-height: 21.9px; }
.toc.sub .page { font-size: 10.91px; }

/* body */
h2 { string-set: section content(); font-size: 20px; line-height: 1.3; border-top: 2.67px solid #0e5f66;
     padding-top: 9px; margin: 0 0 12px; break-after: avoid; }
h3 { font-size: 15.33px; line-height: 1.35; color: #0e5f66; margin: 17px 0 7px; break-after: avoid; }
hr { border: 0; border-top: .67px solid #d7e0e2; margin: 19px 0 25px; }
h2 + h3 { margin-top: 0; }
hr + h3 { margin-top: 0; }
ul, ol { margin: 0 0 8px; padding-left: 19.7px; }
li { margin: 0 0 3.6px; orphans: 2; widows: 2; }
ul { list-style: none; }
ul > li { position: relative; }
ul > li::before { content: "•"; position: absolute; left: -11.5px; }
ul ul > li::before, ol ul > li::before { content: "◦"; }
ul.meta > li::before { content: ""; }
li > ul, li > ol { margin: 3.6px 0 0; }
.box { font-family: "DejaVu Sans", sans-serif; color: #0e5f66; }

table { width: 100%; border-collapse: collapse; font-size: 11.47px; line-height: 1.43; margin: 10px 0 12px; }
tr { break-inside: avoid; }
thead { display: table-header-group; }
th, td { text-align: left; vertical-align: top; padding: 7px 9.3px; }
th { background: #e9f0f1; font-weight: 700; padding-top: 8px; padding-bottom: 8px;
     border-bottom: 1.33px solid #b6c9cc; }
td { border-bottom: .67px solid #d7e0e2; }
tbody tr:nth-child(even) td { background: #f7fafb; }

blockquote { margin: 10px 0 12px; background: #eff5f5; border-left: 3.2px solid #9ec9cc;
             padding: 9px 15px; font-size: 11.87px; color: #33454b; break-inside: avoid; }
blockquote p { margin: 0; }
pre { background: #f4f6f7; border: .67px solid #d7e0e2; border-radius: 4px; padding: 10px 12px;
      font-size: 10.13px; line-height: 1.5; margin: 10px 0 12px; white-space: pre-wrap; break-inside: avoid; }
pre code { font-size: inherit; background: none; padding: 0; white-space: pre-wrap; }
"""


def slug(title: str) -> str:
    return re.sub(r"[\s-]+", "-", re.sub(r"[^\w\s-]", "", title.lower())).strip("-")


def plain(fragment: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", fragment))


def unlink_local(match: re.Match) -> str:
    href, text = match.group(1), match.group(2)
    if href.startswith(("http://", "https://")):
        return match.group(0)
    kind = ' class="codelink"' if text.startswith("<code>") else ""
    return f"<a{kind}>{text}</a>"


def build_html(markdown: str) -> str:
    md = MarkdownIt("commonmark").enable("table")

    # Title block: "# title", an intro paragraph and a bullet list, up to the first rule.
    cover_md, body_md = markdown.split("\n---\n", 1)
    cover = md.render(cover_md)
    cover = cover.replace("<p>", '<p class="lead">', 1).replace("<ul>", '<ul class="meta">', 1)
    body = md.render(body_md)

    toc = []

    def anchor(match: re.Match) -> str:
        level, inner = match.group(1), match.group(2)
        ident = slug(plain(inner))
        toc.append((level, ident, inner))
        return f'<h{level} id="{ident}">{inner}</h{level}>'

    body = re.sub(r"<h([23])>(.*?)</h\1>", anchor, body, flags=re.S)
    body = body.replace("[ ] ", '<span class="box">☐</span> ')

    rows = []
    for level, ident, inner in toc:
        sub = " sub" if level == "3" else ""
        label = re.sub(r"</?a[^>]*>", "", inner)
        rows.append(f'<div class="toc{sub}"><a class="name" href="#{ident}">{label}</a>'
                    f'<span class="dots"></span><span class="page" data-href="#{ident}"></span></div>')
    # the contents list uses plain text for code spans
    contents = re.sub(r"</?code>", "", "\n".join(rows))

    document = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Build a Walking Robot — 4-Hour Robotics Module (Lesson Plan)</title>
<meta name="author" content="Duckbert robotics course">
<meta name="description" content="Beginner-friendly, hands-on robotics lesson plan for 12–17 year olds, built around the open-source biped Duckbert.">
<meta name="keywords" content="robotics, lesson plan, Duckbert, MuJoCo, ROS 2, reinforcement learning">
<style>{CSS}</style>
</head>
<body>
<div class="cover">
<div class="eyebrow">Duckbert robotics course · Instructor lesson plan</div>
{cover}
</div>
<nav>
<div class="contents">Contents</div>
{contents}
</nav>
{body}
</body>
</html>
"""
    return re.sub(r'<a href="([^"#][^"]*)">(.*?)</a>', unlink_local, document, flags=re.S)


def main() -> int:
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else BUILD / "lesson-plan.pdf"
    output.parent.mkdir(parents=True, exist_ok=True)
    document = build_html(SOURCE.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "lesson-plan.html"
        page.write_text(document, encoding="utf-8")
        try:
            subprocess.run(["weasyprint", str(page), str(output)], check=True)
        except FileNotFoundError:
            print("weasyprint is not installed: uv tool install weasyprint", file=sys.stderr)
            return 1
    print(f"wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
