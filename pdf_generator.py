# pdf_generator.py
from utils import clean_code_text, shorten_path

# Try to import FPDF, flag if it's missing
try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False


class PDFWithPageNums(FPDF):
    """Custom PDF class to handle page numbers at the bottom."""
    def footer(self):
        self.set_y(-12.7)
        self.set_font('Arial', 'I', 7)
        self.cell(0, 10, f'pg {self.page_no()}', 0, 0, 'C')


def generate_pdf(files, output_file):
    """
    Takes the list of text/code files and draws them onto a 2-column PDF.
    """
    if not FPDF_AVAILABLE:
        print("Error: fpdf is not installed. Please run 'pip install fpdf'")
        return
        
    print("\nGenerating PDF Document... (This might take a moment)")

    pdf = PDFWithPageNums()
    pdf.set_auto_page_break(auto=False) 
    
    # Define how big our margins and columns are
    margin = 12.7
    col_width = (210 - 2 * margin) / 2  
    max_y = 297 - margin  
    
    state = {'current_col': 0}
    
    def set_col(column_index):
        """Moves the PDF 'cursor' to Left (0) or Right (1) column."""
        state['current_col'] = column_index
        left_m = margin + state['current_col'] * col_width
        pdf.set_left_margin(left_m)
        pdf.set_right_margin(210 - left_m - col_width)
        pdf.set_y(margin) 
        pdf.set_x(left_m)

    def check_space_for_next_line(needed_height):
        """Moves to the next column or next page if out of room."""
        if pdf.get_y() + needed_height > max_y:
            if state['current_col'] == 0:
                set_col(1) 
            else:
                pdf.add_page() 
                set_col(0) 
    
    # Setup the first page
    pdf.add_page()
    set_col(0)
    pdf.set_draw_color(235, 235, 235)
    
    for file_path in files:
        display_name = shorten_path(file_path)
        
        # File Header
        check_space_for_next_line(8) 
        pdf.set_font("Arial", 'B', 7)
        pdf.set_fill_color(248, 248, 248) 
        pdf.multi_cell(col_width, 5, txt=f"FILE: {display_name}", border=1, fill=True)
        
        # Code Font
        pdf.set_font("Courier", size=4.5)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                raw_content = f.read()
                
            content = clean_code_text(raw_content)
            content = content.encode('latin-1', 'replace').decode('latin-1')
            lines = content.split('\n')
            
            for line in lines:
                line = line.replace('\t', '    ') 
                check_space_for_next_line(5) 
                pdf.multi_cell(col_width, 2.5, txt=line if line else " ", border=1)
                    
        except Exception as e:
            check_space_for_next_line(5)
            pdf.multi_cell(col_width, 2.5, txt=f"Error reading file: {e}", border=1)
            
    pdf.output(output_file)
    print(f"Successfully saved PDF to: {output_file}")
