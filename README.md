# semver-tool

Parse, compare and validate semantic versions from the command line.
Stdlib-only Python CLI implementing [SemVer 2.0.0](https://semver.org)
parsing and precedence rules. No network, no dependencies.

## What it does

- `parse` — break a version into major, minor, patch, prerelease and build
- `compare` — compare two versions by SemVer precedence (build metadata ignored, prereleases sort before the release)
- `validate` — check a version string is valid (exit code 1 if not, handy in CI)
- `sort` — sort any number of versions by precedence, lowest first
- `bump` — bump the major, minor or patch number

## How to run

Requires Python 3. No install step.

```bash
python3 semver_tool.py parse 1.2.3-alpha.1+build.42
python3 semver_tool.py compare 1.2.3 1.2.4
python3 semver_tool.py validate 1.2.3
python3 semver_tool.py sort 2.0.0 1.0.0 1.2.3-alpha.1 1.2.3
python3 semver_tool.py bump 1.2.3 minor
```

## Example output

```
$ python3 semver_tool.py parse 1.2.3-alpha.1+build.42
version:    1.2.3-alpha.1+build.42
major:      1
minor:      2
patch:      3
prerelease: alpha.1
build:      build.42

$ python3 semver_tool.py compare 1.0.0-alpha 1.0.0
1.0.0-alpha < 1.0.0

$ python3 semver_tool.py sort 2.0.0 1.0.0 1.2.3-alpha.1 1.2.3
1.0.0
1.2.3-alpha.1
1.2.3
2.0.0

$ python3 semver_tool.py bump 1.2.3 minor
1.3.0
```

Invalid input exits with code 1:

```
$ python3 semver_tool.py validate 1.2
error: invalid semantic version: '1.2'
```
