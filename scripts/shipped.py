"""Fill the "We ship" list in README.md from this account's public repos.

Newest push first. Runs weekly from .github/workflows/shipped.yml, or by hand:
GITHUB_TOKEN=... python3 scripts/shipped.py
"""
import json, os, re, urllib.request
from datetime import datetime

OWNER = "loitering-llc"
LIMIT = 6

def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as r:
        return json.load(r)

repos = get(f"https://api.github.com/users/{OWNER}/repos?type=owner&sort=pushed&per_page=100")
repos = [r for r in repos if not r["fork"] and not r["archived"] and r["name"] != OWNER][:LIMIT]

lines = []
for r in repos:
    when = datetime.strptime(r["pushed_at"], "%Y-%m-%dT%H:%M:%SZ")
    date = f"{when.day} {when:%B %Y}"
    about = f": {r['description'].rstrip('.')}" if r["description"] else ""
    lines.append(f"- **[{r['name']}]({r['html_url']})**{about}. <sub>{date}</sub>")
body = "\n".join(lines) or "- First teasers on the way."

path = os.path.join(os.path.dirname(__file__), "..", "README.md")
readme = open(path).read()
readme = re.sub(r"(<!-- shipped:start -->).*?(<!-- shipped:end -->)",
                lambda m: f"{m.group(1)}\n{body}\n{m.group(2)}", readme, flags=re.S)
open(path, "w").write(readme)
