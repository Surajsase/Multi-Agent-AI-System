import os
import markdown
from xhtml2pdf import pisa
from uuid import uuid4

def export_markdown_to_pdf(md_content: str, output_filename: str = None) -> str:
    """
    Converts markdown content to a PDF file.
    Returns the absolute path to the generated PDF.
    """
    if not output_filename:
        output_filename = f"document_{uuid4().hex[:8]}.pdf"
        
    outputs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs"))
    os.makedirs(outputs_dir, exist_ok=True)
    
    pdf_path = os.path.join(outputs_dir, output_filename)
    
    # Convert MD to HTML
    html_content = markdown.markdown(md_content, extensions=['tables', 'fenced_code'])
    
    # Wrap in basic HTML structure for better PDF styling
    full_html = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Helvetica, Arial, sans-serif; font-size: 12pt; line-height: 1.6; color: #333; }}
            h1 {{ color: #2c3e50; border-bottom: 2px solid #eee; padding-bottom: 10px; }}
            h2 {{ color: #34495e; margin-top: 20px; }}
            li {{ margin-bottom: 5px; }}
            code {{ background-color: #f4f4f4; padding: 2px 4px; border-radius: 3px; font-family: monospace; }}
            pre {{ background-color: #f4f4f4; padding: 10px; border-radius: 5px; font-family: monospace; }}
        </style>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """
    
    # Generate PDF
    with open(pdf_path, "wb") as result_file:
        pisa_status = pisa.CreatePDF(full_html, dest=result_file)
        
    if pisa_status.err:
        raise Exception(f"Failed to generate PDF: {pisa_status.err}")
        
    return pdf_path
