#!/usr/bin/env python3
"""The files of an Angular project that the frontend layer reads, shared by its build and the status check.

    roots(folder)          -> the source folders of the projects in angular.json, relative; Wrong when it cannot be used
    files(folder, exclude) -> {path from the folder: its path on disk} of the *.ts and *.html files, without tests, typings and stories
    settings(folder)       -> the files that can have a configuration value: environment*.ts, and JSON files with such a name

Standard library only.
"""

import fnmatch
import json
import os
import pathlib
import re

SKIP = {"node_modules", "dist", ".angular", ".git", "bin", "obj", "coverage"}
NOT_READ = re.compile(r"\.(spec|test|stories|d)\.ts$|(^|/)test-setup\.ts$")
SETTINGS = re.compile(r"(^|/)environments?/[^/]+\.(ts|json)$|(^|/)(environment[^/]*\.(ts|json)|[^/]*(config|settings|env)[^/]*\.json)$", re.IGNORECASE)


class Wrong(Exception):
    pass


def roots(folder):
    folder = pathlib.Path(folder)
    try:
        projects = json.loads(re.sub(r"^\s*//.*$", "", (folder / "angular.json").read_text(encoding="utf-8-sig"), flags=re.MULTILINE))["projects"]
        found = {(p.get("sourceRoot") or f"{p.get('root') or ''}/src").strip("/") for p in projects.values()}
    except OSError:
        raise Wrong(f"there is no angular.json in {folder}: this skill reads Angular projects only")
    except (ValueError, KeyError, AttributeError, TypeError):
        raise Wrong(f"angular.json in {folder} cannot be read")
    return sorted(r for r in found if (folder / r).is_dir() and ".." not in r.split("/"))


def _walk(folder):
    for root in roots(folder):
        for at, names, files in os.walk(folder / root):
            names[:] = sorted(n for n in names if n not in SKIP)
            for f in sorted(files):
                path = pathlib.Path(at) / f
                yield path.relative_to(folder).as_posix(), path


def files(folder, exclude=()):
    folder = pathlib.Path(folder)
    return dict(sorted((p, path) for p, path in _walk(folder) if p.endswith((".ts", ".html")) and not NOT_READ.search(p) and not any(fnmatch.fnmatchcase(p, x) for x in exclude)))


def settings(folder):
    return {p: path for p, path in _walk(pathlib.Path(folder)) if SETTINGS.search(p)}
