<!-- Copyright (c) 2026 Artem Vekshin (raskastil) -->
<!-- SPDX-License-Identifier: MIT -->

# Third-party notices and corresponding source

The project code is available under the [MIT License](LICENSE). The release packages also contain upstream components with their own licenses. The combined executable using the GPL edition of PyQt6 is distributed under GPLv3. The application files remain available separately under MIT from the release tag.

The release is built from the tagged application source, [build script](scripts/build.py), [dependency pins](requirements.txt), and [release workflow](.github/workflows/release.yml) in this repository. The corresponding upstream source is available from the links below.

| Component | License and source |
| --- | --- |
| PyQt6 6.12.1 | GPLv3. [Source tarball](https://files.pythonhosted.org/packages/61/5f/39d2cf3eabc36006a5c87df6e1ed34928025b4a1768d752859bf404ec341/pyqt6-6.12.1.tar.gz) |
| Qt 6.12.1 | LGPLv3 runtime with additional third-party notices in the Qt source. [Source release](https://download.qt.io/official_releases/qt/6.12/6.12.1/single/qt-everywhere-src-6.12.1.tar.xz) |
| PyQt6-sip 13.13.1 | BSD two-clause terms. [Source tarball](https://files.pythonhosted.org/packages/03/da/164fe6759acbd04c4523a9471c4d11f4b3c744182cb7bbd87faf249ce172/pyqt6_sip-13.13.1.tar.gz) |
| CPython 3.13.17 | Python Software Foundation license and bundled notices. [Source tarball](https://www.python.org/ftp/python/3.13.17/Python-3.13.17.tar.xz) |
| PyInstaller 6.22.3 | GPLv2 or later with its bundling exception. [Source and license](https://github.com/pyinstaller/pyinstaller/tree/v6.22.3) |

The packages include copies of the PyQt6, Qt, and SIP licenses. To rebuild with a different Qt or PyQt build on your own system, install it in the project virtual environment and run the [build script](scripts/build.py) for your platform.
