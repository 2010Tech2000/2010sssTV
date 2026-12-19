
import html
import json
import os
import re
import shutil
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

STYLESHEETS = (
    (
        "style.css",
        "https://2010tech.page.gd/style.css",
        "http://2010tech.page.gd/style.css",
        "https://2010tech.neocities.org/style.css",
    ),
    (
        "themes/theme-dark.css",
        "https://2010tech.page.gd/themes/theme-dark.css",
        "http://2010tech.page.gd/themes/theme-dark.css",
        "https://2010tech.neocities.org/themes/theme-dark.css",
    ),
)
STYLE_BACKUP_DIR = ROOT / "website" / "style-backups"

STYLESHEET_FALLBACK_SCRIPT = r"""
function siteStylesheetFallback(link) {
    var httpUrl = link.getAttribute("data-http-url");
    var mirrorUrl = link.getAttribute("data-mirror-url");

    if (window.location.protocol !== "https:" && httpUrl) {
        link.removeAttribute("data-http-url");
        link.href = httpUrl;
        return;
    }

    if (mirrorUrl) {
        link.removeAttribute("data-mirror-url");
        link.href = mirrorUrl;
        return;
    }

    link.onerror = null;
    link.href = link.getAttribute("data-local-url");
}
"""

THEME_INITIALIZER = r"""
var siteThemeControl = (function () {
    var root = document.documentElement;
    var key = "2010sssTV-theme";
    var theme = "dark";

    function getSavedTheme() {
        var saved = "";

        try {
            if (window.localStorage) {
                saved = window.localStorage.getItem(key) || "";
            }
        } catch (e) {}

        if (saved !== "dark" && saved !== "blue" && saved !== "classic") {
            var cookies = document.cookie.split(";");
            var prefix = key + "=";
            var i;

            for (i = 0; i < cookies.length; i++) {
                var cookie = cookies[i].replace(/^\s+/, "");
                if (cookie.indexOf(prefix) === 0) {
                    saved = cookie.substring(prefix.length);
                    break;
                }
            }
        }

        return saved === "blue" || saved === "classic" ? "blue" : "dark";
    }

    function applyTheme(value) {
        theme = value;
        root.className = "theme-" + value;
    }

    function saveTheme() {
        var expires = new Date();
        expires.setTime(expires.getTime() + 31536000000);
        document.cookie = key + "=" + theme + "; expires="
            + expires.toUTCString() + "; path=/";

        try {
            if (window.localStorage) {
                window.localStorage.setItem(key, theme);
            }
        } catch (e) {}
    }

    applyTheme(getSavedTheme());

    return {
        current: function () {
            return theme;
        },
        toggle: function () {
            applyTheme(theme === "dark" ? "blue" : "dark");
            saveTheme();
            return theme;
        }
    };
})();
"""

THEME_TOGGLE_SCRIPT = r"""
(function () {
    var button = document.getElementById("theme-toggle");

    if (!button) {
        return;
    }

    function updateLabel(theme) {
        button.innerHTML = theme === "dark"
            ? "Switch to blue theme"
            : "Switch to dark theme";
    }

    updateLabel(siteThemeControl.current());
    button.onclick = function () {
        updateLabel(siteThemeControl.toggle());
    };
})();
"""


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
    lines = []
    list_item = re.compile(r" {0,3}(?:[-+*]|\d+[.)])\s+")
    in_fence = False

    for line in source.splitlines():
        if line.strip().startswith(("```", "~~~")):
            in_fence = not in_fence
            lines.append(line)
            continue

        if (
            not in_fence
            and list_item.match(line)
            and lines
            and lines[-1].strip()
            and not list_item.match(lines[-1])
        ):
            lines.append("")

        lines.append(line)

    return markdown.markdown(
        "\n".join(lines),
        extensions=["tables", "fenced_code", "sane_lists"],
    )


