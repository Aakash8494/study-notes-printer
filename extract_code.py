import os
import argparse

# Requires external libraries to run. Install them using:
# pip install fpdf

try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False


def get_matched_files(folder_path, include_exts=None, exclude_dirs=None, exclude_exts=None):
    if exclude_dirs is None:
        exclude_dirs = ['node_modules', '.git', '__pycache__', 'venv', '.next', 'dist', 'build']
        
    if exclude_exts is None:
        # Removed .md from exclusions
        exclude_exts = [
            '.json', '.yaml', '.txt', '.lock', '.log', 
            '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', 
            '.pdf', '.zip', '.tar', '.gz', '.env'
        ]
        
    matched_files = []
    for root, dirs, files in os.walk(folder_path):
        dirs.sort()
        # Modify dirs in-place to skip excluded directories
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        files.sort()
        
        for file in files:
            # Explicitly skip DS_Store regardless of extension rules
            if file == '.DS_Store':
                continue
                
            # If user explicitly provided extensions, ONLY include those
            if include_exts:
                if any(file.endswith(ext) for ext in include_exts):
                    matched_files.append(os.path.join(root, file))
            # Otherwise, include everything EXCEPT the skipped extensions
            else:
                if not any(file.lower().endswith(ext) for ext in exclude_exts):
                    matched_files.append(os.path.join(root, file))
                
    return sorted(matched_files)


def clean_code_text(text):
    """Strips empty lines only at the beginning and end of the file."""
    return text.strip()


def shorten_path(file_path):
    """Trims the absolute path to only show folders after 'GitHub/'."""
    normalized_path = file_path.replace('\\', '/')
    if 'GitHub/' in normalized_path:
        return normalized_path.split('GitHub/')[-1]
    return normalized_path


def create_pdf_doc(files, output_file):
    if not FPDF_AVAILABLE:
        print("Error: fpdf is not installed. Please run 'pip install fpdf'")
        return
        
    print(f"Generating PDF Document... (This might take a moment)")
    
    class PDFWithPageNums(FPDF):
        def header(self):
            font_family = self.font_family
            font_style = self.font_style
            font_size = self.font_size_pt
            
            self.set_font('Arial', 'I', 7)
            pg_text = f'pg {self.page_no()}'
            
            y_pos = 12.7
            self.text(12.7, y_pos, pg_text)                                            
            self.text(105 - (self.get_string_width(pg_text) / 2), y_pos, pg_text)      
            self.text(210 - 12.7 - self.get_string_width(pg_text), y_pos, pg_text)     
            
            if self.page_no() % 2 == 0:
                self.set_left_margin(85)
                self.set_right_margin(12.7)
            else:
                self.set_left_margin(12.7)
                self.set_right_margin(85)
                
            self.set_y(18) 
            self.set_font(font_family, font_style, font_size)

        def footer(self):
            font_family = self.font_family
            font_style = self.font_style
            font_size = self.font_size_pt
            
            self.set_font('Arial', 'I', 7)
            pg_text = f'pg {self.page_no()}'
            
            y_pos = 297 - 12.7 
            self.text(12.7, y_pos, pg_text)                                            
            self.text(105 - (self.get_string_width(pg_text) / 2), y_pos, pg_text)      
            self.text(210 - 12.7 - self.get_string_width(pg_text), y_pos, pg_text)     
            
            self.set_font(font_family, font_style, font_size)

    pdf = PDFWithPageNums()
    pdf.set_auto_page_break(auto=True, margin=12.7)
    pdf.add_page()
    
    # Calculate the Y coordinate where a page break should trigger manually
    page_height = 297
    bottom_margin = 12.7
    trigger_y = page_height - bottom_margin
    
    for file_path in files:
        display_name = shorten_path(file_path)
        
        # Check if title needs a new page before writing
        if pdf.get_y() + 4 > trigger_y:
            pdf.add_page()
            
        pdf.set_font("Arial", 'B', 7)
        pdf.cell(0, 4, txt=display_name, ln=True)
        
        pdf.set_font("Courier", size=5)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                raw_content = f.read()
                
            content = clean_code_text(raw_content)
            content = content.encode('latin-1', 'replace').decode('latin-1')
            
            for line in content.split('\n'):
                # Manual page break check to prevent margin bleed on auto-breaks
                if pdf.get_y() + 2.2 > trigger_y:
                    pdf.add_page()
                
                if line == '':
                    pdf.ln(2.2)
                else:
                    pdf.multi_cell(0, 2.2, txt=line)
                    
        except Exception as e:
            if pdf.get_y() + 2.2 > trigger_y:
                pdf.add_page()
            pdf.multi_cell(0, 2.2, txt=f"Error reading file: {e}")
            
        pdf.ln(1)
        
    pdf.output(output_file)
    print(f"Successfully saved PDF to: {output_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract code files recursively into a PDF.")
    
    parser.add_argument("--folder", type=str, default=None, help="Path to the directory containing code files (optional).")
    parser.add_argument("--ext", type=str, nargs="+", default=None, help="Specific file extensions to include (optional, overrides default exclusions).")
    parser.add_argument("--output", type=str, default="extracted_code", help="Name of the output file (without extension).")
    parser.add_argument("--exclude", type=str, nargs="+", default=['node_modules', '.git', '__pycache__', 'venv', '.next', 'dist', 'build'], help="Folders to skip.")

    args = parser.parse_args()

    # 1. Interactively ask for the folder if not provided via arguments
    target_folder = args.folder
    if not target_folder:
        target_folder = input("Enter the folder path of the code: ").strip()
        # Remove surrounding quotes if the user dragged and dropped the folder into the terminal
        target_folder = target_folder.strip('"').strip("'")

    extensions = args.ext
    exclude_dirs = args.exclude
    
    # 2. Set the output path to be INSIDE the target folder
    output_filename = args.output if args.output.endswith('.pdf') else f"{args.output}.pdf"
    output_filepath = os.path.join(target_folder, output_filename)

    if not os.path.isdir(target_folder):
        print(f"Error: The directory '{target_folder}' does not exist.")
    else:
        if extensions:
            print(f"Searching in '{target_folder}' for files ending with: {', '.join(extensions)}")
        else:
            print(f"Searching in '{target_folder}' for all code files (skipping common non-code files like .json, .yml)...")
            
        files_to_extract = get_matched_files(target_folder, include_exts=extensions, exclude_dirs=exclude_dirs)
        
        if not files_to_extract:
            print("No matching files found.")
        else:
            print(f"Found {len(files_to_extract)} matching files.")
            create_pdf_doc(files_to_extract, output_filepath)
