import os
import argparse
from pathlib import Path

# Requires external libraries to run. Install them using:
# pip install python-docx fpdf

try:
    from docx import Document
    from docx.shared import Pt, Inches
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
    for root, dirs, files in os.walk(folder_path):
        dirs.sort()
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        files.sort()
        for file in files:
            if any(file.endswith(ext) for ext in extensions):
                matched_files.append(os.path.join(root, file))
                
    return sorted(matched_files)


def clean_code_text(text):
    """Strips empty lines only at the beginning and end of the file, preserving internal spacing."""
    return text.strip()


def shorten_path(file_path):
    """Trims the absolute path to only show folders after 'GitHub/'."""
    normalized_path = file_path.replace('\\', '/')
    if 'GitHub/' in normalized_path:
        return normalized_path.split('GitHub/')[-1]
    return normalized_path


def create_word_doc(files, output_file):
    if not DOCX_AVAILABLE:
        print("Error: python-docx is not installed. Please run 'pip install python-docx'")
        return

    # Import specific XML elements needed for Word page numbers
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT

    def insert_page_number(run):
        """Helper to insert dynamic page number XML into a Word run."""
        fldChar1 = OxmlElement('w:fldChar')
        fldChar1.set(qn('w:fldCharType'), 'begin')
        instrText = OxmlElement('w:instrText')
        instrText.set(qn('xml:space'), 'preserve')
        instrText.text = "PAGE"
        fldChar2 = OxmlElement('w:fldChar')
        fldChar2.set(qn('w:fldCharType'), 'separate')
        fldChar3 = OxmlElement('w:fldChar')
        fldChar3.set(qn('w:fldCharType'), 'end')
        
        run._r.append(fldChar1)
        run._r.append(instrText)
        run._r.append(fldChar2)
        run._r.append(fldChar3)

    print("Generating Word Document...")
    doc = Document()
    
    # Enable Mirror Margins so Outside/Inside margins alternate (Even pages code on right)
    doc.settings.element.append(OxmlElement('w:mirrorMargins'))

    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.5)     # Inside margin
        section.right_margin = Inches(3.35)   # Outside margin (Left side on Even pages, Right side on Odd pages)
        
        def add_corners(para):
            para.paragraph_format.tab_stops.add_tab_stop(Inches(3.75), WD_TAB_ALIGNMENT.CENTER)
            para.paragraph_format.tab_stops.add_tab_stop(Inches(7.5), WD_TAB_ALIGNMENT.RIGHT)
            
            run1 = para.add_run("pg ")
            run1.font.size = Pt(8)
            insert_page_number(run1)
            para.add_run("\t")
            
            run2 = para.add_run("pg ")
            run2.font.size = Pt(8)
            insert_page_number(run2)
            para.add_run("\t")
            
            run3 = para.add_run("pg ")
            run3.font.size = Pt(8)
            insert_page_number(run3)

        # Add Page Numbers to Header
        header = section.header
        header_para = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
        add_corners(header_para)

        # Add Page Numbers to Footer
        footer = section.footer
        footer_para = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        add_corners(footer_para)

    for file_path in files:
        display_name = shorten_path(file_path)
        h = doc.add_heading(display_name, level=1)
        
        h.paragraph_format.space_before = Pt(0)
        h.paragraph_format.space_after = Pt(0)
        
        for run in h.runs:
            run.font.size = Pt(7) 
            
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                raw_content = f.read()
                
            content = clean_code_text(raw_content)
            p = doc.add_paragraph(content)
            
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            
            for run in p.runs:
                run.font.name = 'Courier New'
                run.font.size = Pt(5)
        except Exception as e:
            doc.add_paragraph(f"Error reading file: {e}")
            
    doc.save(output_file)
    print(f"Successfully saved Word document to {output_file}")


