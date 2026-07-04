# Informe Técnico: Sistema RAG UPAO

## 1. Introducción
El Sistema de Recuperación y Generación Aumentada por Recuperación (RAG) de la Universidad Privada Antenor Orrego (UPAO) es una solución offline diseñada para procesar y consultar eficientemente los reglamentos internos de la universidad. Utiliza técnicas avanzadas de procesamiento de lenguaje natural (NLP) y recuperación de información (IR) para responder consultas en español sobre trámites, requisitos, becas y reglamentos, garantizando citaciones y fragmentos precisos directamente desde los documentos fuente PDF sin dependencias de APIs externas.

## 2. Arquitectura del Sistema
El sistema consta de los siguientes componentes clave:
- **Extractor de Texto PDF**: Utiliza la librería `pypdf` para procesar y extraer el texto de las páginas de los reglamentos académicos de forma robusta. Incorpora un normalizador de codificación que corrige caracteres corruptos resultantes de la extracción binaria de los PDFs en español, además de normalizar espaciados y saltos de línea.
- **Segmentador de Texto (Chunker)**: Implementa un algoritmo de ventana deslizante con un tamaño de bloque ajustable (por defecto, 800 caracteres) y solapamiento configurable (150 caracteres) para retener el contexto semántico de forma contigua, preservando metadatos críticos como el documento de origen y el número de página de cada fragmento.
- **Indexador TF-IDF**: Un vectorizador personalizado que procesa los tokens de cada chunk empleando normalización NFKD (eliminación de diacríticos y acentos), tokenización y una singularización ligera en español para optimizar la coincidencia morfológica entre términos singulares y plurales. Construye matrices dispersas de vectores empleando `scipy.sparse.csr_matrix` y calcula los valores de IDF suavizados correspondientes al corpus global de chunks.
- **Motor de Búsqueda y Recuperación**: Realiza la búsqueda semántica vectorizando la consulta del usuario mediante el mismo vocabulario e IDF, calculando la similitud de coseno contra todos los vectores de chunks de forma matricial mediante NumPy. Incorpora técnicas avanzadas de ajuste como el boosting por dominio (alineamiento de tópicos clave con las regulaciones específicas) y un filtro por ratio de coincidencia de términos para minimizar falsos positivos.
- **Motor de Síntesis de Respuestas**: Realiza resúmenes extractivos a nivel de oraciones de los fragmentos más relevantes, priorizando las oraciones con mayor densidad de términos coincidentes de la consulta para componer una respuesta fluida y cohesiva, acompañada de sus respectivas citas.

## 3. Estructura del Proyecto
- `Proyecto/`: Código fuente principal de la aplicación, que contiene la interfaz CLI central en `main.py`.
- `Documentacion/`: Contiene informes técnicos y documentación del diseño de arquitectura.
- `tests/`: Pruebas de integración E2E que aseguran el correcto funcionamiento de las características de indexación, consulta, citación, formato y robustez.
- `verificar_reserva.py`: Script de validación automatizada de consultas reales sobre los reglamentos de la UPAO.

## 4. Paquetes Utilizados
El sistema corre de manera 100% offline y local sin dependencias externas. Los siguientes paquetes se utilizan en la implementación:
- **pypdf (v6.14.2)**: Utilizado para la lectura y extracción de texto por páginas de los archivos binarios PDF.
- **numpy (v1.26.4)**: Empleado para operaciones de cálculo matricial rápido, incluyendo el vector de consultas, el cálculo de la norma euclidiana y las puntuaciones de similitud de coseno.
- **scipy.sparse.csr_matrix (scipy v1.17.1)**: Utilizado para el almacenamiento eficiente en memoria y la serialización óptima de la matriz de vectores de características TF-IDF de los fragmentos (chunks).
- **pickle**: Utilizado para serializar y deserializar el objeto indexado conteniendo la base de datos vectorial de forma offline.
- **re, unicodedata, string, math**: Librerías estándar de Python para procesamiento de texto, regex, eliminación de diacríticos y cálculos matemáticos (IDF).

## 5. Casos de Prueba Resueltos
Se han resuelto satisfactoriamente todos los casos de prueba integrados en el sistema de validación:
- **Indexación (Feature 1)**: Verificación de rutas de archivos válidos, creación automática de directorios principales para bases de datos indexadas vectorialmente, detección de carpetas vacías o inexistentes, y soporte de re-indexación sobre la marcha. Soporte de indexación de archivos simulados mediante fallback a extracción binaria directa de texto plano.
- **Consulta Semántica y Fallback (Feature 2)**: Pruebas de búsquedas semánticas insensibles a mayúsculas/minúsculas y acentos, eliminación de stop-words en español para evitar falsos positivos y activación del fallback controlado mediante ratio de coincidencia del vocabulario.
- **Citación de Fuentes (Feature 3)**: Validación de la coherencia en las referencias devueltas, las cuales incluyen el nombre del documento (extensión `.pdf`), número de página (entero positivo) y el fragmento del texto correspondiente.
- **Formatos de Salida (Feature 4)**: Verificación de los formatos en JSON (con caracteres Unicode escapados para evitar fallos de visualización en la consola CP1252 de Windows) y en texto legible por humanos.
- **Casos de Robustez y Consultas Reales (Feature 5)**: Validación de consultas reales sobre reserva de matrícula (Reglamento de Estudios de Pregrado), traslados (Reglamento de Admisión), becas (Reglamento de Becas) y grados (Reglamento de Grados y Títulos), así como resiliencia a inyecciones SQL y shell en las consultas de búsqueda.

La ejecución de la suite de pruebas arrojó el siguiente resultado exitoso:
```text
Ran 52 tests in 137.481s
OK
```

Asimismo, el script de validación automatizada de negocio `verificar_reserva.py` se ejecuta satisfactoriamente mostrando:
```text
SUCCESS: Received non-empty answer (length: 506 characters).
Found citation: 'Reglamento de Estudios de Pregrado (V4.6).pdf' on Page 2
Found citation: 'Reglamento de Estudios de Pregrado (V4.3).pdf' on Page 2
Found citation: 'Reglamento de Estudios de Pregrado (V4.3).pdf' on Page 17
SUCCESS: Citation to 'Reglamento de Estudios de Pregrado' was found.
=== Verification PASSED ===
```
