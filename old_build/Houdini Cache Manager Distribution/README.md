# Houdini Cache Manager

A specialized tool for managing Houdini cache files and frame sequences, with features for sorting, filtering, and organizing cache directories. The tool provides both a command-line interface and a graphical user interface.

## Features

- List files in any cache directory
- Sort files by name, modification date, or size
- Filter files by extension
- Show or hide hidden files
- **Recursively list files in all subdirectories**
- User-friendly GUI with file browser
- Detailed file information (name, size, dates)
- **Frame sequence detection for animation/VFX cache files**
- **Copy or move caches with complete directory structure**
- **Real-time progress tracking during file operations**
- **Selective frame range copying or moving for cache sequences**

## Requirements

- Python 3.6 or higher
- Tkinter (included with most Python installations)

## Usage

### Command Line Interface

Run the tool from the command line:

```bash
python list_files.py
```

#### Command Line Options

- `-d`, `--directory`: Directory to list files from
- `-s`, `--sort`: Sort files by name, date, or size
- `-a`, `--all`: Show hidden files
- `-e`, `--extension`: Filter files by extension (e.g., .txt, .py)
- `-r`, `--recursive`: List files in subdirectories recursively
- `-g`, `--gui`: Launch the graphical user interface

### Graphical User Interface

Launch the GUI directly:

```bash
python list_files.py --gui
```

Or run the GUI module directly:

```bash
python gui.py
```

In the GUI, you can:
- Click "Browse" to select a directory
- Select "Copy" or "Move" from the dropdown menu for your desired operation
- Click "Folder" to copy/move the current folder with all its contents
  - Creates a new folder with "_copy" or "_moved" suffix
  - A progress dialog shows real-time status with file names and progress bar
- Click "Frames" to selectively copy/move only a specific range of frames from a sequence
  - Pre-filled dialog lets you choose which frames to include
  - Option to copy or move the selected files
  - Creates a new folder with frame range in the name
- Choose sorting options from the dropdown
- Check "Show hidden files" to display hidden files
- Check "Include subfolders" to list files recursively
- Enter an extension (with or without the dot) to filter by file type
- Click "Refresh" to update the file list

## Project Structure

- `list_files.py`: Main script with command-line interface
- `file_utils.py`: Core file listing functionality
- `gui.py`: Tkinter-based graphical user interface

## Extending the Tool

The modular design makes it easy to extend the tool:

1. Add new file operations in `file_utils.py`
2. Extend the GUI in `gui.py`
3. Add new command-line options in `list_files.py`

## License

MIT 