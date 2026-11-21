#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Compose AGENTS.md from the Markdown files selected in a profile."""

import argparse
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
from textwrap import indent
import tomllib


ROOT = Path(__file__).resolve().parent.parent
SOURCE_DIRECTORIES = (ROOT / "sections", ROOT / "extra")
DEFAULT_ADDRESS = "마스터"
NAME = re.compile(r"[A-Za-z][A-Za-z0-9_-]*")
SETTING = re.compile(r"\{settings\.([^{}]*)\}")


class BuildError(Exception):
    """An invalid source, profile, or destination prevents generation."""


def table(value: object, required: set[str], optional: set[str], origin: str) -> dict:
    if not isinstance(value, dict):
        raise BuildError(f"{origin}: expected a table")
    missing = required - value.keys()
    unknown = value.keys() - required - optional
    if missing:
        raise BuildError(f"{origin}: missing fields: {', '.join(sorted(missing))}")
    if unknown:
        raise BuildError(f"{origin}: unknown fields: {', '.join(sorted(unknown))}")
    return value


def read_toml(path: Path) -> dict:
    try:
        with path.open("rb") as source:
            return tomllib.load(source)
    except tomllib.TOMLDecodeError as error:
        raise BuildError(f"{path}: {error}") from error


def validate_name(value: object, origin: str) -> str:
    if not isinstance(value, str) or not NAME.fullmatch(value):
        raise BuildError(f"{origin}: invalid name {value!r}; use letters, digits, '_' and '-', starting with a letter")
    return value


def validate_address(value: object, origin: str) -> str:
    if not isinstance(value, str) or not value.strip() or "\x00" in value or value.splitlines() != [value]:
        raise BuildError(f"{origin}: address must be a nonempty single-line string")
    return value


def profile_path(value: str) -> Path:
    if NAME.fullmatch(value):
        return ROOT / "profiles" / f"{value}.toml"
    path = Path(os.path.expanduser(value))
    if path.suffix != ".toml":
        raise BuildError(f"--profile: expected a profile name or a .toml path, got {value!r}")
    return path


def read_profile(path: Path) -> tuple[dict[str, list[str]], str]:
    profile = table(read_toml(path), {"sections"}, {"settings"}, str(path))
    selections = profile["sections"]
    if not isinstance(selections, dict) or not selections:
        raise BuildError(f"{path}: expected a nonempty sections table")
    sections = {}
    for tag, value in selections.items():
        validate_name(tag, f"{path}: sections key")
        origin = f"{path}: sections.{tag}"
        names = [value] if isinstance(value, str) else value
        if not isinstance(names, list) or not names:
            raise BuildError(f"{origin}: expected a file name or a nonempty array of file names")
        sections[tag] = [validate_name(name, origin) for name in names]
    settings = table(profile.get("settings", {}), set(), {"address"}, f"{path}: settings")
    address = validate_address(settings.get("address", DEFAULT_ADDRESS), f"{path}: settings.address")
    return sections, address


def read_source(name: str) -> str:
    candidates = [directory / f"{name}.md" for directory in SOURCE_DIRECTORIES]
    matches = [path for path in candidates if path.is_file()]
    if len(matches) != 1:
        problem = "is ambiguous" if matches else "was not found"
        raise BuildError(f"section file {name!r} {problem}: {', '.join(map(str, candidates))}")
    path = matches[0]
    lines = path.read_text(encoding="utf-8").split("\n")
    first_content = next((index for index, line in enumerate(lines) if line.strip()), None)
    if first_content is None:
        raise BuildError(f"{path}: a section file cannot be empty")
    if lines[first_content][0].isspace():
        raise BuildError(f"{path}:{first_content + 1}: a section body must start without indentation")
    while not lines[-1].strip():
        lines.pop()
    return "\n".join(lines[first_content:])


def render(sections: dict[str, list[str]], address: str) -> str:
    source_names = dict.fromkeys(name for names in sections.values() for name in names)
    sources = {name: read_source(name) for name in source_names}
    blocks = []
    for tag, names in sections.items():
        body = "\n\n".join(sources[name] for name in names)
        blocks.append(f"<{tag}>\n{indent(body, '    ')}\n</{tag}>")
    text = "\n\n".join(blocks) + "\n"
    for match in SETTING.finditer(text):
        if match.group(1) != "address":
            raise BuildError(f"unknown setting placeholder {match.group(0)!r}")
    if "{settings." in SETTING.sub("", text):
        raise BuildError("malformed settings placeholder")
    return SETTING.sub(lambda match: address, text)


def write_output(path: Path, text: str, profile: Path) -> None:
    destination = path.expanduser()
    output_paths = (destination.resolve(), destination.parent.resolve() / destination.name)
    protected_directories = [directory.resolve() for directory in (*SOURCE_DIRECTORIES, ROOT / "profiles", ROOT / "scripts")]
    if profile.resolve() in output_paths or any(
        output_path.is_relative_to(directory)
        for output_path in output_paths
        for directory in protected_directories
    ):
        raise BuildError("output cannot overwrite source files or configuration")
    mode = stat.S_IMODE(destination.stat().st_mode) if destination.exists() else None
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=destination.parent,
            prefix=f".{destination.name}.", suffix=".tmp", delete=False,
        ) as output:
            temporary = Path(output.name)
            output.write(text)
        if mode is not None:
            temporary.chmod(mode)
        os.replace(temporary, destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, help="name from profiles/<name>.toml or path to a .toml file")
    parser.add_argument("--address", help=f"override the profile address; built-in default: {DEFAULT_ADDRESS}")
    parser.add_argument("--output", type=Path, help="destination file; omit to write to stdout")
    args = parser.parse_args()
    try:
        profile = profile_path(args.profile)
        sections, address = read_profile(profile)
        if args.address is not None:
            address = validate_address(args.address, "--address")
        text = render(sections, address)
        if args.output is None:
            sys.stdout.buffer.write(text.encode("utf-8"))
        else:
            write_output(args.output, text, profile)
    except (BuildError, OSError, UnicodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
