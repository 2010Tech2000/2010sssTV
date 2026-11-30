
import html
import json
import os
import urllib.request
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "_site"

OWNER = "2010Tech2000"
REPO = "2010sssTV"

GITHUB_API = (
    f"https://api.github.com/repos/{OWNER}/{REPO}/releases"
)

OUTPUT.mkdir(exist_ok=True)


def get_releases():
    request = urllib.request.Request(
        GITHUB_API + "?per_page=100",
        headers={
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "2010sssTV-Website-Builder",
        },
    )

    token = os.environ.get("GITHUB_TOKEN")

    if token:
        request.add_header("Authorization", f"Bearer {token}")

    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def convert_markdown(source):
    return markdown.markdown(
        source,
        extensions=["tables", "fenced_code", "sane_lists"],
    )


def page(title, content):
    title = html.escape(title)

    return f"""<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN"
    "http://www.w3.org/TR/html4/loose.dtd">
<html>
<head>
    <title>{title} - 2010sssTV</title>
    <meta http-equiv="Content-Type"
          content="text/html; charset=UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <link rel="stylesheet" type="text/css" href="style.css">
</head>
<body>
    <div id="container">
        <div id="header">
            <h1>2010sssTV</h1>
            <p>SSTV for legacy Android devices</p>
        </div>

        <div id="navigation">
            <a href="index.html">Home</a>
            <a href="readme.html">README</a>
            <a href="releases.html">Releases</a>
            <a href="downloads.html">Downloads</a>
            <a href="https://github.com/2010Tech2000/2010sssTV">Source</a>
        </div>

        <div id="content">
            {content}
        </div>

        <div id="footer">
            2010sssTV &mdash;
            <a href="https://github.com/2010Tech2000/2010sssTV">
                GitHub repository
            </a>
        </div>
    </div>
</body>
</html>
"""


def write_page(filename, title, content):
    (OUTPUT / filename).write_text(
        page(title, content),
        encoding="utf-8",
    )


def format_size(size):
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.2f} MB"
    if size >= 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size} bytes"


def build_readme():
    readme = (ROOT / "README.md").read_text(encoding="utf-8-sig")
    content = convert_markdown(readme)

    # Keep README links to this project inside the website.
    content = content.replace(
        f"https://github.com/{OWNER}/{REPO}#",
        "readme.html#",
    )
    content = content.replace(
        f"https://github.com/{OWNER}/{REPO}/releases",
        "releases.html",
    )

    write_page("readme.html", "README", content)


def build_releases(releases):
    content = "<h2>Release history</h2>"

    if not releases:
        content += "<p>No published releases yet.</p>"
    else:
        for release in releases:
            name = html.escape(
                release.get("name") or release.get("tag_name", "Release")
            )
            tag = html.escape(release.get("tag_name", ""))
            date = html.escape(
                (release.get("published_at") or "")[:10]
            )
            body = convert_markdown(release.get("body") or "")

            content += f"""
            <div class="release">
                <h3>{name}</h3>
                <p class="metadata">
                    Version: {tag} | Published: {date}
                </p>
                {body}
            </div>
            """

    write_page("releases.html", "Releases", content)


def build_downloads(releases):
    content = "<h2>Downloads</h2>"
    content += "<p>Download the APK files attached to each release.</p>"

    found_assets = False

    for release in releases:
        assets = release.get("assets", [])

        if not assets:
            continue

        found_assets = True
        name = html.escape(
            release.get("name") or release.get("tag_name", "Release")
        )

        content += f"<h3>{name}</h3><ul>"

        for asset in assets:
            asset_name = html.escape(asset.get("name", "Download"))
            url = html.escape(asset.get("browser_download_url", ""), quote=True)
            size = format_size(asset.get("size", 0))
            count = asset.get("download_count", 0)

            content += f"""
            <li>
                <a href="{url}">{asset_name}</a>
                ({size}, {count} downloads)
            </li>
            """

        content += "</ul>"

    if not found_assets:
        content += "<p>No downloadable release files yet.</p>"

    write_page("downloads.html", "Downloads", content)


def build_home(releases):
    content = """
    <h2>Welcome to 2010sssTV</h2>

    <p>
        2010sssTV is an SSTV application for Android,
        designed to bring Slow Scan Television to older devices.
    </p>

    <p>
        The application supports SSTV transmission and reception,
        along with an image editor.
    </p>

    <h3>Explore the project</h3>

    <ul>
        <li><a href="readme.html">Read about the application</a></li>
        <li><a href="releases.html">View release notes</a></li>
        <li><a href="downloads.html">Download the application</a></li>
    </ul>
    """

    if releases:
        latest = releases[0]
        version = html.escape(latest.get("tag_name", "Latest release"))
        content += f"""
        <h3>Latest release: {version}</h3>
        <p><a href="downloads.html">Get the latest download</a></p>
        """

    write_page("index.html", "Home", content)


def main():
    print("Fetching GitHub releases...")
    releases = get_releases()

    print("Generating README...")
    build_readme()

    print("Generating releases...")
    build_releases(releases)

    print("Generating downloads...")
    build_downloads(releases)

    print("Generating homepage...")
    build_home(releases)

    css = ROOT / "website" / "style.css"
    (OUTPUT / "style.css").write_text(
        css.read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    (OUTPUT / ".nojekyll").write_text("", encoding="utf-8")

    print("Website generated successfully!")


if __name__ == "__main__":
    main()
