import os
import argparse
from pathlib import Path

# Requires external libraries to run. Install them using:
# pip install python-docx fpdf

try:
    from docx import Document
    from docx.shared import Pt
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False


def get_matched_files(folder_path, extensions, exclude_dirs=None):
    if exclude_dirs is None:
        exclude_dirs = ['node_modules', '.git', '__pycache__', 'venv']
        
    matched_files = []
    # Recursively traverse the directory
    for root, dirs, files in os.walk(folder_path):
        # Modify dirs in-place to skip excluded directories entirely
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        
        for file in files:
            # Check if the file matches any of the configured extensions
            if any(file.endswith(ext) for ext in extensions):
                matched_files.append(os.path.join(root, file))
    return matched_files


def create_word_doc(files, output_file):
    if not DOCX_AVAILABLE:
        print("Error: python-docx is not installed. Please run 'pip install python-docx'")
        return

    print("Generating Word Document...")
    doc = Document()

    for file_path in files:
        doc.add_heading(file_path, level=1)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            p = doc.add_paragraph(content)
            
            # Apply monospace font for code blocks
            for run in p.runs:
                run.font.name = 'Courier New'
                run.font.size = Pt(9)
        except Exception as e:
            doc.add_paragraph(f"Error reading file: {e}")
            
    doc.save(output_file)
    print(f"Successfully saved Word document to {output_file}")


def create_pdf_doc(files, output_file):
    if not FPDF_AVAILABLE:
        print("Error: fpdf is not installed. Please run 'pip install fpdf'")
        return
        
    print("Generating PDF Document...")
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # Title
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, txt="Source Code Extraction", ln=True, align='C')
    pdf.ln(10)
    
    for file_path in files:
        # File header
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(0, 10, txt=file_path, ln=True)
        
        # Code block
        pdf.set_font("Courier", size=8)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            # FPDF standard fonts only support latin-1. Replace unsupported characters.
            content = content.encode('latin-1', 'replace').decode('latin-1')
            
            # Multi_cell handles automatic text wrapping
            pdf.multi_cell(0, 4, txt=content)
        except Exception as e:
            pdf.multi_cell(0, 4, txt=f"Error reading file: {e}")
        pdf.ln(8)
        
    pdf.output(output_file)
    print(f"Successfully saved PDF to {output_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract code files recursively into a Word Doc or PDF.")
    
    # Configurations that can be overridden by command-line arguments
    parser.add_argument("--folder", type=str, default=".", help="Path to the directory containing code files.")
    parser.add_argument("--ext", type=str, nargs="+", default=[".ts", ".go"], help="File extensions to include (e.g., .ts .go).")
    parser.add_argument("--format", type=str, choices=["docx", "pdf"], default="pdf", help="Output format: 'docx' or 'pdf'.")
    parser.add_argument("--output", type=str, default="extracted_code", help="Name of the output file (without extension).")
    parser.add_argument("--exclude", type=str, nargs="+", default=['node_modules', '.git', '__pycache__', 'venv', '.next'], help="Folders to skip during extraction.")

    args = parser.parse_args()

    target_folder = args.folder
    extensions = args.ext
    exclude_dirs = args.exclude
    output_format = args.format
    output_filename = f"{args.output}.{output_format}"

    if not os.path.isdir(target_folder):
        print(f"Error: The directory '{target_folder}' does not exist.")
    else:
        print(f"Searching in '{target_folder}' for files ending with: {', '.join(extensions)}")
        print(f"Skipping directories: {', '.join(exclude_dirs)}")
        files_to_extract = get_matched_files(target_folder, extensions, exclude_dirs)
        
        if not files_to_extract:
            print("No matching files found.")
        else:
            print(f"Found {len(files_to_extract)} matching files.")
            
            if output_format == "docx":
                create_word_doc(files_to_extract, output_filename)
            elif output_format == "pdf":
                create_pdf_doc(files_to_extract, output_filename)



# python3 extract_code.py --folder ./src --ext .js .jsx .css --format pdf --output frontend_code

# typescript
# python3 extract_code.py --folder /Users/aakashjadhav/Documents/GitHub/Node JS Full Course 2026 Sangam Mukherjee/2_node_http --ext .ts .tsx --format pdf --output frontend_code

# sql
#python3 extract_code.py --folder '/Users/aakashjadhav/Documents/GitHub/postgres_full_course_2026' --ext .sql --format docx --output code_sql
