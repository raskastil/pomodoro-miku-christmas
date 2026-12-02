# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

import argparse
import os
import platform
import plistlib
import re
import shutil
import subprocess
import sys
import tempfile
from importlib.metadata import distribution
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication


ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
BUNDLES = BUILD / "bundles"
DIST = ROOT / "dist"
MAC_APP_NAME = "Pomodoro Miku Christmas"
DESKTOP_NAME = "pomodoro-miku-christmas"
BUNDLE_ID = f"io.github.raskastil.{DESKTOP_NAME}"
sys.path.insert(0, str(ROOT))

from pomodoro.ui.icon import timer_icon


def run(*arguments):
    return subprocess.run(arguments, cwd=ROOT, check=True)


def parse_arguments():
    parser = argparse.ArgumentParser(description="Build native Pomodoro release packages.")
    parser.add_argument("--version", help="Release version in X.Y.Z format.")
    args = parser.parse_args()
    if args.version is not None and not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", args.version):
        parser.error("--version must use the X.Y.Z release format")
    return args


def native_architecture():
    machine = platform.machine().lower()
    if machine in ("amd64", "x86_64"):
        return "x86_64"
    if machine in ("arm64", "aarch64"):
        return "arm64"
    raise SystemExit(f"Unsupported build architecture: {machine}")


def make_icon():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication([])
    pixmap = timer_icon().pixmap(64, 64)
    if sys.platform == "win32":
        icon = BUILD / "pomodoro.ico"
        if not pixmap.save(str(icon), "ICO"):
            raise SystemExit("Could not save the Windows application icon.")
    elif sys.platform == "darwin":
        icon = BUILD / "pomodoro.icns"
        with tempfile.TemporaryDirectory(dir=BUILD) as temporary:
            iconset = Path(temporary) / "Pomodoro.iconset"
            iconset.mkdir()
            for size in (16, 32, 128, 256, 512):
                for scale, suffix in ((1, ""), (2, "@2x")):
                    image = pixmap.scaled(
                        size * scale, size * scale,
                        transformMode=Qt.TransformationMode.SmoothTransformation,
                    )
                    path = iconset / f"icon_{size}x{size}{suffix}.png"
                    if not image.save(str(path), "PNG"):
                        raise SystemExit(f"Could not save {path.name}.")
            run("iconutil", "-c", "icns", str(iconset), "-o", str(icon))
    else:
        icon = BUILD / f"{DESKTOP_NAME}.png"
        if not pixmap.save(str(icon), "PNG"):
            raise SystemExit("Could not save the Linux application icon.")
    app.quit()
    return icon


def collect_licenses():
    directory = BUILD / "licenses"
    directory.mkdir(exist_ok=True)
    licenses = []
    for filename in ("LICENSE", "THIRD_PARTY.md"):
        destination = directory / filename
        shutil.copyfile(ROOT / filename, destination)
        licenses.append(destination)

    for project in ("PyQt6", "PyQt6-Qt6", "PyQt6-sip"):
        package = distribution(project)
        candidates = [path for path in package.files or () if path.name.upper() == "LICENSE"]
        if not candidates:
            raise SystemExit(f"Could not find the license included with {project} {package.version}.")
        for index, source in enumerate(candidates, 1):
            suffix = f"-{index}" if len(candidates) > 1 else ""
            destination = directory / f"{project}-{package.version}-LICENSE{suffix}.txt"
            shutil.copyfile(source.locate(), destination)
            licenses.append(destination)
    return licenses


def freeze(icon, architecture):
    options = [
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--noupx",
        "--specpath", str(BUILD), "--workpath", str(BUILD / "package"),
        "--distpath", str(BUNDLES),
    ]
    for license_path in collect_licenses():
        options += ["--add-data", f"{license_path}:licenses"]
    if sys.platform == "win32":
        options += ["--onefile", "--windowed", "--name", "Pomodoro", "--icon", str(icon)]
    elif sys.platform == "darwin":
        options += [
            "--onedir", "--windowed", "--name", MAC_APP_NAME, "--icon", str(icon),
            "--osx-bundle-identifier", BUNDLE_ID, "--target-arch", architecture,
        ]
    else:
        options += ["--onedir", "--name", "Pomodoro"]
    run(*options, str(ROOT / "main.pyw"))


def package_macos(version, architecture):
    bundle = BUNDLES / f"{MAC_APP_NAME}.app"
    info_path = bundle / "Contents" / "Info.plist"
    info = plistlib.loads(info_path.read_bytes())
    info.update(
        CFBundleShortVersionString=version,
        CFBundleVersion=version,
        LSMinimumSystemVersion="14.0",
        LSUIElement=True,
    )
    info_path.write_bytes(plistlib.dumps(info, sort_keys=False))
    license_path = bundle / "Contents" / "Resources" / "LICENSE"
    shutil.copyfile(ROOT / "LICENSE", license_path)
    run("codesign", "--force", "--sign", "-", str(bundle))
    run("codesign", "--verify", "--deep", "--strict", str(bundle))
    run("lipo", str(bundle / "Contents" / "MacOS" / info["CFBundleExecutable"]), "-verify_arch", architecture)

    dmg = DIST / f"Pomodoro-{version}-macos-{architecture}.dmg"
    with tempfile.TemporaryDirectory(dir=BUILD) as folder:
        stage = Path(folder)
        run("ditto", str(bundle), str(stage / bundle.name))
        (stage / "Applications").symlink_to("/Applications", target_is_directory=True)
        run(
            "hdiutil", "create", "-ov", "-format", "UDZO", "-fs", "HFS+",
            "-volname", MAC_APP_NAME, "-srcfolder", str(stage), str(dmg),
        )
    run("hdiutil", "verify", str(dmg))
    return dmg


def main():
    args = parse_arguments()
    system = sys.platform
    if system not in ("win32", "darwin") and not system.startswith("linux"):
        raise SystemExit(f"Unsupported build platform: {system}")
    architecture = native_architecture()
    if system != "darwin" and architecture != "x86_64":
        raise SystemExit("The Windows and Linux packages require a native x86_64 build host.")
    if system.startswith("linux"):
        missing = [command for command in ("dpkg-deb", "rpmbuild", "rpm") if not shutil.which(command)]
        if missing:
            raise SystemExit(f"Install the Linux packaging tools: {', '.join(missing)}.")

    version = args.version or "1.0.0"
    BUILD.mkdir(exist_ok=True)
    DIST.mkdir(exist_ok=True)
    icon = make_icon()
    freeze(icon, architecture)

    if system == "win32":
        name = f"Pomodoro-{version}-windows-{architecture}.exe" if args.version else "Pomodoro.exe"
        artifacts = [DIST / name]
        shutil.copyfile(BUNDLES / "Pomodoro.exe", artifacts[0])
    elif system == "darwin":
        artifacts = [package_macos(version, architecture)]
    else:
        from linux_packages import package_linux

        artifacts = package_linux(ROOT, BUNDLES / "Pomodoro", icon, DIST, version)

    for artifact in artifacts:
        print(f"Built {artifact}", flush=True)


if __name__ == "__main__":
    main()
