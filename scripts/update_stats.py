"""Update locally hosted public GitHub statistics for Rustem82."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

USER = "Rustem82"
API = "https://api.github.com"
headers = {"Accept": "application/vnd.github+json", "User-Agent": "Rustem82-profile"}
if os.environ.get("GITHUB_TOKEN"):
    headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]

def get(path):
    with urlopen(Request(API + path, headers=headers), timeout=30) as response:
        return json.load(response)

def svg(profile, repos):
    metrics = [
        ("PUBLIC REPOSITORIES", profile["public_repos"], "#72dcff"),
        ("STARS RECEIVED", sum(r["stargazers_count"] for r in repos), "#bda0ff"),
        ("FOLLOWERS", profile["followers"], "#72dcff"),
        ("FORKS RECEIVED", sum(r["forks_count"] for r in repos), "#bda0ff"),
    ]
    cards = []
    for i, (label, val, color) in enumerate(metrics):
        x = 18 + 218*i
        cards.append(f'<g transform="translate({x},48)"><rect width="210" height="104" rx="12" fill="#17213d" stroke="#3b4b75"/><text x="105" y="33" font-size="11" fill="#a9b9d6" text-anchor="middle">{escape(label)}</text><text x="105" y="76" font-size="32" font-weight="bold" fill="{color}" text-anchor="middle">{val:,}</text></g>')
    return '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="186" viewBox="0 0 900 186" role="img" aria-label="Public GitHub statistics"><defs><linearGradient id="bg"><stop stop-color="#081325"/><stop offset="1" stop-color="#230e3f"/></linearGradient></defs><rect x="2" y="2" width="896" height="182" rx="17" fill="url(#bg)" stroke="#344672"/><g font-family="Arial,sans-serif"><text x="450" y="30" text-anchor="middle" font-size="14" font-weight="bold" fill="#dbe7ff">RUSTEM82 · PUBLIC GITHUB STATISTICS</text>' + "".join(cards) + '<text x="450" y="174" text-anchor="middle" font-size="11" fill="#9fb2d7">Public repositories only · Updated daily by GitHub Actions</text></g></svg>'

def main():
    profile = get(f"/users/{USER}")
    repos = []
    page = 1
    while True:
        batch = get(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    out = Path(__file__).resolve().parents[1] / "assets" / "statistics.svg"
    out.write_text(svg(profile, repos) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
