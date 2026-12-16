#!/usr/bin/env python3
"""Validate the profile README pages and their SVG assets."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent.parent
PAGES = {
    "README.md": "tab-profile-active",
    "PROJECTS.md": "tab-projects-active",
}
STATS_IDS = ("repos", "stars", "followers")
ANIMATED = (
    "header.svg",
    "card-github.svg",
    "card-telegram.svg",
    "card-nexttools.svg",
)
TABS = (
    "tab-profile.svg",
    "tab-profile-active.svg",
    "tab-projects.svg",
    "tab-projects-active.svg",
)

errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def local_target(value: str) -> str | None:
    value = value.strip()
    if not value or value.startswith(("http://", "https://", "#", "mailto:")):
        return None
    return value.split("#", 1)[0].split("?", 1)[0]


def check_page(name: str, active_tab: str) -> None:
    path = ROOT / name
    if not path.is_file():
        fail(f"{name}: missing page")
        return
    text = path.read_text(encoding="utf-8")
    if active_tab not in text:
        fail(f"{name}: does not reference its active tab {active_tab}*")
    if "tab-" not in text:
        fail(f"{name}: no tabs found")
    references = re.findall(r'(?:src|srcset|href)="([^"]+)"', text)
    for value in references:
        target = local_target(value)
        if target and not (ROOT / target).is_file():
            fail(f"{name}: missing local target {target}")
    if text.count("tab-profile-active") + text.count("tab-profile.svg") + text.count("tab-profile-mobile") == 0:
        fail(f"{name}: missing Profile tab")
    if text.count("tab-projects-active") + text.count("tab-projects.svg") + text.count("tab-projects-mobile") == 0:
        fail(f"{name}: missing Projects tab")


def check_svg(path: Path) -> None:
    try:
        root = ElementTree.parse(path).getroot()
    except ElementTree.ParseError as error:
        fail(f"{path.name}: invalid XML ({error})")
        return
    if root.tag.rsplit("}", 1)[-1] != "svg":
        fail(f"{path.name}: root element is not <svg>")
    for attribute in ("width", "height", "viewBox"):
        if not root.get(attribute):
            fail(f"{path.name}: missing {attribute}")
    children = {child.tag.rsplit("}", 1)[-1] for child in root}
    if "title" not in children or "desc" not in children:
        fail(f"{path.name}: missing <title> or <desc>")
    labeled = (root.get("aria-labelledby") or "").split()
    if root.get("role") != "img" or not labeled:
        fail(f"{path.name}: missing role/aria-labelledby")
    for label in labeled:
        if not any(element.get("id") == label for element in root):
            fail(f"{path.name}: aria-labelledby points to missing id {label}")
    if "c2pa" in path.read_text(encoding="utf-8").lower():
        fail(f"{path.name}: still contains C2PA metadata")


def check_stats() -> None:
    text = (ROOT / "assets/stats.svg").read_text(encoding="utf-8")
    for identifier in STATS_IDS:
        match = re.search(rf'id="{identifier}"[^>]*>(\d+)<', text)
        if not match:
            fail(f"assets/stats.svg: missing numeric {identifier}")


def check_pairs() -> None:
    for name in ANIMATED:
        animated = ROOT / "assets" / name
        static = ROOT / "assets" / name.replace(".svg", "-static.svg")
        if not static.is_file():
            fail(f"assets/{static.name}: missing reduced-motion variant")
            continue
        if "<animate" in static.read_text(encoding="utf-8"):
            fail(f"assets/{static.name}: still animated")
        if not animated.is_file() or "<animate" not in animated.read_text(encoding="utf-8"):
            fail(f"assets/{name}: expected animation")
    for name in TABS:
        mobile = ROOT / "assets" / name.replace(".svg", "-mobile.svg")
        if not mobile.is_file():
            fail(f"assets/{mobile.name}: missing mobile tab variant")


def check_avatar() -> None:
    header = ROOT / "assets/header.svg"
    if not header.is_file():
        return
    text = header.read_text(encoding="utf-8")
    matches = re.findall(r'<image id="avatar"[^>]*href="([^"]+)"', text)
    if len(matches) != 1:
        fail(f"assets/header.svg: expected one avatar, found {len(matches)}")
    elif not matches[0].startswith("data:image/"):
        fail("assets/header.svg: avatar is not embedded as a data URI")


def main() -> int:
    for page, active_tab in PAGES.items():
        check_page(page, active_tab)
    for svg in sorted((ROOT / "assets").glob("*.svg")):
        check_svg(svg)
    check_stats()
    check_pairs()
    check_avatar()
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1
    print("profile assets are valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
