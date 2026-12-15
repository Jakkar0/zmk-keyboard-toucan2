#!/usr/bin/env python3
"""Build the firmware described by build.yaml inside the ZMK build image.

This is the local equivalent of what
zmkfirmware/zmk/.github/workflows/build-user-config.yml@v0.3 does on GitHub:
the same west commands, in the same order, against the same manifest
(config/west.yml) and the same build image. It runs *inside* the container,
invoked by scripts/build-local.sh.

The only deliberate difference from CI is where the west workspace lives. CI
runs in a throwaway VM, so it can put zephyr/, zmk/ and .west/ next to the
checkout; locally that would litter the repo, so the workspace (and the build
directories) live in a cache directory instead, and the checkout is only ever
read from and passed in as ZMK_EXTRA_MODULES.
"""

import argparse
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

REPO = Path(os.environ.get("ZMK_REPO", "/repo"))
CACHE = Path(os.environ.get("ZMK_CACHE", "/cache"))
WORKSPACE = CACHE / "ws"
BUILD_ROOT = CACHE / "build"
ARTIFACTS = CACHE / "artifacts"


def sh(cmd, cwd=None):
    print("+ " + " ".join(shlex.quote(str(part)) for part in cmd), flush=True)
    subprocess.run([str(part) for part in cmd], cwd=cwd, check=True)


def load_targets():
    """build.yaml entries, each tagged with the file name it builds to."""
    document = yaml.safe_load((REPO / "build.yaml").read_text()) or {}
    if "include" not in document:
        sys.exit("error: build.yaml has no 'include:' list")

    for entry in document["include"]:
        # Same naming rule as the workflow: artifact-name, else <shield>-<board>-zmk
        name = entry.get("artifact-name") or (
            "-".join(filter(None, [entry.get("shield"), entry["board"]])) + "-zmk"
        )
        entry["slug"] = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("_")
    return document["include"]


def sync_config():
    """Copy config/ into the workspace, the way CI copies it to its base_dir."""
    target = WORKSPACE / "config"
    shutil.copytree(REPO / "config", target, dirs_exist_ok=True)
    return target


def build(entry, clean):
    build_dir = BUILD_ROOT / entry["slug"]
    if clean and build_dir.exists():
        shutil.rmtree(build_dir)

    cmd = ["west", "build", "-s", "zmk/app", "-d", build_dir, "-b", entry["board"]]
    if entry.get("snippet"):
        cmd += ["-S", entry["snippet"]]
    cmd += [
        "--",
        f"-DZMK_CONFIG={WORKSPACE / 'config'}",
        f"-DZMK_EXTRA_MODULES={REPO}",
    ]
    if entry.get("shield"):
        cmd.append(f"-DSHIELD={entry['shield']}")
    cmd += shlex.split(entry.get("cmake-args") or "")
    sh(cmd, cwd=WORKSPACE)

    firmware = build_dir / "zephyr" / "zmk.uf2"
    if not firmware.exists():
        sys.exit(f"error: {firmware} was not produced")
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    shutil.copy2(firmware, ARTIFACTS / f"{entry['slug']}.uf2")
    print(f"firmware: {ARTIFACTS / (entry['slug'] + '.uf2')}")


def main():
    parser = argparse.ArgumentParser(
        description="Build the targets in build.yaml inside the ZMK build image."
    )
    parser.add_argument(
        "targets",
        nargs="*",
        metavar="TARGET",
        help="substring filter on the artifact name, e.g. 'left' (default: all)",
    )
    parser.add_argument("--list", action="store_true", help="list the targets and exit")
    parser.add_argument(
        "--clean", action="store_true", help="delete the build directory before building"
    )
    args = parser.parse_args()

    entries = load_targets()
    if args.list:
        print("\n".join(entry["slug"] for entry in entries))
        return 0

    selected = [
        entry
        for entry in entries
        if not args.targets or any(target in entry["slug"] for target in args.targets)
    ]
    if not selected:
        sys.exit(f"error: nothing matches {' '.join(args.targets)}; try --list")

    # The workflow's steps, in order: init, update, export, then a build per target.
    config = sync_config()
    if not (WORKSPACE / ".west").exists():
        sh(["west", "init", "-l", config], cwd=WORKSPACE)
    sh(["west", "update", "--fetch-opt=--filter=tree:0"], cwd=WORKSPACE)
    sh(["west", "zephyr-export"], cwd=WORKSPACE)

    for entry in selected:
        build(entry, args.clean)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        # west already printed its own diagnostics; the traceback is noise.
        sys.exit(f"error: {error.cmd[0]} {error.cmd[1]} failed ({error.returncode})")
