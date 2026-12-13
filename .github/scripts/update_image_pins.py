"""Bump the template's pinned Docker image tags to their latest release.

Scans the template's compose files for `image: repo:tag` lines whose tag
names at least a major and minor version (e.g. `v1.31`, `0.60.0-alpine`)
and rewrites each tag to the newest one on Docker Hub with the same major
version and the same format. Everything else is left for a human: tags
that only name a major version (`redis:7-alpine`) already float within it,
new major versions can break projects, and tags filled in by Copier
(`postgres:{{ postgres_version }}`) come from `copier.yml`. Images on
other registries are ignored.

Used only by `.github/workflows/pre-commit-autoupdate.yml` in this repo;
not part of the generated template.
"""

from __future__ import annotations

import json
import logging
import re
import urllib.request
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

IMAGE_RE = re.compile(
    r"^(?P<prefix>\s*image:\s*)(?P<repo>(?:[a-z0-9_-]+/)?[a-z0-9._-]+)"
    r":(?P<tag>v?\d+(?:\.\d+)+(?:-[\w.-]+)?)(?=\s|$)"
)
TAG_RE = re.compile(r"(?P<v>v?)(?P<version>\d+(?:\.\d+)+)(?P<suffix>(?:-[\w.-]+)?)")
TEMPLATE_DIR = Path("template")


def find_compose_files() -> list[Path]:
    """Return the template's compose files, whose names contain Jinja."""
    return sorted(
        path
        for path in TEMPLATE_DIR.iterdir()
        if path.is_file() and "docker-compose." in path.name
    )


def fetch_tags(repo: str) -> list[str]:
    """Fetch all tag names for a Docker Hub repo, following pagination."""
    if "/" not in repo:
        repo = f"library/{repo}"
    tags: list[str] = []
    url = f"https://hub.docker.com/v2/repositories/{repo}/tags?page_size=100"
    while url:
        with urllib.request.urlopen(url, timeout=30) as response:
            page = json.load(response)
        tags.extend(entry["name"] for entry in page["results"])
        url = page["next"]
    return tags


def parse_tag(tag: str) -> tuple[tuple[str, int, str], tuple[int, ...]] | None:
    """Split a tag into its format and version.

    Args:
        tag: A Docker image tag.

    Returns:
        The format (`v` prefix, number of version parts, suffix) and the
        version, or None if the tag isn't a release version.
    """
    match = TAG_RE.fullmatch(tag)
    if match is None:
        return None
    version = tuple(int(part) for part in match.group("version").split("."))
    return (match.group("v"), len(version), match.group("suffix")), version


def latest_tag(current: str, tags: list[str]) -> str:
    """Return the newest tag with current's format and major version."""
    parsed = parse_tag(current)
    if parsed is None:
        return current
    current_format, best_version = parsed
    best_tag = current
    for tag in tags:
        candidate = parse_tag(tag)
        if candidate is None:
            continue
        tag_format, version = candidate
        if tag_format != current_format or version[0] != best_version[0]:
            continue
        if version > best_version:
            best_version, best_tag = version, tag
    return best_tag


def main() -> None:
    """Bump every pinned image tag in the template's compose files."""
    tags_by_repo: dict[str, list[str]] = {}
    for file in find_compose_files():
        lines = file.read_text().splitlines()
        changed = False
        for index, line in enumerate(lines):
            match = IMAGE_RE.match(line)
            if match is None:
                continue
            repo, tag = match.group("repo"), match.group("tag")
            if repo not in tags_by_repo:
                tags_by_repo[repo] = fetch_tags(repo)
            new_tag = latest_tag(tag, tags_by_repo[repo])
            if new_tag == tag:
                continue
            logger.info("%s: %s:%s -> %s", file, repo, tag, new_tag)
            lines[index] = (
                f"{match.group('prefix')}{repo}:{new_tag}{line[match.end() :]}"
            )
            changed = True
        if changed:
            file.write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
