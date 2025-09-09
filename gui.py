import tkinter as tk
from tkinter import filedialog, ttk, messagebox, simpledialog
import os
import re
import shutil
from file_utils import list_files, format_file_size, detect_frame_sequences, copy_folder_with_structure

class ToolTip:
    """Create a tooltip for a given widget"""
    def __init__(self, widget, text='widget info'):
        self.widget = widget
        self.text = text
        self.widget.bind("<Enter>", self.enter)
        self.widget.bind("<Leave>", self.leave)
        self.tooltip_window = None

    def enter(self, event=None):
        """Show tooltip on mouse enter"""
        if self.tooltip_window or not self.text:
            return
        x, y, _, _ = self.widget.bbox("insert") if hasattr(self.widget, 'bbox') else (0, 0, 0, 0)
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25
        
        self.tooltip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry("+%d+%d" % (x, y))
        
        label = tk.Label(tw, text=self.text, justify='left',
                        background="#ffffe0", relief='solid', borderwidth=1,
                        font=("tahoma", "8", "normal"), wraplength=300)
        label.pack(ipadx=1)

    def leave(self, event=None):
        """Hide tooltip on mouse leave"""
        if self.tooltip_window:
            self.tooltip_window.destroy()
            self.tooltip_window = None

class HelpDialog:
    """Dialog window to display help content"""
    def __init__(self, parent):
        self.parent = parent
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Houdini Cache Manager - Help")
        self.dialog.geometry("800x600")
        self.dialog.minsize(600, 400)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Make it resizable
        self.dialog.resizable(True, True)
        
        # Create widgets
        self._create_widgets()
        
        # Center the dialog
        self.center_window()
        
    def _create_widgets(self):
        # Create main frame with padding
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill='both', expand=True)
        
        # Create title
        title_label = ttk.Label(main_frame, text="Houdini Cache Manager - User Guide", 
                               font=("TkDefaultFont", 14, "bold"))
        title_label.pack(pady=(0, 10))
        
        # Create frame for text widget with scrollbar
        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill='both', expand=True)
        
        # Create text widget with scrollbar
        self.text_widget = tk.Text(text_frame, wrap='word', font=("Consolas", 9))
        scrollbar = ttk.Scrollbar(text_frame, command=self.text_widget.yview)
        self.text_widget.configure(yscrollcommand=scrollbar.set)
        
        # Pack text widget and scrollbar
        self.text_widget.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Load help content
        self.load_help_content()
        
        # Make text widget read-only
        self.text_widget.config(state='disabled')
        
        # Create button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', pady=(10, 0))
        
        # Close button
        close_button = ttk.Button(button_frame, text="Close", command=self.dialog.destroy)
        close_button.pack(side='right')
        
    def load_help_content(self):
        """Load help content from file or use embedded content"""
        try:
            # Try to load from help file
            with open('help_content.txt', 'r', encoding='utf-8') as f:
                content = f.read()
        except FileNotFoundError:
            # Fallback to embedded content
            content = """HOUDINI CACHE MANAGER - USER GUIDE
=====================================

OVERVIEW
--------
The Houdini Cache Manager is a specialized tool designed for managing Houdini cache files and frame sequences used in 3D animation and VFX workflows.

MAIN FEATURES
-------------

1. FILE BROWSING & LISTING
   • Browse any directory on your system
   • View detailed file information (name, size, modification date, creation date)
   • Sort files by name (alphabetical), date (newest first), or size (largest first)
   • Filter files by extension (e.g., .exr, .jpg, .bgeo)
   • Show or hide hidden files (files starting with a dot)
   • Include files from all subdirectories (recursive listing)

2. FRAME SEQUENCE DETECTION
   • Automatically detects animation frame sequences
   • Identifies files with 4-digit numbers (e.g., render_0001.exr, render_0002.exr)
   • Displays frame range information in the status bar
   • Shows total number of frames detected

3. FOLDER OPERATIONS
   • Copy or move entire folders with complete directory structure
   • Preserve all subdirectories and file organization
   • Choose destination directory for operations
   • Real-time progress tracking with file-by-file updates
   • Automatic conflict resolution (adds numbered suffixes if target exists)

4. FRAME RANGE OPERATIONS
   • Copy or move only specific frame ranges from sequences
   • Select start and end frames from detected sequences
   • Create new folders with frame range in the name
   • Maintain directory structure for selected frames
   • Progress tracking for frame operations

HOW TO USE
----------

BASIC FILE BROWSING:
1. Click "Browse" to select a directory
2. Use sorting options to organize files
3. Apply filters to narrow down results
4. Click "Refresh" to update the list

COPYING/MOVING ENTIRE FOLDERS:
1. Navigate to the folder you want to copy/move
2. Select "Copy" or "Move" from the operations menu
3. Click "Folder" button
4. Choose destination directory in the dialog
5. Confirm the operation
6. Monitor progress in the progress dialog

COPYING/MOVING FRAME RANGES:
1. Navigate to a directory containing frame sequences
2. Ensure frame sequences are detected (check status bar)
3. Select "Copy" or "Move" from the operations menu
4. Click "Frames" button
5. Select start and end frames in the dialog
6. Choose operation type (copy or move)
7. Confirm the operation
8. Monitor progress in the progress dialog

TOOLTIPS
--------
Hover over any button or control to see helpful tooltips explaining their function.

OPERATION TYPES
---------------

COPY OPERATIONS:
• Creates duplicates of files/folders
• Original files remain in source location
• Use for backups or creating working copies
• Creates folders with "_copy" suffix

MOVE OPERATIONS:
• Relocates files/folders to new location
• Removes files from source location
• Use for organizing or transferring files
• Creates folders with "_moved" suffix
• Removes empty directories after moving

TIPS FOR VFX WORKFLOWS
---------------------
• Use recursive listing to see all files in complex directory structures
• Filter by extension (.exr, .bgeo, .abc) to focus on specific file types
• Use frame range operations to work with specific animation segments
• Create backups before major operations using copy mode
• Use move operations to organize cache files across different drives"""
        
        # Insert content into text widget
        self.text_widget.insert('1.0', content)
        
    def center_window(self):
        """Center the dialog window on the parent window"""
        self.dialog.update_idletasks()
        
        # Get parent and dialog dimensions
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()
        parent_x = self.parent.winfo_rootx()
        parent_y = self.parent.winfo_rooty()
        
        dialog_width = self.dialog.winfo_width()
        dialog_height = self.dialog.winfo_height()
        
        # Calculate position
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        # Set position
        self.dialog.geometry(f"+{x}+{y}")

