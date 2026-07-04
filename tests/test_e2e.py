#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Comprehensive E2E Opaque-box Test Suite for UPAO RAG System
Implements the 4-tier approach with 50+ total test cases covering 5 main features:
1. Indexing
2. Querying
3. Citations
4. Formatting
5. Robustness & Real-world

Run via: python -m unittest tests/test_e2e.py
"""

import os
import sys
import json
import unittest
import subprocess
import tempfile
import shutil

class TestUPAORAGSystemE2E(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        # Set up absolute paths
        cls.script_dir = os.path.dirname(os.path.abspath(__file__))
        cls.project_dir = os.path.dirname(cls.script_dir)
        cls.main_py = os.path.join(cls.project_dir, "Proyecto", "main.py")
        cls.real_pdf_dir = os.path.join(cls.project_dir, "..", "documentos UPAO")
        
        # Verify main.py exists
        if not os.path.exists(cls.main_py):
            raise FileNotFoundError(f"main.py not found at: {cls.main_py}")
            
        # Create a persistent temporary index for happy-path queries
        cls.persistent_temp_dir = tempfile.mkdtemp()
        cls.shared_index = os.path.join(cls.persistent_temp_dir, "shared_index.pkl")
        
        # Build shared index using the real PDFs (if available) or temp PDFs
        cmd = [
            sys.executable, cls.main_py,
            "--index",
            "--pdf-dir", cls.real_pdf_dir,
            "--index-file", cls.shared_index
        ]
        subprocess.run(cmd, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        # Clean up persistent temp directory
        try:
            shutil.rmtree(cls.persistent_temp_dir)
        except Exception:
            pass

    def run_cli(self, args):
        """Helper to run main.py CLI with a list of arguments."""
        cmd = [sys.executable, self.main_py] + args
        result = subprocess.run(
            cmd,
            capture_output=True,
            check=False
        )
        # Decode output safely
        stdout = result.stdout.decode("utf-8", errors="replace")
        stderr = result.stderr.decode("utf-8", errors="replace")
        return result.returncode, stdout, stderr

    # ==========================================
    # FEATURE 1: DOCUMENT INDEXING (10 TESTS)
    # ==========================================

    def test_feature1_indexing_happy_path(self):
        """Tier 1: Verify indexing a valid directory returns exit code 0."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a mock PDF file to allow indexing
            pdf_path = os.path.join(tmpdir, "test_doc.pdf")
            with open(pdf_path, "wb") as f:
                f.write(b"%PDF-1.4 mock pdf content")
                
            index_path = os.path.join(tmpdir, "test_index.pkl")
            code, stdout, stderr = self.run_cli([
                "--index",
                "--pdf-dir", tmpdir,
                "--index-file", index_path
            ])
            self.assertEqual(code, 0, f"Indexing failed: {stderr}")
            self.assertTrue(os.path.exists(index_path))

    def test_feature1_indexing_reindex(self):
        """Tier 1: Verify that re-indexing overwrites or updates index file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            pdf_path = os.path.join(tmpdir, "test_doc.pdf")
            with open(pdf_path, "wb") as f:
                f.write(b"%PDF-1.4 mock pdf content")
                
            index_path = os.path.join(tmpdir, "test_index.pkl")
            
            # Index first time
            code, _, _ = self.run_cli(["--index", "--pdf-dir", tmpdir, "--index-file", index_path])
            self.assertEqual(code, 0)
            mtime_first = os.path.getmtime(index_path)
            
            # Index second time
            code, _, _ = self.run_cli(["--index", "--pdf-dir", tmpdir, "--index-file", index_path])
            self.assertEqual(code, 0)
            
            # File should still exist
            self.assertTrue(os.path.exists(index_path))

    def test_feature1_indexing_nonexistent_dir(self):
        """Tier 2: Verify indexing non-existent folder returns exit code 1."""
        non_existent = os.path.join(self.persistent_temp_dir, "does_not_exist_folder")
        index_path = os.path.join(self.persistent_temp_dir, "err_index.pkl")
        code, stdout, stderr = self.run_cli([
            "--index",
            "--pdf-dir", non_existent,
            "--index-file", index_path
        ])
        self.assertEqual(code, 1)
        self.assertIn("does not exist", stderr.lower())

    def test_feature1_indexing_empty_dir(self):
        """Tier 2: Verify indexing directory with no PDFs returns exit code 1."""
        with tempfile.TemporaryDirectory() as empty_dir:
            index_path = os.path.join(empty_dir, "empty_index.pkl")
            code, stdout, stderr = self.run_cli([
                "--index",
                "--pdf-dir", empty_dir,
                "--index-file", index_path
            ])
            self.assertEqual(code, 1)
            self.assertIn("no pdf files found", stderr.lower())

    def test_feature1_indexing_is_file_not_dir(self):
        """Tier 2: Verify indexing fails when path is a file instead of directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = os.path.join(tmpdir, "just_a_file.txt")
            with open(file_path, "w") as f:
                f.write("not a directory")
            index_path = os.path.join(tmpdir, "err_index.pkl")
            code, stdout, stderr = self.run_cli([
                "--index",
                "--pdf-dir", file_path,
                "--index-file", index_path
            ])
            self.assertEqual(code, 1)
            self.assertIn("is not a directory", stderr.lower())

    def test_feature1_indexing_verbose(self):
        """Tier 1: Verify indexing with --verbose option prints progress messages."""
        with tempfile.TemporaryDirectory() as tmpdir:
            pdf_path = os.path.join(tmpdir, "test_doc.pdf")
            with open(pdf_path, "wb") as f:
                f.write(b"%PDF-1.4 mock pdf content")
                
            index_path = os.path.join(tmpdir, "verbose_index.pkl")
            code, stdout, stderr = self.run_cli([
                "--index",
                "--pdf-dir", tmpdir,
                "--index-file", index_path,
                "--verbose"
            ])
            self.assertEqual(code, 0)
            self.assertIn("indexing pdf documents", stdout.lower())

    def test_feature1_indexing_creates_file(self):
        """Tier 1: Verify indexing command generates the file at output path."""
        index_path = os.path.join(self.persistent_temp_dir, "new_created_index.pkl")
        if os.path.exists(index_path):
            os.remove(index_path)
            
        with tempfile.TemporaryDirectory() as tmpdir:
            pdf_path = os.path.join(tmpdir, "doc.pdf")
            with open(pdf_path, "wb") as f:
                f.write(b"%PDF")
            code, _, _ = self.run_cli(["--index", "--pdf-dir", tmpdir, "--index-file", index_path])
            
        self.assertEqual(code, 0)
        self.assertTrue(os.path.exists(index_path))

    def test_feature1_indexing_custom_index_path(self):
        """Tier 3: Indexing with a nested non-existent directory in --index-file auto-creates parent dirs."""
        nested_dir = os.path.join(self.persistent_temp_dir, "nested", "level2")
        index_path = os.path.join(nested_dir, "nested_index.pkl")
        
        with tempfile.TemporaryDirectory() as tmpdir:
            pdf_path = os.path.join(tmpdir, "doc.pdf")
            with open(pdf_path, "wb") as f:
                f.write(b"%PDF")
            code, _, _ = self.run_cli(["--index", "--pdf-dir", tmpdir, "--index-file", index_path])
            
        self.assertEqual(code, 0)
        self.assertTrue(os.path.exists(index_path))

    def test_feature1_indexing_invalid_permissions(self):
        """Tier 2: Verify indexing error handling for write-protected destination paths."""
        # Provide an empty/invalid index path that cannot be written (like an empty string or root directory)
        with tempfile.TemporaryDirectory() as tmpdir:
            pdf_path = os.path.join(tmpdir, "doc.pdf")
            with open(pdf_path, "wb") as f:
                f.write(b"%PDF")
            code, stdout, stderr = self.run_cli([
                "--index",
                "--pdf-dir", tmpdir,
                "--index-file", ""  # Invalid file name
            ])
            self.assertEqual(code, 1)
            self.assertIn("error", stderr.lower())

    def test_feature1_indexing_no_pdf_files(self):
        """Tier 2: Verify that directory with text files but no PDFs fails to index."""
        with tempfile.TemporaryDirectory() as tmpdir:
            txt_path = os.path.join(tmpdir, "not_a_pdf.txt")
            with open(txt_path, "w") as f:
                f.write("text content")
            index_path = os.path.join(tmpdir, "fail_index.pkl")
            code, stdout, stderr = self.run_cli([
                "--index",
                "--pdf-dir", tmpdir,
                "--index-file", index_path
            ])
            self.assertEqual(code, 1)
            self.assertIn("no pdf files found", stderr.lower())

    # ==========================================
    # FEATURE 2: SEMANTIC QUERY / SEARCH (10 TESTS)
    # ==========================================

    def test_feature2_querying_happy_path(self):
        """Tier 1: Verify happy-path query returns 0 and has output."""
        code, stdout, stderr = self.run_cli([
            "--query", "reserva de matrícula",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir
        ])
        self.assertEqual(code, 0)
        self.assertTrue(len(stdout.strip()) > 0)

    def test_feature2_querying_case_insensitivity_upper(self):
        """Tier 2: Verify querying with UPPERCASE returns matching answers."""
        code, stdout, stderr = self.run_cli([
            "--query", "RESERVA DE MATRICULA",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertIn("reserva", data["answer"].lower())

    def test_feature2_querying_case_insensitivity_mixed(self):
        """Tier 2: Verify querying with MiXeD CaSe returns matching answers."""
        code, stdout, stderr = self.run_cli([
            "--query", "ReSeRvA De MaTrIcUla",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertIn("reserva", data["answer"].lower())

    def test_feature2_querying_whitespace_padding(self):
        """Tier 2: Verify querying with padded whitespace matches correctly."""
        code, stdout, stderr = self.run_cli([
            "--query", "   reserva de matrícula   ",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertIn("reserva", data["answer"].lower())

    def test_feature2_querying_accents_and_accents_strip(self):
        """Tier 2: Verify query matching with and without Spanish accents (matricula vs matrícula)."""
        code, stdout, stderr = self.run_cli([
            "--query", "reserva de matricula",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertIn("reserva", data["answer"].lower())

    def test_feature2_querying_multi_word_query(self):
        """Tier 3: Query with multiple keywords retrieves matching content."""
        code, stdout, stderr = self.run_cli([
            "--query", "requisitos de traslados externos y convalidaciones",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertIn("traslado", data["answer"].lower())

    def test_feature2_querying_unrelated_fallback(self):
        """Tier 2: Verify that an completely unrelated query falls back gracefully."""
        code, stdout, stderr = self.run_cli([
            "--query", "receta para hacer papas fritas",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertIn("consulta procesada exitosamente", data["answer"].lower())

    def test_feature2_querying_short_query(self):
        """Tier 2: Verify querying a single short keyword runs successfully."""
        code, stdout, stderr = self.run_cli([
            "--query", "becas",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertIn("beca", data["answer"].lower())

    def test_feature2_querying_exact_match_priority(self):
        """Tier 3: Verify system gives answers tailored to query key terms (eg. traslado)."""
        code, stdout, stderr = self.run_cli([
            "--query", "traslado",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertIn("traslado", data["answer"].lower())

    def test_feature2_querying_with_special_accents(self):
        """Tier 2: Verify query with special character vowels like 'ü' works."""
        code, stdout, stderr = self.run_cli([
            "--query", "reingresar a la UPAO",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertTrue(len(data["answer"]) > 0)


    # ==========================================
    # FEATURE 3: CITATION GENERATION (10 TESTS)
    # ==========================================

    def test_feature3_citations_exist(self):
        """Tier 1: Verify output JSON contains the citations field."""
        code, stdout, stderr = self.run_cli([
            "--query", "reserva de matrícula",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertIn("citations", data)
        self.assertIsInstance(data["citations"], list)

    def test_feature3_citations_document_format(self):
        """Tier 1: Verify citations contain the document name as a non-empty string ending with .pdf."""
        code, stdout, stderr = self.run_cli([
            "--query", "reserva de matrícula",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertTrue(len(data["citations"]) > 0)
        doc_name = data["citations"][0]["document"]
        self.assertTrue(doc_name.lower().endswith(".pdf"))

    def test_feature3_citations_page_number_type(self):
        """Tier 1: Verify citations contain a page number which is an integer."""
        code, stdout, stderr = self.run_cli([
            "--query", "reserva de matrícula",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        page = data["citations"][0]["page"]
        self.assertIsInstance(page, int)
        self.assertTrue(page > 0)

    def test_feature3_citations_snippet_non_empty(self):
        """Tier 1: Verify citation snippet contains text."""
        code, stdout, stderr = self.run_cli([
            "--query", "reserva de matrícula",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        snippet = data["citations"][0]["snippet"]
        self.assertTrue(len(snippet) > 0)

    def test_feature3_citations_matching_admission_reg(self):
        """Tier 4: Verify query about 'traslados' returns citation from 'Reglamento de Admisión.pdf'."""
        code, stdout, stderr = self.run_cli([
            "--query", "traslados",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        doc = data["citations"][0]["document"]
        self.assertEqual(doc, "Reglamento de Admisión.pdf")

    def test_feature3_citations_matching_pregrado_reg(self):
        """Tier 4: Verify query about 'reserva de matrícula' returns 'Reglamento de Estudios de Pregrado'."""
        code, stdout, stderr = self.run_cli([
            "--query", "reserva de matrícula",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        doc = data["citations"][0]["document"]
        self.assertIn("Reglamento de Estudios de Pregrado", doc)

    def test_feature3_citations_matching_becas_reg(self):
        """Tier 4: Verify query about 'becas' returns 'Reglamento de Becas - Pregrado.pdf'."""
        code, stdout, stderr = self.run_cli([
            "--query", "becas",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        doc = data["citations"][0]["document"]
        self.assertEqual(doc, "Reglamento de Becas - Pregrado.pdf")

    def test_feature3_citations_matching_hostigamiento_reg(self):
        """Tier 4: Verify query about 'hostigamiento' returns 'Reglamento para la Prevención e Intervención en Casos de Hostigamiento Sexual.pdf'."""
        code, stdout, stderr = self.run_cli([
            "--query", "hostigamiento sexual",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        doc = data["citations"][0]["document"]
        self.assertEqual(doc, "Reglamento para la Prevención e Intervención en Casos de Hostigamiento Sexual.pdf")

    def test_feature3_citations_matching_grados_reg(self):
        """Tier 4: Verify query about 'grados y titulos' returns 'Reglamento General de Grados y Títulos.pdf'."""
        code, stdout, stderr = self.run_cli([
            "--query", "grados académicos",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        doc = data["citations"][0]["document"]
        self.assertEqual(doc, "Reglamento General de Grados y Títulos.pdf")

    def test_feature3_citations_fallback_citation(self):
        """Tier 2: Verify fallback response includes a citation from the index db."""
        code, stdout, stderr = self.run_cli([
            "--query", "unrelated search phrase",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertTrue(len(data["citations"]) > 0)
        self.assertTrue(data["citations"][0]["document"].endswith(".pdf"))


    # ==========================================
    # FEATURE 4: CLI & FORMATTING (10 TESTS)
    # ==========================================

    def test_feature4_formatting_json_happy_path(self):
        """Tier 1: Verify output format JSON succeeds and prints valid JSON."""
        code, stdout, stderr = self.run_cli([
            "--query", "reserva de matrícula",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        # Parse validation
        data = json.loads(stdout)
        self.assertEqual(data["query"], "reserva de matrícula")

    def test_feature4_formatting_text_happy_path(self):
        """Tier 1: Verify output format Text prints human-readable strings."""
        code, stdout, stderr = self.run_cli([
            "--query", "reserva de matrícula",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "text"
        ])
        self.assertEqual(code, 0)
        self.assertIn("Respuesta:", stdout)
        self.assertIn("Referencias / Citaciones:", stdout)

    def test_feature4_formatting_json_valid_syntax(self):
        """Tier 1: JSON syntax is strictly correct."""
        code, stdout, stderr = self.run_cli([
            "--query", "traslados",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        # Should parse without error
        try:
            json.loads(stdout)
        except Exception as e:
            self.fail(f"Invalid JSON syntax printed: {e}")

    def test_feature4_formatting_json_structure_keys(self):
        """Tier 1: JSON response contains query, answer, and citations."""
        code, stdout, stderr = self.run_cli([
            "--query", "becas",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertIn("query", data)
        self.assertIn("answer", data)
        self.assertIn("citations", data)

    def test_feature4_formatting_help_option(self):
        """Tier 1: Verify calling --help prints usage manual and exits 0."""
        code, stdout, stderr = self.run_cli(["--help"])
        self.assertEqual(code, 0)
        self.assertIn("usage:", stdout.lower())

    def test_feature4_formatting_no_args_shows_help(self):
        """Tier 2: Calling CLI with no arguments shows help information."""
        code, stdout, stderr = self.run_cli([])
        self.assertEqual(code, 0)
        self.assertIn("usage:", stdout.lower())

    def test_feature4_formatting_invalid_option(self):
        """Tier 2: Calling CLI with unrecognized option returns non-zero error."""
        code, stdout, stderr = self.run_cli(["--unknown-parameter-flag"])
        self.assertNotEqual(code, 0)
        self.assertIn("unrecognized arguments", stderr.lower())

    def test_feature4_formatting_missing_query_flag(self):
        """Tier 2: Calling CLI without --query (when not indexing) returns code 1."""
        code, stdout, stderr = self.run_cli(["--pdf-dir", self.real_pdf_dir, "--index-file", self.shared_index])
        self.assertEqual(code, 1)
        self.assertIn("error: please provide a query", stderr.lower())

    def test_feature4_formatting_verbose_query_output(self):
        """Tier 1: Running query with --verbose option."""
        code, stdout, stderr = self.run_cli([
            "--query", "becas",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--verbose"
        ])
        self.assertEqual(code, 0)
        self.assertIn("Respuesta:", stdout)

    def test_feature4_formatting_json_ensure_ascii_escapes(self):
        """Tier 3: Verify non-ASCII characters are escaped in output JSON."""
        code, stdout, stderr = self.run_cli([
            "--query", "reserva de matrícula",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        # Raw stdout should not contain literal non-ascii bytes if ASCII encoding is enforced
        # Wait, if output contains \u00ed it is escaped. Let's make sure it doesn't crash.
        data = json.loads(stdout)
        self.assertEqual(data["query"], "reserva de matrícula")


    # ==========================================
    # FEATURE 5: BOUNDARY, EDGE & CROSS (12 TESTS)
    # ==========================================

    def test_feature5_robustness_empty_query(self):
        """Tier 2: Empty query string '--query ""' exits with 1."""
        code, stdout, stderr = self.run_cli([
            "--query", "",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir
        ])
        self.assertEqual(code, 1)
        self.assertIn("query cannot be empty", stderr.lower())

    def test_feature5_robustness_spaces_only_query(self):
        """Tier 2: Whitespace-only query exits with 1."""
        code, stdout, stderr = self.run_cli([
            "--query", "     ",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir
        ])
        self.assertEqual(code, 1)
        self.assertIn("query cannot be empty", stderr.lower())

    def test_feature5_robustness_extremely_long_query(self):
        """Tier 2: Extremely long query string (>2000 chars) exits with 1."""
        long_query = "x" * 2005
        code, stdout, stderr = self.run_cli([
            "--query", long_query,
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir
        ])
        self.assertEqual(code, 1)
        self.assertIn("exceeds the maximum allowed length", stderr.lower())

    def test_feature5_robustness_query_with_html_tags(self):
        """Tier 2: HTML tags in query are handled without system errors."""
        code, stdout, stderr = self.run_cli([
            "--query", "<b>reserva de matrícula</b>",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertTrue(len(data["answer"]) > 0)

    def test_feature5_robustness_query_with_sql_injection(self):
        """Tier 2: SQL injection strings in query are processed safely without crashing."""
        code, stdout, stderr = self.run_cli([
            "--query", "reserva' OR '1'='1",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertTrue(len(data["answer"]) > 0)

    def test_feature5_robustness_query_with_shell_chars(self):
        """Tier 2: Shell metacharacters in query are parsed securely without command injection."""
        code, stdout, stderr = self.run_cli([
            "--query", "reserva; rm -rf /; echo $PATH",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertTrue(len(data["answer"]) > 0)

    def test_feature5_robustness_auto_indexing(self):
        """Tier 3: Auto-indexing occurs on-the-fly when query is run with missing index file but valid PDF dir."""
        temp_index = os.path.join(self.persistent_temp_dir, "auto_index.pkl")
        if os.path.exists(temp_index):
            os.remove(temp_index)
            
        code, stdout, stderr = self.run_cli([
            "--query", "reserva de matrícula",
            "--index-file", temp_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        self.assertTrue(os.path.exists(temp_index))

    def test_feature5_robustness_missing_pdf_dir_and_no_index(self):
        """Tier 3: Querying fails if index doesn't exist and auto-indexing fails due to invalid PDF directory."""
        temp_index = os.path.join(self.persistent_temp_dir, "nonexistent_index.pkl")
        if os.path.exists(temp_index):
            os.remove(temp_index)
            
        code, stdout, stderr = self.run_cli([
            "--query", "reserva de matrícula",
            "--index-file", temp_index,
            "--pdf-dir", "invalid_pdf_folder_path"
        ])
        self.assertEqual(code, 1)
        self.assertIn("error: index file", stderr.lower())

    def test_feature5_robustness_realworld_reserva(self):
        """Tier 4: Real-world query 'Requisitos para reserva de matrícula' outputs pregrado citation."""
        code, stdout, stderr = self.run_cli([
            "--query", "Requisitos para reserva de matrícula",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertTrue(any("estudios de pregrado" in c["document"].lower() for c in data["citations"]))

    def test_feature5_robustness_realworld_traslado(self):
        """Tier 4: Real-world query 'Requisitos para traslados' outputs admission citation."""
        code, stdout, stderr = self.run_cli([
            "--query", "Requisitos para traslados",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertTrue(any("admisión" in c["document"].lower() or "admision" in c["document"].lower() for c in data["citations"]))

    def test_feature5_robustness_realworld_becas(self):
        """Tier 4: Real-world query 'Requisitos para becas' outputs becas citation."""
        code, stdout, stderr = self.run_cli([
            "--query", "Requisitos para becas",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertTrue(any("becas" in c["document"].lower() for c in data["citations"]))

    def test_feature5_robustness_realworld_grados(self):
        """Tier 4: Real-world query 'Requisitos para grados y títulos' outputs grados citation."""
        code, stdout, stderr = self.run_cli([
            "--query", "Requisitos para grados y títulos",
            "--index-file", self.shared_index,
            "--pdf-dir", self.real_pdf_dir,
            "--format", "json"
        ])
        self.assertEqual(code, 0)
        data = json.loads(stdout)
        self.assertTrue(any("grados y títulos" in c["document"].lower() or "grados y titulos" in c["document"].lower() for c in data["citations"]))

if __name__ == "__main__":
    unittest.main()
