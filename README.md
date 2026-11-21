<h1 align="center">AGENTS.md</h1>

<p align="center">
  Instructions for coding agents and ChatGPT.
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-EUPL%201.2-6366f1?style=flat-square" alt="License: EUPL 1.2"></a>
</p>

<p align="center">
  <a href="AGENTS.md"><strong>AGENTS.md</strong></a>
  &nbsp;·&nbsp;
  <a href="CHATGPT.md"><strong>CHATGPT.md</strong></a>
</p>

## Build an instruction profile

Run from the repository root.

```sh
uv run scripts/build.py --profile current --output AGENTS.md
```

`--profile current` loads `profiles/current.toml`.
Each `[sections]` key names an output tag, and its value selects one file or an ordered array of files by filename without `.md`.

```toml
[sections]
reasoning = "reasoning"
communication = ["communication", "dialog"]
```

The builder emits sections in key order and joins the files for each key in array order.
It trims blank lines at file boundaries and inserts one blank line between bodies.
For example, it wraps the two selected communication bodies together in `<communication>...</communication>`.
Start each source at the left margin and keep each condition and its actions in the same file.
Use indentation for branches within a file and keep nested tags such as `<template>` in the body.

The builder looks up each name in the repository's `sections/` and `extra/` for a UTF-8 `.md` file, even when the profile lives elsewhere.
A missing name or one found in both directories is an error.
Use the Git-ignored `extra/` directory for private bodies and select them in `[sections]` like any other source.

Pass a TOML path to use a local profile.
Omit `--output` to write to standard output.

```sh
uv run scripts/build.py --profile "$HOME/.config/agents/private.toml"
```

Set `address` under `[settings]` to fill `{settings.address}` in the sources, or override it with `--address`.
