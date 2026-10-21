# scanner.py
import os

def scan_directory(folder_path, include_exts=None, exclude_dirs=None, exclude_exts=None):
    """
    Walks through the folders to find files. 
    Returns two things:
    1. A list of file paths that passed the filters.
    2. A list of all unique file extensions that are ACTUALLY being included.
    """
    
    # Default folders to skip (like virtual environments or build folders)
    if exclude_dirs is None:
        exclude_dirs = ['node_modules', '.git', '__pycache__', 'venv', '.next', 'dist', 'build']
        
    # Default file extensions to skip
    if exclude_exts is None:
        exclude_exts = [
            '.yaml', '.txt', '.lock', '.log', 
            '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', 
            '.pdf', '.zip', '.tar', '.gz', '.env', 'csv', '.mp4', '.mp3', '.exe', '.dll', '.bin',
            '.woff', '.woff2', '.eot', '.ttf', '.otf',
            '.map', '.sum'
        ]
        
    matched_files = []
    extensions_to_proceed_with = set() # This will only hold extensions we keep
    
    for root, dirs, files in os.walk(folder_path):
        
        # Sort folders and remove excluded ones
        dirs.sort()
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        
        # Sort files
        files.sort()
        
        for file in files:
            # Skip hidden system files
            if file == '.DS_Store' or file == 'package-lock.json':
                continue
            
            full_path = os.path.join(root, file)
            is_matched = False
                
            # Check if it passes our filters
            if include_exts:
                if any(file.endswith(e) for e in include_exts):
                    is_matched = True
            else:
                if not any(file.lower().endswith(e) for e in exclude_exts):
                    is_matched = True
            
            # ONLY if the file passed the filter, we save it and record its extension
            if is_matched:
                matched_files.append(full_path)
                
                # Grab the extension to show the user later
                _, ext = os.path.splitext(file)
                ext = ext.lower()
                if ext:  
                    extensions_to_proceed_with.add(ext)
                
    return sorted(matched_files), sorted(list(extensions_to_proceed_with))
