import os
from pypdf import PdfReader, PdfWriter, PageObject, Transformation

def create_tightly_stacked_notes(input_pdf_path, output_pdf_path):
    print(f"Reading original PDF: {input_pdf_path}")
    reader = PdfReader(input_pdf_path)
    writer = PdfWriter()
    
    # Standard A4 size in points
    a4_width = 595.27
    a4_height = 841.89
    
    # Set the text column to exactly 40% of the A4 page width
    target_width = a4_width * 0.40
    
    current_blank_page = None
    current_y_position = a4_height
    
    for i, page in enumerate(reader.pages):
        if current_blank_page is None:
            current_blank_page = PageObject.create_blank_page(width=a4_width, height=a4_height)
            current_y_position = a4_height
        
        orig_width = float(page.mediabox.width)
        orig_height = float(page.mediabox.height)
        
        # 1. CROP THE ORIGINAL PAGE
        # Remove 15% from the top and 15% from the bottom to cut out native margins, 
        # headers, and footers so paragraphs stack flush against each other.
        top_crop_percent = 0.15
        bottom_crop_percent = 0.15
        
        new_top = orig_height * (1 - top_crop_percent)
        new_bottom = orig_height * bottom_crop_percent
        
        # Apply the crop
        page.cropbox.upper_left = (0, new_top)
        page.cropbox.lower_right = (orig_width, new_bottom)
        
        cropped_height = new_top - new_bottom
        
        # 2. SCALE TO 40% WIDTH
        scale = target_width / orig_width
        scaled_height = cropped_height * scale
        
        # 3. CHECK FIT
        # If this page will run off the bottom, save the current sheet and start a new A4 page
        if current_y_position - scaled_height < 0 and current_y_position != a4_height:
            writer.add_page(current_blank_page)
            current_blank_page = PageObject.create_blank_page(width=a4_width, height=a4_height)
            current_y_position = a4_height
            
        # 4. STACK TIGHTLY (0 Spacing)
        y_offset = current_y_position - scaled_height
        
        # Offset calculation must account for the cropped bottom coordinates
        translate_y = y_offset - (new_bottom * scale)
        
        transform = Transformation().scale(scale, scale).translate(0, translate_y)
        page.add_transformation(transform)
        
        current_blank_page.merge_page(page)
        
        # Move the Y position up precisely to the top of the newly placed block
        current_y_position = y_offset
        
        if i == len(reader.pages) - 1:
            writer.add_page(current_blank_page)

    print("Writing new tightly-packed PDF...")
    with open(output_pdf_path, "wb") as f:
        writer.write(f)
    print(f"Success! Saved to: {output_pdf_path}")

if __name__ == "__main__":
    input_path = "/Users/aakashjadhav/Documents/BOOKS IMP/King, Warrior, Magician, Lover/King, Warrior, Magician, Lover.pdf"
    output_path = "/Users/aakashjadhav/Documents/BOOKS IMP/King, Warrior, Magician, Lover/King_Warrior_Notes_40Percent.pdf"
    
    if os.path.exists(input_path):
        create_tightly_stacked_notes(input_path, output_path)
    else:
        print("File not found. Please check the input path.")