def page(title, content, root_path):
    title = html.escape(title)
    page_suffix = "" if title == "Home" else " /" + title

    return f"""<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN"
    "http://www.w3.org/TR/html4/loose.dtd">
<html class="theme-dark">
<head>
    <title>{title} - 2010sssTV</title>
    <link rel="icon" type="image/png" href="http://2010tech.page.gd/icons/2010sssTV.png">
    <meta http-equiv="Content-Type"
          content="text/html; charset=UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <script type="text/javascript">
    {STYLESHEET_FALLBACK_SCRIPT}
    </script>
    <link rel="stylesheet" type="text/css"
        href="{STYLESHEETS[0][1]}"
        data-http-url="{STYLESHEETS[0][2]}"
        data-mirror-url="{STYLESHEETS[0][3]}"
        data-local-url="{root_path}style.css"
        onerror="siteStylesheetFallback(this)">
    <link rel="stylesheet" type="text/css"
        href="{STYLESHEETS[1][1]}"
        data-http-url="{STYLESHEETS[1][2]}"
        data-mirror-url="{STYLESHEETS[1][3]}"
        data-local-url="{root_path}themes/theme-dark.css"
        onerror="siteStylesheetFallback(this)">
    <link rel="stylesheet" type="text/css"
          href="{root_path}theme-fallback.css">
    <script type="text/javascript">
    {THEME_INITIALIZER}
    </script>
</head>
<body id="top">
    <div class="window">
        <div class="window-header">
            <span>2010sssTV{page_suffix}</span>
            <a href="#sidebar" class="jump-btn">Menu &#9660;</a>
        </div>

        <table class="container" border="0" cellpadding="0" cellspacing="15">
            <tr>
                <td class="main-content">
                    {content}
                </td>

                <td class="sidebar" id="sidebar" width="240">
                    <div class="sidebar-card">
                        <div class="sidebar-card-title">Pages</div>
                        <div class="sidebar-card-body">
                            <ul>
                                <li>&#9658; <a href="{root_path}">Home</a></li>
                                <li>&#9658; <a href="{root_path}readme/">About the app (readme)</a></li>
                                <li>&#9658; <a href="{root_path}releases/">Releases</a></li>
                                <li>&#9658; <a href="{root_path}downloads/">Downloads</a></li>
                            </ul>
                        </div>
                    </div>

                    <div class="sidebar-card">
                        <div class="sidebar-card-title">Go to 2010Tech's website</div>
                        <div class="sidebar-card-body">
                            <ul>
                                <li>&#9658; <a href="http://2010tech.page.gd/">Main Page</a></li>
                            </ul>
                        </div>
                    </div>

                    <div class="sidebar-card">
                        <div class="sidebar-card-title">GitHub links</div>
                        <div class="sidebar-card-body">
                            <ul>
                                <li>&#9658; <a href="https://github.com/2010Tech2000/2010sssTV">GitHub source</a></li>
                                <li>&#9658; <a href="https://github.com/2010Tech2000/2010sssTV/releases">GitHub releases</a></li>
                            </ul>
                        </div>
                    </div>

                    <div class="sidebar-card">
                        <div class="sidebar-card-title">Appearance</div>
                        <div class="sidebar-card-body">
                            <button type="button" class="btn" id="theme-toggle"
                                    style="display: block; width: 100%; box-sizing: border-box;">
                                Turn off dark theme
                            </button>
                        </div>
                    </div>
                </td>
            </tr>
        </table>
    </div>

    <div style="width: 100%; color: #FFFFFF; text-align: center; padding: 6px 0; text-shadow: 1px 1px 2px #000000; filter: drop-shadow(1px 1px 2px rgba(0, 0, 0, 0.7));">
        2010sssTV &mdash;
        <a href="https://github.com/2010Tech2000/2010sssTV">GitHub repository</a>
        | 2010Tech
    </div>
    <script type="text/javascript">
    {THEME_TOGGLE_SCRIPT}
    </script>
</body>
</html>
"""


def write_page(route, title, content):
    root_path = "../" if route else "./"
    output_dir = OUTPUT / route if route else OUTPUT
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "index.html").write_text(
        page(title, content, root_path),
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
        "#",
    )
    content = content.replace(
        f"https://github.com/{OWNER}/{REPO}/releases",
        "../releases/",
    )
    content = content.replace(
        'href="NOTICE"',
        f'href="https://github.com/{OWNER}/{REPO}/blob/main/NOTICE"',
    )
    content = f'<div class="content-box markdown-body">{content}</div>'

    write_page("readme", "README", content)


