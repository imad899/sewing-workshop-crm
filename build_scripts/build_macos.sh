#!/bin/bash
# =============================================================================
# Build Script for Sewing Workshop CRM - macOS
# =============================================================================
# This script builds the application as a standalone .app bundle for macOS.
#
# Prerequisites:
#   - Python 3.8+
#   - pip
#   - Xcode Command Line Tools (for codesigning, optional)
#
# Usage:
#   chmod +x build_macos.sh
#   ./build_macos.sh
# =============================================================================

set -e  # Exit on error

echo "=============================================="
echo "  Sewing Workshop CRM - macOS Build Script"
echo "=============================================="
echo ""

# Navigate to project root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

echo "📁 Project directory: $PROJECT_DIR"
echo ""

# Check Python version
echo "🐍 Checking Python version..."
python3 --version
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Install/upgrade dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo ""

# Clean previous builds
echo "🧹 Cleaning previous builds..."
rm -rf build/ dist/ __pycache__/
rm -f *.spec.bak
echo ""

# Build the executable
echo "🔨 Building macOS application bundle..."
pyinstaller \
    --name "Sewing Workshop CRM" \
    --onefile \
    --windowed \
    --add-data "assets:assets" \
    --hidden-import "PyQt5.sip" \
    --exclude-module tkinter \
    --exclude-module matplotlib \
    --exclude-module numpy \
    --osx-bundle-identifier "com.sewingworkshop.crm" \
    --clean \
    main.py

echo ""
echo "✅ Build complete!"
echo ""

# Check if we should create a DMG
read -p "Would you like to create a DMG installer? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📀 Creating DMG installer..."
    
    # Check if create-dmg is installed
    if command -v create-dmg &> /dev/null; then
        create-dmg \
            --volname "Sewing Workshop CRM" \
            --window-pos 200 120 \
            --window-size 600 400 \
            --icon-size 100 \
            --icon "Sewing Workshop CRM.app" 150 185 \
            --app-drop-link 450 185 \
            "dist/Sewing Workshop CRM.dmg" \
            "dist/"
        echo "✅ DMG created: dist/Sewing Workshop CRM.dmg"
    else
        echo "⚠️  create-dmg not found. Install it with: brew install create-dmg"
        echo "   Skipping DMG creation."
    fi
fi

echo ""
echo "📍 Application location: $PROJECT_DIR/dist/Sewing Workshop CRM"
echo ""

# Show file info
echo "📊 File information:"
ls -lh "dist/"
echo ""

# Deactivate virtual environment
deactivate

echo "=============================================="
echo "  Build finished successfully!"
echo "=============================================="
echo ""
echo "To run the application:"
echo "  open dist/Sewing\\ Workshop\\ CRM.app"
echo ""
echo "Or double-click the app in Finder."
echo ""
