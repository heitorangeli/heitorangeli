
import os
import requests
from html import escape

USERNAME = os.environ["GH_USERNAME"]
TOKEN = os.environ["GITHUB_TOKEN"]

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json"
}

# Collect repositories
repositories = []
page = 1

while True:
    url = (
        f"https://api.github.com/users/{USERNAME}/repos"
        f"?per_page=100&page={page}&type=owner"
    )

    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()

    data = response.json()
    repositories.extend(
        repo for repo in data
        if not repo["fork"]
    )

    if len(data) < 100:
        break

    page += 1

# Collect language statistics
languages = {}

for repo in repositories:
    url = f"https://api.github.com/repos/{USERNAME}/{repo['name']}/languages"

    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()

    for language, size in response.json().items():
        languages[language] = languages.get(language, 0) + size

total = sum(languages.values())

if total == 0:
    raise RuntimeError("No language data found.")

languages = sorted(
    languages.items(),
    key=lambda item: item[1],
    reverse=True
)[:8]

# Language colors
colors = {
    "C++": "#f34b7d",
    "Python": "#3572A5",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "C": "#555555",
    "Java": "#b07219",
    "C#": "#178600",
    "PHP": "#4F5D95",
    "Go": "#00ADD8",
    "Rust": "#dea584",
    "Ruby": "#701516",
    "Shell": "#89e051",
    "SQL": "#e38c00"
}

# Generate SVG
width = 760
height = 100 + len(languages) * 48
bar_width = 420

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" '
    f'width="{width}" height="{height}" '
    f'viewBox="0 0 {width} {height}">',
    '<rect width="100%" height="100%" rx="14" fill="#0d1117"/>',
    '<text x="30" y="42" fill="#c9d1d9" '
    'font-size="22" font-weight="bold" '
    'font-family="Arial">Most Used Languages</text>'
]

for i, (language, size) in enumerate(languages):
    percentage = size / total * 100
    y = 82 + i * 48
    color = colors.get(language, "#8b949e")

    svg.append(
        f'<text x="30" y="{y}" fill="#c9d1d9" '
        f'font-size="14" font-family="Arial">'
        f'{escape(language)}</text>'
    )

    svg.append(
        f'<rect x="180" y="{y-13}" width="{bar_width}" '
        f'height="13" rx="6" fill="#30363d"/>'
    )

    svg.append(
        f'<rect x="180" y="{y-13}" '
        f'width="{bar_width * percentage / 100:.2f}" '
        f'height="13" rx="6" fill="{color}"/>'
    )

    svg.append(
        f'<text x="630" y="{y}" fill="#c9d1d9" '
        f'font-size="14" font-family="Arial">'
        f'{percentage:.1f}%</text>'
    )

svg.append("</svg>")

os.makedirs("dist", exist_ok=True)

with open("dist/github-languages.svg", "w", encoding="utf-8") as file:
    file.write("\n".join(svg))

print("Language chart generated successfully!")
