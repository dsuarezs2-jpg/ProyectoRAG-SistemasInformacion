# Test Infrastructure & Strategy - UPAO RAG System

This document outlines the testing strategy, feature inventory, methodology, and the list of test cases designed for the UPAO RAG (Retrieval-Augmented Generation) search system.

---

## 1. Testing Methodology

We employ an **opaque-box End-to-End (E2E)** testing approach. The test runner executes the application via command-line arguments using python sub-processes (`subprocess.run`). This guarantees that we validate:
1. **Interface Contract**: CLI arguments (`--query`, `--pdf-dir`, `--index-file`, `--format`, `--index`, `--verbose`) behave exactly as defined.
2. **Execution Flow**: Validates proper operating system exit codes (e.g., `0` for success, `1` for execution/validation errors, `2` for parameter errors).
3. **Format Serialization**: Verifies output schemas for standard plain text and structured JSON formats.
4. **Resiliency**: Validates boundary cases, invalid inputs, and security-oriented injection attempts without breaking the application.

---

## 2. Features Inventory

The test suite covers **5 primary features** of the RAG system:

| Feature ID | Feature Name | Description |
|------------|--------------|-------------|
| **F1**     | Document Indexing | Scanning the PDF source folder, reading documents, building the index, and writing database files. |
| **F2**     | Semantic Querying | Inputting search queries and matching relevant content from indexed regulations. |
| **F3**     | Citation Generation | Extracting citations containing document filenames, page numbers, and exact text snippets. |
| **F4**     | Formatting & Interface | Exporting responses to standard text or JSON formats and handling CLI commands (like `--help`). |
| **F5**     | Robustness & Real-world | Processing edge cases (empty strings, length limits, special characters, security injection patterns) and matching real-world query queries. |

---

## 3. Test Cases List (4-Tier Approach)

The test suite contains **52 distinct test cases** organized across the 4-tier model.

### Tier 1: Feature Coverage (Happy Path)
*Checks basic functionalities under normal parameters.*

1. `test_feature1_indexing_happy_path`: Indexes a directory containing a valid PDF file.
2. `test_feature1_indexing_reindex`: Overwrites an existing index file successfully during re-indexing.
3. `test_feature1_indexing_verbose`: Displays processing logs when `--verbose` is passed.
4. `test_feature1_indexing_creates_file`: Asserts that an index file is actually created on disk.
5. `test_feature2_querying_happy_path`: Validates a standard search query returns exit code `0`.
6. `test_feature3_citations_exist`: Verifies that the JSON output contains the `citations` list key.
7. `test_feature3_citations_document_format`: Checks that cited document names end with `.pdf`.
8. `test_feature3_citations_page_number_type`: Confirms cited page numbers are positive integers.
9. `test_feature3_citations_snippet_non_empty`: Confirms cited text snippets are non-empty strings.
10. `test_feature4_formatting_json_happy_path`: Verifies query runs with `--format json` successfully.
11. `test_feature4_formatting_text_happy_path`: Verifies query runs with `--format text` successfully.
12. `test_feature4_formatting_json_valid_syntax`: Confirms output is parser-valid JSON.
13. `test_feature4_formatting_json_structure_keys`: Asserts JSON schema includes `query`, `answer`, and `citations`.
14. `test_feature4_formatting_help_option`: Confirms `--help` prints usage instructions and exits `0`.
15. `test_feature4_formatting_verbose_query_output`: Confirms querying with `--verbose` flag works.

### Tier 2: Boundary & Edge Cases
*Tests handling of incorrect, empty, extreme, or unexpected inputs.*

