#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Verification Script for UPAO RAG System
Runs the query: "Requisitos para reserva de matrícula"
Verifies:
1. System returns a non-empty response.
2. Response includes a citation to a PDF document (e.g., "Reglamento de Estudios de Pregrado").
Exit code is 0 on success, non-zero on failure.
"""

import subprocess
import sys
import os
import json

def main():
    print("=== Running UPAO RAG System Verification ===")
    
    # Define paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    main_py = os.path.join(script_dir, "Proyecto", "main.py")
    pdf_dir = os.path.join(script_dir, "..", "documentos UPAO")
    index_file = os.path.join(script_dir, "index.pkl")
    
    query = "Requisitos para reserva de matrícula"
    print(f"Query: '{query}'")
    print(f"Executing: python {main_py}")
    
    # Build command
    cmd = [
        sys.executable,
        main_py,
        "--query", query,
        "--pdf-dir", pdf_dir,
        "--index-file", index_file,
        "--format", "json"
    ]
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            check=False
        )
        stdout = result.stdout.decode("utf-8", errors="replace")
        stderr = result.stderr.decode("utf-8", errors="replace")
    except Exception as e:
        print(f"Error executing sub-process: {e}", file=sys.stderr)
        return 1

    # Check exit code
    if result.returncode != 0:
        print(f"FAIL: main.py exited with non-zero code {result.returncode}", file=sys.stderr)
        print(f"Stderr: {stderr}", file=sys.stderr)
        print(f"Stdout: {stdout}", file=sys.stderr)
        return 1

    # Parse stdout
    output = stdout.strip()
    if not output:
        print("FAIL: The output was completely empty.", file=sys.stderr)
        return 1
    
    print("\n--- Raw CLI Output ---")
    print(output)
    print("----------------------\n")
    
    try:
        data = json.loads(output)
    except json.JSONDecodeError as e:
        print(f"FAIL: Output is not valid JSON. Error: {e}", file=sys.stderr)
        print(f"Raw Output:\n{output}", file=sys.stderr)
        return 1

    # Verify answers and citations
    answer = data.get("answer", "")
    citations = data.get("citations", [])
    
    if not answer.strip():
        print("FAIL: The 'answer' field is empty.", file=sys.stderr)
        return 1
        
    print(f"SUCCESS: Received non-empty answer (length: {len(answer)} characters).")

    # Check citations
    citation_found = False
    citation_text = "Reglamento de Estudios de Pregrado"
    
    for citation in citations:
        doc_name = citation.get("document", "")
        print(f"Found citation: '{doc_name}' on Page {citation.get('page')}")
        if citation_text.lower() in doc_name.lower():
            citation_found = True
            
    if citation_found:
        print(f"SUCCESS: Citation to '{citation_text}' was found.")
        print("=== Verification PASSED ===")
        return 0
    else:
        print(f"FAIL: No citation matching '{citation_text}' was found in output.", file=sys.stderr)
        print("=== Verification FAILED ===")
        return 1

if __name__ == "__main__":
    sys.exit(main())