class CopyProgressDialog:
    """Dialog window to show progress of folder copying operation"""
    def __init__(self, parent, source_dir, operation_type="Copy"):
        self.parent = parent
        self.source_dir = source_dir
        self.operation_type = operation_type  # "Copy" or "Move"
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"{operation_type}ing Folder")
        self.dialog.geometry("500x400")
        self.dialog.minsize(400, 300)
        self.dialog.transient(parent)  # Set to be on top of the parent window
        self.dialog.grab_set()  # Modal mode
        
        # Make it non-resizable
        self.dialog.resizable(False, False)
        
        # Create widgets
        self._create_widgets()
        
        # Center the dialog
        self.center_window()
        
        # Set initial values
        self.update_progress(0)
        self.update_file_status(f"Preparing to {operation_type.lower()}...")
        
    def _create_widgets(self):
        # Frame for header
        header_frame = ttk.Frame(self.dialog, padding="10 10 10 5")
        header_frame.pack(fill='x')
        
        # Title
        title = ttk.Label(header_frame, text=f"{self.operation_type}ing: {self.source_dir}", font=("TkDefaultFont", 10, "bold"))
        title.pack(anchor='w')
        
        # Frame for progress
        progress_frame = ttk.Frame(self.dialog, padding="10 5 10 5")
        progress_frame.pack(fill='x')
        
        # Progress bar
        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(
            progress_frame, 
            orient="horizontal", 
            length=480, 
            mode="determinate",
            variable=self.progress_var
        )
        self.progress_bar.pack(fill='x', padx=5, pady=5)
        
        # Progress label
        self.progress_label = ttk.Label(progress_frame, text="0%")
        self.progress_label.pack(anchor='e', padx=5)
        
        # Frame for file status
        status_frame = ttk.Frame(self.dialog, padding="10 5 10 10")
        status_frame.pack(fill='both', expand=True)
        
        # Status label
        status_label = ttk.Label(status_frame, text="Files being copied:")
        status_label.pack(anchor='w', padx=5, pady=5)
        
        # Create frame for the file status with a border
        file_frame = ttk.Frame(status_frame, borderwidth=1, relief='solid')
        file_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # File status text widget with scrollbar
        self.file_status = tk.Text(file_frame, height=10, width=50, wrap='word')
        self.file_status.pack(side='left', fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(file_frame, command=self.file_status.yview)
        scrollbar.pack(side='right', fill='y')
        
        self.file_status.config(yscrollcommand=scrollbar.set)
        self.file_status.config(state='disabled')  # Make it read-only
        
        # Frame for buttons
        button_frame = ttk.Frame(self.dialog, padding="10 5 10 10")
        button_frame.pack(fill='x')
        
        # Cancel button
        self.cancel_button = ttk.Button(button_frame, text="Cancel", command=self.cancel)
        self.cancel_button.pack(side='right', padx=5)
        
    def center_window(self):
        """Center the dialog window on the parent window"""
        self.dialog.update_idletasks()
        
        # Get parent and dialog dimensions
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()
        parent_x = self.parent.winfo_rootx()
        parent_y = self.parent.winfo_rooty()
        
        dialog_width = self.dialog.winfo_width()
        dialog_height = self.dialog.winfo_height()
        
        # Calculate position
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        # Set position
        self.dialog.geometry(f"+{x}+{y}")
        
    def update_progress(self, progress_value):
        """Update the progress bar and label"""
        self.progress_var.set(progress_value)
        self.progress_label.config(text=f"{progress_value}%")
        self.dialog.update_idletasks()
        
    def update_file_status(self, message):
        """Add a message to the file status text widget"""
        self.file_status.config(state='normal')
        self.file_status.insert('end', message + '\n')
        self.file_status.see('end')  # Scroll to the end
        self.file_status.config(state='disabled')
        self.dialog.update_idletasks()
        
    def finish(self):
        """Change the dialog to completed state"""
        self.cancel_button.config(text="Close", command=self.dialog.destroy)
        
    def cancel(self):
        """Cancel the copy operation"""
        if messagebox.askyesno("Cancel Copy", "Are you sure you want to cancel the copy operation?"):
            self.dialog.destroy()

class FrameRangeDialog(simpledialog.Dialog):
    """Dialog to select frame range for copying"""
    def __init__(self, parent, min_frame, max_frame, title=None):
        self.min_frame = min_frame
        self.max_frame = max_frame
        self.result_min = min_frame
        self.result_max = max_frame
        self.operation = "copy"  # Default operation
        super().__init__(parent, title)
        
    def body(self, master):
        ttk.Label(master, text="Select frame range:").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))
        
        # Create frame range widgets
        ttk.Label(master, text="Start Frame:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.start_var = tk.StringVar(value=str(self.min_frame))
        self.start_entry = ttk.Entry(master, textvariable=self.start_var, width=10)
        self.start_entry.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        
        ttk.Label(master, text="End Frame:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.end_var = tk.StringVar(value=str(self.max_frame))
        self.end_entry = ttk.Entry(master, textvariable=self.end_var, width=10)
        self.end_entry.grid(row=2, column=1, sticky="w", padx=5, pady=5)
        
        # Total frames label
        self.total_var = tk.StringVar(value=f"Total: {self.max_frame - self.min_frame + 1} frames")
        self.total_label = ttk.Label(master, textvariable=self.total_var)
        self.total_label.grid(row=3, column=0, columnspan=2, sticky="w", padx=5, pady=(10, 5))
        
        # Operation selection (copy or move)
        operation_frame = ttk.LabelFrame(master, text="Operation", padding="5 5 5 5")
        operation_frame.grid(row=4, column=0, columnspan=2, sticky="ew", padx=5, pady=10)
        
        self.operation_var = tk.StringVar(value="copy")
        self.copy_radio = ttk.Radiobutton(operation_frame, text="Copy files", value="copy", variable=self.operation_var)
        self.copy_radio.pack(anchor="w", pady=2)
        self.move_radio = ttk.Radiobutton(operation_frame, text="Move files", value="move", variable=self.operation_var)
        self.move_radio.pack(anchor="w", pady=2)
        
        # Update total when values change
        self.start_var.trace_add("write", self.update_total)
        self.end_var.trace_add("write", self.update_total)
        
        return self.start_entry  # initial focus
    
    def update_total(self, *args):
        """Update the total frames display"""
        try:
            start = int(self.start_var.get())
            end = int(self.end_var.get())
            total = max(0, end - start + 1)
            self.total_var.set(f"Total: {total} frames")
        except ValueError:
            self.total_var.set("Invalid input")
    
    def validate(self):
        """Validate the input values"""
        try:
            start = int(self.start_var.get())
            end = int(self.end_var.get())
            
            # Check range validity
            if start < 0 or end < 0:
                messagebox.showerror("Invalid Range", "Frame numbers must be positive.")
                return False
                
            if start > end:
                messagebox.showerror("Invalid Range", "Start frame must be less than or equal to end frame.")
                return False
            
            self.result_min = start
            self.result_max = end
            return True
        except ValueError:
            messagebox.showerror("Invalid Input", "Frame numbers must be integers.")
            return False
    
    def apply(self):
        """Store the result"""
        self.result = (self.result_min, self.result_max, self.operation_var.get())

class FileListApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Houdini Cache Manager")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)
        
        # Configuration variables
        self.directory_var = tk.StringVar(value=os.getcwd())
        self.sort_var = tk.StringVar(value="name")
        self.show_hidden_var = tk.BooleanVar(value=False)
        self.extension_var = tk.StringVar(value="")
        self.recursive_var = tk.BooleanVar(value=True)
        
        # Store detected frame range
        self.detected_frame_range = (None, None)
        
        self._create_widgets()
        self._create_layout()
        
        # Initial file listing
        self.refresh_file_list()
        
    def _create_widgets(self):
        # Directory selection frame
        self.dir_frame = ttk.Frame(self.root, padding="10 10 10 0")
        self.dir_label = ttk.Label(self.dir_frame, text="Directory:")
        self.dir_entry = ttk.Entry(self.dir_frame, textvariable=self.directory_var, width=50)
        self.browse_btn = ttk.Button(self.dir_frame, text="Browse", command=self.browse_directory)
        
        # Operations dropdown
        self.operations_var = tk.StringVar(value="Move")
        self.operations_menu = ttk.OptionMenu(
            self.dir_frame, 
            self.operations_var, 
            "Move",
            "Copy", 
            "Move"
        )
        
        self.copy_folder_btn = ttk.Button(self.dir_frame, text="Folder", command=self.copy_current_folder)
        self.copy_frames_btn = ttk.Button(self.dir_frame, text="Frames", command=self.copy_frame_range)
        
        # Add tooltips to buttons
        ToolTip(self.browse_btn, "Browse and select a directory to view its files")
        ToolTip(self.operations_menu, "Choose between Copy (duplicate files) or Move (relocate files)")
        ToolTip(self.copy_folder_btn, "Copy or move the entire current folder with all its contents to a destination directory")
        ToolTip(self.copy_frames_btn, "Copy or move only specific frame ranges from animation sequences (files with 4-digit numbers)")
        
        # Options frame
        self.options_frame = ttk.Frame(self.root, padding="10 5 10 5")
        
        # Sort options
        self.sort_label = ttk.Label(self.options_frame, text="Sort by:")
        self.sort_combo = ttk.Combobox(self.options_frame, textvariable=self.sort_var, 
                                      values=["name", "date", "size"], width=10, state="readonly")
        
        # Show hidden files
        self.hidden_check = ttk.Checkbutton(self.options_frame, text="Show hidden files", 
                                           variable=self.show_hidden_var)
        
        # Recursive option
        self.recursive_check = ttk.Checkbutton(self.options_frame, text="Include subfolders", 
                                              variable=self.recursive_var)
        
        # Extension filter
        self.ext_label = ttk.Label(self.options_frame, text="Filter extension:")
        self.ext_entry = ttk.Entry(self.options_frame, textvariable=self.extension_var, width=10)
        
        # Refresh button
        self.refresh_btn = ttk.Button(self.options_frame, text="Refresh", command=self.refresh_file_list)
        
        # Help button
        self.help_btn = ttk.Button(self.options_frame, text="Help", command=self.show_help)
        
        # Add tooltips to other UI elements
        ToolTip(self.sort_combo, "Sort files by name (alphabetical), date (newest first), or size (largest first)")
        ToolTip(self.hidden_check, "Show or hide hidden files (files starting with a dot)")
        ToolTip(self.recursive_check, "Include files from all subdirectories, not just the current directory")
        ToolTip(self.ext_entry, "Filter files by extension (e.g., .exr, .jpg, .bgeo). Leave empty to show all files")
        ToolTip(self.refresh_btn, "Update the file list with current settings")
        ToolTip(self.help_btn, "Open help documentation and user guide")
        
        # File list frame with Treeview
        self.list_frame = ttk.Frame(self.root, padding="10 0 10 10")
        
        # Create Treeview with scrollbars
        self.tree_columns = ("name", "size", "modified", "created")
        self.tree = ttk.Treeview(self.list_frame, columns=self.tree_columns, show="headings")
        
        # Configure column headings
        self.tree.heading("name", text="Filename", command=lambda: self.set_sort("name"))
        self.tree.heading("size", text="Size", command=lambda: self.set_sort("size"))
        self.tree.heading("modified", text="Last Modified", command=lambda: self.set_sort("date"))
        self.tree.heading("created", text="Created", command=lambda: self.set_sort("date"))
        
        # Configure column widths
        self.tree.column("name", width=300, minwidth=100)
        self.tree.column("size", width=100, minwidth=80)
        self.tree.column("modified", width=150, minwidth=100)
        self.tree.column("created", width=150, minwidth=100)
        
        # Add scrollbars
        self.vsb = ttk.Scrollbar(self.list_frame, orient="vertical", command=self.tree.yview)
        self.hsb = ttk.Scrollbar(self.list_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=self.vsb.set, xscrollcommand=self.hsb.set)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        
    def _create_layout(self):
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(2, weight=1)  # File list gets all extra space
        
        # Layout directory frame
        self.dir_frame.grid(row=0, column=0, sticky="ew")
        self.dir_frame.columnconfigure(1, weight=1)
        
        self.dir_label.grid(row=0, column=0, sticky="w", padx=(0, 5))
        self.dir_entry.grid(row=0, column=1, sticky="ew", padx=5)
        self.browse_btn.grid(row=0, column=2, sticky="e", padx=5)
        self.operations_menu.grid(row=0, column=3, sticky="e", padx=5)
        self.copy_folder_btn.grid(row=0, column=4, sticky="e", padx=5)
        self.copy_frames_btn.grid(row=0, column=5, sticky="e")
        
        # Layout options frame
        self.options_frame.grid(row=1, column=0, sticky="ew")
        
        self.sort_label.grid(row=0, column=0, sticky="w", padx=(0, 5))
        self.sort_combo.grid(row=0, column=1, sticky="w", padx=5)
        self.hidden_check.grid(row=0, column=2, sticky="w", padx=10)
        self.recursive_check.grid(row=0, column=3, sticky="w", padx=10)
        self.ext_label.grid(row=0, column=4, sticky="w", padx=(10, 5))
        self.ext_entry.grid(row=0, column=5, sticky="w", padx=5)
        self.refresh_btn.grid(row=0, column=6, sticky="e", padx=5)
        self.help_btn.grid(row=0, column=7, sticky="e", padx=10)
        
        # Layout file list frame
        self.list_frame.grid(row=2, column=0, sticky="nsew")
        self.list_frame.columnconfigure(0, weight=1)
        self.list_frame.rowconfigure(0, weight=1)
        
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.vsb.grid(row=0, column=1, sticky="ns")
        self.hsb.grid(row=1, column=0, sticky="ew")
        
        # Layout status bar
        self.status_bar.grid(row=3, column=0, sticky="ew")
        
    def browse_directory(self):
        """Open directory browser dialog"""
        directory = filedialog.askdirectory(initialdir=self.directory_var.get())
        if directory:  # User didn't cancel
            self.directory_var.set(directory)
            self.refresh_file_list()
            
    def set_sort(self, sort_type):
        """Set sort method and refresh list"""
        self.sort_var.set(sort_type)
        self.refresh_file_list()
        
    def show_help(self):
        """Show the help dialog"""
        HelpDialog(self.root)
            
    def copy_current_folder(self):
        """Copy or move the current folder with its structure to a new location"""
        current_dir = self.directory_var.get()
        operation = self.operations_var.get()  # "Copy" or "Move"
        
        # Ask user to select destination directory
        destination_dir = filedialog.askdirectory(
            title=f"Select destination directory for {operation.lower()}ing folder",
            initialdir=os.path.dirname(current_dir)
        )
        
        if not destination_dir:  # User cancelled
            return
            
        # Ask for confirmation
        if not messagebox.askyesno(f"Confirm {operation}", 
                                  f"Are you sure you want to {operation.lower()} '{current_dir}' to '{destination_dir}' with all its contents?"):
            return
        
        # Create and show the progress dialog
        progress_dialog = CopyProgressDialog(self.root, current_dir, operation)
        
        # Define callback functions
        def update_progress(progress):
            progress_dialog.update_progress(progress)
            
        def update_file_status(message):
            progress_dialog.update_file_status(message)
        
        # Run the copy operation in a separate thread to avoid freezing the GUI
        import threading
        
        def copy_thread():
            # Use the selected destination directory
            source_dir = os.path.abspath(current_dir)
            dir_name = os.path.basename(source_dir)
            target_dir = os.path.join(destination_dir, dir_name)
            
            # Handle case where target already exists by adding numbered suffix
            counter = 1
            original_target = target_dir
            while os.path.exists(target_dir):
                target_dir = f"{original_target}_{counter}"
                counter += 1
            
            try:
                # Get list of all files to copy
                update_file_status(f"Scanning files...")
                files_to_process = []
                total_size = 0
                
                for root, dirs, files in os.walk(source_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        rel_path = os.path.relpath(file_path, source_dir)
                        file_size = os.path.getsize(file_path)
                        files_to_process.append((file_path, rel_path, file_size))
                        total_size += file_size
                        
                # Create root target directory
                os.makedirs(target_dir, exist_ok=True)
                
                # Process files with progress tracking
                bytes_processed = 0
                for i, (file_path, rel_path, file_size) in enumerate(files_to_process):
                    # Report progress
                    progress = 0 if total_size == 0 else min(int(bytes_processed * 100 / total_size), 99)
                    update_progress(progress)
                    
                    # Report current file
                    target_file_path = os.path.join(target_dir, rel_path)
                    if operation.lower() == "copy":
                        update_file_status(f"Copying: {rel_path}")
                    else:
                        update_file_status(f"Moving: {rel_path}")
                    
                    # Ensure target directory exists
                    target_file_dir = os.path.dirname(target_file_path)
                    os.makedirs(target_file_dir, exist_ok=True)
                    
                    # Copy or move the file
                    if operation.lower() == "copy":
                        shutil.copy2(file_path, target_file_path)
                    else:  # Move
                        shutil.move(file_path, target_file_path)
                        
                    bytes_processed += file_size
                
                # If moving, remove empty directories in source
                if operation.lower() == "move":
                    for root, dirs, files in os.walk(source_dir, topdown=False):
                        if not os.listdir(root):  # Check if directory is empty
                            update_file_status(f"Removing empty directory: {os.path.relpath(root, source_dir)}")
                            os.rmdir(root)
                
                # Final progress update
                update_progress(100)
                
                if operation.lower() == "copy":
                    message = f"Successfully copied to '{target_dir}'"
                else:
                    message = f"Successfully moved to '{target_dir}'"
                    
                self.root.after(0, lambda: self._handle_copy_result(True, message, progress_dialog))
            except Exception as e:
                error_msg = f"Error during {operation.lower()} operation: {str(e)}"
                self.root.after(0, lambda: self._handle_copy_result(False, error_msg, progress_dialog))
            
        # Start the copy thread
        threading.Thread(target=copy_thread, daemon=True).start()
    
    def _handle_copy_result(self, success, message, progress_dialog):
        """Handle the result of the copy operation"""
        progress_dialog.finish()
        
        if success:
            progress_dialog.update_file_status(message)
            # Update the file list to include the new folder if needed
            self.refresh_file_list()
        else:
            progress_dialog.update_file_status(f"Error: {message}")
            messagebox.showerror("Error", message)
            
    def refresh_file_list(self):
        """Refresh the file listing based on current settings"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Get directory
        directory = self.directory_var.get()
        
        # Prepare filter settings
        extension = self.extension_var.get()
        if extension and not extension.startswith('.'):
            extension = '.' + extension
            
        # Debug - print recursive state
        recursive_state = self.recursive_var.get()
        print(f"Recursive listing: {recursive_state}")
            
        # Get file list
        file_list = list_files(
            directory, 
            sort_by=self.sort_var.get(),
            show_hidden=self.show_hidden_var.get(),
            extension=extension if extension else None,
            recursive=recursive_state
        )
        
        # Display files in treeview
        for file_info in file_list:
            self.tree.insert('', 'end', values=(
                file_info['name'],
                format_file_size(file_info['size']),
                file_info['modified'].strftime("%Y-%m-%d %H:%M:%S"),
                file_info['created'].strftime("%Y-%m-%d %H:%M:%S")
            ))
            
        # Detect frame sequences
        min_frame, max_frame = detect_frame_sequences(file_list)
        
        # Store detected frame range for later use
        self.detected_frame_range = (min_frame, max_frame)
        
        # Update status bar
        status_text = f"Total files: {len(file_list)}  |  Directory: {directory}"
        if min_frame is not None and max_frame is not None:
            frame_range = f"  |  Frame range: {min_frame:04d}-{max_frame:04d} ({max_frame-min_frame+1} frames)"
            status_text += frame_range
            
        self.status_var.set(status_text)
    
    def copy_frame_range(self):
        """Copy or move only files within a selected frame range"""
        min_frame, max_frame = self.detected_frame_range
        
        # Check if we have a frame sequence
        if min_frame is None or max_frame is None:
            messagebox.showinfo("No Frame Sequence", "No frame sequence detected in the current directory.")
            return
        
        # Show dialog to select frame range
        dialog = FrameRangeDialog(self.root, min_frame, max_frame, "Select Frame Range")
        if not dialog.result:
            return  # User cancelled
            
        selected_min, selected_max, operation = dialog.result
        operation_display = "Copy" if operation == "copy" else "Move"
        
        # Get current directory
        current_dir = self.directory_var.get()
        
        # Ask for confirmation
        if not messagebox.askyesno(f"Confirm Frame {operation_display}", 
                                 f"{operation_display} frames {selected_min:04d}-{selected_max:04d} from '{current_dir}'?"):
            return
        
        # Create and show the progress dialog
        progress_dialog = CopyProgressDialog(self.root, current_dir, operation_display)
        
        # Define callback functions
        def update_progress(progress):
            progress_dialog.update_progress(progress)
            
        def update_file_status(message):
            progress_dialog.update_file_status(message)
        
        # Run the copy operation in a separate thread
        import threading
        
        def copy_thread():
            # Create target path with "_frames_XXX_YYY" appended
            source_dir = os.path.abspath(current_dir)
            parent_dir = os.path.dirname(source_dir)
            dir_name = os.path.basename(source_dir)
            
            if operation == "copy":
                target_name = f"{dir_name}_frames_{selected_min:04d}_{selected_max:04d}"
            else:  # move
                target_name = f"{dir_name}_frames_{selected_min:04d}_{selected_max:04d}_moved"
                
            target_dir = os.path.join(parent_dir, target_name)
            
            # Handle case where target already exists by adding numbered suffix
            counter = 1
            original_target = target_dir
            while os.path.exists(target_dir):
                target_dir = f"{original_target}_{counter}"
                counter += 1
            
            try:
                # Get list of all files in the directory
                update_file_status(f"Scanning for frame files...")
                files_to_process = []
                total_size = 0
                pattern = re.compile(r'(\d{4})')
                
                # Track which directories contain matching frame files
                directories_with_frames = set()
                
                # Walk through the directory
                for root, dirs, files in os.walk(source_dir):
                    # Check each file
                    for filename in files:
                        # Check if the file contains a 4-digit frame number
                        match = pattern.search(filename)
                        if match:
                            try:
                                frame_num = int(match.group(1))
                                # Check if it's in our selected range
                                if selected_min <= frame_num <= selected_max:
                                    file_path = os.path.join(root, filename)
                                    rel_path = os.path.relpath(file_path, source_dir)
                                    target_file = os.path.join(target_dir, rel_path)
                                    file_size = os.path.getsize(file_path)
                                    
                                    files_to_process.append((file_path, target_file, rel_path, file_size))
                                    total_size += file_size
                                    
                                    # Add this directory to our tracking set
                                    directories_with_frames.add(os.path.dirname(file_path))
                            except ValueError:
                                continue
                
                # Check if we found any files to copy
                if not files_to_process:
                    self.root.after(0, lambda: progress_dialog.update_file_status("No matching frame files found!"))
                    self.root.after(0, lambda: progress_dialog.finish())
                    return
                
                # Create the target directory
                os.makedirs(target_dir, exist_ok=True)
                
                # Copy files with progress tracking
                update_file_status(f"Found {len(files_to_process)} files to {operation}. Starting...")
                bytes_processed = 0
                
                for i, (src_file, dst_file, rel_path, file_size) in enumerate(files_to_process):
                    # Report progress
                    progress = 0 if total_size == 0 else min(int(bytes_processed * 100 / total_size), 99)
                    update_progress(progress)
                    
                    if operation == "copy":
                        update_file_status(f"Copying: {rel_path}")
                    else:
                        update_file_status(f"Moving: {rel_path}")
                    
                    # Ensure target directory exists
                    dst_dir = os.path.dirname(dst_file)
                    os.makedirs(dst_dir, exist_ok=True)
                    
                    # Copy or move the file
                    if operation == "copy":
                        shutil.copy2(src_file, dst_file)
                    else:  # move
                        shutil.move(src_file, dst_file)
                        
                    bytes_processed += file_size
                
                # If moving, remove empty directories in source
                if operation == "move":
                    for dir_path in sorted(directories_with_frames, key=len, reverse=True):
                        if os.path.exists(dir_path) and not os.listdir(dir_path):
                            update_file_status(f"Removing empty directory: {os.path.relpath(dir_path, source_dir)}")
                            os.rmdir(dir_path)
                
                # Final update
                update_progress(100)
                
                if operation == "copy":
                    message = f"Successfully copied {len(files_to_process)} files to '{target_dir}'"
                else:
                    message = f"Successfully moved {len(files_to_process)} files to '{target_dir}'"
                    
                self.root.after(0, lambda: self._handle_frame_copy_result(True, message, progress_dialog))
            
            except Exception as e:
                operation_text = "copying" if operation == "copy" else "moving"
                error_msg = f"Error {operation_text} frames: {str(e)}"
                self.root.after(0, lambda: self._handle_frame_copy_result(False, error_msg, progress_dialog))
            
        # Start the copy thread
        threading.Thread(target=copy_thread, daemon=True).start()
    
    def _handle_frame_copy_result(self, success, message, progress_dialog):
        """Handle the result of the frame range copy operation"""
        progress_dialog.finish()
        
        if success:
            progress_dialog.update_file_status(message)
            # Update the file list to reflect changes
            self.refresh_file_list()
        else:
            progress_dialog.update_file_status(f"Error: {message}")
            messagebox.showerror("Error", message)

def run_app():
    """Launch the file listing application"""
    root = tk.Tk()
    app = FileListApp(root)
    root.mainloop()
    
if __name__ == "__main__":
    run_app() 