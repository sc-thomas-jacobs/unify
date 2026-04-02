# -*- mode: python ; coding: utf-8 -*-

"""
Production-ready PyInstaller spec for your mail-merge CLI tool.
Includes python-docx, docxtpl, docxcompose resources.
Adds metadata, UPX compression, and future-friendly structure.
"""

from PyInstaller.utils.hooks import collect_data_files
import os

# ------------------------------------------------------------------------------
#  Collect required XML/templates for Word-processing libraries
# ------------------------------------------------------------------------------
datas = (
    collect_data_files('docx') +
    collect_data_files('docxtpl') +
    collect_data_files('docxcompose')
)

# ------------------------------------------------------------------------------
#  Optional: Application metadata (you can customise this)
# ------------------------------------------------------------------------------
APP_NAME = "unify"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Internal Mail Merge Utility"
APP_ICON = None  # e.g., "assets/icon.ico"

# ------------------------------------------------------------------------------
#  Main build configuration
# ------------------------------------------------------------------------------
a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[
        # Ensure Typer/Click dynamic imports are tracked
        "jinja2.ext",
        "docxcompose",
        "docx",
        "docxtpl",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=1,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,                  #  UPX enabled (safe for CLI apps)
    upx_exclude=[],
    console=True,              #  Keep console since it's a CLI
    icon=APP_ICON,
    disable_windowed_traceback=False,
    target_arch=None,
)

# ------------------------------------------------------------------------------
# Optional: Deployment-friendly single folder output
# ------------------------------------------------------------------------------
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name=APP_NAME
)