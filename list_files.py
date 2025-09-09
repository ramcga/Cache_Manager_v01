#!/usr/bin/env python3
"""
Houdini Cache Manager - Tool for managing Houdini cache files and frame sequences.
This tool provides both command-line and GUI interfaces for organizing and handling cache files.
"""

import argparse
import sys
from file_utils import list_files, format_file_size

def display_files_cli(file_list):
    """Display formatted file list information in command-line"""
    if not file_list:
        print("No files found.")
        return
    
    # Print header
    print(f"{'Filename':<30} {'Size':<10} {'Last Modified':<20}")
    print("-" * 60)
    
    # Print each file's information
    for file_info in file_list:
        size_str = format_file_size(file_info['size'])
        date_str = file_info['modified'].strftime("%Y-%m-%d %H:%M:%S")
        print(f"{file_info['name']:<30} {size_str:<10} {date_str:<20}")
    
    print(f"\nTotal files: {len(file_list)}")

def command_line_interface():
    """Run the command-line interface for the tool"""
    # Set up argument parser
    parser = argparse.ArgumentParser(description="List files in a directory")
    parser.add_argument("-d", "--directory", help="Directory to list files from", default=None)
    parser.add_argument("-s", "--sort", choices=["name", "date", "size"], 
                        help="Sort files by name, modification date, or size")
    parser.add_argument("-a", "--all", action="store_true", help="Show hidden files")
    parser.add_argument("-e", "--extension", help="Filter files by extension (e.g., .txt, .py)")
    parser.add_argument("-r", "--recursive", action="store_true", help="List files in subdirectories")
    parser.add_argument("-g", "--gui", action="store_true", help="Launch graphical user interface")
    
    args = parser.parse_args()
    
    # Launch GUI if requested
    if args.gui:
        try:
            from gui import run_app
            run_app()
            return
        except ImportError as e:
            print(f"Error loading GUI: {e}")
            print("Falling back to command-line interface.")
    
    # Ask user for directory path if not provided
    directory = args.directory
    if directory is None:
        directory = input("Enter directory path (press Enter for current directory): ").strip()
        if not directory:
            import os
            directory = os.getcwd()
    
    # Get and display the file list
    files = list_files(
        directory, 
        sort_by=args.sort, 
        show_hidden=args.all, 
        extension=args.extension,
        recursive=args.recursive
    )
    display_files_cli(files)

if __name__ == "__main__":
    try:
        command_line_interface()
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1) 