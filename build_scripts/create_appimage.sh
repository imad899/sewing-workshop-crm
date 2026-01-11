#!/bin/bash
# =============================================================================
# Create AppImage for Sewing Workshop CRM - Linux
# =============================================================================
# This script creates an AppImage package for easy Linux distribution.
#
# Prerequisites:
#   - The application must be built first (run build_linux.sh)
#   - wget (to download appimagetool)
#
# Usage:
#   chmod +x create_appimage.sh
#   ./create_appimage.sh
# =============================================================================

set -e  # Exit on error

echo "=============================================="
echo "  Sewing Workshop CRM - AppImage Creator"
echo "=============================================="
echo ""

# Navigate to project root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

APP_NAME="Sewing_Workshop_CRM"
VERSION="1.0.0"

echo "📁 Project directory: $PROJECT_DIR"
echo ""

# Check if the executable exists
if [ ! -f "dist/Sewing Workshop CRM" ]; then
    echo "❌ Error: Executable not found!"
    echo "   Please run build_linux.sh first."
    exit 1
fi

# Create AppDir structure
echo "📂 Creating AppDir structure..."
APPDIR="$PROJECT_DIR/AppDir"
rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/bin"
mkdir -p "$APPDIR/usr/share/applications"
mkdir -p "$APPDIR/usr/share/icons/hicolor/256x256/apps"

# Copy executable
echo "📋 Copying executable..."
cp "dist/Sewing Workshop CRM" "$APPDIR/usr/bin/sewing-workshop-crm"
chmod +x "$APPDIR/usr/bin/sewing-workshop-crm"

# Copy desktop file
echo "📋 Copying desktop file..."
cp "assets/sewing-workshop-crm.desktop" "$APPDIR/usr/share/applications/"
cp "assets/sewing-workshop-crm.desktop" "$APPDIR/"

# Copy icon
echo "🎨 Copying icon..."
cp "assets/icon.png" "$APPDIR/usr/share/icons/hicolor/256x256/apps/sewing-workshop-crm.png"
cp "assets/icon.png" "$APPDIR/sewing-workshop-crm.png"

# Create AppRun script
echo "📝 Creating AppRun script..."
cat > "$APPDIR/AppRun" << 'EOF'
#!/bin/bash
SELF=$(readlink -f "$0")
HERE=${SELF%/*}
export PATH="${HERE}/usr/bin:${PATH}"
exec "${HERE}/usr/bin/sewing-workshop-crm" "$@"
EOF
chmod +x "$APPDIR/AppRun"

# Download appimagetool if not present
APPIMAGETOOL="$PROJECT_DIR/appimagetool-x86_64.AppImage"
if [ ! -f "$APPIMAGETOOL" ]; then
    echo "📥 Downloading appimagetool..."
    wget -q "https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage" -O "$APPIMAGETOOL"
    chmod +x "$APPIMAGETOOL"
fi

# Create AppImage
echo "📦 Creating AppImage..."
ARCH=x86_64 "$APPIMAGETOOL" "$APPDIR" "dist/${APP_NAME}-${VERSION}-x86_64.AppImage"

# Cleanup
echo "🧹 Cleaning up..."
rm -rf "$APPDIR"

echo ""
echo "✅ AppImage created successfully!"
echo ""
echo "📍 Location: dist/${APP_NAME}-${VERSION}-x86_64.AppImage"
echo ""
echo "To run:"
echo "  chmod +x dist/${APP_NAME}-${VERSION}-x86_64.AppImage"
echo "  ./dist/${APP_NAME}-${VERSION}-x86_64.AppImage"
echo ""
