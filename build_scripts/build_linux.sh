#!/bin/bash
# =============================================================================
# Build Script for Sewing Workshop CRM - Linux
# =============================================================================
# This script builds the application as a standalone executable for Linux.
#
# Prerequisites:
#   - Python 3.8+
#   - pip
#
# Usage:
#   chmod +x build_linux.sh
#   ./build_linux.sh
# =============================================================================

set -e  # Exit on error

echo "=============================================="
echo "  Sewing Workshop CRM - Linux Build Script"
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
echo "🔨 Building executable..."
pyinstaller \
    --name "Sewing Workshop CRM" \
    --onefile \
    --windowed \
    --add-data "assets:assets" \
    --hidden-import "PyQt5.sip" \
    --exclude-module tkinter \
    --exclude-module matplotlib \
    --exclude-module numpy \
    --clean \
    main.py

echo ""
echo "✅ Build complete!"
echo ""
echo "📍 Executable location: $PROJECT_DIR/dist/Sewing Workshop CRM"
echo ""

# Make executable
chmod +x "dist/Sewing Workshop CRM"

# Show file info
echo "📊 File information:"
ls -lh "dist/Sewing Workshop CRM"
echo ""

# Deactivate virtual environment
deactivate

echo "=============================================="
echo "  Build finished successfully!"
echo "=============================================="
echo ""
echo "To run the application:"
echo "  ./dist/Sewing\\ Workshop\\ CRM"
echo ""
