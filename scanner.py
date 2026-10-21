# scanner.py
import os

def scan_directory(folder_path, include_exts=None, exclude_dirs=None, exclude_exts=None):
    """
    Walks through the folders to find files. 
    Returns two things:
    1. A list of file paths that matched our criteria.
    2. A list of all unique file extensions found in the entire directory.
    """
    
    # Default folders to skip (like virtual environments or build folders)
    if exclude_dirs is None:
        exclude_dirs = ['node_modules', '.git', '__pycache__', 'venv', '.next', 'dist', 'build']
        
    # Default file extensions to skip (images, logs, zips, etc.)
    if exclude_exts is None:
        exclude_exts = [
            '.yaml', '.txt', '.lock', '.log', 
            '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', 
            '.pdf', '.zip', '.tar', '.gz', '.env'
        ]
        
    matched_files = []
    all_found_extensions = set() # A 'set' automatically prevents duplicates
    
    # os.walk goes through every folder and subfolder
    for root, dirs, files in os.walk(folder_path):
        
        # Sort folders alphabetically
        dirs.sort()
        # Remove folders we want to skip
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        
        # Sort files alphabetically
        files.sort()
        
        for file in files:
            # Skip hidden system files and package-lock files
            if file == '.DS_Store' or file == 'package-lock.json':
                continue
            
            # Find the extension of the current file (e.g., '.py' from 'script.py')
            _, ext = os.path.splitext(file)
            ext = ext.lower()
            if ext:  
                all_found_extensions.add(ext)
                
            full_path = os.path.join(root, file)
                
            # If the user specifically asked for certain extensions
            if include_exts:
                if any(file.endswith(e) for e in include_exts):
                    matched_files.append(full_path)
            # Otherwise, just exclude the ones we don't want
            else:
                if not any(file.lower().endswith(e) for e in exclude_exts):
                    matched_files.append(full_path)
                
    return sorted(matched_files), sorted(list(all_found_extensions))
