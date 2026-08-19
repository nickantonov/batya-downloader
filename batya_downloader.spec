# -*- mode: python ; coding: utf-8 -*-
# Батя Downloader — PyInstaller spec (v2.0 Modern)
# Copyright © Borodachamba Studio by Nick Antonov. All rights reserved.

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

datas = (
    collect_data_files('customtkinter')
    + [('img/icon.ico', 'img'), ('img/yarlik_progi.png', 'img')]
)

hiddenimports = (
    collect_submodules('customtkinter')
    + [
        'PIL',
        'PIL._imagingtk',
        'PIL.Image',
        'PIL.ImageTk',
        'yt_dlp',
        'yt_dlp.extractor',
        'yt_dlp.extractor.youtube',
        'self_heal',
    ]
)

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[
        ('bin/ffmpeg.exe', '.'),
        ('bin/ffprobe.exe', '.'),
    ],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='BatyaDownloader',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='img/icon.ico',
)
