# AppImage Installer GUI

A simple GTK-based GUI tool to install AppImage applications on Linux.

## Features

- Select and install AppImage files
- Optional thumbnail/icon support
- Automatic app name detection from filename
- Optional app description
- Creates desktop entry files
- Optional desktop shortcut creation

## Requirements

- Python 3
- GTK 3 (Python bindings via `gi`)
- `pkexec` or `sudo` for elevated privileges (to write to `/opt/`)

## Installation

### Option 1: Install via system packages (Recommended)

On Debian/Ubuntu:
```bash
sudo apt-get install python3-gi python3-gi-cairo gir1.2-gtk-3.0
```

On Arch Linux:
```bash
sudo pacman -S python-gobject gtk3
```

On Fedora:
```bash
sudo dnf install python3-gobject gtk3
```

### Option 2: Install via pip (requires system dependencies first)

**Note:** PyGObject requires system-level GTK libraries. Install the system packages above first, then:

```bash
pip install -r requirements.txt
```

Or install directly:
```bash
pip install PyGObject
```

## Usage

Run the script:
```bash
python3 appimage_installer.py
```

Or make it executable and run directly:
```bash
chmod +x appimage_installer.py
./appimage_installer.py
```

## How it works

1. **Select AppImage**: Choose your `.AppImage` file (required)
2. **Select Thumbnail** (optional): Choose an icon/thumbnail image
3. **App Name** (optional): Enter a name for the application (auto-detected from filename if empty)
4. **App Description** (optional): Enter a description for the application
5. **Desktop Shortcut**: Check the box if you want a shortcut on your desktop
6. **Install**: Click the Install button

The script will:
- Move the AppImage to `/opt/[app_name]/[app_name].AppImage`
- Copy the thumbnail to `/opt/[app_name]/thumbnail.[ext]` (if provided)
- Create a `.desktop` file in `~/.local/share/applications/`
- Optionally create a symlink on the desktop

## Notes

- The script requires elevated privileges to write to `/opt/`. It will use `pkexec` (polkit) if available, otherwise `sudo`.
- App names are automatically sanitized to remove invalid characters for file paths.
- If a thumbnail is not provided, the AppImage file itself will be used as the icon.
