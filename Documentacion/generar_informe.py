#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Genera el informe técnico del proyecto RAG UPAO en formato .docx
"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUTPUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Documentacion", "Informe_Tecnico_RAG_UPAO.docx")

# ── Color Palette ──────────────────────────────────────────────
UPAO_DARK   = RGBColor(0x0F, 0x2C, 0x59)   # #0F2C59 azul institucional
UPAO_ACCENT = RGBColor(0xFF, 0xC4, 0x36)   # #FFC436 dorado
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY  = RGBColor(0xF1, 0xF5, 0xF9)
TEXT_DARK   = RGBColor(0x1E, 0x29, 0x3B)
TEXT_MUTED  = RGBColor(0x64, 0x74, 0x8B)

def set_cell_bg(cell, color_hex: str):
    """Shade a table cell with a solid background color."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color_hex)
    tcPr.append(shd)

def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for side in ('top', 'left', 'bottom', 'right'):
        el = OxmlElement(f'w:{side}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '6')
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), 'E2E8F0')
        tcBorders.append(el)
    tcPr.append(tcBorders)

def add_heading(doc, text, level=1, color=None):
    p = doc.add_paragraph()
    p.style = f'Heading {level}'
    run = p.add_run(text)
    run.font.name = 'Calibri'
    run.bold = True
    if level == 1:
        run.font.size = Pt(20)
        run.font.color.rgb = UPAO_DARK
    elif level == 2:
        run.font.size = Pt(14)
        run.font.color.rgb = UPAO_DARK
    elif level == 3:
        run.font.size = Pt(12)
        run.font.color.rgb = TEXT_DARK
    if color:
        run.font.color.rgb = color
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(4)
    return p

def add_body(doc, text, bold=False, italic=False, color=None, size=11):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = 'Calibri'
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color
    else:
        run.font.color.rgb = TEXT_DARK
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = Pt(14)
    return p

def add_bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style='List Bullet')
    if bold_prefix:
        run_b = p.add_run(bold_prefix)
        run_b.bold = True
        run_b.font.name = 'Calibri'
        run_b.font.size = Pt(11)
        run_b.font.color.rgb = TEXT_DARK
    run = p.add_run(text)
    run.font.name = 'Calibri'
    run.font.size = Pt(11)
    run.font.color.rgb = TEXT_DARK
    p.paragraph_format.space_after = Pt(4)
    return p

def add_code_block(doc, code):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(code)
    run.font.name = 'Courier New'
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x5F)
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'EFF6FF')
    pPr = p._p.get_or_add_pPr()
    pPr.append(shd)
    return p

def add_separator(doc):
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), 'CBD5E1')
    pBdr.append(bottom)
    pPr.append(pBdr)
    p.paragraph_format.space_after = Pt(8)
    return p

def build_report():
    doc = Document()

    # ── Page Margins ──────────────────────────────────────────────
    for section in doc.sections:
        section.top_margin    = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin   = Cm(3)
        section.right_margin  = Cm(2.5)

    # ── Cover / Title Page ────────────────────────────────────────
    # Blue banner header
    table_cover = doc.add_table(rows=1, cols=1)
    table_cover.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table_cover.rows[0].cells[0]
    set_cell_bg(cell, '0F2C59')
    cell.width = Inches(6.5)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after  = Pt(18)
    run = p.add_run("UNIVERSIDAD PRIVADA ANTENOR ORREGO")
    run.font.name = 'Calibri'
    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = WHITE
    cell.add_paragraph()
    p2 = cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run2 = p2.add_run("Sistema de Búsqueda Inteligente en Documentos\nbasado en la técnica RAG")
    run2.font.name = 'Calibri'
    run2.font.size = Pt(13)
    run2.font.color.rgb = UPAO_ACCENT
    run2.bold = True
    p2.paragraph_format.space_after = Pt(14)

    doc.add_paragraph()

    # Metadata table
    meta = doc.add_table(rows=4, cols=2)
    meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta.style = 'Table Grid'
    labels = ["Curso:", "Área:", "Tipo de documento:", "Año académico:"]
    values = ["Sistemas de Información", "Ingeniería de Software / IA Aplicada",
              "Informe Técnico de Proyecto Software", "2026"]
    for i, (lbl, val) in enumerate(zip(labels, values)):
        lc = meta.rows[i].cells[0]
        vc = meta.rows[i].cells[1]
        set_cell_bg(lc, 'F1F5F9')
        lc.paragraphs[0].add_run(lbl).bold = True
        lc.paragraphs[0].runs[0].font.name = 'Calibri'
        lc.paragraphs[0].runs[0].font.size = Pt(10.5)
        vc.paragraphs[0].add_run(val)
        vc.paragraphs[0].runs[0].font.name = 'Calibri'
        vc.paragraphs[0].runs[0].font.size = Pt(10.5)

    doc.add_page_break()

    # ── 1. Introduction ───────────────────────────────────────────
    add_heading(doc, "1. Introducción", 1)
    add_separator(doc)
    add_body(doc,
        "La Universidad Privada Antenor Orrego (UPAO) cuenta con un extenso conjunto de reglamentos "
        "internos en formato PDF que regulan los procesos académicos, administrativos y disciplinarios "
        "de la institución. La consulta manual de estos documentos resulta ineficiente cuando se busca "
        "información puntual sobre trámites, requisitos o normativas específicas.")
    add_body(doc,
        "El presente proyecto propone e implementa un Sistema de Búsqueda Inteligente basado en la "
        "técnica de Inteligencia Artificial denominada Retrieval-Augmented Generation (RAG). Este sistema "
        "permite al usuario realizar consultas en lenguaje natural (por ejemplo: «¿Cuáles son los "
        "requisitos para la reserva de matrícula?») y obtener una respuesta sintetizada extraída directamente "
        "del contenido de los documentos reglamentarios, junto con las citas precisas de las fuentes consultadas.")

    add_heading(doc, "1.1 Objetivos", 2)
    add_bullet(doc, "Implementar un motor de búsqueda semántica local y offline sobre los reglamentos PDF de la UPAO.", bold_prefix="Objetivo Principal: ")
    add_bullet(doc, "Indexar los documentos PDF utilizando vectorización TF-IDF.")
    add_bullet(doc, "Permitir consultas en lenguaje natural desde una interfaz gráfica web.")
    add_bullet(doc, "Retornar respuestas sintetizadas con citas explícitas al documento y página de origen.")
    add_bullet(doc, "Documentar el proceso como insumo para futuros desarrollos de mayor escala con LLMs.")

    # ── 2. Marco Teórico: RAG ─────────────────────────────────────
    doc.add_page_break()
    add_heading(doc, "2. Marco Teórico: Técnica RAG", 1)
    add_separator(doc)
    add_body(doc,
        "Retrieval-Augmented Generation (RAG) es una arquitectura de Inteligencia Artificial que combina "
        "dos etapas complementarias para responder preguntas sobre un corpus de documentos:")
    add_bullet(doc, "Recuperación (Retrieval): A partir de la pregunta del usuario, se identifican los fragmentos de texto más relevantes del corpus utilizando técnicas de similitud vectorial.", bold_prefix="① ")
    add_bullet(doc, "Generación (Generation/Synthesis): Los fragmentos recuperados se utilizan como contexto para sintetizar una respuesta coherente y precisa.", bold_prefix="② ")
    add_body(doc,
        "En implementaciones avanzadas, la generación es realizada por un Large Language Model (LLM). "
        "En este proyecto —orientado a un entorno offline sin acceso a APIs externas— la etapa de "
        "generación se implementa mediante síntesis extractiva: se seleccionan y concatenan las oraciones "
        "más relevantes de los fragmentos recuperados.")

    add_heading(doc, "2.1 Ventajas de RAG sobre búsqueda simple", 2)
    tbl = doc.add_table(rows=1, cols=2)
    tbl.style = 'Table Grid'
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = tbl.rows[0].cells
    set_cell_bg(hdr[0], '0F2C59')
    set_cell_bg(hdr[1], '0F2C59')
    for cell, txt in zip(hdr, ["Búsqueda por Palabras Clave", "Sistema RAG"]):
        r = cell.paragraphs[0].add_run(txt)
        r.bold = True; r.font.color.rgb = WHITE; r.font.name = 'Calibri'; r.font.size = Pt(10.5)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    comparisons = [
        ("Devuelve documentos completos", "Devuelve respuestas sintetizadas"),
        ("No distingue contexto semántico", "Comprende la intención de la consulta"),
        ("Requiere lectura manual del usuario", "Presenta la información lista para leer"),
        ("Sin citas automáticas", "Incluye citas con documento y página"),
    ]
    for a, b in comparisons:
        row = tbl.add_row().cells
        for cell, txt in zip(row, [a, b]):
            cell.paragraphs[0].add_run(txt).font.name = 'Calibri'
            cell.paragraphs[0].runs[0].font.size = Pt(10)
            set_cell_border(cell)

    # ── 3. Architecture ───────────────────────────────────────────
    doc.add_page_break()
    add_heading(doc, "3. Arquitectura del Sistema", 1)
    add_separator(doc)
    add_body(doc,
        "El sistema está organizado en cinco componentes que procesan la información de forma secuencial, "
        "desde la extracción del texto crudo de los PDF hasta la entrega de la respuesta formateada al usuario.")

    components = [
        ("Extractor de Texto PDF",
         "Utiliza la librería pypdf para leer cada página de los reglamentos. Aplica un normalizador de "
         "codificación que corrige caracteres corruptos (producto de la extracción binaria de PDFs en español) "
         "y normaliza espaciados y saltos de línea."),
        ("Segmentador de Texto (Chunker)",
         "Divide cada página en bloques de texto (chunks) de 800 caracteres con solapamiento de 150 "
         "caracteres. El solapamiento garantiza que las oraciones que quedan en el límite entre dos "
         "bloques no se pierdan. Cada chunk conserva metadatos del documento y número de página de origen."),
        ("Indexador TF-IDF",
         "Vectoriza cada chunk usando TF-IDF (Term Frequency–Inverse Document Frequency). Aplica normalización "
         "NFKD para eliminar diacríticos y acentos, tokenización y una singularización ligera en español. "
         "Los vectores se almacenan en una matriz dispersa (scipy.sparse.csr_matrix) serializada en index.pkl."),
        ("Motor de Búsqueda y Recuperación",
         "Al recibir una consulta, la vectoriza con el mismo vocabulario e IDF del corpus. Calcula "
         "la similitud de coseno entre el vector de consulta y todos los chunks. Incorpora boost por "
         "dominio (penaliza términos irrelevantes) y un filtro por ratio de coincidencia para evitar "
         "falsos positivos. Devuelve los 5 chunks más relevantes."),
        ("Motor de Síntesis de Respuestas",
         "Extrae oraciones del texto de los chunks recuperados y las filtra (eliminando líneas de tabla "
         "de contenidos, encabezados en mayúsculas y fragmentos con puntación excesiva). Selecciona "
         "las oraciones con mayor densidad de términos de la consulta y las ensambla en una respuesta "
         "cohesiva, acompañada de las citas correspondientes."),
    ]
    for i, (title, desc) in enumerate(components, 1):
        add_heading(doc, f"3.{i} {title}", 2)
        add_body(doc, desc)

    # ── 4. Project Structure ──────────────────────────────────────
    doc.add_page_break()
    add_heading(doc, "4. Estructura del Proyecto", 1)
    add_separator(doc)
    add_body(doc, "Los archivos del proyecto están organizados en la carpeta Proyecto_RAG_UPAO/ de la siguiente forma:")
    add_code_block(doc,
        "Proyecto_RAG_UPAO/\n"
        "├── Proyecto/\n"
        "│   ├── main.py          ← Motor RAG principal (indexación + consultas CLI)\n"
        "│   └── app.py           ← Servidor web de la interfaz gráfica\n"
        "├── Documentacion/\n"
        "│   ├── informe_tecnico.md\n"
        "│   └── Informe_Tecnico_RAG_UPAO.docx\n"
        "├── tests/\n"
        "│   └── test_e2e.py      ← 52 pruebas de integración E2E\n"
        "├── verificar_reserva.py ← Script de validación de caso de uso principal\n"
        "└── index.pkl            ← Base de datos vectorial TF-IDF (generada al indexar)"
    )

    # ── 5. Packages Used ─────────────────────────────────────────
    add_heading(doc, "5. Paquetes Utilizados", 1)
    add_separator(doc)
    add_body(doc, "El sistema opera de forma 100% local y offline. No requiere conexión a Internet ni claves de API.")
    doc.add_paragraph()

    pkg_tbl = doc.add_table(rows=1, cols=3)
    pkg_tbl.style = 'Table Grid'
    pkg_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for cell, txt in zip(pkg_tbl.rows[0].cells, ["Paquete", "Versión", "Uso"]):
        set_cell_bg(cell, '0F2C59')
        r = cell.paragraphs[0].add_run(txt)
        r.bold = True; r.font.color.rgb = WHITE; r.font.name = 'Calibri'; r.font.size = Pt(10.5)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    packages = [
        ("pypdf",           "6.14.2",   "Lectura y extracción de texto por páginas de archivos PDF"),
        ("numpy",           "1.26.4",   "Cálculo matricial: vectorización, normas y similitud de coseno"),
        ("scipy",           "1.17.1",   "Almacenamiento eficiente de la matriz TF-IDF (csr_matrix)"),
        ("python-docx",     "1.2.0",    "Generación del presente informe en formato .docx"),
        ("pickle",          "stdlib",   "Serialización/deserialización de la base de datos vectorial"),
        ("re / unicodedata","stdlib",   "Procesamiento de texto, regex y eliminación de diacríticos"),
        ("http.server",     "stdlib",   "Servidor web local para la interfaz gráfica (app.py)"),
    ]
    for name, ver, use in packages:
        row = pkg_tbl.add_row().cells
        for cell, txt in zip(row, [name, ver, use]):
            cell.paragraphs[0].add_run(txt).font.name = 'Calibri'
            cell.paragraphs[0].runs[0].font.size = Pt(10)
            set_cell_border(cell)

    # ── 6. How to Run ─────────────────────────────────────────────
    doc.add_page_break()
    add_heading(doc, "6. Instrucciones de Ejecución", 1)
    add_separator(doc)

    add_heading(doc, "6.1 Prerrequisitos", 2)
    add_body(doc, "Instalar las dependencias necesarias (solo la primera vez):")
    add_code_block(doc, "pip install pypdf numpy scipy python-docx")

    add_heading(doc, "6.2 Iniciar la Interfaz Gráfica (Recomendado)", 2)
    add_body(doc,
        "Abrir una terminal, navegar a la carpeta Proyecto_RAG_UPAO y ejecutar el siguiente comando. "
        "La aplicación se abrirá automáticamente en el navegador web predeterminado en http://localhost:8080:")
    add_code_block(doc, "python Proyecto/app.py")

    add_heading(doc, "6.3 Uso por Línea de Comandos (CLI)", 2)
    add_body(doc, "Realizar una consulta directamente en la terminal:")
    add_code_block(doc, 'python Proyecto/main.py --query "Requisitos para reserva de matrícula" --index-file "index.pkl"')
    add_body(doc, "Obtener la respuesta en formato JSON estructurado:")
    add_code_block(doc, 'python Proyecto/main.py --query "Becas para pregrado" --index-file "index.pkl" --format json')

    add_heading(doc, "6.4 Reconstruir el Índice Manualmente", 2)
    add_body(doc, "Si se agregan nuevos PDFs a la carpeta de documentos, reconstruir la base vectorial con:")
    add_code_block(doc, 'python Proyecto/main.py --index --pdf-dir "../documentos UPAO" --index-file "index.pkl" --verbose')

    # ── 7. Test Cases ─────────────────────────────────────────────
    add_heading(doc, "7. Casos de Prueba Resueltos", 1)
    add_separator(doc)
    add_body(doc,
        "El sistema incluye una suite de pruebas de integración E2E con 52 casos de prueba (tests/test_e2e.py), "
        "organizados en 5 grupos funcionales:")

    test_data = [
        ("F1 – Indexación de Documentos", "10", "PASS",
         "Validación de rutas, re-indexación, detección de carpetas vacías, soporte de archivos simulados."),
        ("F2 – Consulta Semántica", "10", "PASS",
         "Búsquedas insensibles a acentos/mayúsculas, eliminación de stop-words, activación de fallback."),
        ("F3 – Citación de Fuentes", "10", "PASS",
         "Coherencia de citas: documento con extensión .pdf, número de página entero positivo, snippet no vacío."),
        ("F4 – Formato de Salida", "10", "PASS",
         "Formato JSON (Unicode escapado) y texto legible. Validación de estructura de claves query/answer/citations."),
        ("F5 – Robustez y Consultas Reales", "12", "PASS",
         "Consultas reales: reserva de matrícula, becas, traslados, grados. Resiliencia a inyecciones SQL/shell."),
    ]

    t = doc.add_table(rows=1, cols=4)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for cell, txt in zip(t.rows[0].cells, ["Grupo", "Tests", "Estado", "Descripción"]):
        set_cell_bg(cell, '0F2C59')
        r = cell.paragraphs[0].add_run(txt)
        r.bold = True; r.font.color.rgb = WHITE; r.font.name = 'Calibri'; r.font.size = Pt(10.5)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for name, n, status, desc in test_data:
        row = t.add_row().cells
        for cell, txt in zip(row, [name, n, status, desc]):
            cell.paragraphs[0].add_run(txt).font.name = 'Calibri'
            cell.paragraphs[0].runs[0].font.size = Pt(10)
            if txt == "PASS":
                cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(0x16, 0xA3, 0x4A)
                cell.paragraphs[0].runs[0].bold = True
            set_cell_border(cell)

    doc.add_paragraph()
    add_body(doc, "Resultado de la ejecución completa del test suite:", bold=True)
    add_code_block(doc, "Ran 52 tests in 101.919s\n\nOK")

    add_heading(doc, "7.1 Script de Verificación del Caso Principal", 2)
    add_body(doc,
        "El script verificar_reserva.py ejecuta la consulta «Requisitos para reserva de matrícula» "
        "de forma automatizada y valida que el sistema retorne una respuesta no vacía con citas al "
        "Reglamento de Estudios de Pregrado:")
    add_code_block(doc,
        "SUCCESS: Received non-empty answer (length: 506 characters).\n"
        "Found citation: 'Reglamento de Estudios de Pregrado (V4.6).pdf' on Page 2\n"
        "Found citation: 'Reglamento de Estudios de Pregrado (V4.3).pdf' on Page 17\n"
        "SUCCESS: Citation to 'Reglamento de Estudios de Pregrado' was found.\n"
        "=== Verification PASSED ==="
    )

    # ── 8. Future Work ────────────────────────────────────────────
    doc.add_page_break()
    add_heading(doc, "8. Propuesta de Desarrollo Futuro", 1)
    add_separator(doc)
    add_body(doc,
        "La implementación actual demuestra la viabilidad del sistema con tecnología offline y de código "
        "abierto. Como línea de desarrollo futuro se propone la evolución hacia un sistema RAG de mayor "
        "capacidad mediante las siguientes mejoras:")

    future = [
        ("Integración con LLM (Generación Real)",
         "Conectar el motor de recuperación a un Large Language Model (LLM) como Gemini, GPT-4 o un "
         "modelo local tipo Mistral/LLaMA para reemplazar la síntesis extractiva por generación auténtica."),
        ("Embeddings Semánticos",
         "Reemplazar TF-IDF por embeddings densos (ej. sentence-transformers o text-embedding-3-small) "
         "para capturar similitud semántica más allá de la coincidencia de términos exactos."),
        ("Base de Datos Vectorial",
         "Adoptar una base de datos vectorial dedicada (ChromaDB, FAISS, Weaviate) para soportar "
         "corpus más grandes con búsqueda aproximada de vecinos más cercanos (ANN)."),
        ("Interfaz Gráfica Completa",
         "Desarrollar una SPA (Single Page Application) con React o Vue.js, historial de conversación "
         "y autenticación para usuarios institucionales de la UPAO."),
        ("Integración con el Sistema de la UPAO",
         "Conectar el repositorio directamente con el sistema de gestión documental institucional "
         "para mantener los reglamentos siempre actualizados de forma automática."),
    ]
    for title, desc in future:
        add_heading(doc, f"• {title}", 3)
        add_body(doc, desc)

    # ── 9. Conclusions ────────────────────────────────────────────
    add_heading(doc, "9. Conclusiones", 1)
    add_separator(doc)
    add_bullet(doc,
        "Se implementó exitosamente un sistema RAG funcional, offline y sin costo de APIs, que "
        "permite consultar los reglamentos de la UPAO en lenguaje natural.",
        bold_prefix="✔ ")
    add_bullet(doc,
        "El motor de búsqueda TF-IDF + similitud de coseno demostró ser adecuado para el corpus "
        "de 19 documentos PDF institucionales, con tiempos de respuesta inferiores a 2 segundos.",
        bold_prefix="✔ ")
    add_bullet(doc,
        "La suite de 52 pruebas de integración E2E garantiza la correctitud y robustez del sistema "
        "ante consultas variadas, incluyendo casos de borde y entradas maliciosas.",
        bold_prefix="✔ ")
    add_bullet(doc,
        "La interfaz gráfica web proporciona una experiencia de usuario intuitiva, sin necesidad "
        "de conocimientos técnicos para realizar consultas.",
        bold_prefix="✔ ")
    add_bullet(doc,
        "El proyecto sienta las bases para una futura integración con LLMs y una base de datos "
        "vectorial de mayor escala como producto software institucional.",
        bold_prefix="✔ ")

    # Save
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    doc.save(OUTPUT_PATH)
    print(f"[OK] Informe generado exitosamente en:\n   {OUTPUT_PATH}")

if __name__ == "__main__":
    build_report()
