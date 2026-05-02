# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for edinvest — bundles Textual CSS assets."""

import os
import site
from pathlib import Path

block_cipher = None

# Locate textual's bundled CSS/asset directory
def _textual_data():
    for sp in site.getsitepackages():
        css_dir = Path(sp) / "textual" / "css"
        if css_dir.is_dir():
            return [(str(css_dir), "textual/css")]
    return []


a = Analysis(
    ["src/edinvest/__main__.py"],
    pathex=[],
    binaries=[],
    datas=_textual_data(),
    hiddenimports=[
        "textual",
        "textual.app",
        "textual.screen",
        "textual.widgets",
        "textual.widgets._data_table",
        "textual.widgets._header",
        "textual.widgets._footer",
        "textual.widgets._label",
        "textual.widgets._select",
        "textual.widgets._input",
        "textual.widgets._button",
        "textual.containers",
        "rich",
        "pdfplumber",
        "pandas",
        "openpyxl",
        "yfinance",
        "requests",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="edinvest",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
