#!/usr/bin/env python3
"""Parse, compare and validate semantic versions from the command line.

Stdlib-only Python CLI. Implements SemVer 2.0.0 parsing and precedence
rules (https://semver.org). No network, no dependencies.

Usage:
  python3 semver_tool.py parse 1.2.3-alpha.1+build.42
  python3 semver_tool.py compare 1.2.3 1.2.4
  python3 semver_tool.py validate 1.2.3
  python3 semver_tool.py sort 2.0.0 1.0.0 1.2.3-alpha.1
  python3 semver_tool.py bump 1.2.3 minor
"""
import argparse
import re
import sys

SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)


class SemVer:
    def __init__(self, text):
        m = SEMVER_RE.match(text.strip())
        if not m:
            raise ValueError(f"invalid semantic version: {text!r}")
        self.major = int(m.group(1))
        self.minor = int(m.group(2))
        self.patch = int(m.group(3))
        self.prerelease = m.group(4) or ""
        self.build = m.group(5) or ""
        self.original = text.strip()

    def __str__(self):
        s = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease:
            s += f"-{self.prerelease}"
        if self.build:
            s += f"+{self.build}"
        return s

    def _pre_key(self):
        if not self.prerelease:
            return (1,)
        parts = []
        for ident in self.prerelease.split("."):
            if ident.isdigit():
                parts.append((0, int(ident), ""))
            else:
                parts.append((1, 0, ident))
        return (0, parts)

    def compare(self, other):
        for a, b in ((self.major, other.major), (self.minor, other.minor), (self.patch, other.patch)):
            if a != b:
                return -1 if a < b else 1
        ka, kb = self._pre_key(), other._pre_key()
        if ka == kb:
            return 0
        return -1 if ka < kb else 1

    def bump(self, part):
        if part == "major":
            return SemVer(f"{self.major + 1}.0.0")
        if part == "minor":
            return SemVer(f"{self.major}.{self.minor + 1}.0")
        if part == "patch":
            return SemVer(f"{self.major}.{self.minor}.{self.patch + 1}")
        raise ValueError(f"unknown bump part: {part}")


def cmd_parse(args):
    v = SemVer(args.version)
    print(f"version:    {v}")
    print(f"major:      {v.major}")
    print(f"minor:      {v.minor}")
    print(f"patch:      {v.patch}")
    print(f"prerelease: {v.prerelease or '(none)'}")
    print(f"build:      {v.build or '(none)'}")
    return 0


def cmd_compare(args):
    a, b = SemVer(args.a), SemVer(args.b)
    c = a.compare(b)
    if c < 0:
        print(f"{a} < {b}")
    elif c > 0:
        print(f"{a} > {b}")
    else:
        print(f"{a} == {b}")
    return 0


def cmd_validate(args):
    SemVer(args.version)
    print(f"{args.version.strip()} is a valid semantic version")
    return 0


def cmd_sort(args):
    versions = [SemVer(v) for v in args.versions]
    from functools import cmp_to_key
    versions.sort(key=cmp_to_key(lambda x, y: x.compare(y)))
    for v in versions:
        print(v)
    return 0


def cmd_bump(args):
    print(SemVer(args.version).bump(args.part))
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="Parse, compare and validate semantic versions (SemVer 2.0.0).")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("parse", help="break a version into its parts")
    s.add_argument("version")
    s.set_defaults(func=cmd_parse)
    s = sub.add_parser("compare", help="compare two versions by precedence")
    s.add_argument("a")
    s.add_argument("b")
    s.set_defaults(func=cmd_compare)
    s = sub.add_parser("validate", help="check a version is valid (exit 1 if not)")
    s.add_argument("version")
    s.set_defaults(func=cmd_validate)
    s = sub.add_parser("sort", help="sort versions by precedence, lowest first")
    s.add_argument("versions", nargs="+")
    s.set_defaults(func=cmd_sort)
    s = sub.add_parser("bump", help="bump major, minor or patch")
    s.add_argument("version")
    s.add_argument("part", choices=["major", "minor", "patch"])
    s.set_defaults(func=cmd_bump)
    args = p.parse_args(argv)
    try:
        return args.func(args)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
