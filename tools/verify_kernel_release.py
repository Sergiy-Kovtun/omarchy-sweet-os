#!/usr/bin/env python3
"""Structural safety/integrity checks for OmaSweet AnyKernel release artifacts.

This validates archive contents and declared installer target only. It does not
prove that a kernel boots or is compatible with a ROM/device build.
"""
import argparse
import sys
import tarfile
from pathlib import PurePosixPath
from zipfile import ZipFile, BadZipFile


def check_kernel_zip(path):
    with ZipFile(path) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"ZIP CRC failure: {bad}")
        names = set(archive.namelist())
        required = {"Image.gz-dtb", "anykernel.sh", "LICENSE", "tools/ak3-core.sh"}
        missing = sorted(required - names)
        if missing:
            raise ValueError("Missing required entries: " + ", ".join(missing))
        script = archive.read("anykernel.sh").decode("utf-8", errors="strict")
        lines = [line.strip() for line in script.splitlines() if line.strip() and not line.lstrip().startswith("#")]
        if "BLOCK=/dev/block/by-name/boot;" not in lines:
            raise ValueError("Installer target is not the expected boot by-name path")
        if "IS_SLOT_DEVICE=0;" not in lines:
            raise ValueError("Expected build setting IS_SLOT_DEVICE=0; device and ROM slot compatibility are not verified")
        if ". tools/ak3-core.sh;" not in lines or "dump_boot;" not in lines or "write_boot;" not in lines:
            raise ValueError("Expected AnyKernel boot read/repack/write flow is incomplete")
        if any("flash_generic" in line or "flash_boot" in line for line in lines):
            raise ValueError("Unexpected additional/manual flash command in installer")
        if not any(line == "device.name1=sweet" for line in lines):
            raise ValueError("Installer does not declare sweet as a supported device")
        forbidden = {"dtbo", "recovery_dtbo", "vendor_boot", "init_boot"}
        unexpected = sorted(n for n in names if PurePosixPath(n).name in forbidden)
        if unexpected:
            raise ValueError("Unexpected extra partition image(s): " + ", ".join(unexpected))
        return len(names), archive.getinfo("Image.gz-dtb").file_size


def check_modules(path):
    with tarfile.open(path, "r:gz") as archive:
        members = archive.getmembers()
        bad = [m.name for m in members if m.name.startswith("/") or ".." in PurePosixPath(m.name).parts]
        if bad:
            raise ValueError("Unsafe path(s) in modules archive: " + ", ".join(bad[:5]))
        ko = [m.name for m in members if m.isfile() and m.name.endswith(".ko")]
        if not ko:
            raise ValueError("Modules archive contains no .ko files")
        return len(ko)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("zip", nargs="?", help="AnyKernel3 kernel ZIP to inspect")
    parser.add_argument("--modules", help="Optional modules tar.gz to inspect")
    args = parser.parse_args()
    try:
        if args.zip:
            count, size = check_kernel_zip(args.zip)
            print(f"ZIP audit PASS: {count} entries; Image.gz-dtb={size} bytes; target boot only")
        if args.modules:
            count = check_modules(args.modules)
            print(f"Modules archive audit PASS: {count} .ko file(s)")
        if not args.zip and not args.modules:
            parser.error("provide a ZIP and/or --modules archive")
    except (OSError, BadZipFile, tarfile.TarError, KeyError, UnicodeError, ValueError) as exc:
        print(f"RELEASE AUDIT FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
