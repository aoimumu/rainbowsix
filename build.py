#!/usr/bin/env python3
"""Build static HTML site from Rainbow Six novel markdown files."""

import glob
import re
import os

NUMERAL_MAP = {
    '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6,
    '七': 7, '八': 8, '九': 9, '十': 10, '十一': 11, '十二': 12
}

CSS = r"""
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
    background: #1a1a1a;
    color: #e0d8cc;
    font: 17px/1.9 "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif;
    max-width: 680px;
    margin: 0 auto;
    padding: 20px 24px 80px;
}
nav a {
    color: #c9a96e;
    text-decoration: none;
    transition: color 0.2s;
}
nav a:hover { color: #e0c87a; }
.top-nav {
    position: sticky;
    top: 0;
    background: rgba(26, 26, 26, 0.92);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    padding: 12px 0;
    border-bottom: 1px solid #333;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 40px;
    z-index: 10;
}
.nav-chapter {
    color: #888;
    font-size: 0.9rem;
}
.bottom-nav {
    margin-top: 60px;
    padding-top: 20px;
    border-top: 1px solid #333;
    display: flex;
    justify-content: space-between;
}
h1 {
    font-size: 1.6rem;
    text-align: center;
    margin: 40px 0 50px;
    font-weight: 500;
    color: #f0e6d3;
}
p {
    margin: 0 0 1.2em;
    text-indent: 2em;
}
hr {
    border: none;
    text-align: center;
    margin: 40px 0;
}
hr::after {
    content: "* * *";
    color: #555;
    font-size: 0.9rem;
    letter-spacing: 8px;
}
.index-title {
    text-align: center;
    margin: 80px 0 60px;
}
.index-title h1 {
    font-size: 1.8rem;
    margin: 0 0 10px;
}
.index-title p {
    color: #888;
    text-indent: 0;
    text-align: center;
    font-size: 0.95rem;
}
.chapter-list {
    list-style: none;
    padding: 0;
}
.chapter-list li {
    margin: 10px 0;
}
.chapter-list a {
    display: flex;
    align-items: center;
    padding: 16px 20px;
    border: 1px solid #2a2a2a;
    border-radius: 6px;
    color: #e0d8cc;
    text-decoration: none;
    transition: background 0.2s, border-color 0.2s;
}
.chapter-list a:hover {
    background: #222;
    border-color: #444;
}
.chapter-num {
    color: #c9a96e;
    font-size: 0.85rem;
    margin-right: 16px;
    white-space: nowrap;
}
.chapter-title-text {
    font-size: 1rem;
}
.footer {
    text-align: center;
    margin-top: 80px;
    padding-top: 30px;
    border-top: 1px solid #2a2a2a;
    color: #666;
    font-size: 0.85rem;
}
@media (max-width: 520px) {
    body { padding: 16px 16px 60px; font-size: 16px; }
    h1 { font-size: 1.4rem; margin: 30px 0 35px; }
    .top-nav { font-size: 0.9rem; }
    .nav-chapter { display: none; }
    .index-title { margin: 50px 0 40px; }
    .index-title h1 { font-size: 1.5rem; }
}
"""

CHAPTER_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} - 彩虹六号同人小说</title>
<style>
{css}
</style>
</head>
<body>
<nav class="top-nav">
    {prev_link}
    <span class="nav-chapter">第{num_cn}卷</span>
    {next_link}
</nav>
<main>
<h1>{title}</h1>
{content}
</main>
<nav class="bottom-nav">
    {prev_link}
    <a href="index.html">目录</a>
    {next_link}
</nav>
</body>
</html>"""

INDEX_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>彩虹六号同人小说</title>
<style>
{css}
</style>
</head>
<body>
<div class="index-title">
    <h1>彩虹六号同人小说</h1>
    <p>{chapter_count}卷 · 已完结</p>
</div>
<ol class="chapter-list">
{chapter_items}
</ol>
<div class="footer">
    <p>高桥悠人 系列</p>
</div>
</body>
</html>"""


