#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
UPAO RAG Graphical User Interface (GUI) Server
Launches a local web application with a premium UPAO-branded interface.
No third-party packages required (uses built-in http.server and webbrowser).
"""

import os
import sys
import json
import urllib.parse
import subprocess
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
import socket

# Get absolute paths to resources
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
MAIN_PY = os.path.join(SCRIPT_DIR, "main.py")
INDEX_FILE = os.path.join(PROJECT_DIR, "index.pkl")
# On Render, PDFs live beside the repo root; locally they are in ../documentos UPAO
PDF_DIR = os.environ.get("PDF_DIR", os.path.join(PROJECT_DIR, "..", "documentos UPAO"))
# Render injects PORT; fall back to 8080 for local use
PORT = int(os.environ.get("PORT", 8080))

HTML_CONTENT = """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Asistente RAG - Reglamentos UPAO</title>
    <!-- Google Fonts: Inter & Outfit -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    
    <style>
        :root {
            --primary: #0F2C59;
            --primary-light: #1A3E72;
            --accent: #FFC436;
            --accent-hover: #F0B01F;
            --bg-gradient: linear-gradient(135deg, #f5f7fa 0%, #e4e8f0 100%);
            --card-bg: rgba(255, 255, 255, 0.9);
            --text-dark: #1E293B;
            --text-muted: #64748B;
            --border: #E2E8F0;
            --shadow: 0 10px 30px rgba(15, 44, 89, 0.08);
            --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: 'Inter', sans-serif;
            background: var(--bg-gradient);
            color: var(--text-dark);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 2rem 1rem;
        }

        .container {
            width: 100%;
            max-width: 850px;
            display: flex;
            flex-direction: column;
            gap: 2rem;
        }

        /* Hero Header */
        header {
            text-align: center;
            margin-bottom: 0.5rem;
            animation: fadeInDown 0.6s ease-out;
        }

        .brand-badge {
            background-color: var(--primary);
            color: white;
            padding: 0.4rem 1.2rem;
            border-radius: 50px;
            font-size: 0.85rem;
            font-weight: 600;
            letter-spacing: 1px;
            display: inline-block;
            margin-bottom: 1rem;
            box-shadow: 0 4px 10px rgba(15, 44, 89, 0.2);
            text-transform: uppercase;
        }

        h1 {
            font-family: 'Outfit', sans-serif;
            color: var(--primary);
            font-size: 2.25rem;
            font-weight: 800;
            margin-bottom: 0.5rem;
            letter-spacing: -0.5px;
        }

        header p {
            color: var(--text-muted);
            font-size: 1rem;
            font-weight: 400;
        }

        /* Search Section Card */
        .search-card {
            background: var(--card-bg);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.8);
            border-radius: 24px;
            padding: 2.2rem;
            box-shadow: var(--shadow);
            display: flex;
            flex-direction: column;
            gap: 1.2rem;
            animation: fadeInUp 0.6s ease-out 0.1s both;
        }

        .search-box {
            position: relative;
            display: flex;
            gap: 0.75rem;
        }

        .search-input-wrapper {
            position: relative;
            flex-grow: 1;
        }

        .search-input-wrapper svg {
            position: absolute;
            left: 1.25rem;
            top: 50%;
            transform: translateY(-50%);
            width: 1.25rem;
            height: 1.25rem;
            fill: none;
            stroke: var(--text-muted);
            stroke-width: 2;
            pointer-events: none;
            transition: var(--transition);
        }

        .search-input {
            width: 100%;
            padding: 1.15rem 1.25rem 1.15rem 3.2rem;
            font-size: 1.05rem;
            font-family: inherit;
            border: 2px solid var(--border);
            border-radius: 16px;
            outline: none;
            background: white;
            transition: var(--transition);
            color: var(--text-dark);
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.02);
        }

        .search-input:focus {
            border-color: var(--primary);
            box-shadow: 0 0 0 4px rgba(15, 44, 89, 0.1);
        }

        .search-input:focus + svg {
            stroke: var(--primary);
        }

        .search-btn {
            background: var(--primary);
            color: white;
            border: none;
            padding: 0 1.8rem;
            font-size: 1.05rem;
            font-family: inherit;
            font-weight: 600;
            border-radius: 16px;
            cursor: pointer;
            transition: var(--transition);
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            box-shadow: 0 4px 12px rgba(15, 44, 89, 0.15);
        }

        .search-btn:hover {
            background: var(--primary-light);
            transform: translateY(-1px);
            box-shadow: 0 6px 15px rgba(15, 44, 89, 0.25);
        }

        .search-btn:active {
            transform: translateY(1px);
        }

        /* Suggestions */
        .suggestions {
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
        }

        .suggestions span {
            font-size: 0.85rem;
            font-weight: 600;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .suggestion-list {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }

        .suggestion-chip {
            background: rgba(15, 44, 89, 0.05);
            color: var(--primary-light);
            border: 1px solid rgba(15, 44, 89, 0.08);
            padding: 0.5rem 1rem;
            border-radius: 12px;
            font-size: 0.85rem;
            font-weight: 500;
            cursor: pointer;
            transition: var(--transition);
            user-select: none;
        }

        .suggestion-chip:hover {
            background: var(--primary);
            color: white;
            border-color: var(--primary);
            transform: translateY(-1px);
        }

        /* State views */
        .status-container {
            display: none;
            align-items: center;
            justify-content: center;
            gap: 0.75rem;
            padding: 1.5rem;
            background: var(--card-bg);
            border-radius: 16px;
            border: 1px solid var(--border);
            box-shadow: var(--shadow);
            animation: fadeIn 0.4s ease-out;
        }

        .spinner {
            width: 1.5rem;
            height: 1.5rem;
            border: 3px solid rgba(15, 44, 89, 0.1);
            border-top: 3px solid var(--primary);
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }

        .status-text {
            font-size: 0.95rem;
            color: var(--text-dark);
            font-weight: 500;
        }

        /* Results Display Card */
        .result-card {
            display: none;
            background: var(--card-bg);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.8);
            border-radius: 24px;
            padding: 2.2rem;
            box-shadow: var(--shadow);
            flex-direction: column;
            gap: 1.8rem;
            animation: fadeInUp 0.6s ease-out both;
        }

        .result-section h3 {
            font-family: 'Outfit', sans-serif;
            color: var(--primary);
            font-size: 1.3rem;
            font-weight: 700;
            margin-bottom: 0.75rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .result-section h3 svg {
            width: 1.35rem;
            height: 1.35rem;
            fill: none;
            stroke: var(--primary);
            stroke-width: 2;
        }

        .answer-text {
            font-size: 1.05rem;
            line-height: 1.65;
            color: var(--text-dark);
            background: white;
            padding: 1.5rem;
            border-radius: 16px;
            border: 1px solid var(--border);
            box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.01);
            white-space: pre-line;
        }

        /* Citations list */
        .citations-list {
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }

        .citation-item {
            background: white;
            border: 1px solid var(--border);
            border-left: 5px solid var(--accent);
            border-radius: 14px;
            padding: 1.25rem;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.02);
            transition: var(--transition);
        }

        .citation-item:hover {
            transform: translateX(4px);
            box-shadow: 0 6px 12px rgba(15, 44, 89, 0.06);
            border-left-color: var(--primary);
        }

        .citation-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.75rem;
            flex-wrap: wrap;
            gap: 0.5rem;
        }

        .doc-title-wrapper {
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .doc-title-wrapper svg {
            width: 1.2rem;
            height: 1.2rem;
            fill: none;
            stroke: #EF4444; /* PDF red */
            stroke-width: 2;
        }

        .doc-title {
            font-weight: 600;
            color: var(--primary-light);
            font-size: 0.95rem;
        }

        .page-badge {
            background: #F1F5F9;
            color: var(--text-muted);
            padding: 0.25rem 0.75rem;
            border-radius: 50px;
            font-size: 0.8rem;
            font-weight: 600;
        }

        .citation-snippet {
            font-size: 0.9rem;
            line-height: 1.55;
            color: var(--text-muted);
            background: #F8FAFC;
            padding: 0.85rem 1rem;
            border-radius: 10px;
            border-left: 3px solid #CBD5E1;
            font-style: italic;
        }

        /* Footer */
        footer {
            text-align: center;
            color: var(--text-muted);
            font-size: 0.8rem;
            margin-top: auto;
            padding-top: 3rem;
            animation: fadeIn 0.8s ease-out;
        }

        footer a {
            color: var(--primary);
            text-decoration: none;
            font-weight: 500;
        }

        footer a:hover {
            text-decoration: underline;
        }

        /* Animations */
        @keyframes spin {
            100% { transform: rotate(360deg); }
        }
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        @keyframes fadeInDown {
            from { opacity: 0; transform: translateY(-20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes fadeInUp {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Hero Header -->
        <header>
            <div class="brand-badge">Repositorio UPAO</div>
            <h1>Buscador Inteligente</h1>
            <p>Encuentra información al instante en los reglamentos de la universidad mediante RAG</p>
        </header>

        <!-- Search Input Card -->
        <div class="search-card">
            <div class="search-box">
                <div class="search-input-wrapper">
                    <input type="text" id="query-input" class="search-input" placeholder="Ej: Requisitos para reserva de matrícula..." autocomplete="off">
                    <svg viewBox="0 0 24 24">
                        <circle cx="11" cy="11" r="8"></circle>
                        <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
                    </svg>
                </div>
                <button id="search-btn" class="search-btn">
                    <span>Consultar</span>
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                        <line x1="5" y1="12" x2="19" y2="12"></line>
                        <polyline points="12 5 19 12 12 19"></polyline>
                    </svg>
                </button>
            </div>

            <!-- Suggestions -->
            <div class="suggestions">
                <span>Preguntas Frecuentes</span>
                <div class="suggestion-list">
                    <div class="suggestion-chip">Requisitos para reserva de matrícula</div>
                    <div class="suggestion-chip">Becas para estudiantes de pregrado</div>
                    <div class="suggestion-chip">Requisitos de traslado externo</div>
                    <div class="suggestion-chip">Reglamento de hostigamiento sexual</div>
                </div>
            </div>
        </div>

        <!-- Loading view -->
        <div id="status-card" class="status-container">
            <div class="spinner"></div>
            <div id="status-text" class="status-text">Analizando reglamentos en segundo plano...</div>
        </div>

        <!-- Result View Card -->
        <div id="result-card" class="result-card">
            <!-- Synthesized Answer -->
            <div class="result-section">
                <h3>
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                    </svg>
                    Respuesta Sintetizada
                </h3>
                <div id="answer" class="answer-text"></div>
            </div>

            <!-- Citations -->
            <div class="result-section">
                <h3>
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                        <polyline points="14 2 14 8 20 8"></polyline>
                        <line x1="16" y1="13" x2="8" y2="13"></line>
                        <line x1="16" y1="17" x2="8" y2="17"></line>
                        <polyline points="10 9 9 9 8 9"></polyline>
                    </svg>
                    Referencias y Citas de Origen
                </h3>
                <div id="citations" class="citations-list"></div>
            </div>
        </div>

        <!-- Footer -->
        <footer>
            Proyecto RAG Local &bull; Universidad Privada Antenor Orrego &bull; <a href="/informe" target="_blank">Ver Informe Técnico</a>
        </footer>
    </div>

    <script>
        const queryInput = document.getElementById('query-input');
        const searchBtn = document.getElementById('search-btn');
        const statusCard = document.getElementById('status-card');
        const statusText = document.getElementById('status-text');
        const resultCard = document.getElementById('result-card');
        const answerDiv = document.getElementById('answer');
        const citationsDiv = document.getElementById('citations');

        // Trigger search on button click
        searchBtn.addEventListener('click', performSearch);

        // Trigger search on enter press
        queryInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') {
                performSearch();
            }
        });

        // Set suggestion clicks
        document.querySelectorAll('.suggestion-chip').forEach(chip => {
            chip.addEventListener('click', () => {
                queryInput.value = chip.textContent;
                performSearch();
            });
        });

        async function performSearch() {
            const query = queryInput.value.trim();
            if (!query) return;

            // Update UI State
            statusCard.style.display = 'flex';
            statusText.textContent = `Buscando en los reglamentos: "${query}"...`;
            resultCard.style.display = 'none';

            try {
                const response = await fetch(`/api/query?q=${encodeURIComponent(query)}`);
                if (!response.ok) {
                    throw new Error('Error al procesar la búsqueda por el servidor local.');
                }
                const data = await response.json();

                // Build Answer
                answerDiv.textContent = data.answer || "No se ha podido sintetizar una respuesta.";

                // Build Citations
                citationsDiv.innerHTML = '';
                if (data.citations && data.citations.length > 0) {
                    data.citations.forEach(cit => {
                        const citItem = document.createElement('div');
                        citItem.className = 'citation-item';

                        citItem.innerHTML = `
                            <div class="citation-header">
                                <div class="doc-title-wrapper">
                                    <svg viewBox="0 0 24 24">
                                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                                        <polyline points="14 2 14 8 20 8"></polyline>
                                    </svg>
                                    <span class="doc-title">${cit.document}</span>
                                </div>
                                <span class="page-badge">Página ${cit.page}</span>
                            </div>
                            <div class="citation-snippet">"${cit.snippet}"</div>
                        `;
                        citationsDiv.appendChild(citItem);
                    });
                } else {
                    citationsDiv.innerHTML = '<div style="color: var(--text-muted); font-size: 0.9rem; font-style: italic;">No se encontraron referencias específicas en el repositorio.</div>';
                }

                // Show Results
                statusCard.style.display = 'none';
                resultCard.style.display = 'flex';
                resultCard.scrollIntoView({ behavior: 'smooth' });

            } catch (error) {
                console.error(error);
                statusText.textContent = `Error: ${error.message}`;
                const spinner = statusCard.querySelector('.spinner');
                if (spinner) spinner.style.display = 'none';
            }
        }
    </script>
</body>
</html>
"""

class RAGGUIHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Suppress server logging to keep CLI neat
        pass

    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        
        # Serves Main HTML interface
        if parsed_url.path == "/" or parsed_url.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_CONTENT.encode("utf-8"))
            return

        # Serves the Technical Report markdown raw
        elif parsed_url.path == "/informe" or parsed_url.path == "/informe_tecnico.md":
            report_path = os.path.join(PROJECT_DIR, "Documentacion", "informe_tecnico.md")
            if os.path.exists(report_path):
                self.send_response(200)
                self.send_header("Content-Type", "text/markdown; charset=utf-8")
                self.end_headers()
                with open(report_path, "r", encoding="utf-8") as f:
                    self.wfile.write(f.read().encode("utf-8"))
            else:
                self.send_error(404, "Technical report file not found.")
            return

        # API Query Endpoint
        elif parsed_url.path == "/api/query":
            params = urllib.parse.parse_qs(parsed_url.query)
            query = params.get("q", [""])[0]
            
            if not query.strip():
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Query parameter 'q' is missing or empty"}).encode("utf-8"))
                return

            # Execute main.py via subprocess to extract JSON formatted RAG output
            cmd = [
                sys.executable,
                MAIN_PY,
                "--query", query,
                "--index-file", INDEX_FILE,
                "--pdf-dir", PDF_DIR,
                "--format", "json"
            ]

            try:
                result = subprocess.run(cmd, capture_output=True, check=False)
                stdout = result.stdout.decode("utf-8", errors="replace").strip()
                
                # Try parsing JSON output
                try:
                    data = json.loads(stdout)
                    self.send_response(200)
                except json.JSONDecodeError:
                    # In case of stdout contamination, wrap raw output
                    data = {
                        "query": query,
                        "answer": stdout if stdout else "Error en la ejecución del motor RAG.",
                        "citations": []
                    }
                    self.send_response(500)
            except Exception as e:
                data = {
                    "query": query,
                    "answer": f"Error del sistema: {str(e)}",
                    "citations": []
                }
                self.send_response(500)

            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))
            return

        # Static file serve fallback (404)
        else:
            self.send_error(404, "Page not found.")

def find_free_port(start_port=8080):
    port = start_port
    while port < 65535:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("", port))
                return port
            except OSError:
                port += 1
    return 8080

def main():
    print("ASISTENTE DE BUSQUEDA ACADEMICA UPAO (RAG)")
    print(f"Puerto: {PORT}")

    # Auto-build index on startup if not present (needed on fresh Render deploy)
    if not os.path.exists(INDEX_FILE):
        print("Index not found. Building index from PDFs...")
        if os.path.exists(PDF_DIR) and os.path.isdir(PDF_DIR):
            result = subprocess.run(
                [sys.executable, MAIN_PY,
                 "--index",
                 "--pdf-dir", PDF_DIR,
                 "--index-file", INDEX_FILE,
                 "--verbose"],
                capture_output=False
            )
            if result.returncode != 0:
                print("WARNING: Index build failed. Queries may not work.", file=sys.stderr)
            else:
                print("Index built successfully.")
        else:
            print(f"WARNING: PDF directory '{PDF_DIR}' not found. Set PDF_DIR env var.", file=sys.stderr)

    # Bind to 0.0.0.0 so Render can reach the port
    server_address = ("0.0.0.0", PORT)

    try:
        httpd = HTTPServer(server_address, RAGGUIHandler)
    except Exception as e:
        print(f"Error starting web server: {e}", file=sys.stderr)
        return 1

    print(f"Server running on http://0.0.0.0:{PORT}/")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("Server stopped.")

    return 0

if __name__ == "__main__":
    sys.exit(main())
