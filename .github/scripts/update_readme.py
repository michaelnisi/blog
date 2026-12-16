#!/usr/bin/env python3
"""Rewrite the recent posts list in README.md from _posts/."""
import pathlib
import re

COUNT = 5
START = "<!-- recent-posts:start -->"
END = "<!-- recent-posts:end -->"

root = pathlib.Path(__file__).resolve().parents[2]
posts = sorted((root / "_posts").glob("*.md"), reverse=True)[:COUNT]

lines = []
for post in posts:
    match = re.search(r'^title:\s*"?(.*?)"?\s*$', post.read_text(), re.MULTILINE)
    title = match.group(1) if match else post.stem
    lines.append(f"- [{title}](_posts/{post.name})")

readme = root / "README.md"
text = readme.read_text()
block = f"{START}\n" + "\n".join(lines) + f"\n{END}"
readme.write_text(re.sub(re.escape(START) + ".*?" + re.escape(END), lambda _: block, text, flags=re.DOTALL))
