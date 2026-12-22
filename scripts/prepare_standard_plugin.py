#!/usr/bin/env python3
"""Create a deterministic archive of the standard Agent Plugins package."""

import argparse
import os
import subprocess
import sys
import zipfile
from pathlib import Path


REPOSITORY = Path(__file__).resolve().parent.parent
PACKAGE = REPOSITORY / "red-hat-technical-advisor"
DEFAULT_ARCHIVE = REPOSITORY / "dist" / "standard" / f"{PACKAGE.name}.zip"


class PreparationError(Exception):
    pass


def resolve_repository_path(value):
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = REPOSITORY / path
    path = path.resolve()
    if not path.is_relative_to(REPOSITORY):
        raise PreparationError(f"Path must remain inside the repository: {value}")
    return path


def validate_source_package():
    command = [sys.executable, str(REPOSITORY / "scripts/validate_plugin.py")]
    completed = subprocess.run(command, check=False)
    if completed.returncode != 0:
        raise PreparationError("Plugin package validation failed")


def zip_info(name, mode):
    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    info.external_attr = mode << 16
    if name.endswith("/"):
        info.external_attr |= 0x10
    return info


def create_archive(archive_path):
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    staged_archive_path = archive_path.parent / f".{archive_path.name}.tmp"
    with zipfile.ZipFile(staged_archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(zip_info(PACKAGE.name + "/", 0o755), b"")
        for path in sorted(PACKAGE.rglob("*")):
            relative_path = path.relative_to(PACKAGE)
            archive_name = f"{PACKAGE.name}/{relative_path.as_posix()}"
            if path.is_dir():
                archive.writestr(zip_info(archive_name + "/", 0o755), b"")
            else:
                archive.writestr(
                    zip_info(archive_name, 0o644),
                    path.read_bytes(),
                )
    return staged_archive_path


def publish_archive(staged_archive_path, archive_path):
    if archive_path.is_dir():
        raise PreparationError(f"Archive path is a directory: {archive_path}")
    if archive_path.exists():
        archive_path.unlink()
    os.replace(staged_archive_path, archive_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", default=str(DEFAULT_ARCHIVE.relative_to(REPOSITORY)))
    arguments = parser.parse_args()

    archive_path = resolve_repository_path(arguments.archive)
    if archive_path.is_relative_to(PACKAGE):
        raise PreparationError("--archive must not write inside the source package")

    validate_source_package()
    staged_archive_path = create_archive(archive_path)
    try:
        publish_archive(staged_archive_path, archive_path)
    finally:
        if staged_archive_path.exists():
            staged_archive_path.unlink()

    print(f"Created standard plugin archive: {archive_path}")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except PreparationError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
