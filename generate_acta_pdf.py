import os
import fitz  # PyMuPDF

def generate_pdf_acta():
    target_pdf = r"c:\Users\ASUS CI5\Desktop\PAO 6\Comunitarias\practicas\07 jul. aaaa\ACTA_OFICIAL_APERTURA_CURSO_CISCO.pdf"

    doc = fitz.open()
    page = doc.new_page(width=595, height=842) # A4 (595 x 842 pt)

    # Colors
    c_red = (0.8, 0, 0)
    c_dark = (0.1, 0.1, 0.18)
    c_muted = (0.42, 0.46, 0.49)
    c_bg_gray = (0.95, 0.96, 0.97)
    c_border = (0.8, 0.82, 0.85)

    # Header Box
    page.draw_rect(fitz.Rect(40, 35, 555, 38), color=c_red, fill=c_red)

    # Institutional Text
    page.insert_text((40, 58), "ESCUELA SUPERIOR POLITÉCNICA DE CHIMBORAZO", fontsize=11, fontname="helv", color=c_dark)
    page.insert_text((40, 72), "FACULTAD DE INFORMÁTICA Y ELECTRÓNICA • ACADEMIA CISCO", fontsize=9.5, fontname="helv", color=c_red)

    # Title
    page.insert_text((40, 102), "ACTA OFICIAL DE APERTURA Y NÓMINA DE CURSO", fontsize=15, fontname="helv", color=c_dark)
    page.insert_text((40, 118), "CERTIFICACIÓN DE CUMPLIMIENTO DEL UMBRAL AUTOFINANCIABLE (RN 15 ALUMNOS)", fontsize=8.5, fontname="helv", color=c_muted)

    page.draw_line(fitz.Point(40, 128), fitz.Point(555, 128), color=c_border, width=1)

    # Section 1: Course Info Box
    page.draw_rect(fitz.Rect(40, 138, 555, 230), color=c_border, fill=c_bg_gray)
    page.insert_text((50, 155), "1. DATOS INFORMATIVOS DEL PARALELO (SIGIC-ESPOCH)", fontsize=10, fontname="helv", color=c_red)

    course_info = [
        ("Curso Cisco:", "CISCO CCNAv7: Introduction to Networks (ITN)", "Instructor:", "Ing. Marco Vinicio Ramos Valencia"),
        ("Paralelo:", "Paralelo 'A' (Presencial FIE)", "Periodo Lectivo:", "2026-1 (Nov 2026 - Feb 2027)"),
        ("Cupo Máximo:", "20 Estudiantes", "Umbral Mínimo:", "15 Estudiantes (Regla RN)"),
        ("Inscritos Auditados:", "16 Estudiantes (UMBRAL SUPERADO)", "Estado:", "CONFIRMADO Y APTO PARA INICIO")
    ]

    y_pos = 172
    for r in course_info:
        page.insert_text((50, y_pos), r[0], fontsize=8.5, fontname="helv", color=c_dark)
        page.insert_text((135, y_pos), r[1], fontsize=8.5, fontname="helv", color=c_dark)
        page.insert_text((320, y_pos), r[2], fontsize=8.5, fontname="helv", color=c_dark)
        page.insert_text((395, y_pos), r[3], fontsize=8.5, fontname="helv", color=c_dark)
        y_pos += 13

    # Section 2: Student Ledger Table
    page.insert_text((40, 248), "2. NÓMINA OFICIAL DE ESTUDIANTES MATRICULADOS Y VERIFICADOS", fontsize=10, fontname="helv", color=c_red)

    # Table Header
    y_table = 258
    page.draw_rect(fitz.Rect(40, y_table, 555, y_table + 18), color=c_red, fill=c_red)
    page.insert_text((45, y_table + 12), "#", fontsize=8, fontname="helv", color=(1,1,1))
    page.insert_text((65, y_table + 12), "Cédula", fontsize=8, fontname="helv", color=(1,1,1))
    page.insert_text((135, y_table + 12), "Nombres y Apellidos", fontsize=8, fontname="helv", color=(1,1,1))
    page.insert_text((275, y_table + 12), "Correo Institucional", fontsize=8, fontname="helv", color=(1,1,1))
    page.insert_text((420, y_table + 12), "Tarifa", fontsize=8, fontname="helv", color=(1,1,1))
    page.insert_text((485, y_table + 12), "Estado", fontsize=8, fontname="helv", color=(1,1,1))

    students = [
        ("1", "0604889240", "Anthony Gabriel Abad Abad", "anthony.abad@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"),
        ("2", "0605123456", "Martín Ronquillo", "martin.ronquillo@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"),
        ("3", "0609988771", "Carlos David Mendoza Guano", "carlos.mendoza@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"),
        ("4", "1709988772", "Estudiante Externo Profesional", "profesional.externo@gmail.com", "General ($120)", "MATRICULADA"),
        ("5", "0601122334", "Andrea Paulina Silva Vinueza", "andrea.silva@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"),
        ("6", "0602233445", "Bryan Alexander Caguana", "bryan.caguana@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"),
        ("7", "0603344556", "Diana Marcela López Ramos", "diana.lopez@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"),
        ("8", "0604455667", "Kevin Fernando Morales Ortiz", "kevin.morales@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"),
        ("9", "0605566778", "Evelyn Nicole Castro Villamar", "evelyn.castro@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"),
        ("10", "0606677889", "Juan Carlos Peñafiel Lara", "juan.penafiel@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"),
        ("11", "0607788990", "Paola Estefanía Guaman Guaman", "paola.guaman@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"),
        ("12", "0608899001", "Diego Fabricio Salazar Torres", "diego.salazar@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"),
        ("13", "0609900112", "Valeria Soledad Moreno Chávez", "valeria.moreno@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"),
        ("14", "0600011223", "Mateo Sebastián Cruz Gavilanes", "mateo.cruz@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"),
        ("15", "0601122344", "Joselyn Alexandra Romero Paz", "joselyn.romero@espoch.edu.ec", "Institucional ($80)", "MATRICULADA"),
        ("16", "1702233455", "Ing. Wilson Patricio Ramos E.", "wilson.ramos@redes.ec", "General ($120)", "MATRICULADA")
    ]

    curr_y = y_table + 18
    for idx, s in enumerate(students):
        bg = c_bg_gray if idx % 2 == 1 else (1,1,1)
        page.draw_rect(fitz.Rect(40, curr_y, 555, curr_y + 15), color=c_border, fill=bg)
        page.insert_text((45, curr_y + 11), s[0], fontsize=7.5, fontname="helv", color=c_dark)
        page.insert_text((65, curr_y + 11), s[1], fontsize=7.5, fontname="helv", color=c_dark)
        page.insert_text((135, curr_y + 11), s[2], fontsize=7.5, fontname="helv", color=c_dark)
        page.insert_text((275, curr_y + 11), s[3], fontsize=7.5, fontname="helv", color=c_dark)
        page.insert_text((420, curr_y + 11), s[4], fontsize=7.5, fontname="helv", color=c_dark)
        page.insert_text((485, curr_y + 11), s[5], fontsize=7.5, fontname="helv", color=(0.1, 0.5, 0.2))
        curr_y += 15

    # Section 3: Financial Summary
    curr_y += 12
    page.insert_text((40, curr_y), "3. LIQUIDACIÓN FINANCIERA AUDITADA (MÓDULO DE PAGOS)", fontsize=10, fontname="helv", color=c_red)
    curr_y += 10
    page.draw_rect(fitz.Rect(40, curr_y, 555, curr_y + 45), color=c_border, fill=c_bg_gray)
    page.insert_text((50, curr_y + 16), "• Total Recaudado Auditado: $1,360.00 USD (14 Estudiantes Politécnicos + 2 Estudiantes Externos)", fontsize=8.5, fontname="helv", color=c_dark)
    page.insert_text((50, curr_y + 29), "• Estado de Cobranza: 100% de los comprobantes de depósito verificados con éxito en Fase 4.", fontsize=8.5, fontname="helv", color=c_dark)
    page.insert_text((50, curr_y + 41), "• Cumplimiento Institucional: El paralelo cumple y supera el umbral autofinanciable de 15 alumnos.", fontsize=8.5, fontname="helv", color=c_dark)

    # Section 4: Signatures
    curr_y += 65
    page.insert_text((40, curr_y), "4. FIRMAS DE RESPONSABILIDAD Y AUTORIZACIÓN", fontsize=10, fontname="helv", color=c_red)
    curr_y += 35

    # Signature line 1
    page.draw_line(fitz.Point(50, curr_y), fitz.Point(190, curr_y), color=c_dark, width=1)
    page.insert_text((55, curr_y + 12), "Ing. Marco Vinicio Ramos V.", fontsize=8, fontname="helv", color=c_dark)
    page.insert_text((55, curr_y + 22), "Coordinador Academia CISCO", fontsize=7.5, fontname="helv", color=c_muted)
    page.insert_text((55, curr_y + 32), "Custodio de Laboratorios FIE", fontsize=7.5, fontname="helv", color=c_muted)

    # Signature line 2
    page.draw_line(fitz.Point(225, curr_y), fitz.Point(365, curr_y), color=c_dark, width=1)
    page.insert_text((230, curr_y + 12), "Docente / Instructor Asignado", fontsize=8, fontname="helv", color=c_dark)
    page.insert_text((230, curr_y + 22), "Cátedra de Redes CISCO FIE", fontsize=7.5, fontname="helv", color=c_muted)
    page.insert_text((230, curr_y + 32), "Facultad de Informática y Electrónica", fontsize=7.5, fontname="helv", color=c_muted)

    # Signature line 3
    page.draw_line(fitz.Point(400, curr_y), fitz.Point(540, curr_y), color=c_dark, width=1)
    page.insert_text((405, curr_y + 12), "Decanato / Subdecanato", fontsize=8, fontname="helv", color=c_dark)
    page.insert_text((405, curr_y + 22), "Facultad de Informática y Electrónica", fontsize=7.5, fontname="helv", color=c_muted)
    page.insert_text((405, curr_y + 32), "ESPOCH - Riobamba", fontsize=7.5, fontname="helv", color=c_muted)

    # Footer
    page.insert_text((40, 815), "Sistema SIGIC-ESPOCH • Módulo de Prematrícula y Control de Estudiantes Cisco • Emitido: Noviembre 2026", fontsize=7.5, fontname="helv", color=c_muted)

    doc.save(target_pdf)
    print(f"PDF generado con éxito en: {target_pdf}")

if __name__ == "__main__":
    generate_pdf_acta()
