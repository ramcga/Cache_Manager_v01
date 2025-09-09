import os
import re
import shutil
from datetime import datetime

def list_files(directory, sort_by=None, show_hidden=False, extension=None, recursive=False):
    """
    List all files in a directory with options for sorting and filtering.
    
    Args:
        directory (str): Path to the directory
        sort_by (str): Sort method ('name', 'date', 'size')
        show_hidden (bool): Whether to show hidden files
        extension (str): Filter by file extension
        recursive (bool): Whether to include files from subdirectories
    
    Returns:
        list: List of file information dictionaries
    """
    # Check if directory exists
    if not os.path.exists(directory):
        print(f"Error: Directory '{directory}' does not exist.")
        return []
    
    if not os.path.isdir(directory):
        print(f"Error: '{directory}' is not a directory.")
        return []
    
    file_list = []
    
    # Function to process a file
    def process_file(file_path, filename, rel_path=""):
        # Skip hidden files if not requested
        if not show_hidden and filename.startswith('.'):
            return
        
        # Filter by extension if specified
        if extension and not filename.endswith(extension):
            return
        
        # Get file stats
        stats = os.stat(file_path)
        display_name = os.path.join(rel_path, filename) if rel_path else filename
        
        file_info = {
            'name': display_name,
            'path': file_path,
            'size': stats.st_size,
            'modified': datetime.fromtimestamp(stats.st_mtime),
            'created': datetime.fromtimestamp(stats.st_ctime)
        }
        
        file_list.append(file_info)
    
    # Choose between recursive and non-recursive listing
    if recursive:
        # Walk through all subdirectories
        for root, dirs, files in os.walk(directory):
            # Skip hidden directories if not requested
            if not show_hidden:
                dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            # Calculate relative path from the base directory
            rel_path = os.path.relpath(root, directory)
            rel_path = "" if rel_path == "." else rel_path
            
            # Process each file
            for filename in files:
                file_path = os.path.join(root, filename)
                process_file(file_path, filename, rel_path)
    else:
        # Only list files in the top-level directory
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            
            # Skip if not a file
            if not os.path.isfile(file_path):
                continue
            
            process_file(file_path, filename)
    
    # Sort the file list
    if sort_by == 'name':
        file_list.sort(key=lambda x: x['name'])
    elif sort_by == 'date':
        file_list.sort(key=lambda x: x['modified'], reverse=True)
    elif sort_by == 'size':
        file_list.sort(key=lambda x: x['size'], reverse=True)
    
    return file_list

def format_file_size(size_bytes):
    """Format file size in a human-readable format"""
    for unit in ['bytes', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"

def detect_frame_sequences(file_list):
    """
    Detect frame sequences in filenames with 4-digit numbers.
    
    Args:
        file_list (list): List of file dictionaries
        
    Returns:
        tuple: (min_frame, max_frame) or (None, None) if no sequences found
    """
    # Regular expression to find 4-digit numbers in filenames
    pattern = re.compile(r'(\d{4})')
    
    frame_numbers = []
    
    for file_info in file_list:
        filename = os.path.basename(file_info['name'])
        match = pattern.search(filename)
        if match:
            try:
                frame_number = int(match.group(1))
                frame_numbers.append(frame_number)
            except ValueError:
                continue
    
    if frame_numbers:
        return min(frame_numbers), max(frame_numbers)
    else:
        return None, None

def copy_folder_with_structure(source_path, progress_callback=None, file_callback=None):
    """
    Copy a folder and its contents to a new folder with "_copy" appended to its name.
    The new folder is created at the same location as the source folder.
    
    Args:
        source_path (str): Path to the source directory
        progress_callback (function): Callback for progress updates (0-100)
        file_callback (function): Callback to report current file being copied
        
    Returns:
        tuple: (success, message) where success is a boolean and message is a string
              describing the result or error
    """
    if not os.path.exists(source_path):
        return False, f"Source directory '{source_path}' does not exist."
    
    if not os.path.isdir(source_path):
        return False, f"'{source_path}' is not a directory."
    
    # Create target path with "_copy" appended
    source_dir = os.path.abspath(source_path)
    parent_dir = os.path.dirname(source_dir)
    dir_name = os.path.basename(source_dir)
    target_name = f"{dir_name}_copy"
    target_dir = os.path.join(parent_dir, target_name)
    
    # Handle case where target already exists by adding numbered suffix
    counter = 1
    original_target = target_dir
    while os.path.exists(target_dir):
        target_dir = f"{original_target}_{counter}"
        counter += 1
    
    try:
        # Get list of all files to copy
        file_list = []
        total_size = 0
        
        for root, dirs, files in os.walk(source_dir):
            for file in files:
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, source_dir)
                file_size = os.path.getsize(file_path)
                file_list.append((file_path, rel_path, file_size))
                total_size += file_size
                
        # Create root target directory
        os.makedirs(target_dir, exist_ok=True)
        
        # Copy files with progress tracking
        bytes_copied = 0
        for i, (file_path, rel_path, file_size) in enumerate(file_list):
            # Report progress
            if progress_callback:
                progress = 0 if total_size == 0 else min(int(bytes_copied * 100 / total_size), 99)
                progress_callback(progress)
                
            # Report current file
            target_file_path = os.path.join(target_dir, rel_path)
            if file_callback:
                file_callback(f"Copying: {rel_path}")
                
            # Ensure target directory exists
            target_file_dir = os.path.dirname(target_file_path)
            os.makedirs(target_file_dir, exist_ok=True)
                
            # Copy the file
            shutil.copy2(file_path, target_file_path)
            bytes_copied += file_size
            
        # Final progress update
        if progress_callback:
            progress_callback(100)
            
        if file_callback:
            file_callback("Copy completed successfully!")
            
        return True, f"Successfully copied to '{target_dir}'"
    except Exception as e:
        return False, f"Error copying directory: {str(e)}" 