def create_pdf_doc(files, output_file):
    if not FPDF_AVAILABLE:
        print("Error: fpdf is not installed. Please run 'pip install fpdf'")
        return
        
    print("Generating PDF Document...")
    
    class PDFWithPageNums(FPDF):
        def header(self):
            # Save current font state before header modification
            font_family = self.font_family
            font_style = self.font_style
            font_size = self.font_size_pt
            
            self.set_font('Arial', 'I', 7)
            pg_text = f'pg {self.page_no()}'
            
            # Use absolute text positioning to avoid interfering with body cursor/margins
            y_pos = 12.7
            self.text(12.7, y_pos, pg_text)                                            # Top Left
            self.text(105 - (self.get_string_width(pg_text) / 2), y_pos, pg_text)      # Top Center
            self.text(210 - 12.7 - self.get_string_width(pg_text), y_pos, pg_text)     # Top Right
            
            # Alternate margins: Even pages code on right, Odd pages code on left
            if self.page_no() % 2 == 0:
                self.set_left_margin(85)
                self.set_right_margin(12.7)
            else:
                self.set_left_margin(12.7)
                self.set_right_margin(85)
                
            self.set_y(18) # Shift Y explicitly down below the header line
            
            # Restore previous font state
            self.set_font(font_family, font_style, font_size)

        def footer(self):
            # Save current font state before footer modification
            font_family = self.font_family
            font_style = self.font_style
            font_size = self.font_size_pt
            
            self.set_font('Arial', 'I', 7)
            pg_text = f'pg {self.page_no()}'
            
            # Use absolute text positioning
            y_pos = 297 - 12.7 
            self.text(12.7, y_pos, pg_text)                                            # Bottom Left
            self.text(105 - (self.get_string_width(pg_text) / 2), y_pos, pg_text)      # Bottom Center
            self.text(210 - 12.7 - self.get_string_width(pg_text), y_pos, pg_text)     # Bottom Right
            
            # Restore previous font state
            self.set_font(font_family, font_style, font_size)


    pdf = PDFWithPageNums()
    
    pdf.set_auto_page_break(auto=True, margin=12.7)
    pdf.add_page()
    
    for file_path in files:
        display_name = shorten_path(file_path)
        pdf.set_font("Arial", 'B', 7)
        pdf.cell(0, 4, txt=display_name, ln=True)
        
        pdf.set_font("Courier", size=5)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                raw_content = f.read()
                
            content = clean_code_text(raw_content)
            content = content.encode('latin-1', 'replace').decode('latin-1')
            
            # Process line-by-line so FPDF naturally picks up the new margin layout if a page breaks mid-file
            for line in content.split('\n'):
                if line == '':
                    pdf.ln(2.2)
                else:
                    pdf.multi_cell(0, 2.2, txt=line)
                    
        except Exception as e:
            pdf.multi_cell(0, 2.2, txt=f"Error reading file: {e}")
            
        pdf.ln(1)
        
    pdf.output(output_file)
    print(f"Successfully saved PDF to {output_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract code files recursively into a Word Doc or PDF.")
    
    parser.add_argument("--folder", type=str, default=".", help="Path to the directory containing code files.")
    parser.add_argument("--ext", type=str, nargs="+", default=[".ts", ".go"], help="File extensions to include.")
    parser.add_argument("--format", type=str, choices=["docx", "pdf"], default="pdf", help="Output format: 'docx' or 'pdf'.")
    parser.add_argument("--output", type=str, default="extracted_code", help="Name of the output file.")
    parser.add_argument("--exclude", type=str, nargs="+", default=['node_modules', '.git', '__pycache__', 'venv', '.next'], help="Folders to skip.")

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
        files_to_extract = get_matched_files(target_folder, extensions, exclude_dirs)
        
        if not files_to_extract:
            print("No matching files found.")
        else:
            print(f"Found {len(files_to_extract)} matching files.")
            if output_format == "docx":
                create_word_doc(files_to_extract, output_filename)
            elif output_format == "pdf":
                create_pdf_doc(files_to_extract, output_filename)


# ==============================================================================
# EXAMPLE USAGE COMMANDS (Easy Copy & Paste)
# ==============================================================================

# --- Your Specific Projects ---
# Node JS Full Course
# python3 extract_code.py --folder "/Users/aakashjadhav/Documents/GitHub/nodejs-core-2026" --ext .ts .tsx --format pdf --output frontend_code
#
# Postgres SQL
# python3 extract_code.py --folder "/Users/aakashjadhav/Documents/GitHub/postgres_full_course_2026" --ext .sql --format docx --output code_sql

# --- General Frameworks & Languages ---
# JavaScript / React / Frontend
# python3 extract_code.py --folder ./src --ext .js .jsx .css --format pdf --output react_frontend
#
# TypeScript / Next.js
# python3 extract_code.py --folder ./src --ext .ts .tsx .css --format pdf --output nextjs_code
#
# Python / Django / Flask / Data Science
# python3 extract_code.py --folder ./ --ext .py --format pdf --output python_backend
#
# Go / Golang
# python3 extract_code.py --folder ./ --ext .go --format pdf --output golang_backend
#
# Java / Spring Boot
# python3 extract_code.py --folder ./src/main/java --ext .java --format docx --output java_code
#
# C / C++
# python3 extract_code.py --folder ./src --ext .c .cpp .h .hpp --format docx --output cpp_code
#
# Rust
# python3 extract_code.py --folder ./src --ext .rs --format pdf --output rust_code


# python3 extract_code.py --folder "/Users/aakashjadhav/Documents/GitHub/nodejs-core-2026" --ext .js .tsx --format pdf --output frontend_code
