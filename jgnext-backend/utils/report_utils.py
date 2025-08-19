from fpdf import FPDF
import tempfile
import base64

def generate_marketing_report(data):
    """
    Gera um relatório PDF simples e retorna o conteúdo em base64.
    """
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'Relatório de Marketing', ln=True, align='C')
    pdf.set_font('Arial', '', 12)
    for key, value in data.items():
        pdf.cell(0, 10, f'{key}: {value}', ln=True)
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
        pdf.output(tmp.name)
        tmp.seek(0)
        pdf_bytes = tmp.read()
    return base64.b64encode(pdf_bytes).decode('utf-8')