16. `test_feature1_indexing_nonexistent_dir`: Fails cleanly if PDF folder does not exist.
17. `test_feature1_indexing_empty_dir`: Fails cleanly if PDF folder contains no PDF documents.
18. `test_feature1_indexing_is_file_not_dir`: Fails cleanly if PDF folder argument points to a file instead.
19. `test_feature1_indexing_invalid_permissions`: Fails cleanly when writing index to write-restricted/invalid paths.
20. `test_feature1_indexing_no_pdf_files`: Fails cleanly if directory contains text files but no PDFs.
21. `test_feature2_querying_case_insensitivity_upper`: Querying with uppercase still matches successfully.
22. `test_feature2_querying_case_insensitivity_mixed`: Querying with mixed-case letters matches successfully.
23. `test_feature2_querying_whitespace_padding`: Strips leading/trailing spaces before matching.
24. `test_feature2_querying_accents_and_accents_strip`: Normalizes Spanish characters (accents).
25. `test_feature2_querying_unrelated_fallback`: Returns a fallback answer for queries with no matching docs.
26. `test_feature2_querying_short_query`: Processes short single-word queries without errors.
27. `test_feature2_querying_with_special_accents`: Handles characters like `ü` or `ñ` in search terms.
28. `test_feature3_citations_fallback_citation`: Generates index-based fallback citation for mismatched queries.
29. `test_feature4_formatting_no_args_shows_help`: Runs CLI with no arguments, prints help, and exits `0`.
30. `test_feature4_formatting_invalid_option`: Runs CLI with unrecognized arguments and exits with a non-zero code.
31. `test_feature4_formatting_missing_query_flag`: Fails when query parameters are missing.
32. `test_feature5_robustness_empty_query`: Rejects empty queries `--query ""` with exit code `1`.
33. `test_feature5_robustness_spaces_only_query`: Rejects queries with only spaces with exit code `1`.
34. `test_feature5_robustness_extremely_long_query`: Rejects queries exceeding 2000 characters with exit code `1`.
35. `test_feature5_robustness_query_with_html_tags`: Sanitizes or parses query with HTML elements safely.
36. `test_feature5_robustness_query_with_sql_injection`: Sanitizes query strings containing SQL keywords.
37. `test_feature5_robustness_query_with_shell_chars`: Safely handles queries containing shell separator characters.

### Tier 3: Cross-Feature Combinations
*Validates workflows combining multiple features.*

38. `test_feature1_indexing_custom_index_path`: Indexes and creates parent folders of custom index files.
39. `test_feature2_querying_multi_word_query`: Searches multi-word terms matching multiple rules.
40. `test_feature2_querying_exact_match_priority`: Prioritizes terms like "traslado" to get the target answer.
41. `test_feature4_formatting_json_ensure_ascii_escapes`: Confirms JSON responses use safe ASCII encoding escapes for Unicode.
42. `test_feature5_robustness_auto_indexing`: Auto-indexes documents on-the-fly when index file is missing.
43. `test_feature5_robustness_missing_pdf_dir_and_no_index`: Rejects execution if both database and PDF sources are missing.

### Tier 4: Real-World Scenarios
*Checks correctness of outputs for key student queries and citations.*

44. `test_feature3_citations_matching_admission_reg`: Matches "traslados" to `Reglamento de Admisión.pdf`.
45. `test_feature3_citations_matching_pregrado_reg`: Matches "reserva de matrícula" to `Reglamento de Estudios de Pregrado (V4.6).pdf` (or `(V4.3).pdf`).
46. `test_feature3_citations_matching_becas_reg`: Matches "becas" to `Reglamento de Becas - Pregrado.pdf`.
47. `test_feature3_citations_matching_hostigamiento_reg`: Matches "hostigamiento sexual" to `Reglamento para la Prevención e Intervención en Casos de Hostigamiento Sexual.pdf`.
48. `test_feature3_citations_matching_grados_reg`: Matches "grados" to `Reglamento General de Grados y Títulos.pdf`.
49. `test_feature5_robustness_realworld_reserva`: Validates actual output text and pregrado citation for reservation queries.
50. `test_feature5_robustness_realworld_traslado`: Validates actual output text and admission citation for transfer queries.
51. `test_feature5_robustness_realworld_becas`: Validates actual output text and scholarship citation for scholarship queries.
52. `test_feature5_robustness_realworld_grados`: Validates actual output text and degrees citation for graduation queries.
