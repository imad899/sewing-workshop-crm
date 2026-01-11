# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller Spec File for Sewing Workshop CRM

This file configures how PyInstaller builds the executable.
Build with: pyinstaller sewing_crm.spec

Options configured:
- Single executable file (onefile)
- No console window (windowed)
- Application icon included
- All necessary PyQt5 imports
"""

import sys
import os

# Get the directory containing this spec file
spec_dir = os.path.dirname(os.path.abspath(SPEC))

block_cipher = None

# Analysis - gather all the necessary files and dependencies
a = Analysis(
    ['main.py'],  # Entry point script
    pathex=[spec_dir],
    binaries=[],
    datas=[
        # Include assets folder (icons, images)
        ('assets', 'assets'),
    ],
    hiddenimports=[
        # PyQt5 modules that might not be detected automatically
        'PyQt5',
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.QtWidgets',
        'PyQt5.sip',
        # SQLite
        'sqlite3',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Exclude unnecessary modules to reduce size
        'tkinter',
        'matplotlib',
        'numpy',
        'pandas',
        'scipy',
        'PIL',
        'cv2',
        'tensorflow',
        'torch',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# Create the PYZ archive
pyz = PYZ(
    a.pure,
    a.zipped_data,
    cipher=block_cipher,
)

# Create the executable
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Sewing Workshop CRM',  # Name of the executable
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,  # Use UPX compression if available
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window (GUI application)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # Icon settings - use appropriate format for each platform
    icon='assets/icon.png' if sys.platform != 'win32' else 'assets/icon.ico',
)

# macOS specific - create an app bundle
if sys.platform == 'darwin':
    app = BUNDLE(
        exe,
        name='Sewing Workshop CRM.app',
        icon='assets/icon.png',
        bundle_identifier='com.sewingworkshop.crm',
        info_plist={
            'CFBundleName': 'Sewing Workshop CRM',
            'CFBundleDisplayName': 'Sewing Workshop CRM',
            'CFBundleVersion': '1.0.0',
            'CFBundleShortVersionString': '1.0.0',
            'NSHighResolutionCapable': 'True',
        },
    )