def num_to_chinese(n):
    mapping = {1: '一', 2: '二', 3: '三', 4: '四', 5: '五', 6: '六',
               7: '七', 8: '八', 9: '九', 10: '十', 11: '十一', 12: '十二'}
    return mapping.get(n, str(n))


def discover_chapters():
    md_files = glob.glob('第*卷*.md')
    chapters = []
    for filepath in md_files:
        filename = os.path.basename(filepath)
        m = re.match(r'第([一二三四五六七八九十]+)卷_(.+)\.md$', filename)
        if not m:
            continue
        numeral = m.group(1)
        num = NUMERAL_MAP.get(numeral)
        if num is None:
            continue
        with open(filepath, 'r', encoding='utf-8') as f:
            first_line = f.readline().strip()
        title = first_line.lstrip('#').strip()
        html_filename = filename.replace('.md', '.html')
        chapters.append({
            'num': num,
            'filename': filename,
            'title': title,
            'html_filename': html_filename
        })
    chapters.sort(key=lambda c: c['num'])
    return chapters


def md_to_html(text):
    blocks = re.split(r'\n\s*\n', text.strip())

    result = []
    skipped_header_sep = False

    for i, block in enumerate(blocks):
        block = block.strip()
        if not block:
            continue

        # Skip H1 title (always first block)
        if i == 0 and block.startswith('# '):
            continue

        # Skip the FIRST --- after H1 (header separator)
        if not skipped_header_sep and block == '---':
            skipped_header_sep = True
            continue

        # Subsequent --- are scene breaks
        if block == '---':
            result.append('<hr>')
            continue

        # Subheadings
        if block.startswith('### '):
            result.append(f'<h3>{block[4:]}</h3>')
        elif block.startswith('## '):
            result.append(f'<h2>{block[3:]}</h2>')
        else:
            result.append(f'<p>{block}</p>')

    return '\n'.join(result)


def render_chapter_page(chapter, prev_chapter, next_chapter):
    with open(chapter['filename'], 'r', encoding='utf-8') as f:
        md_text = f.read()

    content_html = md_to_html(md_text)

    prev_link = f'<a href="{prev_chapter["html_filename"]}">← 上一卷</a>' if prev_chapter else '<span></span>'
    next_link = f'<a href="{next_chapter["html_filename"]}">下一卷 →</a>' if next_chapter else '<span></span>'

    html = CHAPTER_TEMPLATE.format(
        title=chapter['title'],
        css=CSS,
        num_cn=num_to_chinese(chapter['num']),
        prev_link=prev_link,
        next_link=next_link,
        content=content_html
    )

    with open(chapter['html_filename'], 'w', encoding='utf-8') as f:
        f.write(html)

    return chapter['html_filename']


def render_index(chapters):
    items = []
    for ch in chapters:
        items.append(
            f'<li><a href="{ch["html_filename"]}">'
            f'<span class="chapter-num">第{num_to_chinese(ch["num"])}卷</span>'
            f'<span class="chapter-title-text">{ch["title"]}</span>'
            f'</a></li>'
        )

    html = INDEX_TEMPLATE.format(
        css=CSS,
        chapter_count=len(chapters),
        chapter_items='\n'.join(items)
    )

    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(html)

    return 'index.html'


def main():
    chapters = discover_chapters()
    if not chapters:
        print("错误：未找到任何章节文件（第*卷*.md）")
        return

    print(f"发现 {len(chapters)} 个章节:")
    for ch in chapters:
        print(f"  {ch['filename']} -> {ch['html_filename']}")

    generated = []
    for i, ch in enumerate(chapters):
        prev_ch = chapters[i - 1] if i > 0 else None
        next_ch = chapters[i + 1] if i < len(chapters) - 1 else None
        out = render_chapter_page(ch, prev_ch, next_ch)
        generated.append(out)
        print(f"  生成: {out}")

    index_out = render_index(chapters)
    generated.append(index_out)
    print(f"  生成: {index_out}")

    print(f"\n完成！共生成 {len(generated)} 个文件。")
    print("运行 python -m http.server 即可本地预览。")


if __name__ == '__main__':
    main()
