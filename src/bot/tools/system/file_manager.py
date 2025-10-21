from langchain.tools import tool
import os
import shutil
import subprocess
import platform
from pathlib import Path
import json
from datetime import datetime
import sys
sys.path.append('..')
from tools.safety_system import safe_tool_execution

try:
    from user_config import USER_PATH, USER_DESKTOP, USER_DOCUMENTS, USER_DOWNLOADS
except ImportError:
    # Fallback to default paths if user_config is not available
    USER_PATH = os.path.expanduser("~")
    USER_DESKTOP = os.path.join(USER_PATH, "Desktop")
    USER_DOCUMENTS = os.path.join(USER_PATH, "Documents") 
    USER_DOWNLOADS = os.path.join(USER_PATH, "Downloads")

@tool("list_files", return_direct=True)
def list_files(directory: str = ".", show_hidden: bool = False) -> str:
    """
    List files and folders in a directory.
    Examples: "list files", "show files in Documents", "list files in C:\\Users"
    """
    try:
        if directory == "." or directory.lower() in ["current", "here"]:
            directory = os.getcwd()
        elif directory.lower() == "desktop":
            directory = USER_DESKTOP
        elif directory.lower() == "documents":
            directory = USER_DOCUMENTS
        elif directory.lower() == "downloads":
            directory = USER_DOWNLOADS
        
        if not os.path.exists(directory):
            return f"Directory '{directory}' does not exist."
        
        items = []
        for item in os.listdir(directory):
            if not show_hidden and item.startswith('.'):
                continue
            
            full_path = os.path.join(directory, item)
            if os.path.isdir(full_path):
                items.append(f"📁 {item}/")
            else:
                size = os.path.getsize(full_path)
                size_str = format_file_size(size)
                items.append(f"📄 {item} ({size_str})")
        
        if not items:
            return f"Directory '{directory}' is empty."
        
        items.sort()
        result = f"Contents of '{directory}':\n\n" + "\n".join(items[:20])
        
        if len(items) > 20:
            result += f"\n\n... and {len(items) - 20} more items"
        
        return result
        
    except Exception as e:
        return f"Error listing files: {str(e)}"

@tool("create_folder", return_direct=True)
def create_folder(folder_name: str, location: str = ".") -> str:
    """
    Create a new folder.
    Examples: "create folder called Projects", "make a folder named Work on Desktop"
    """
    try:
        if location.lower() == "desktop":
            location = USER_DESKTOP
        elif location.lower() == "documents":
            location = USER_DOCUMENTS
        elif location == ".":
            location = os.getcwd()
        
        folder_path = os.path.join(location, folder_name)
        
        if os.path.exists(folder_path):
            return f"Folder '{folder_name}' already exists in {location}."
        
        os.makedirs(folder_path, exist_ok=True)
        return f"Created folder '{folder_name}' in {location}, sir."
        
    except Exception as e:
        return f"Error creating folder: {str(e)}"

@tool("delete_file", return_direct=True)
@safe_tool_execution("delete_file", requires_confirmation=True)
def delete_file(file_path: str, confirm: bool = False) -> str:
    """
    Delete a file or folder (moves to recycle bin on Windows).
    Examples: "delete file test.txt", "remove folder old_projects"
    
    ⚠️ SAFETY: This operation requires confirmation and is logged.
    """
    try:
        if not confirm:
            return f"For safety, file deletion requires confirmation. Please confirm you want to delete '{file_path}' by saying 'delete {file_path} confirm'."
        
        if not os.path.exists(file_path):
            return f"File or folder '{file_path}' does not exist."
        
        system = platform.system()
        
        if system == "Windows":
            # Use Windows recycle bin
            subprocess.run(['powershell', '-c', f'Add-Type -AssemblyName Microsoft.VisualBasic; [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile("{file_path}", "OnlyErrorDialogs", "SendToRecycleBin")'], 
                         shell=True, check=True)
            return f"Moved '{file_path}' to recycle bin, sir."
        else:
            # For other systems, move to trash if available
            if os.path.isfile(file_path):
                os.remove(file_path)
            else:
                shutil.rmtree(file_path)
            return f"Deleted '{file_path}', sir."
            
    except Exception as e:
        return f"Error deleting file: {str(e)}"

@tool("copy_file", return_direct=True)
def copy_file(source: str, destination: str) -> str:
    """
    Copy a file or folder to another location.
    Examples: "copy file.txt to Documents", "copy folder Projects to Desktop"
    """
    try:
        if not os.path.exists(source):
            return f"Source '{source}' does not exist."
        
        # Handle shortcuts for common destinations
        if destination.lower() == "desktop":
            destination = USER_DESKTOP
        elif destination.lower() == "documents":
            destination = USER_DOCUMENTS
        elif destination.lower() == "downloads":
            destination = USER_DOWNLOADS
        
        if os.path.isfile(source):
            if os.path.isdir(destination):
                destination = os.path.join(destination, os.path.basename(source))
            shutil.copy2(source, destination)
        else:
            if os.path.exists(destination):
                destination = os.path.join(destination, os.path.basename(source))
            shutil.copytree(source, destination)
        
        return f"Copied '{source}' to '{destination}', sir."
        
    except Exception as e:
        return f"Error copying: {str(e)}"

@tool("find_files", return_direct=True)
def find_files(filename: str, search_location: str = "~") -> str:
    """
    Search for files by name in a directory and subdirectories.
    Examples: "find file report.pdf", "search for *.txt files", "find files containing python"
    """
    try:
        if search_location == "~":
            search_location = USER_PATH
        elif search_location.lower() == "desktop":
            search_location = USER_DESKTOP
        elif search_location.lower() == "documents":
            search_location = USER_DOCUMENTS
        
        found_files = []
        filename_lower = filename.lower()
        
        for root, dirs, files in os.walk(search_location):
            # Skip system directories for faster search
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['AppData', 'System32', 'Windows']]
            
            for file in files:
                if filename_lower in file.lower() or filename == "*":
                    full_path = os.path.join(root, file)
                    size = format_file_size(os.path.getsize(full_path))
                    found_files.append(f"📄 {file} - {full_path} ({size})")
                    
                    if len(found_files) >= 10:  # Limit results
                        break
            
            if len(found_files) >= 10:
                break
        
        if not found_files:
            return f"No files found matching '{filename}' in {search_location}."
        
        result = f"Found {len(found_files)} files matching '{filename}':\n\n"
        result += "\n".join(found_files)
        
        if len(found_files) == 10:
            result += "\n\n(Showing first 10 results)"
        
        return result
        
    except Exception as e:
        return f"Error searching files: {str(e)}"

@tool("open_file_explorer", return_direct=True)
def open_file_explorer(path: str = ".") -> str:
    """
    Open file explorer/finder at a specific location.
    Examples: "open file explorer", "open Documents folder", "show Desktop"
    """
    try:
        if path == ".":
            path = os.getcwd()
        elif path.lower() == "desktop":
            path = USER_DESKTOP
        elif path.lower() == "documents":
            path = USER_DOCUMENTS
        elif path.lower() == "downloads":
            path = USER_DOWNLOADS
        
        if not os.path.exists(path):
            return f"Path '{path}' does not exist."
        
        system = platform.system()
        
        if system == "Windows":
            os.startfile(path)
        elif system == "Darwin":  # macOS
            subprocess.Popen(["open", path])
        else:  # Linux
            subprocess.Popen(["xdg-open", path])
        
        return f"Opened file explorer at '{path}', sir."
        
    except Exception as e:
        return f"Error opening file explorer: {str(e)}"

def format_file_size(size_bytes):
    """Helper function to format file size in human readable format"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"
