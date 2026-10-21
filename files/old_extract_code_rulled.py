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
        exclude_exts = [
            '.yaml', '.txt', '.lock', '.log', 
            '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', 
            '.pdf', '.zip', '.tar', '.gz', '.env'
        ]
        
    matched_files = []
    for root, dirs, files in os.walk(folder_path):
        dirs.sort()
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        files.sort()
        
        for file in files:
            if file == '.DS_Store' or file == 'package-lock.json':
                continue
                
            if include_exts:
                if any(file.endswith(ext) for ext in include_exts):
                    matched_files.append(os.path.join(root, file))
            else:
                if not any(file.lower().endswith(ext) for ext in exclude_exts):
                    matched_files.append(os.path.join(root, file))
                
    return sorted(matched_files)


def clean_code_text(text):
    return text.strip()


def shorten_path(file_path):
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
        def footer(self):
            self.set_y(-12.7)
            self.set_font('Arial', 'I', 7)
            pg_text = f'pg {self.page_no()}'
            self.cell(0, 10, pg_text, 0, 0, 'C')

    pdf = PDFWithPageNums()
    pdf.set_auto_page_break(auto=False) 
    
    # Layout constants
    margin = 12.7
    col_width = (210 - 2 * margin) / 2
    max_y = 297 - margin
    
    # State tracking
    global current_col
    current_col = 0
    
    def set_col(c_idx):
        global current_col
        current_col = c_idx
        left_m = margin + current_col * col_width
        pdf.set_left_margin(left_m)
        pdf.set_right_margin(210 - left_m - col_width)
        pdf.set_y(margin)
        pdf.set_x(left_m)

    def add_notes_page():
        """Generates the alternate page with 2 empty bordered columns"""
        pdf.add_page()
        pdf.set_left_margin(margin)
        pdf.set_right_margin(margin)
        
        # Draw 2 columns of empty Excel-like cells
        for c in range(2):
            y = margin
            x = margin + c * col_width
            while y + 5 <= max_y:
                pdf.set_xy(x, y)
                pdf.cell(col_width, 5, border=1)
                y += 5

    def check_y(needed_height):
        """Checks if there's enough space in the column; advances col/page if not."""
        global current_col
        if pdf.get_y() + needed_height > max_y:
            if current_col == 0:
                # Move to Right Column
                set_col(1)
            else:
                # Column 1 is full. Add a Notes page, then new Code page
                add_notes_page()
                pdf.add_page() 
                set_col(0)
    
    # Start immediately with Code on Page 1
    pdf.add_page()
    set_col(0)
    
    # Set VERY light grey color for all borders (RGB: 235, 235, 235)
    pdf.set_draw_color(235, 235, 235)
    
    for file_path in files:
        display_name = shorten_path(file_path)
        
        check_y(8) 
        pdf.set_font("Arial", 'B', 7)
        # Very light grey fill for the file headers to match the soft borders
        pdf.set_fill_color(248, 248, 248) 
        pdf.multi_cell(col_width, 5, txt=f"FILE: {display_name}", border=1, fill=True)
        
        pdf.set_font("Courier", size=5)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                raw_content = f.read()
                
            content = clean_code_text(raw_content)
            content = content.encode('latin-1', 'replace').decode('latin-1')
            lines = content.split('\n')
            
            for line in lines:
                line = line.replace('\t', '    ') 
                check_y(5) 
                
                pdf.multi_cell(col_width, 2.5, txt=line if line else " ", border=1)
                    
        except Exception as e:
            check_y(5)
            pdf.multi_cell(col_width, 2.5, txt=f"Error reading file: {e}", border=1)
            
    # Always end on a completed note page to keep the pairing perfect
    add_notes_page()
        
    pdf.output(output_file)
    print(f"Successfully saved PDF to: {output_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract code files recursively into a PDF.")
    
    parser.add_argument("--folder", type=str, default=None, help="Path to the directory containing code files (optional).")
    parser.add_argument("--ext", type=str, nargs="+", default=None, help="Specific file extensions to include.")
    parser.add_argument("--output", type=str, default="extracted_code", help="Name of the output file (without extension).")
    parser.add_argument("--exclude", type=str, nargs="+", default=['node_modules', '.git', '__pycache__', 'venv', '.next', 'dist', 'build'], help="Folders to skip.")

    args = parser.parse_args()

    target_folder = args.folder
    if not target_folder:
        target_folder = input("Enter the folder path of the code: ").strip()
        target_folder = target_folder.strip('"').strip("'")

    extensions = args.ext
    exclude_dirs = args.exclude
    
    output_filename = args.output if args.output.endswith('.pdf') else f"{args.output}.pdf"
    output_filepath = os.path.join(target_folder, output_filename)

    if not os.path.isdir(target_folder):
        print(f"Error: The directory '{target_folder}' does not exist.")
    else:
        if extensions:
            print(f"Searching in '{target_folder}' for files ending with: {', '.join(extensions)}")
        else:
            print(f"Searching in '{target_folder}' for all code files...")
            
        files_to_extract = get_matched_files(target_folder, include_exts=extensions, exclude_dirs=exclude_dirs)
        
        if not files_to_extract:
            print("No matching files found.")
        else:
            print(f"Found {len(files_to_extract)} matching files.")
            create_pdf_doc(files_to_extract, output_filepath)
