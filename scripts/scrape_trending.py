#!/usr/bin/env python3
"""
Scrape GitHub trending repositories and return structured data.
Usage: python3 scrape_trending.py [--lang <language>] [--since <daily|weekly|monthly>] [--readme]
"""

import argparse
import json
import re
import urllib.request
import urllib.error


def fetch_url(url: str, timeout: int = 30) -> str:
    """Fetch content from URL with proper headers."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8")


def fetch_trending_page(language: str = "", since: str = "daily") -> str:
    """Fetch the GitHub trending page HTML."""
    url = "https://github.com/trending"
    if language:
        url += f"/{language}"
    url += f"?since={since}"
    return fetch_url(url)


def fetch_readme(repo_path: str) -> str:
    """Fetch README content from a GitHub repository."""
    # Try different README filenames
    readme_names = ["README.md", "readme.md", "README.rst", "README.txt", "readme.txt"]

    for readme_name in readme_names:
        raw_url = f"https://raw.githubusercontent.com/{repo_path}/main/{readme_name}"
        try:
            content = fetch_url(raw_url, timeout=10)
            return content
        except urllib.error.HTTPError:
            # Try master branch
            raw_url = f"https://raw.githubusercontent.com/{repo_path}/master/{readme_name}"
            try:
                content = fetch_url(raw_url, timeout=10)
                return content
            except urllib.error.HTTPError:
                continue
        except Exception:
            continue

    # Fallback: try to extract README from GitHub page
    try:
        html = fetch_url(f"https://github.com/{repo_path}", timeout=10)
        readme_match = re.search(
            r'<article[^>]*class="[^"]*markdown-body[^"]*"[^>]*>(.*?)</article>',
            html,
            re.DOTALL
        )
        if readme_match:
            # Strip HTML tags and get plain text
            text = re.sub(r'<[^>]+>', '', readme_match.group(1))
            return text.strip()
    except Exception:
        pass

    return ""


def extract_readme_summary(readme: str, max_lines: int = 30) -> str:
    """Extract a summary from README content."""
    if not readme:
        return ""

    lines = readme.split("\n")
    summary_lines = []
    in_code_block = False
    header_found = False

    for line in lines:
        # Skip empty lines at the beginning
        if not summary_lines and not line.strip():
            continue

        # Track code blocks
        if line.strip().startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue

        # Skip badges, images, and heavy formatting
        if re.match(r'^\[!\[', line) or re.match(r'^<img', line):
            continue
        if re.match(r'^!\[', line) and 'badge' in line.lower():
            continue

        # Clean up markdown links but keep text
        cleaned = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', line)
        # Clean up images
        cleaned = re.sub(r'!\[([^\]]*)\]\([^)]+\)', '', cleaned)
        # Clean up HTML tags
        cleaned = re.sub(r'<[^>]+>', '', cleaned)

        if cleaned.strip():
            summary_lines.append(cleaned.rstrip())
            # Check if we've found a header and enough content
            if cleaned.startswith("#"):
                header_found = True
            if header_found and len(summary_lines) >= max_lines:
                break

    # Limit total lines
    return "\n".join(summary_lines[:max_lines])


def parse_trending_repos(html: str) -> list[dict]:
    """Parse trending repositories from HTML."""
    repos = []

    # Match each repo article/row
    repo_pattern = r'<article[^>]*class="[^"]*Box-row[^"]*"[^>]*>(.*?)</article>'
    repo_matches = re.findall(repo_pattern, html, re.DOTALL)

    for repo_html in repo_matches:
        repo = {}

        # Extract repo path (owner/name)
        path_match = re.search(r'<h2[^>]*>.*?href="/([^"]+)"', repo_html, re.DOTALL)
        if path_match:
            repo["path"] = path_match.group(1).strip()
            repo["url"] = f"https://github.com/{repo['path']}"

            # Split into owner and name
            parts = repo["path"].split("/")
            repo["owner"] = parts[0] if parts else ""
            repo["name"] = parts[1] if len(parts) > 1 else ""

        # Extract description
        desc_match = re.search(r'<p[^>]*class="[^"]*col-9[^"]*"[^>]*>(.*?)</p>', repo_html, re.DOTALL)
        if desc_match:
            desc = re.sub(r'<[^>]+>', '', desc_match.group(1))
            repo["description"] = desc.strip()

        # Extract language
        lang_match = re.search(
            r'<span[^>]*itemprop="programmingLanguage"[^>]*>([^<]+)</span>',
            repo_html
        )
        repo["language"] = lang_match.group(1).strip() if lang_match else ""

        # Extract stars count
        stars_match = re.search(
            r'href="/[^"]+/stargazers"[^>]*>\s*<svg[^>]*>.*?</svg>\s*([\d,]+)',
            repo_html,
            re.DOTALL
        )
        if stars_match:
            repo["stars"] = stars_match.group(1).strip()

        # Extract forks count
        forks_match = re.search(
            r'href="/[^"]+/forks"[^>]*>\s*<svg[^>]*>.*?</svg>\s*([\d,]+)',
            repo_html,
            re.DOTALL
        )
        if forks_match:
            repo["forks"] = forks_match.group(1).strip()

        # Extract stars today
        stars_today_match = re.search(r'([\d,]+)\s*stars\s*today', repo_html)
        if stars_today_match:
            repo["stars_today"] = stars_today_match.group(1).strip()

        if repo.get("path"):
            repos.append(repo)

    return repos


def format_output(repos: list[dict], format_type: str = "markdown", include_readme: bool = False) -> str:
    """Format repos for output."""
    if format_type == "json":
        if include_readme:
            for repo in repos:
                readme = fetch_readme(repo["path"])
                repo["readme"] = extract_readme_summary(readme)
        return json.dumps(repos, indent=2, ensure_ascii=False)

    lines = ["# GitHub Trending Repositories\n"]

    for i, repo in enumerate(repos, 1):
        lines.append(f"## {i}. [{repo.get('path', 'Unknown')}]({repo.get('url', '')})")

        if repo.get("description"):
            lines.append(f"\n> {repo['description']}")

        meta = []
        if repo.get("language"):
            meta.append(f"Language: {repo['language']}")
        if repo.get("stars"):
            meta.append(f"Stars: {repo['stars']}")
        if repo.get("forks"):
            meta.append(f"Forks: {repo['forks']}")
        if repo.get("stars_today"):
            meta.append(f"Stars today: {repo['stars_today']}")

        if meta:
            lines.append(f"\n{' | '.join(meta)}")

        # Fetch and add README summary
        if include_readme:
            readme = fetch_readme(repo["path"])
            if readme:
                summary = extract_readme_summary(readme)
                lines.append(f"\n### README\n\n```\n{summary}\n```")

        lines.append("\n---\n")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Scrape GitHub trending repositories")
    parser.add_argument("--lang", default="", help="Filter by language (e.g., python, javascript)")
    parser.add_argument("--since", choices=["daily", "weekly", "monthly"], default="daily",
                        help="Time range (default: daily)")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown",
                        help="Output format (default: markdown)")
    parser.add_argument("--readme", action="store_true",
                        help="Include README summary for each repo (slower)")
    parser.add_argument("--limit", type=int, default=0,
                        help="Limit number of repos to fetch (0 = all)")
    args = parser.parse_args()

    html = fetch_trending_page(args.lang, args.since)
    repos = parse_trending_repos(html)

    if args.limit > 0:
        repos = repos[:args.limit]

    output = format_output(repos, args.format, args.readme)
    print(output)


if __name__ == "__main__":
    main()