def build_releases(releases):
    content = ""

    if not releases:
        content += (
            '<div class="content-box"><p>No published releases yet.</p></div>'
        )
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
            assets = release_assets_markup(release.get("assets", []))

            content += f"""
            <div class="content-box release">
                <h3 class="release-title">{name}</h3>
                <p class="metadata">
                    Version: {tag} | Published: {date}
                </p>
                <div class="markdown-body">
                    {body}
                </div>
                {assets}
            </div>
            """

    write_page("releases", "Releases", content)


def release_assets_markup(assets):
    if not assets:
        return ""

    rows = []

    for asset in assets:
        asset_name = html.escape(asset.get("name", "Download"))
        url = html.escape(asset.get("browser_download_url", ""), quote=True)
        size = format_size(asset.get("size", 0))
        count = asset.get("download_count", 0)
        count_label = "download" if count == 1 else "downloads"

        rows.append(f"""
            <tr>
                <td class="release-asset-name">
                    <a href="{url}">{asset_name}</a>
                </td>
                <td class="release-asset-stats">{size}</td>
                <td class="release-asset-stats">
                    {count} {count_label}
                </td>
            </tr>
        """)

    return f"""
        <div class="release-assets">
            <h4 class="release-assets-heading">
                Assets <span>({len(assets)})</span>
            </h4>
            <table class="release-assets-table"
                   border="0" cellpadding="0" cellspacing="0">
                <tbody>
                    {''.join(rows)}
                </tbody>
            </table>
        </div>
    """


def build_downloads(releases):
    content = '<div class="content-box"><h2>Downloads</h2>'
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
            count_label = "download" if count == 1 else "downloads"

            content += f"""
            <li>
                <a href="{url}">{asset_name}</a>
                ({size}, {count} {count_label})
            </li>
            """

        content += "</ul>"

    if not found_assets:
        content += "<p>No downloadable release files yet.</p>"

    content += "</div>"
    write_page("downloads", "Downloads", content)


def build_home():
    readme = (ROOT / "README.md").read_text(encoding="utf-8-sig")
    intro_lines = readme.splitlines()[:10]
    if intro_lines and intro_lines[0].startswith("# "):
        intro_lines[0] = "#" + intro_lines[0]
    intro = convert_markdown("\n".join(intro_lines))
    content = f'<div class="content-box markdown-body">{intro}</div>'
    content += """
    <div class="content-box">
        <h2>Explore the project</h2>

        <ul>
            <li><a href="readme/">Read about the application</a></li>
            <li><a href="releases/">View release notes</a></li>
            <li><a href="downloads/">Download the application</a></li>
        </ul>
    </div>
    """

    write_page("", "Home", content)


def refresh_stylesheet_backups():
    for relative_path, primary_url, _, _ in STYLESHEETS:
        backup_path = STYLE_BACKUP_DIR / relative_path

        try:
            with urllib.request.urlopen(primary_url, timeout=20) as response:
                stylesheet = response.read()
            if not stylesheet:
                raise ValueError("empty stylesheet response")
        except (OSError, urllib.error.URLError, ValueError) as error:
            if backup_path.is_file():
                print(
                    f"Could not refresh {relative_path}; "
                    "keeping the existing backup."
                )
            else:
                print(f"No backup available for {relative_path}: {error}")
            continue

        backup_path.parent.mkdir(parents=True, exist_ok=True)
        backup_path.write_bytes(stylesheet)
        print(f"Updated stylesheet backup: {relative_path}")


def copy_stylesheet_backups():
    for relative_path, _, _, _ in STYLESHEETS:
        backup_path = STYLE_BACKUP_DIR / relative_path
        if not backup_path.is_file():
            continue

        output_path = OUTPUT / relative_path
        output_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(backup_path, output_path)


def main():
    print("Refreshing stylesheet backups...")
    refresh_stylesheet_backups()

    print("Fetching GitHub releases...")
    releases = get_releases()

    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir(parents=True)

    print("Generating README...")
    build_readme()

    print("Generating releases...")
    build_releases(releases)

    print("Generating downloads...")
    build_downloads(releases)

    print("Generating homepage...")
    build_home()

    css = ROOT / "website" / "theme-fallback.css"
    (OUTPUT / "theme-fallback.css").write_text(
        css.read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    copy_stylesheet_backups()

    (OUTPUT / ".nojekyll").write_text("", encoding="utf-8")

    print("Website generated successfully!")


if __name__ == "__main__":
    main()
