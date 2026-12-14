#!/usr/bin/env python3
import calendar
import json
import re
from datetime import date
from pathlib import Path


POSTS = Path("_posts")
ARCHIVES = Path("archives")


def yaml_string(value):
    return json.dumps(value, ensure_ascii=False)


def main():
    pages = {}
    for post in POSTS.glob("*.md"):
        text = post.read_text(encoding="utf-8")
        frontmatter = text.split("---", 2)[1]
        if re.search(r"^published:\s*false\s*$", frontmatter, re.M):
            continue
        match = re.search(r'^permalink:\s*"([^"]+)"', frontmatter, re.M)
        if not match:
            match = re.match(r"^(\d{4})-(\d{2})-(\d{2})-(.+)$", post.stem)
            if not match:
                raise ValueError(f"Cannot determine post permalink for {post}")
            permalink = f"/{match[1]}/{match[2]}/{match[3]}/{match[4]}/"
        else:
            permalink = match.group(1)

        parts = permalink.strip("/").split("/")
        if len(parts) < 4 or not all(part.isdigit() for part in parts[:3]):
            raise ValueError(f"Invalid post permalink in {post}: {match.group(1)}")

        year, month, day = parts[:3]
        pages[(year,)] = (f"Posts for {year}", f"/{year}/")
        pages[(year, month)] = (
            f"{calendar.month_name[int(month)]} {year}",
            f"/{year}/{month}/",
        )
        current_date = date(int(year), int(month), int(day))
        pages[(year, month, day)] = (
            f"Posts from {current_date.strftime('%B %-d, %Y')}",
            f"/{year}/{month}/{day}/",
        )

    for old_page in ARCHIVES.rglob("*.md") if ARCHIVES.exists() else []:
        old_page.unlink()

    for parts, (title, permalink) in pages.items():
        target = ARCHIVES.joinpath(*parts[:-1], f"{parts[-1]}.md")
        target.parent.mkdir(parents=True, exist_ok=True)
        metadata = [
            "layout: archive",
            f"title: {yaml_string(title)}",
            f'archive_year: "{parts[0]}"',
            f"permalink: {yaml_string(permalink)}",
        ]
        if len(parts) > 1:
            metadata.append(f'archive_month: "{int(parts[1]):02d}"')
        if len(parts) > 2:
            metadata.append(f'archive_day: "{int(parts[2]):02d}"')
        target.write_text("---\n" + "\n".join(metadata) + "\n---\n", encoding="utf-8")

    print(f"Generated {len(pages)} archive pages.")


if __name__ == "__main__":
    main()
