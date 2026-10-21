# utils.py

def clean_code_text(text):
    """Removes extra spaces or newlines from the start and end of the text."""
    return text.strip()

def shorten_path(file_path):
    """
    Makes the file path shorter for the PDF header.
    If it finds 'GitHub/' in the path, it cuts off everything before it.
    """
    normalized_path = file_path.replace('\\', '/')
    if 'GitHub/' in normalized_path:
        return normalized_path.split('GitHub/')[-1]
    return normalized_path

def confirm_with_user(matched_files, found_extensions):
    """
    Displays the summary of what was found and asks the user to confirm.
    Returns True if user says yes, False if no.
    """
    print("\n" + "="*40)
    print("SCAN SUMMARY")
    print("="*40)
    
    # Updated text to clarify these are the FILTERED extensions
    print(f"File extensions that passed the filter and will be included:\n{', '.join(found_extensions)}\n")
    
    # Show how many files actually matched our filter
    print(f"Total matching code files to be added to PDF: {len(matched_files)}")
    print("="*40)
    
    # If no files matched, we can't proceed anyway
    if len(matched_files) == 0:
        return False
        
    # Ask the user if they want to continue
    while True:
        choice = input("Do you want to proceed with creating the PDF? (y/n): ").strip().lower()
        if choice in ['y', 'yes']:
            return True
        elif choice in ['n', 'no']:
            return False
        else:
            print("Please enter 'y' for yes or 'n' for no.")
