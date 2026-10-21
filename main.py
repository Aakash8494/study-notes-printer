import os
import argparse
from dotenv import load_dotenv

# Try importing external libraries, warn if missing
try:
    from fpdf import FPDF
except ImportError:
    print("Error: Missing fpdf. Run: pip install fpdf")
    exit(1)

# ==========================================
# 1. FILE SCANNER LOGIC
# ==========================================
def scan_directory(folder, include_exts, exclude_dirs, exclude_exts):
    """Walks the folder and returns matched file paths and their extensions."""
    matched_files = []
    found_exts = set()

    for root, dirs, files in os.walk(folder):
        # Remove excluded directories (modifies the list in-place)
        dirs[:] = [d for d in dirs if d not in exclude_dirs]

        for file in files:
            if file in ['.DS_Store', 'package-lock.json']: 
                continue
                
            # Check if file matches our criteria
            if include_exts:
                is_matched = any(file.endswith(e) for e in include_exts)
            else:
                is_matched = not any(file.lower().endswith(e) for e in exclude_exts)

            # If matched, save the path and record the extension
            if is_matched:
                matched_files.append(os.path.join(root, file))
                ext = os.path.splitext(file)[1].lower()
                if ext: 
                    found_exts.add(ext)

    return sorted(matched_files), sorted(list(found_exts))

# ==========================================
# 2. PDF GENERATION LOGIC
# ==========================================
class PDF(FPDF):
    """Custom PDF class to automatically add page numbers."""
    def footer(self):
        self.set_y(-12.7)
        self.set_font('Arial', 'I', 7)
        self.cell(0, 10, f'pg {self.page_no()}', 0, 0, 'C')

def generate_pdf(files, output_file):
    """Draws the files onto a 2-column PDF document."""
    print("\nGenerating PDF Document... (This might take a moment)")
    pdf = PDF()
    pdf.set_auto_page_break(auto=False)
    
    # Layout configuration
    margin, col_width, max_y = 12.7, 92.3, 284.3  # A4 math (210x297mm)
    state = {'col': 0}

    def set_col(c):
        """Moves cursor to column 0 (Left) or 1 (Right)."""
        state['col'] = c
        left_m = margin + (c * col_width)
        pdf.set_left_margin(left_m)
        pdf.set_right_margin(210 - left_m - col_width)
        pdf.set_y(margin)
        pdf.set_x(left_m)

    def check_space(h):
        """Switches column or adds a page if out of vertical space."""
        if pdf.get_y() + h > max_y:
            set_col(1) if state['col'] == 0 else (pdf.add_page(), set_col(0))

    # Initialize first page
    pdf.add_page()
    set_col(0)
    pdf.set_draw_color(235, 235, 235)

    for path in files:
        # Simplify path for header (remove everything before 'GitHub/')
        short_path = path.split('GitHub/')[-1] if 'GitHub/' in path.replace('\\', '/') else path
        
        # Draw header
        check_space(8)
        pdf.set_font("Arial", 'B', 7)
        pdf.set_fill_color(248, 248, 248)
        pdf.multi_cell(col_width, 5, txt=f"FILE: {short_path}", border=1, fill=True)
        
        # Draw code contents
        pdf.set_font("Courier", size=4.5)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                lines = f.read().strip().encode('latin-1', 'replace').decode('latin-1').split('\n')
                
            for i, line in enumerate(lines):
                # Speed optimization: truncate files over 1500 lines
                if i > 1500:
                    check_space(5)
                    pdf.multi_cell(col_width, 2.5, txt="... [TRUNCATED] ...")
                    break
                
                check_space(5)
                # Removed 'border=1' here for massive speed improvement
                pdf.multi_cell(col_width, 2.5, txt=line.replace('\t', '    ') if line else " ")
        except Exception as e:
            check_space(5)
            pdf.multi_cell(col_width, 2.5, txt=f"Error: {e}")
            
    pdf.output(output_file)
    print(f"Successfully saved PDF to: {output_file}")

# ==========================================
# 3. MAIN SCRIPT EXECUTION
# ==========================================
if __name__ == "__main__":
    load_dotenv() # Load variables from .env file

    # 1. Parse Command Line Arguments
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", type=str, help="Path to code folder")
    parser.add_argument("--ext", type=str, nargs="+", help="Specific extensions to include")
    parser.add_argument("--output", type=str, default="extracted_code", help="Output filename")
    parser.add_argument("--exclude", type=str, nargs="+", default=['node_modules', '.git', '__pycache__', 'venv', '.next', 'dist', 'build'])
    
    # Default extensions to exclude if no --ext is provided
    default_exclude_exts = ['.yaml', '.txt', '.lock', '.log', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.pdf', '.zip', '.tar', '.gz', '.env']
    args = parser.parse_args()

    # 2. Determine Folder Path (CLI -> .env -> Prompt)
    target_folder = args.folder or os.getenv("DEFAULT_FOLDER_PATH")
    if target_folder:
        print(f"Using folder path: {target_folder}")
    else:
        target_folder = input("Enter folder path (or press Enter for current folder): ").strip() or "."

    if not os.path.isdir(target_folder):
        print(f"Error: Directory '{target_folder}' not found.")
        exit(1)

    # 3. Scan for files
    print(f"Searching for files... (Filtering by: {args.ext if args.ext else 'All Code'})")
    files, exts = scan_directory(target_folder, args.ext, args.exclude, default_exclude_exts)

    if not files:
        print("No matching files found.")
        exit(0)

    # 4. Confirm with user
    print(f"\n{'='*40}\nSCAN SUMMARY\n{'='*40}")
    print(f"Included Extensions: {', '.join(exts)}")
    print(f"Total Files Found: {len(files)}\n{'='*40}")
    
    if input("Proceed with PDF generation? (y/n): ").strip().lower() in ['y', 'yes']:
        out_name = args.output if args.output.endswith('.pdf') else f"{args.output}.pdf"
        generate_pdf(files, os.path.join(target_folder, out_name))
    else:
        print("Cancelled.")
