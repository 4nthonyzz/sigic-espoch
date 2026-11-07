import os
import sys
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

def build_acta_apertura():
    doc = Document()

    # Margins: 1 inch on all sides
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    HEX_RED = "CC0000"
    HEX_DARK = "1A1A2E"
    HEX_GRAY_BG = "F4F6F8"
    HEX_SUCCESS_BG = "E8F5E9"
    HEX_SUCCESS_BORDER = "2E7D32"

    COLOR_RED = RGBColor(204, 0, 0)
    COLOR_DARK = RGBColor(26, 26, 46)
    COLOR_MUTED = RGBColor(108, 117, 125)
    COLOR_BODY = RGBColor(45, 55, 72)
    COLOR_SUCCESS = RGBColor(46, 125, 50)

    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Arial'
        run.font.size = Pt(13)
        run.font.bold = True
        run.font.color.rgb = COLOR_RED
        return p

    def add_p(text="", bold_prefix="", space_after=4):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_bold = p.add_run(bold_prefix)
            r_bold.font.name = 'Calibri'
            r_bold.font.size = Pt(10)
            r_bold.font.bold = True
            r_bold.font.color.rgb = COLOR_BODY
        if text:
            r_text = p.add_run(text)
            r_text.font.name = 'Calibri'
            r_text.font.size = Pt(10)
            r_text.font.color.rgb = COLOR_BODY
        return p

    def set_table_styling(tbl, col_widths, headers, data):
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        hdr_cells = tbl.rows[0].cells
        for idx, text in enumerate(headers):
            hdr_cells[idx].text = text
            hdr_cells[idx].width = Inches(col_widths[idx])
            shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{HEX_RED}"/>')
            hdr_cells[idx]._tc.get_or_add_tcPr().append(shd)
            p = hdr_cells[idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            for run in p.runs:
                run.font.name = 'Arial'
                run.font.size = Pt(8.5)
                run.font.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)

        for row_idx, row_data in enumerate(data):
            row_cells = tbl.add_row().cells
            bg_color = HEX_GRAY_BG if row_idx % 2 == 1 else "FFFFFF"
            for col_idx, cell_value in enumerate(row_data):
                row_cells[col_idx].text = str(cell_value)
                row_cells[col_idx].width = Inches(col_widths[col_idx])
                shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_color}"/>')
                row_cells[col_idx]._tc.get_or_add_tcPr().append(shd)
                p = row_cells[col_idx].paragraphs[0]
                p.paragraph_format.space_before = Pt(2.5)
                p.paragraph_format.space_after = Pt(2.5)
                p.paragraph_format.line_spacing = 1.05
                for run in p.runs:
                    run.font.name = 'Calibri'
                    run.font.size = Pt(8.5)
                    run.font.color.rgb = COLOR_BODY

    # --- ENCABEZADO INSTITUCIONAL ---
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(8)
    p_inst.paragraph_format.space_after = Pt(2)
    r_inst = p_inst.add_run("ESCUELA SUPERIOR POLITÉCNICA DE CHIMBORAZO\nFACULTAD DE INFORMÁTICA Y ELECTRÓNICA\nACADEMIA CISCO - FIE")
    r_inst.font.name = 'Arial'
    r_inst.font.size = Pt(11)
    r_inst.font.bold = True
    r_inst.font.color.rgb = COLOR_DARK

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(3)
    r_t = p_title.add_run("ACTA OFICIAL DE APERTURA DE PARALELO Y NÓMINA DE CURSO")
    r_t.font.name = 'Arial'
    r_t.font.size = Pt(16)
    r_t.font.bold = True
    r_t.font.color.rgb = COLOR_RED

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(12)
    r_sub = p_sub.add_run("CERTIFICACIÓN DE CUMPLIMIENTO DEL UMBRAL DE 15 ESTUDIANTES PARA INICIO DE CLASES")
    r_sub.font.name = 'Arial'
    r_sub.font.size = Pt(10)
    r_sub.font.italic = True
    r_sub.font.color.rgb = COLOR_MUTED

    # --- FICHA TÉCNICA DEL PARALELO ---
    add_h1("1. Ficha Técnica y Parámetros del Curso")
    tbl_curso = doc.add_table(rows=1, cols=2)
    tbl_curso.alignment = WD_TABLE_ALIGNMENT.CENTER
    curso_headers = ["Parámetro Institucional", "Detalle Registrado en SIGIC-ESPOCH"]
    curso_data = [
        ["Nombre del Curso Oficial", "CISCO CCNAv7: Introduction to Networks (ITN)"],
        ["Paralelo Habilitado", "Paralelo 'A' (Modalidad Presencial FIE)"],
        ["Coordinador / Custodio", "Ing. Marco Vinicio Ramos Valencia"],
        ["Instructor Asignado", "Ing. Docente Responsable de Cátedra CISCO"],
        ["Periodo Académico", "Periodo Lectivo 2026-1"],
        ["Vigencia de Clases", "15 de Noviembre de 2026 al 15 de Febrero de 2027"],
        ["Capacidad de Aula (Cupo Máx.)", "20 Estudiantes"],
        ["Umbral Mínimo Exigido", "15 Estudiantes (Regla de Negocio RN Autofinanciable)"],
        ["Total de Inscritos Confirmados", "16 Estudiantes (UMBRAL SUPERADO - 106% DE COBERTURA)"],
        ["Estado Administrativo", "CONFIRMADA Y AUDITADA (Fase 4 Completada)"]
    ]
    set_table_styling(tbl_curso, [2.5, 4.0], curso_headers, curso_data)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # --- NÓMINA OFICIAL DE ESTUDIANTES ---
    add_h1("2. Nómina Oficial de Estudiantes Matriculados")
    add_p("La presente nómina certifica a los estudiantes formalmente matriculados tras la verificación de sus depósitos bancarios:")

    tbl_est = doc.add_table(rows=1, cols=6)
    est_headers = ["No", "Cédula", "Nombres del Estudiante", "Correo Institucional", "Tarifa", "Estado"]
    est_data = [
        ["1", "0604889240", "Anthony Gabriel Abad Abad", "anthony.abad@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"],
        ["2", "0605123456", "Martín Ronquillo", "martin.ronquillo@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"],
        ["3", "0609988771", "Carlos David Mendoza Guano", "carlos.mendoza@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"],
        ["4", "1709988772", "Estudiante Externo Profesional", "profesional.externo@gmail.com", "General ($120)", "MATRICULADA"],
        ["5", "0601122334", "Andrea Paulina Silva Vinueza", "andrea.silva@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"],
        ["6", "0602233445", "Bryan Alexander Caguana", "bryan.caguana@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"],
        ["7", "0603344556", "Diana Marcela López Ramos", "diana.lopez@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"],
        ["8", "0604455667", "Kevin Fernando Morales Ortiz", "kevin.morales@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"],
        ["9", "0605566778", "Evelyn Nicole Castro Villamar", "evelyn.castro@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"],
        ["10", "0606677889", "Juan Carlos Peñafiel Lara", "juan.penafiel@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"],
        ["11", "0607788990", "Paola Estefanía Guaman Guaman", "paola.guaman@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"],
        ["12", "0608899001", "Diego Fabricio Salazar Torres", "diego.salazar@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"],
        ["13", "0609900112", "Valeria Soledad Moreno Chávez", "valeria.moreno@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"],
        ["14", "0600011223", "Mateo Sebastián Cruz Gavilanes", "mateo.cruz@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"],
        ["15", "0601122344", "Joselyn Alexandra Romero Paz", "joselyn.romero@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"],
        ["16", "1702233455", "Ing. Wilson Patricio Ramos E.", "wilson.ramos@redes.ec", "General ($120)", "MATRICULADA"]
    ]
    set_table_styling(tbl_est, [0.4, 1.0, 2.0, 1.8, 1.3, 0.9], est_headers, est_data)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # --- LIQUIDACIÓN FINANCIERA ---
    add_h1("3. Resumen y Liquidación de Pagos Auditados")
    add_p("Cálculo financiero consolidado procesado por el módulo SIGIC-ESPOCH:")
    add_p("14 Estudiantes Politécnicos ($80 c/u) + 2 Estudiantes Externos ($120 c/u) = $1,360.00 USD.", bold_prefix="• Recaudación Bruta Proyectada: ")
    add_p("100% de los depósitos bancarios verificados administrativamente.", bold_prefix="• Estado de Cobranza: ")
    add_p("Supera el umbral de 15 alumnos, garantizando el costo operativo y licencias.", bold_prefix="• Viabilidad Financiera: ")

    # --- FIRMAS OFICIALES ---
    add_h1("4. Legalización y Firmas de Responsabilidad")
    add_p("Para constancia y autorización oficial del inicio de actividades académicas en la Academia Cisco FIE:")

    tbl_sig = doc.add_table(rows=1, cols=3)
    tbl_sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig_widths = [2.1, 2.1, 2.3]
    row_sig = tbl_sig.rows[0].cells
    signatures = [
        ("__________________________\nIng. Marco Vinicio Ramos V.\nCoordinador Academia CISCO\nCustodio de Laboratorios FIE", WD_ALIGN_PARAGRAPH.CENTER),
        ("__________________________\nInstructor Asignado\nDocente Responsable\nFacultad de Informática y Electrónica", WD_ALIGN_PARAGRAPH.CENTER),
        ("__________________________\nDecanato / Subdecanato\nFacultad de Informática y Electrónica\nESPOCH", WD_ALIGN_PARAGRAPH.CENTER)
    ]
    for idx, (sig_text, align) in enumerate(signatures):
        row_sig[idx].width = Inches(sig_widths[idx])
        p = row_sig[idx].paragraphs[0]
        p.alignment = align
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(sig_text)
        r.font.name = 'Calibri'
        r.font.size = Pt(9)
        r.font.bold = True
        r.font.color.rgb = COLOR_DARK

    target_docx = r"c:\Users\ASUS CI5\Desktop\PAO 6\Comunitarias\practicas\07 jul. aaaa\ACTA_OFICIAL_APERTURA_CURSO_CISCO.docx"
    target_pdf = r"c:\Users\ASUS CI5\Desktop\PAO 6\Comunitarias\practicas\07 jul. aaaa\ACTA_OFICIAL_APERTURA_CURSO_CISCO.pdf"

    doc.save(target_docx)
    print(f"DOCX generado con éxito en: {target_docx}")

    try:
        import win32com.client
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        wdFormatPDF = 17
        doc_word = word.Documents.Open(os.path.abspath(target_docx))
        doc_word.SaveAs(os.path.abspath(target_pdf), FileFormat=wdFormatPDF)
        doc_word.Close()
        word.Quit()
        print(f"PDF generado con éxito en: {target_pdf}")
    except Exception as e:
        print(f"Aviso durante conversión PDF con Word: {e}")

if __name__ == "__main__":
    build_acta_apertura()
