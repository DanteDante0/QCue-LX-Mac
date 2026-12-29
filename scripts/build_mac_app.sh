#!/bin/bash
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

if [ ! -d ".venv" ]; then
    echo "Virtual environment not found. Running scripts/setup_mac.sh first..."
    ./scripts/setup_mac.sh
fi

find .venv -name '._*' -delete 2>/dev/null || true
source .venv/bin/activate

if ! python3 -c "import PyInstaller" >/dev/null 2>&1; then
    echo "Installing PyInstaller in .venv..."
    pip install pyinstaller
    find .venv -name '._*' -delete 2>/dev/null || true
fi

# Build on a native APFS temp directory so exFAT AppleDouble (._*) files
# cannot corrupt PyInstaller cleanup, framework symlinks, or codesign.
STAGE_DIR="$(mktemp -d)"
trap 'rm -rf "$STAGE_DIR"' EXIT

ICON_ARGS=()
if [ -f "$(pwd)/QCue LX icon.icns" ]; then
    cp "$(pwd)/QCue LX icon.icns" "$STAGE_DIR/QCueLX.icns"
    ICON_ARGS+=("--icon" "$STAGE_DIR/QCueLX.icns")
fi

echo "=== Building standalone 'QCue LX.app' for $(uname -m) (staging on APFS) ==="
pyinstaller \
    --noconfirm \
    --clean \
    --windowed \
    --name "QCue LX" \
    --workpath "$STAGE_DIR/work" \
    --distpath "$STAGE_DIR/dist" \
    --specpath "$STAGE_DIR" \
    --hidden-import ui.main_window \
    --hidden-import ui.theme \
    --hidden-import pythonosc \
    --hidden-import mido \
    --hidden-import rtmidi \
    --hidden-import pygame \
    --hidden-import core.joystick_engine \
    --hidden-import core.joystick_profiles \
    --hidden-import core.help_content \
    --hidden-import ui.help_dialog \
    --hidden-import ui.special_lx_panel \
    --hidden-import ui.access_panel \
    --exclude-module tkinter \
    --exclude-module PySide6.QtWebEngineCore \
    --exclude-module PySide6.QtWebEngineWidgets \
    --exclude-module PySide6.QtPdf \
    --exclude-module PySide6.QtPdfWidgets \
    --exclude-module PySide6.QtQml \
    --exclude-module PySide6.QtQmlModels \
    --exclude-module PySide6.QtQmlMeta \
    --exclude-module PySide6.QtQmlWorkerScript \
    --exclude-module PySide6.QtQuick \
    --exclude-module PySide6.QtQuickWidgets \
    --exclude-module PySide6.QtVirtualKeyboard \
    --exclude-module PySide6.QtSvg \
    --exclude-module PySide6.QtSvgWidgets \
    --exclude-module PySide6.QtOpenGL \
    --exclude-module PySide6.QtOpenGLWidgets \
    --exclude-module PySide6.QtNetwork \
    "${ICON_ARGS[@]}" \
    --add-data "$(pwd)/fixtures:fixtures" \
    --add-data "$(pwd)/core/osc_profiles.json:core" \
    "$(pwd)/main.py"

APP_PATH="$STAGE_DIR/dist/QCue LX.app"
echo "=== Pruning unused Qt frameworks & plugins to minimize footprint ==="
for PYS6_DIR in "$APP_PATH/Contents/Frameworks/PySide6" "$APP_PATH/Contents/Resources/PySide6"; do
    [ -d "$PYS6_DIR" ] || continue
    for mod in QtPdf QtQuick QtQml QtQmlModels QtQmlMeta QtQmlWorkerScript QtVirtualKeyboard QtVirtualKeyboardQml QtOpenGL QtSvg QtNetwork; do
        rm -rf "$PYS6_DIR/Qt/lib/${mod}.framework" "$PYS6_DIR/${mod}.abi3.so" "$PYS6_DIR/${mod}.pyi"
    done
    rm -rf \
        "$PYS6_DIR/Qt/translations" \
        "$PYS6_DIR/Qt/qml" \
        "$PYS6_DIR/Qt/plugins/tls" \
        "$PYS6_DIR/Qt/plugins/networkinformation" \
        "$PYS6_DIR/Qt/plugins/generic" \
        "$PYS6_DIR/Qt/plugins/iconengines" \
        "$PYS6_DIR/Qt/plugins/platforminputcontexts" \
        "$PYS6_DIR/Qt/plugins/imageformats/libqpdf.dylib" \
        "$PYS6_DIR/Qt/plugins/imageformats/libqsvg.dylib" \
        "$PYS6_DIR/Qt/plugins/platforms/libqminimal.dylib" \
        "$PYS6_DIR/Qt/plugins/platforms/libqoffscreen.dylib"
done
for top_mod in QtPdf QtQuick QtQml QtQmlModels QtQmlMeta QtQmlWorkerScript QtVirtualKeyboard QtVirtualKeyboardQml QtOpenGL QtSvg QtNetwork; do
    rm -rf "$APP_PATH/Contents/Frameworks/${top_mod}" "$APP_PATH/Contents/Resources/${top_mod}"
done

find "$APP_PATH" -name '._*' -delete 2>/dev/null || true
xattr -cr "$APP_PATH" 2>/dev/null || true
codesign -s - --force --deep "$APP_PATH"

mkdir -p dist
rm -rf "dist/QCue LX" "dist/QCue LX.app"
export COPYFILE_DISABLE=1
cp -R "$APP_PATH" "dist/QCue LX.app"

echo "=== Built 'dist/QCue LX.app' ($(uname -m)) ==="
echo "Tip: drag 'dist/QCue LX.app' to /Applications."
echo "If copied across an exFAT drive or another Mac, run: xattr -cr '/Applications/QCue LX.app'"
