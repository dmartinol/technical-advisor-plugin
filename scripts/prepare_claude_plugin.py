#!/usr/bin/env python3
"""Generate and validate a Claude Code plugin from the standard package."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


REPOSITORY = Path(__file__).resolve().parent.parent
PACKAGE = REPOSITORY / "red-hat-technical-advisor"
OUTPUT_ROOT = REPOSITORY / "dist" / "claude"
CLAUDE_ARCHIVE_NAME = "claude-red-hat-technical-advisor.zip"
EXPECTED_SKILLS = {
    "technical-advisor",
    "openshift-deployment",
    "openshift-installation",
    "support-expert",
}


class PreparationError(Exception):
    pass


def read_json(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise PreparationError(f"Cannot read {path.relative_to(REPOSITORY)}: {exc}") from exc
    if not isinstance(value, dict):
        raise PreparationError(f"{path.relative_to(REPOSITORY)} must contain a JSON object")
    return value


def require_nonblank_string(value, field):
    if not isinstance(value, str) or not value.strip():
        raise PreparationError(f"{field} must be a nonblank string")


def build_claude_manifest(source_manifest):
    extensions = source_manifest.get("extensions")
    openai_extension = extensions.get("com.openai") if isinstance(extensions, dict) else None
    interface = openai_extension.get("interface") if isinstance(openai_extension, dict) else None
    display_name = interface.get("displayName") if isinstance(interface, dict) else None

    manifest = {
        "name": source_manifest.get("name"),
        "displayName": display_name or source_manifest.get("name"),
        "version": source_manifest.get("version"),
        "description": source_manifest.get("description"),
        "author": source_manifest.get("author"),
        "keywords": source_manifest.get("keywords", []),
    }

    for field in ("name", "displayName", "version", "description"):
        require_nonblank_string(manifest[field], f"plugin.json: {field}")
    if not isinstance(manifest["author"], dict):
        raise PreparationError("plugin.json: author must be an object")
    require_nonblank_string(manifest["author"].get("name"), "plugin.json: author.name")
    if not isinstance(manifest["keywords"], list) or not all(
        isinstance(keyword, str) and keyword.strip() for keyword in manifest["keywords"]
    ):
        raise PreparationError("plugin.json: keywords must be an array of nonblank strings")

    return manifest


def validate_source_package():
    manifest = read_json(PACKAGE / "plugin.json")
    mcp = read_json(PACKAGE / "mcp.json")

    if manifest.get("name") != PACKAGE.name:
        raise PreparationError("plugin.json: name must match the package directory")
    if not isinstance(mcp.get("mcpServers"), dict):
        raise PreparationError("mcp.json: mcpServers must be an object")

    skills_directory = PACKAGE / "skills"
    if not skills_directory.is_dir():
        raise PreparationError("skills/: directory is missing")
    skill_names = {
        path.name
        for path in skills_directory.iterdir()
        if path.is_dir() and (path / "SKILL.md").is_file()
    }
    if skill_names != EXPECTED_SKILLS:
        missing = sorted(EXPECTED_SKILLS - skill_names)
        extra = sorted(skill_names - EXPECTED_SKILLS)
        details = []
        if missing:
            details.append("missing " + ", ".join(missing))
        if extra:
            details.append("unexpected " + ", ".join(extra))
        raise PreparationError("skills/: " + "; ".join(details))

    return build_claude_manifest(manifest)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def create_staged_plugin(stage_root):
    plugin_name = PACKAGE.name
    plugin_root = stage_root / plugin_name
    plugin_root.mkdir(parents=True)

    claude_manifest = validate_source_package()
    write_json(plugin_root / ".claude-plugin" / "plugin.json", claude_manifest)
    shutil.copyfile(PACKAGE / "mcp.json", plugin_root / ".mcp.json")
    shutil.copytree(PACKAGE / "skills", plugin_root / "skills")

    return plugin_root


def validate_with_claude(claude_executable, plugin_root):
    command = [claude_executable, "plugin", "validate", "--strict", str(plugin_root)]
    environment = os.environ.copy()
    environment["DISABLE_AUTOUPDATER"] = "1"
    try:
        completed = subprocess.run(command, check=False, env=environment)
    except OSError as exc:
        raise PreparationError(f"Cannot run Claude Code validator {claude_executable!r}: {exc}") from exc
    if completed.returncode != 0:
        raise PreparationError("Claude plugin validation failed")


def zip_info(name, mode):
    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    info.external_attr = mode << 16
    if name.endswith("/"):
        info.external_attr |= 0x10
    return info


def create_plugin_zip(plugin_root, zip_path):
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(zip_info(plugin_root.name + "/", 0o755), b"")
        for path in sorted(plugin_root.rglob("*")):
            relative_path = path.relative_to(plugin_root)
            if path.is_dir():
                archive.writestr(zip_info(relative_path.as_posix() + "/", 0o755), b"")
            else:
                archive.writestr(
                    zip_info(relative_path.as_posix(), 0o644),
                    path.read_bytes(),
                )


def publish_outputs(staged_plugin_root, staged_zip_path):
    final_zip_path = OUTPUT_ROOT / CLAUDE_ARCHIVE_NAME
    legacy_zip_path = OUTPUT_ROOT / f"{PACKAGE.name}.zip"
    expanded_plugin_path = OUTPUT_ROOT / PACKAGE.name

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    if expanded_plugin_path.is_symlink() or (
        expanded_plugin_path.exists() and not expanded_plugin_path.is_dir()
    ):
        raise PreparationError(f"Refusing to replace non-directory: {expanded_plugin_path}")
    if expanded_plugin_path.exists():
        shutil.rmtree(expanded_plugin_path)
    if legacy_zip_path.exists():
        legacy_zip_path.unlink()
    if final_zip_path.exists():
        final_zip_path.unlink()
    os.replace(staged_zip_path, final_zip_path)

    return final_zip_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--claude", default="claude", help="Claude Code executable")
    arguments = parser.parse_args()

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    stage_root = Path(tempfile.mkdtemp(prefix=".claude-plugin-", dir=OUTPUT_ROOT))
    try:
        staged_plugin_root = create_staged_plugin(stage_root)
        validate_with_claude(arguments.claude, staged_plugin_root)
        staged_zip_path = stage_root / f"{PACKAGE.name}.zip"
        create_plugin_zip(staged_plugin_root, staged_zip_path)
        final_zip_path = publish_outputs(staged_plugin_root, staged_zip_path)
    except PreparationError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(stage_root, ignore_errors=True)

    print(f"Created Claude plugin archive: {final_zip_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
