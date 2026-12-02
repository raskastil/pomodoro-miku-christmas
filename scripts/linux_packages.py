# Copyright (c) 2026 Artem Vekshin (raskastil)
# SPDX-License-Identifier: MIT

import os
import shutil
import subprocess
import tempfile
from pathlib import Path


NAME = "pomodoro-miku-christmas"
APP_NAME = "Pomodoro Miku Christmas"
SUMMARY = "System tray Pomodoro, countdown timer and stopwatch"
DESCRIPTION = "A desktop timer with multiple themes, a stopwatch, and an animated Christmas garland."
INSTALL_DIR = f"/opt/{NAME}"
EXECUTABLE = f"{INSTALL_DIR}/Pomodoro"
MAINTAINER = "Artem Vekshin <100278978+raskastil@users.noreply.github.com>"

# The frozen Qt runtime still links to these system graphics/XCB libraries.
DEB_DEPENDENCIES = (
    "libstdc++6", "libgcc-s1", "libdbus-1-3", "libegl1", "libgl1", "libfontconfig1",
    "libfreetype6", "libglib2.0-0t64 | libglib2.0-0", "libice6", "libsm6", "libx11-6",
    "libx11-xcb1", "libxext6", "libxrender1", "libxcb1", "libxcb-cursor0", "libxcb-icccm4",
    "libxcb-image0", "libxcb-keysyms1", "libxcb-randr0", "libxcb-render-util0", "libxcb-shape0",
    "libxcb-shm0", "libxcb-sync1", "libxcb-xfixes0", "libxcb-xinerama0", "libxcb-xkb1",
    "libxkbcommon0", "libxkbcommon-x11-0",
)
RPM_LIBRARIES = (
    "libstdc++.so.6", "libgcc_s.so.1", "libdbus-1.so.3", "libEGL.so.1", "libGL.so.1",
    "libfontconfig.so.1", "libfreetype.so.6", "libglib-2.0.so.0", "libICE.so.6",
    "libSM.so.6", "libX11.so.6", "libX11-xcb.so.1", "libXext.so.6", "libXrender.so.1",
    "libxcb.so.1", "libxcb-cursor.so.0", "libxcb-icccm.so.4", "libxcb-image.so.0",
    "libxcb-keysyms.so.1", "libxcb-randr.so.0", "libxcb-render-util.so.0", "libxcb-shape.so.0",
    "libxcb-shm.so.0", "libxcb-sync.so.1", "libxcb-xfixes.so.0", "libxcb-xinerama.so.0",
    "libxcb-xkb.so.1", "libxkbcommon.so.0", "libxkbcommon-x11.so.0",
)


def command(*args, capture=False, cwd=None):
    return subprocess.run(args, text=True, capture_output=capture, check=True, cwd=cwd).stdout


def glibc_version():
    identifier = os.confstr("CS_GNU_LIBC_VERSION")
    if not identifier or not identifier.startswith("glibc "):
        raise SystemExit("Building Linux packages requires a glibc distribution.")
    return identifier.split()[1]


def stage_files(stage, bundle, icon, license_file):
    shutil.copytree(bundle, stage / INSTALL_DIR[1:], symlinks=True)
    binary_dir = stage / "usr" / "bin"
    binary_dir.mkdir(parents=True)
    (binary_dir / NAME).symlink_to(EXECUTABLE)

    share = stage / "usr" / "share"
    applications = share / "applications"
    applications.mkdir(parents=True)
    (applications / f"{NAME}.desktop").write_text(
        f"""[Desktop Entry]
Type=Application
Name={APP_NAME}
Comment={SUMMARY}
Exec={NAME}
Icon={NAME}
Terminal=false
Categories=Utility;Clock;
StartupWMClass={NAME}
""",
        encoding="utf-8",
    )
    icon_directory = share / "icons" / "hicolor" / "64x64" / "apps"
    icon_directory.mkdir(parents=True)
    shutil.copyfile(icon, icon_directory / f"{NAME}.png")
    doc_dir = share / "doc" / NAME
    doc_dir.mkdir(parents=True)
    shutil.copyfile(license_file, doc_dir / "copyright")


