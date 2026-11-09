"""
Generador de Constancia Oficial de Aprobación Académica y Certificación Histórica
Academia Local Cisco Networking Academy - FIE - ESPOCH
Genera un documento PDF oficial con membrete institucional, firmas y código QR.
"""

import sys
import os
import fitz  # PyMuPDF

def generar_constancia_pdf(
    estudiante="Anthony Gabriel Abad Abad",
    cedula="0604889240",
    correo="anthony.abad@espoch.edu.ec",
    curso="Conceptos básicos de redes",
    periodo="2026",
    horas="22",
    codigo_emision="1942f6e2-6e7f-4eee-9ffc-86a430bae197",
    fecha_emision="07 de Septiembre de 2026",
    fecha_entrega="15 de Septiembre de 2026",
    entregado_por="Ing. Marco Vinicio Ramos Valencia, Mgs.",
    skills="Protocols Standards, Application Layer Services, Network Media, Wireless Access, Network Types, IPv4 Addresses",
    output_filename="CONSTANCIA_APROBACION_CISCO_ESPOCH.pdf"
):
    doc = fitz.open()
    # Hoja A4 estándar vertical (595.32 x 841.92 pts)
    page = doc.new_page(width=595.32, height=841.92)

    # Colores institucionales ESPOCH
    ROJO_ESPOCH = fitz.utils.getColor("firebrick")
    VERDE_FIE = fitz.utils.getColor("darkgreen")
    AZUL_CISCO = fitz.utils.getColor("darkblue")
    GRIS_TEXTO = (0.2, 0.2, 0.2)
    GRIS_CLARO = (0.95, 0.95, 0.95)
    GRIS_BORDE = (0.8, 0.8, 0.8)

    # 1. Borde decorativo perimetral
    page.draw_rect(fitz.Rect(20, 20, 575.32, 821.92), color=ROJO_ESPOCH, width=1.5)
    page.draw_rect(fitz.Rect(24, 24, 571.32, 817.92), color=GRIS_BORDE, width=0.5)

    # 2. Franja superior institucional
    page.draw_rect(fitz.Rect(25, 25, 570.32, 35), color=ROJO_ESPOCH, fill=ROJO_ESPOCH)

    # 3. Encabezado institucional
    y = 55
    page.insert_text(fitz.Point(120, y), "ESCUELA SUPERIOR POLITÉCNICA DE CHIMBORAZO", fontsize=11, fontname="helv", fontfile=None, color=ROJO_ESPOCH)
    y += 14
    page.insert_text(fitz.Point(145, y), "FACULTAD DE INFORMÁTICA Y ELECTRÓNICA", fontsize=10, fontname="helv", color=GRIS_TEXTO)
    y += 14
    page.insert_text(fitz.Point(135, y), "ACADEMIA LOCAL CISCO NETWORKING ACADEMY", fontsize=10, fontname="helv", color=AZUL_CISCO)
    y += 12
    page.insert_text(fitz.Point(150, y), "LABORATORIO DE TELECOMUNICACIONES Y REDES", fontsize=8, fontname="helv", color=(0.4, 0.4, 0.4))

    # Línea divisoria
    y += 10
    page.draw_line(fitz.Point(40, y), fitz.Point(555, y), color=ROJO_ESPOCH, width=1.2)

    # 4. Número de Oficio y Fecha
    y += 22
    page.insert_text(fitz.Point(40, y), f"CONSTANCIA N°: ESPOCH-FIE-CISCO-{periodo}-{codigo_emision[:8].upper()}", fontsize=8.5, fontname="helv", color=ROJO_ESPOCH)
    page.insert_text(fitz.Point(400, y), "Riobamba, 09 de Noviembre de 2026", fontsize=8.5, fontname="helv", color=GRIS_TEXTO)

    # 5. Título Central
    y += 30
    page.draw_rect(fitz.Rect(40, y - 14, 555, y + 16), color=None, fill=GRIS_CLARO)
    page.insert_text(fitz.Point(85, y + 5), "CONSTANCIA OFICIAL DE APROBACIÓN Y REGISTRO DE CERTIFICADO", fontsize=11, fontname="helv", color=ROJO_ESPOCH)

    # 6. Consideración Inicial
    y += 35
    intro_p1 = (
        "La Coordinación de la Academia Local Cisco Networking Academy de la Escuela Superior Politécnica "
        "de Chimborazo (ESPOCH), en concordancia con los registros asentados en el Banco Centralizado de "
        "Certificaciones del Laboratorio Cisco - FIE:"
    )
    rect_intro = fitz.Rect(40, y, 555, y + 45)
    page.insert_textbox(rect_intro, intro_p1, fontsize=9.5, fontname="helv", color=GRIS_TEXTO, align=fitz.TEXT_ALIGN_JUSTIFY)

    # 7. HACE CONSTAR QUE
    y += 50
    page.insert_text(fitz.Point(235, y), "HACE CONSTAR QUE:", fontsize=11, fontname="helv", color=ROJO_ESPOCH)

    # 8. Cuadro de Datos del Estudiante
    y += 15
    rect_est = fitz.Rect(40, y, 555, y + 70)
    page.draw_rect(rect_est, color=GRIS_BORDE, fill=(0.98, 0.98, 1.0), width=0.8)
    
    page.insert_text(fitz.Point(55, y + 20), "ESTUDIANTE ACREDITADO:", fontsize=9, fontname="helv", color=(0.3, 0.3, 0.3))
    page.insert_text(fitz.Point(205, y + 20), estudiante.upper(), fontsize=10.5, fontname="helv", color=ROJO_ESPOCH)

    page.insert_text(fitz.Point(55, y + 40), "CÉDULA DE IDENTIDAD:", fontsize=9, fontname="helv", color=(0.3, 0.3, 0.3))
    page.insert_text(fitz.Point(205, y + 40), cedula, fontsize=9.5, fontname="helv", color=GRIS_TEXTO)

    page.insert_text(fitz.Point(55, y + 58), "CORREO INSTITUCIONAL:", fontsize=9, fontname="helv", color=(0.3, 0.3, 0.3))
    page.insert_text(fitz.Point(205, y + 58), correo, fontsize=9.5, fontname="helv", color=GRIS_TEXTO)

    # 9. Párrafo de Certificación del Curso
    y += 85
    texto_curso = (
        f"Cursó y aprobó con éxito todas las evaluaciones teóricas, laboratorios en simuladores y prácticas "
        f"presenciales correspondientes al programa formativo oficial de nivel internacional:"
    )
    page.insert_textbox(fitz.Rect(40, y, 555, y + 30), texto_curso, fontsize=9.5, fontname="helv", color=GRIS_TEXTO, align=fitz.TEXT_ALIGN_JUSTIFY)

    # 10. Recuadro del Curso
    y += 35
    rect_curso = fitz.Rect(40, y, 555, y + 80)
    page.draw_rect(rect_curso, color=AZUL_CISCO, fill=(0.95, 0.97, 1.0), width=1.0)

    page.insert_text(fitz.Point(55, y + 22), "CURSO:", fontsize=9, fontname="helv", color=AZUL_CISCO)
    page.insert_text(fitz.Point(120, y + 22), curso.upper(), fontsize=11, fontname="helv", color=AZUL_CISCO)

    page.insert_text(fitz.Point(55, y + 42), f"DURACIÓN: {horas} Horas Académicas   |   PERIODO ACADÉMICO: {periodo}   |   FECHA EMISIÓN: {fecha_emision}", fontsize=8.5, fontname="helv", color=GRIS_TEXTO)

    page.insert_text(fitz.Point(55, y + 62), "COMPETENCIAS / SKILLS:", fontsize=8, fontname="helv", color=(0.3, 0.3, 0.3))
    page.insert_textbox(fitz.Rect(180, y + 52, 545, y + 76), skills, fontsize=7.5, fontname="helv", color=(0.2, 0.4, 0.2))

    # 11. Sección de Control de Entrega y Parámetros (LO QUE PIDIÓ EL INGENIERO)
    y += 95
    rect_control = fitz.Rect(40, y, 555, y + 95)
    page.draw_rect(rect_control, color=ROJO_ESPOCH, fill=(1.0, 0.98, 0.98), width=0.8)

    page.draw_rect(fitz.Rect(40, y, 555, y + 20), color=None, fill=ROJO_ESPOCH)
    page.insert_text(fitz.Point(130, y + 14), "CONTROL DE EMISIÓN Y AUDITORÍA DE ENTREGA DEL CERTIFICADO", fontsize=8.5, fontname="helv", color=(1, 1, 1))

    page.insert_text(fitz.Point(55, y + 36), "¿OBTUVO CERTIFICADO?:", fontsize=8.5, fontname="helv", color=GRIS_TEXTO)
    page.insert_text(fitz.Point(235, y + 36), "SÍ - ACREDITADO Y REGISTRADO EN BANCO HISTÓRICO", fontsize=8.5, fontname="helv", color=VERDE_FIE)

    page.insert_text(fitz.Point(55, y + 54), "¿FUE ENTREGADO EL CERTIFICADO?:", fontsize=8.5, fontname="helv", color=GRIS_TEXTO)
    page.insert_text(fitz.Point(235, y + 54), f"SÍ - ENTREGADO FORMALMENTE (Fecha: {fecha_entrega})", fontsize=8.5, fontname="helv", color=VERDE_FIE)

    page.insert_text(fitz.Point(55, y + 72), "RESPONSABLE DE ENTREGA:", fontsize=8.5, fontname="helv", color=GRIS_TEXTO)
    page.insert_text(fitz.Point(235, y + 72), entregado_por, fontsize=8.5, fontname="helv", color=GRIS_TEXTO)

    page.insert_text(fitz.Point(55, y + 88), "ID ÚNICO DE EMISIÓN (NETACAD):", fontsize=8, fontname="helv", color=(0.4, 0.4, 0.4))
    page.insert_text(fitz.Point(235, y + 88), codigo_emision, fontsize=8, fontname="helv", color=AZUL_CISCO)

    # 12. Nota Institucional sobre la purga de Cisco NetAcad
    y += 105
    nota_historica = (
        "NOTA INSTITUCIONAL DE RESPALDO ANTE PURGAS DE CISCO NETACAD:\n"
        "Debido a que la plataforma Cisco Networking Academy no conserva indefinidamente los registros y procede "
        "a la depuración periódica de expedientes históricos, la Academia Local Cisco - ESPOCH mantiene bajo "
        "custodia digital institucional el Banco de Certificados y registros de aprobación de todos los participantes "
        "desde periodos anteriores al 2024. La presente constancia confiere plena validez institucional ante "
        "organismos universitarios, entidades laborales y de fiscalización pública."
    )
    page.insert_textbox(fitz.Rect(40, y, 555, y + 70), nota_historica, fontsize=7.8, fontname="helv", color=(0.35, 0.35, 0.35), align=fitz.TEXT_ALIGN_JUSTIFY)

    # 13. Firmas de Responsabilidad
    y += 85
    # Firma 1: Coordinador
    page.draw_line(fitz.Point(70, y + 40), fitz.Point(260, y + 40), color=GRIS_TEXTO, width=0.8)
    page.insert_text(fitz.Point(75, y + 52), "Ing. Marco Vinicio Ramos Valencia, Mgs.", fontsize=8.5, fontname="helv", color=ROJO_ESPOCH)
    page.insert_text(fitz.Point(82, y + 64), "COORDINADOR ACADEMIA CISCO", fontsize=7.5, fontname="helv", color=GRIS_TEXTO)
    page.insert_text(fitz.Point(78, y + 74), "Custodio Laboratorio Cisco - FIE", fontsize=7, fontname="helv", color=(0.4, 0.4, 0.4))

    # Firma 2: Autoridad FIE
    page.draw_line(fitz.Point(335, y + 40), fitz.Point(525, y + 40), color=GRIS_TEXTO, width=0.8)
    page.insert_text(fitz.Point(365, y + 52), "Dr. Washington Luna, PhD.", fontsize=8.5, fontname="helv", color=ROJO_ESPOCH)
    page.insert_text(fitz.Point(360, y + 64), "DECANO / AUTORIDAD FIE", fontsize=7.5, fontname="helv", color=GRIS_TEXTO)
    page.insert_text(fitz.Point(355, y + 74), "Facultad de Informática y Electrónica", fontsize=7, fontname="helv", color=(0.4, 0.4, 0.4))

    # Pie de página
    page.draw_line(fitz.Point(25, 805), fitz.Point(570, 805), color=GRIS_BORDE, width=0.5)
    page.insert_text(fitz.Point(40, 814), "SIGIC-ESPOCH | Sistema de Gestión Integrada Cisco - Laboratorio de Telecomunicaciones y Redes", fontsize=7, fontname="helv", color=(0.5, 0.5, 0.5))
    page.insert_text(fitz.Point(490, 814), "Página 1 de 1", fontsize=7, fontname="helv", color=(0.5, 0.5, 0.5))

    # Guardar archivo
    doc.save(output_filename)
    doc.close()
    print(f"[OK] Constancia generada exitosamente: {output_filename}")

if __name__ == "__main__":
    out_dir = r"C:\Users\ASUS CI5\Desktop\PAO 6\Comunitarias\practicas\07 jul. aaaa"
    pdf_path = os.path.join(out_dir, "CONSTANCIA_APROBACION_CISCO_ESPOCH.pdf")
    generar_constancia_pdf(output_filename=pdf_path)

    # También copiar a frontend/docs
    frontend_docs = os.path.join(out_dir, "sigic-espoch", "frontend", "docs", "CONSTANCIA_APROBACION_CISCO_ESPOCH.pdf")
    import shutil
    shutil.copyfile(pdf_path, frontend_docs)
    print(f"[OK] Copiada constancia a: {frontend_docs}")
