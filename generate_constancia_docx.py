import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

def create_constancia_docx():
    doc = Document()
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    # Encabezado
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_inst = p_inst.add_run("ESCUELA SUPERIOR POLITÉCNICA DE CHIMBORAZO\n")
    r_inst.bold = True
    r_inst.font.size = Pt(12)
    r_inst.font.color.rgb = RGBColor(178, 34, 34)

    r_fac = p_inst.add_run("FACULTAD DE INFORMÁTICA Y ELECTRÓNICA\n")
    r_fac.bold = True
    r_fac.font.size = Pt(11)
    r_fac.font.color.rgb = RGBColor(50, 50, 50)

    r_acad = p_inst.add_run("ACADEMIA LOCAL CISCO NETWORKING ACADEMY - LAB. CISCO\n")
    r_acad.bold = True
    r_acad.font.size = Pt(10.5)
    r_acad.font.color.rgb = RGBColor(0, 51, 153)

    r_sub = p_inst.add_run("Riobamba - Ecuador")
    r_sub.font.size = Pt(9)
    r_sub.font.italic = True
    r_sub.font.color.rgb = RGBColor(100, 100, 100)

    doc.add_paragraph()

    # Oficio y fecha
    p_meta = doc.add_paragraph()
    r_of = p_meta.add_run("CONSTANCIA N°: ESPOCH-FIE-CISCO-2026-CERT-0194\n")
    r_of.bold = True
    r_of.font.size = Pt(9.5)
    r_of.font.color.rgb = RGBColor(178, 34, 34)
    r_f = p_meta.add_run("FECHA DE EMISIÓN: 09 de Noviembre de 2026")
    r_f.font.size = Pt(9)

    # Título
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_t = p_title.add_run("CONSTANCIA OFICIAL DE APROBACIÓN ACADÉMICA Y AUDITORÍA DE ENTREGA DE CERTIFICADO")
    r_t.bold = True
    r_t.font.size = Pt(12)
    r_t.font.color.rgb = RGBColor(178, 34, 34)

    # Intro
    p_body = doc.add_paragraph()
    p_body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_body.paragraph_format.line_spacing = 1.15
    p_body.add_run(
        "La Coordinación de la Academia Local Cisco Networking Academy de la Escuela Superior Politécnica "
        "de Chimborazo (ESPOCH), en concordancia con los registros asentados en el Banco Centralizado de "
        "Certificaciones del Laboratorio de Telecomunicaciones y Redes CISCO - FIE:\n\n"
    )
    r_hc = p_body.add_run("HACE CONSTAR QUE:\n\n")
    r_hc.bold = True
    r_hc.font.size = Pt(11)
    r_hc.font.color.rgb = RGBColor(178, 34, 34)

    p_body.add_run(
        "El/La estudiante ANTHONY GABRIEL ABAD ABAD, portador(a) de la cédula de ciudadanía N° 0604889240 y correo "
        "institucional anthony.abad@espoch.edu.ec, cursó y aprobó satisfactoriamente con aprovechamiento y cumplimiento "
        "total de requerimientos teóricos y prácticos el curso de capacitación especializada de nivel profesional:\n"
    )

    # Cuadro de curso
    t_curso = doc.add_table(rows=4, cols=2)
    t_curso.alignment = WD_TABLE_ALIGNMENT.CENTER
    datos_c = [
        ("Programa / Curso Aprobado:", "Conceptos básicos de redes (Networking Basics)"),
        ("Duración e Intensidad Horaria:", "22 Horas Pedagógicas Acreditadas"),
        ("Periodo Académico y Emisión:", "Periodo 2026 | Fecha Emisión: 07 de Septiembre de 2026"),
        ("Competencias Adquiridas (Skills):", "Protocols Standards, Application Layer Services, Network Media, Wireless Access, Network Types, IPv4 Addresses")
    ]
    for i, (k, v) in enumerate(datos_c):
        t_curso.rows[i].cells[0].paragraphs[0].add_run(k).bold = True
        t_curso.rows[i].cells[0].paragraphs[0].runs[0].font.size = Pt(9)
        t_curso.rows[i].cells[1].paragraphs[0].add_run(v)
        t_curso.rows[i].cells[1].paragraphs[0].runs[0].font.size = Pt(9)

    doc.add_paragraph()

    # Cuadro de Auditoría de Entrega (Requerimiento especial del Ingeniero)
    p_aud = doc.add_paragraph()
    r_aud_title = p_aud.add_run("CONTROL DE EMISIÓN Y AUDITORÍA DE ENTREGA DEL CERTIFICADO (BANCO HISTÓRICO):")
    r_aud_title.bold = True
    r_aud_title.font.size = Pt(10)
    r_aud_title.font.color.rgb = RGBColor(178, 34, 34)

    t_aud = doc.add_table(rows=4, cols=2)
    t_aud.alignment = WD_TABLE_ALIGNMENT.CENTER
    datos_a = [
        ("Identificador Único (Cert ID NetAcad):", "1942f6e2-6e7f-4eee-9ffc-86a430bae197"),
        ("¿Obtuvo Certificado Acreditado?:", "SÍ - Registrado y validado en el Banco de Certificados ESPOCH"),
        ("¿Fue Entregado el Certificado?:", "SÍ - ENTREGADO FORMALMENTE (Fecha de Entrega: 15/09/2026)"),
        ("Responsable de Verificación y Entrega:", "Ing. Marco Vinicio Ramos Valencia, Mgs. (Coordinador CISCO - FIE)")
    ]
    for i, (k, v) in enumerate(datos_a):
        t_aud.rows[i].cells[0].paragraphs[0].add_run(k).bold = True
        t_aud.rows[i].cells[0].paragraphs[0].runs[0].font.size = Pt(9)
        t_aud.rows[i].cells[1].paragraphs[0].add_run(v)
        t_aud.rows[i].cells[1].paragraphs[0].runs[0].font.size = Pt(9)

    doc.add_paragraph()

    # Nota sobre la purga de Cisco
    p_nota = doc.add_paragraph()
    p_nota.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r_np = p_nota.add_run("NOTA INSTITUCIONAL DE RESPALDO ANTE PURGAS DE NETACAD: ")
    r_np.bold = True
    r_np.font.size = Pt(8.5)
    r_np.font.color.rgb = RGBColor(178, 34, 34)
    r_nb = p_nota.add_run(
        "En razón de que la plataforma Cisco Networking Academy realiza periódicamente la depuración de sus bases de datos "
        "(eliminando registros anteriores al 2024), la Academia Cisco - ESPOCH mantiene bajo custodia el Banco Centralizado "
        "de Certificados para certificar permanentemente el récord histórico de los estudiantes aprobados."
    )
    r_nb.font.size = Pt(8.5)
    r_nb.font.italic = True

    doc.add_paragraph()

    # Firmas
    t_firmas = doc.add_table(rows=1, cols=2)
    t_firmas.alignment = WD_TABLE_ALIGNMENT.CENTER
    c1 = t_firmas.rows[0].cells[0].paragraphs[0]
    c1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c1.add_run("\n\n_____________________________________\n").bold = True
    c1.add_run("Ing. Marco Vinicio Ramos Valencia, Mgs.\n").bold = True
    c1.add_run("COORDINADOR ACADEMIA CISCO\nCustodio Laboratorio Cisco - FIE").font.size = Pt(8.5)

    c2 = t_firmas.rows[0].cells[1].paragraphs[0]
    c2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c2.add_run("\n\n_____________________________________\n").bold = True
    c2.add_run("Dr. Washington Luna, PhD.\n").bold = True
    c2.add_run("DECANO / AUTORIDAD FIE\nFacultad de Informática y Electrónica").font.size = Pt(8.5)

    out_docx = r"C:\Users\ASUS CI5\Desktop\PAO 6\Comunitarias\practicas\07 jul. aaaa\CONSTANCIA_APROBACION_CISCO_ESPOCH.docx"
    doc.save(out_docx)
    print(f"[OK] Generado DOCX: {out_docx}")

    frontend_docx = r"C:\Users\ASUS CI5\Desktop\PAO 6\Comunitarias\practicas\07 jul. aaaa\sigic-espoch\frontend\docs\CONSTANCIA_APROBACION_CISCO_ESPOCH.docx"
    import shutil
    shutil.copyfile(out_docx, frontend_docx)
    print(f"[OK] Copiado a frontend: {frontend_docx}")

if __name__ == "__main__":
    create_constancia_docx()
