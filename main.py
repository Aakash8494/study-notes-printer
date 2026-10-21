# main.py
import os
import argparse

# Import our custom logic from the other files in the same folder
from scanner import scan_directory
from utils import confirm_with_user
from pdf_generator import generate_pdf

def main():
    """This is the entry point of the script where everything gets triggered."""
    
    # Setup Argument Parser
    parser = argparse.ArgumentParser(description="Extract code files recursively into a PDF.")
    parser.add_argument("--folder", type=str, default=None, help="Path to the directory containing code files.")
    parser.add_argument("--ext", type=str, nargs="+", default=None, help="Specific file extensions to include.")
    parser.add_argument("--output", type=str, default="extracted_code", help="Name of the output file.")
    parser.add_argument("--exclude", type=str, nargs="+", default=['node_modules', '.git', '__pycache__', 'venv', '.next', 'dist', 'build'], help="Folders to skip.")
    args = parser.parse_args()

    # 1. GET FOLDER PATH
    target_folder = args.folder
    if not target_folder:
        target_folder = input("Enter the folder path of the code: ").strip()
        target_folder = target_folder.strip('"').strip("'")

    if not os.path.isdir(target_folder):
        print(f"Error: The directory '{target_folder}' does not exist.")
        return 

    # 2. SETUP OUTPUT FILE
    output_filename = args.output if args.output.endswith('.pdf') else f"{args.output}.pdf"
    output_filepath = os.path.join(target_folder, output_filename)

    # 3. PRINT SEARCH INTENT
    if args.ext:
        print(f"\nSearching in '{target_folder}' for files ending with: {', '.join(args.ext)}...")
    else:
        print(f"\nSearching in '{target_folder}' for all code files...")
        
    # 4. SCAN THE DIRECTORY (Using our scanner module)
    files_to_extract, all_extensions = scan_directory(
        target_folder, 
        include_exts=args.ext, 
        exclude_dirs=args.exclude
    )
    
    if not files_to_extract:
        print("No matching files found. Exiting.")
        return

    # 5. CONFIRMATION (Using our utils module)
    should_proceed = confirm_with_user(files_to_extract, all_extensions)
    
    # 6. GENERATE PDF (Using our pdf_generator module)
    if should_proceed:
        generate_pdf(files_to_extract, output_filepath)
    else:
        print("PDF generation cancelled by user.")

if __name__ == "__main__":
    main()
