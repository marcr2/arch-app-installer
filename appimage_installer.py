#!/usr/bin/env python3
"""
AppImage Installer GUI
A simple GUI tool to install AppImage applications on Linux.
"""

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk
import os
import shutil
import subprocess
import glob
import tempfile

class AppImageInstaller(Gtk.Window):
    def __init__(self):
        Gtk.Window.__init__(self, title="AppImage Installer")
        self.set_default_size(600, 500)
        self.set_border_width(10)
        
        # Store selected file paths
        self.appimage_path = None
        self.thumbnail_path = None
        
        # Create main container
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.add(vbox)
        
        # AppImage file chooser
        appimage_frame = Gtk.Frame(label="AppImage/Shell Script File (Required)")
        appimage_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10, margin=10)
        self.appimage_button = Gtk.Button(label="Select .AppImage or .sh file")
        self.appimage_button.connect("clicked", self.on_appimage_clicked)
        self.appimage_label = Gtk.Label(label="No file selected")
        self.appimage_label.set_ellipsize(True)
        appimage_box.pack_start(self.appimage_button, False, False, 0)
        appimage_box.pack_start(self.appimage_label, True, True, 0)
        appimage_frame.add(appimage_box)
        vbox.pack_start(appimage_frame, False, False, 0)
        
        # Thumbnail file chooser
        thumbnail_frame = Gtk.Frame(label="Thumbnail (Optional)")
        thumbnail_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10, margin=10)
        self.thumbnail_button = Gtk.Button(label="Select thumbnail.png")
        self.thumbnail_button.connect("clicked", self.on_thumbnail_clicked)
        self.icon_button = Gtk.Button(label="Browse System Icons")
        self.icon_button.connect("clicked", self.on_icon_clicked)
        self.thumbnail_label = Gtk.Label(label="No file selected")
        self.thumbnail_label.set_ellipsize(True)
        thumbnail_box.pack_start(self.thumbnail_button, False, False, 0)
        thumbnail_box.pack_start(self.icon_button, False, False, 0)
        thumbnail_box.pack_start(self.thumbnail_label, True, True, 0)
        thumbnail_frame.add(thumbnail_box)
        vbox.pack_start(thumbnail_frame, False, False, 0)
        
        # App name entry
        name_frame = Gtk.Frame(label="App Name (Optional)")
        name_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10, margin=10)
        self.name_entry = Gtk.Entry()
        self.name_entry.set_placeholder_text("Auto-detected from filename if empty")
        name_box.pack_start(self.name_entry, True, True, 0)
        name_frame.add(name_box)
        vbox.pack_start(name_frame, False, False, 0)
        
        # App description entry
        desc_frame = Gtk.Frame(label="App Description (Optional)")
        desc_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5, margin=10)
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_min_content_height(100)
        self.desc_textview = Gtk.TextView()
        self.desc_textview.set_wrap_mode(Gtk.WrapMode.WORD)
        scrolled.add(self.desc_textview)
        desc_box.pack_start(scrolled, True, True, 0)
        desc_frame.add(desc_box)
        vbox.pack_start(desc_frame, True, True, 0)
        
        # Desktop shortcut checkbox
        self.desktop_shortcut = Gtk.CheckButton(label="Create desktop shortcut")
        vbox.pack_start(self.desktop_shortcut, False, False, 0)
        
        # Install button
        self.install_button = Gtk.Button(label="Install")
        self.install_button.connect("clicked", self.on_install_clicked)
        self.install_button.get_style_context().add_class("suggested-action")
        vbox.pack_start(self.install_button, False, False, 0)
    
    def on_appimage_clicked(self, widget):
        dialog = Gtk.FileChooserDialog(
            title="Select AppImage or Shell Script File",
            parent=self,
            action=Gtk.FileChooserAction.OPEN
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OPEN, Gtk.ResponseType.OK
        )
        
        # Filter for AppImage files
        filter_appimage = Gtk.FileFilter()
        filter_appimage.set_name("AppImage files")
        filter_appimage.add_pattern("*.AppImage")
        filter_appimage.add_pattern("*.appimage")
        dialog.add_filter(filter_appimage)
        
        # Filter for shell script files
        filter_sh = Gtk.FileFilter()
        filter_sh.set_name("Shell script files")
        filter_sh.add_pattern("*.sh")
        dialog.add_filter(filter_sh)
        
        # Filter for all supported files
        filter_all = Gtk.FileFilter()
        filter_all.set_name("All supported files")
        filter_all.add_pattern("*.AppImage")
        filter_all.add_pattern("*.appimage")
        filter_all.add_pattern("*.sh")
        dialog.add_filter(filter_all)
        
        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            self.appimage_path = dialog.get_filename()
            self.appimage_label.set_text(os.path.basename(self.appimage_path))
            
            # Auto-detect app name if entry is empty
            if not self.name_entry.get_text():
                app_name = self.extract_app_name(self.appimage_path)
                self.name_entry.set_text(app_name)
        
        dialog.destroy()
    
    def on_thumbnail_clicked(self, widget):
        dialog = Gtk.FileChooserDialog(
            title="Select Thumbnail Image",
            parent=self,
            action=Gtk.FileChooserAction.OPEN
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OPEN, Gtk.ResponseType.OK
        )
        
        # Filter for image files
        filter_image = Gtk.FileFilter()
        filter_image.set_name("Image files")
        filter_image.add_mime_type("image/png")
        filter_image.add_mime_type("image/jpeg")
        filter_image.add_mime_type("image/jpg")
        filter_image.add_mime_type("image/svg+xml")
        filter_image.add_pattern("*.png")
        filter_image.add_pattern("*.jpg")
        filter_image.add_pattern("*.jpeg")
        filter_image.add_pattern("*.svg")
        dialog.add_filter(filter_image)
        
        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            self.thumbnail_path = dialog.get_filename()
            self.thumbnail_label.set_text(os.path.basename(self.thumbnail_path))
        
        dialog.destroy()
    
    def get_icon_directories(self):
        """Get list of directories where icons are stored."""
        icon_dirs = []
        # Standard system icon directories
        system_dirs = [
            "/usr/share/icons",
            "/usr/share/pixmaps",
            os.path.expanduser("~/.local/share/icons"),
            os.path.expanduser("~/.icons"),
        ]
        for dir_path in system_dirs:
            if os.path.exists(dir_path) and os.path.isdir(dir_path):
                icon_dirs.append(dir_path)
        return icon_dirs
    
    def find_icon_files(self, directory):
        """Find all icon files in a directory recursively."""
        icon_extensions = ['.png', '.svg', '.xpm', '.jpg', '.jpeg']
        icon_files = []
        
        for root, dirs, files in os.walk(directory):
            # Skip hidden directories
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            for file in files:
                file_path = os.path.join(root, file)
                if any(file.lower().endswith(ext) for ext in icon_extensions):
                    icon_files.append(file_path)
        
        return sorted(icon_files)
    
    def on_icon_clicked(self, widget):
        """Open dialog to browse and select icon from system icon sets."""
        icon_dirs = self.get_icon_directories()
        
        if not icon_dirs:
            self.show_error_dialog(
                "No icon directories found.\n\n"
                "Common locations:\n"
                "- /usr/share/icons\n"
                "- /usr/share/pixmaps\n"
                "- ~/.local/share/icons"
            )
            return
        
        # Create dialog with icon selection
        dialog = Gtk.Dialog(
            title="Select Icon from System",
            parent=self,
            flags=Gtk.DialogFlags.MODAL
        )
        dialog.set_default_size(700, 500)
        dialog.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OK, Gtk.ResponseType.OK
        )
        
        # Create main container
        content_area = dialog.get_content_area()
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin=10)
        content_area.pack_start(main_box, True, True, 0)
        
        # Icon directory selection
        dir_label = Gtk.Label(label="Icon Directory:")
        dir_label.set_halign(Gtk.Align.START)
        main_box.pack_start(dir_label, False, False, 0)
        
        dir_combo = Gtk.ComboBoxText()
        for icon_dir in icon_dirs:
            dir_combo.append_text(icon_dir)
        dir_combo.set_active(0)
        main_box.pack_start(dir_combo, False, False, 0)
        
        # Scrolled window for icon list
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_min_content_height(300)
        scrolled.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        
        # Icon list store
        icon_store = Gtk.ListStore(str, str)  # path, display name
        icon_tree = Gtk.TreeView(model=icon_store)
        
        # Icon path column
        path_renderer = Gtk.CellRendererText()
        path_column = Gtk.TreeViewColumn("Icon Path", path_renderer, text=0)
        icon_tree.append_column(path_column)
        
        # Display name column
        name_renderer = Gtk.CellRendererText()
        name_column = Gtk.TreeViewColumn("Name", name_renderer, text=1)
        icon_tree.append_column(name_column)
        
        scrolled.add(icon_tree)
        main_box.pack_start(scrolled, True, True, 0)
        
        # Selection
        selection = icon_tree.get_selection()
        selected_icon = [None]
        
        def on_selection_changed(selection):
            model, tree_iter = selection.get_selected()
            if tree_iter:
                selected_icon[0] = model[tree_iter][0]
        
        selection.connect("changed", on_selection_changed)
        
        # Function to load icons from directory
        def load_icons_from_dir():
            current_dir = dir_combo.get_active_text()
            if not current_dir:
                return
            
            icon_store.clear()
            icon_files = self.find_icon_files(current_dir)
            
            for icon_file in icon_files:
                display_name = os.path.basename(icon_file)
                icon_store.append([icon_file, display_name])
        
        # Load icons when directory changes
        def on_dir_changed(combo):
            load_icons_from_dir()
        
        dir_combo.connect("changed", on_dir_changed)
        
        # Initial load
        load_icons_from_dir()
        
        dialog.show_all()
        response = dialog.run()
        
        if response == Gtk.ResponseType.OK and selected_icon[0]:
            self.thumbnail_path = selected_icon[0]
            self.thumbnail_label.set_text(os.path.basename(self.thumbnail_path))
        
        dialog.destroy()
    
    def extract_app_name(self, filepath):
        """Extract app name from AppImage or shell script filename."""
        basename = os.path.basename(filepath)
        # Remove .AppImage or .appimage extension
        if basename.lower().endswith('.appimage'):
            basename = basename[:-9]
        # Remove .sh extension
        elif basename.lower().endswith('.sh'):
            basename = basename[:-3]
        return basename
    
    def get_description(self):
        """Get description text from text view."""
        buffer = self.desc_textview.get_buffer()
        start_iter = buffer.get_start_iter()
        end_iter = buffer.get_end_iter()
        return buffer.get_text(start_iter, end_iter, False).strip()
    
    def show_error_dialog(self, message):
        """Show an error dialog."""
        dialog = Gtk.MessageDialog(
            parent=self,
            flags=Gtk.DialogFlags.MODAL,
            type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.OK,
            message_format=message
        )
        dialog.run()
        dialog.destroy()
    
    def show_success_dialog(self, message):
        """Show a success dialog."""
        dialog = Gtk.MessageDialog(
            parent=self,
            flags=Gtk.DialogFlags.MODAL,
            type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            message_format=message
        )
        dialog.run()
        dialog.destroy()
    
    def on_install_clicked(self, widget):
        # Validate AppImage or shell script file is selected
        if not self.appimage_path or not os.path.exists(self.appimage_path):
            self.show_error_dialog("Please select an AppImage or shell script file.")
            return
        
        # Get app name (use entry or auto-detect)
        app_name = self.name_entry.get_text().strip()
        if not app_name:
            app_name = self.extract_app_name(self.appimage_path)
        
        if not app_name:
            self.show_error_dialog("App name cannot be empty.")
            return
        
        # Sanitize app name (remove invalid characters for paths)
        app_name = "".join(c for c in app_name if c.isalnum() or c in ('-', '_'))
        if not app_name:
            self.show_error_dialog("App name contains only invalid characters.")
            return
        
        # Get description
        app_description = self.get_description()
        
        try:
            # Step 1: Move AppImage or shell script to /opt/[app_name]/
            opt_dir = f"/opt/{app_name}"
            
            # Determine file extension and destination filename
            file_ext = os.path.splitext(self.appimage_path)[1].lower()
            if file_ext == '.sh':
                opt_file = f"{opt_dir}/{app_name}.sh"
            else:
                opt_file = f"{opt_dir}/{app_name}.AppImage"
            
            # Check if directory already exists
            if os.path.exists(opt_dir):
                self.show_error_dialog(f"Directory {opt_dir} already exists. Please choose a different app name.")
                return
            
            # Step 2: Handle thumbnail path (determine icon path)
            icon_path = opt_file  # Default to file itself
            if self.thumbnail_path and os.path.exists(self.thumbnail_path):
                thumbnail_ext = os.path.splitext(self.thumbnail_path)[1]
                icon_path = f"{opt_dir}/thumbnail{thumbnail_ext}"
            
            # Create a temporary shell script to execute all sudo operations at once
            try:
                # Try using pkexec first (polkit, GUI password prompt)
                # If pkexec is not available, fall back to sudo
                sudo_cmd = "pkexec" if shutil.which("pkexec") else "sudo"
                
                # Create a temporary shell script
                with tempfile.NamedTemporaryFile(mode='w', suffix='.sh', delete=False) as script_file:
                    script_path = script_file.name
                    script_content = f"""#!/bin/bash
set -e
# Create directory
mkdir -p "{opt_dir}"
# Copy file (AppImage or shell script)
cp "{self.appimage_path}" "{opt_file}"
# Make executable
chmod +x "{opt_file}"
"""
                    # Copy thumbnail if provided (don't fail if this fails)
                    if self.thumbnail_path and os.path.exists(self.thumbnail_path):
                        script_content += f'# Copy thumbnail (allow failure)\ncp "{self.thumbnail_path}" "{icon_path}" || true\n'
                    
                    script_file.write(script_content)
                    script_file.flush()
                
                # Make the script executable
                os.chmod(script_path, 0o755)
                
                # Execute the script with sudo/pkexec (single password prompt)
                result = subprocess.run(
                    [sudo_cmd, "bash", script_path],
                    check=False,
                    capture_output=True,
                    text=True
                )
                
                # Clean up the temporary script
                try:
                    os.unlink(script_path)
                except Exception:
                    pass
                
                if result.returncode != 0:
                    # If copying thumbnail failed, fall back to using file as icon
                    if self.thumbnail_path and os.path.exists(self.thumbnail_path):
                        icon_path = opt_file
                    else:
                        raise subprocess.CalledProcessError(
                            result.returncode,
                            sudo_cmd,
                            result.stderr or "Failed to install file"
                        )
                else:
                    # Verify thumbnail was copied (if it was supposed to be)
                    if self.thumbnail_path and os.path.exists(self.thumbnail_path):
                        if not os.path.exists(icon_path):
                            # Thumbnail copy failed, use file as icon
                            icon_path = opt_file
                            
            except subprocess.CalledProcessError as e:
                self.show_error_dialog(
                    f"Failed to install file to /opt/: {e.stderr or str(e)}\n\n"
                    f"Please ensure you have permission to write to /opt/ or run with appropriate privileges."
                )
                return
            except Exception as e:
                self.show_error_dialog(f"Permission error: {str(e)}\n\nPlease ensure you have permission to write to /opt/")
                return
            
            # Step 3: Create .desktop file
            desktop_dir = os.path.expanduser("~/.local/share/applications")
            os.makedirs(desktop_dir, exist_ok=True)
            
            desktop_file = f"{desktop_dir}/{app_name}.desktop"
            
            # Determine if this is a shell script - shell scripts need Terminal=true
            is_shell_script = file_ext == '.sh'
            terminal_setting = "true" if is_shell_script else "false"
            
            desktop_content = f"""[Desktop Entry]
Type=Application
Name={app_name}
Exec={opt_file}
Icon={icon_path}
Terminal={terminal_setting}
Categories=Utility;
"""
            if app_description:
                desktop_content = desktop_content.replace(
                    "Categories=Utility;",
                    f"Comment={app_description}\nCategories=Utility;"
                )
            
            with open(desktop_file, 'w') as f:
                f.write(desktop_content)
            
            # Make desktop file executable
            os.chmod(desktop_file, 0o755)
            
            # Step 4: Create desktop shortcut if requested
            if self.desktop_shortcut.get_active():
                desktop_path = os.path.expanduser("~/Desktop")
                os.makedirs(desktop_path, exist_ok=True)
                
                shortcut_path = f"{desktop_path}/{app_name}.desktop"
                if os.path.exists(shortcut_path):
                    os.remove(shortcut_path)
                
                os.symlink(desktop_file, shortcut_path)
            
            self.show_success_dialog(
                f"File installed successfully!\n\n"
                f"App: {app_name}\n"
                f"Location: {opt_file}\n"
                f"Desktop file: {desktop_file}"
            )
            
        except Exception as e:
            self.show_error_dialog(f"An error occurred: {str(e)}")

def main():
    app = AppImageInstaller()
    app.connect("destroy", Gtk.main_quit)
    app.show_all()
    Gtk.main()

if __name__ == "__main__":
    main()