def make_deb(stage, dist, version, glibc):
    metadata = stage / "DEBIAN"
    metadata.mkdir()
    installed_size = sum(
        item.stat().st_size for item in stage.rglob("*") if not item.is_symlink() and item.is_file()
    )
    depends = ", ".join((f"libc6 (>= {glibc})", *DEB_DEPENDENCIES))
    (metadata / "control").write_text(
        f"""Package: {NAME}
Version: {version}
Section: utils
Priority: optional
Architecture: amd64
Maintainer: {MAINTAINER}
Installed-Size: {(installed_size + 1023) // 1024}
Depends: {depends}
Homepage: https://github.com/raskastil/{NAME}
Description: {SUMMARY}
 {DESCRIPTION}
""",
        encoding="utf-8",
    )
    output = dist / f"{NAME}_{version}_amd64.deb"
    command("dpkg-deb", "-Zxz", "--build", "--root-owner-group", str(stage), str(output))
    package_info = command("dpkg-deb", "--field", str(output), "Package", "Version", "Architecture",
                           capture=True)
    if not all(value in package_info for value in (NAME, version, "amd64")):
        raise SystemExit(f"Unexpected Debian metadata in {output.name}.")
    contents = command("dpkg-deb", "--contents", str(output), capture=True)
    if not all(path in contents for path in (EXECUTABLE, f"/usr/share/applications/{NAME}.desktop")):
        raise SystemExit(f"Required files are missing from {output.name}.")
    return output


def make_rpm(top, stage, dist, version, glibc):
    for folder in ("BUILD", "BUILDROOT", "RPMS", "SOURCES", "SPECS", "SRPMS"):
        (top / folder).mkdir(parents=True)
    depends = "\n".join(f"Requires: {library}()(64bit)" for library in RPM_LIBRARIES)
    spec = top / "SPECS" / f"{NAME}.spec"
    spec.write_text(
        f"""%global debug_package %{{nil}}
%global __os_install_post %{{nil}}
%global _build_id_links none

Name: {NAME}
Version: {version}
Release: 1
Summary: {SUMMARY}
License: MIT AND GPL-3.0-only AND LGPL-3.0-only AND BSD-2-Clause
URL: https://github.com/raskastil/{NAME}
BuildArch: x86_64
AutoReqProv: no
Requires: glibc >= {glibc}
{depends}

%description
{DESCRIPTION}

%install
mkdir -p "%{{buildroot}}"
cp -a "%{{pomodoro_stage}}/." "%{{buildroot}}/"

%files
%license /usr/share/doc/{NAME}/copyright
{INSTALL_DIR}
/usr/bin/{NAME}
/usr/share/applications/{NAME}.desktop
/usr/share/icons/hicolor/64x64/apps/{NAME}.png
""",
        encoding="utf-8",
    )
    command(
        "rpmbuild", "-bb", "--define", f"_topdir {top}",
        "--define", f"pomodoro_stage {stage}", str(spec),
    )
    filename = f"{NAME}-{version}-1.x86_64.rpm"
    output = dist / filename
    shutil.copyfile(top / "RPMS" / "x86_64" / filename, output)
    package_info = command("rpm", "-qp", "--qf", "%{NAME} %{VERSION} %{ARCH}", str(output),
                           capture=True)
    if package_info != f"{NAME} {version} x86_64":
        raise SystemExit(f"Unexpected RPM metadata in {output.name}.")
    contents = command("rpm", "-qpl", str(output), capture=True)
    if not all(path in contents for path in (EXECUTABLE, f"/usr/share/applications/{NAME}.desktop")):
        raise SystemExit(f"Required files are missing from {output.name}.")
    return output


def package_linux(root, bundle, icon, dist, version):
    glibc = glibc_version()
    with tempfile.TemporaryDirectory(dir=root / "build") as storage:
        directory = Path(storage)
        rpm_stage = directory / "rpm-stage"
        stage_files(rpm_stage, bundle, icon, root / "LICENSE")
        # Stage separately so Debian's control metadata does not enter the RPM.
        deb_stage = directory / "deb-stage"
        shutil.copytree(rpm_stage, deb_stage, symlinks=True)
        return [
            make_deb(deb_stage, dist, version, glibc),
            make_rpm(directory / "rpm", rpm_stage, dist, version, glibc),
        ]
