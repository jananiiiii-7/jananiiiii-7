
import json
import urllib.request
import html
from pathlib import Path

PROFILES = [
    "janani-sree.e356ce74",
    "janani-sree-d.e6fb9f69",
]

README = Path("README.md")
START = "<!-- CREDLY-BADGES:START -->"
END = "<!-- CREDLY-BADGES:END -->"


def fetch_badges(username):
    url = f"https://www.credly.com/users/{username}/badges.json?page=1&page_size=100"

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json",
        },
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.loads(response.read().decode("utf-8"))

    badges = []

    for item in result.get("data", []):
        if item.get("state") != "accepted":
            continue

        if item.get("public") is False:
            continue

        template = item.get("badge_template") or {}

        name = template.get("name", "Certification")
        image = (
            item.get("image_url")
            or (template.get("image") or {}).get("url")
            or template.get("image_url")
        )

        badge_id = item.get("id")

        if not image or not badge_id:
            continue

        badges.append({
            "id": badge_id,
            "name": name,
            "image": image,
            "url": f"https://www.credly.com/badges/{badge_id}/public_url",
        })

    return badges


def main():
    all_badges = {}

    for username in PROFILES:
        print(f"Fetching badges from {username}...")
        badges = fetch_badges(username)

        for badge in badges:
            all_badges[badge["id"]] = badge

    badges = sorted(
        all_badges.values(),
        key=lambda badge: badge["name"].lower()
    )

    if not badges:
        raise RuntimeError("No public accepted badges found.")

    cards = []

    for badge in badges:
        name = html.escape(badge["name"], quote=True)
        image = html.escape(badge["image"], quote=True)
        url = html.escape(badge["url"], quote=True)

        cards.append(
            f'<a href="{url}" target="_blank">'
            f'<img src="{image}" width="115" '
            f'alt="{name}" title="{name}"/>'
            f'</a>'
        )

    generated = "\n".join(cards)

    content = README.read_text(encoding="utf-8")

    if START not in content or END not in content:
        raise RuntimeError("Credly markers not found in README.md")

    before, remaining = content.split(START, 1)
    _, after = remaining.split(END, 1)

    updated = (
        before
        + START
        + "\n<div align=\"center\">\n"
        + generated
        + "\n</div>\n"
        + END
        + after
    )

    README.write_text(updated, encoding="utf-8")

    print(f"Updated README with {len(badges)} badges.")


if __name__ == "__main__":
    main()
