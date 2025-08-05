#!/usr/bin/env python3
"""
Comprehensive Document Processor
Extract text, figures, and tables from various document formats using PyMuPDF.
Supports text extraction to markdown, figure extraction to PNG, and table extraction to CSV.
"""

import fitz  # PyMuPDF
import os
import sys
import csv
import re
from typing import List, Optional, Tuple, Dict, Any
from pathlib import Path
import mimetypes

# Supported file extensions based on PyMuPDF feature matrix
SUPPORTED_EXTENSIONS = {
    '.pdf': 'PDF',
    '.xps': 'XPS',
    '.epub': 'EPUB',
    '.mobi': 'MOBI',
    '.fb2': 'FB2',
    '.cbz': 'CBZ',
    '.html': 'HTML',
    '.htm': 'HTML',
    '.xml': 'XML',
    '.svg': 'SVG',
    '.png': 'PNG',
    '.jpg': 'JPEG',
    '.jpeg': 'JPEG',
    '.tiff': 'TIFF',
    '.tif': 'TIFF',
    '.bmp': 'BMP',
    '.gif': 'GIF',
    '.webp': 'WEBP'
}


def get_file_extension(filepath: str) -> str:
    """Get the file extension and validate it's supported."""
    _, ext = os.path.splitext(filepath.lower())
    return ext


def is_supported_format(filepath: str) -> bool:
    """Check if the file format is supported by PyMuPDF."""
    ext = get_file_extension(filepath)
    return ext in SUPPORTED_EXTENSIONS


def get_format_name(filepath: str) -> str:
    """Get the format name for a given file."""
    ext = get_file_extension(filepath)
    return SUPPORTED_EXTENSIONS.get(ext, "Unknown format")


def extract_text_to_markdown(doc: fitz.Document, output_file: str) -> bool:
    """Extract text from document and save as markdown."""
    try:
        markdown_content = []
        markdown_content.append("# Document Text Extraction\n\n")

        for page_num in range(doc.page_count):
            page = doc[page_num]

            # Extract text in natural reading order
            text = page.get_text("text")

            if text.strip():
                markdown_content.append(f"## Page {page_num + 1}\n\n")
                markdown_content.append(text)
                markdown_content.append("\n\n")

        # Write to markdown file
        with open(output_file, 'w', encoding='utf-8') as f:
            f.writelines(markdown_content)

        print(f"✓ Text extracted to: {output_file}")
        return True

    except Exception as e:
        print(f"✗ Error extracting text: {e}")
        return False


def extract_figures_to_png(doc: fitz.Document, page_numbers: List[int], output_dir: str) -> int:
    """Extract figures from specified pages and save as PNG."""
    extracted_count = 0

    try:
        for page_num in page_numbers:
            if page_num < 0 or page_num >= doc.page_count:
                print(f"⚠️  Page {page_num + 1} is out of range, skipping...")
                continue

            page = doc[page_num]
            print(f"\nProcessing page {page_num + 1}...")

            # Extract embedded images
            image_list = page.get_images()
            if image_list:
                print(f"  Found {len(image_list)} embedded image(s)")

                for img_index, img in enumerate(image_list):
                    try:
                        xref = img[0]
                        pix = fitz.Pixmap(doc, xref)

                        # Skip images with alpha channel for PNG
                        if pix.alpha:
                            print(
                                f"    Skipping image {img_index + 1} (has alpha channel)")
                            pix = None
                            continue

                        # Create filename
                        img_filename = f"page{page_num + 1}_image{img_index + 1}_{pix.width}x{pix.height}.png"
                        img_path = os.path.join(output_dir, img_filename)

                        # Save the image
                        pix.save(img_path)
                        extracted_count += 1
                        print(f"    ✓ Saved: {img_filename}")

                        # Free pixmap resources
                        pix = None

                    except Exception as e:
                        print(
                            f"    ✗ Error extracting image {img_index + 1}: {e}")

            # Extract graphics (rasterized page content)
            try:
                # Create a pixmap of the entire page
                mat = fitz.Matrix(2, 2)  # 2x zoom for better quality
                pix = page.get_pixmap(matrix=mat)

                # Create filename
                graphics_filename = f"page{page_num + 1}_graphics_{pix.width}x{pix.height}.png"
                graphics_path = os.path.join(output_dir, graphics_filename)

                # Save the graphics
                pix.save(graphics_path)
                extracted_count += 1
                print(f"  ✓ Saved graphics: {graphics_filename}")

                # Free pixmap resources
                pix = None

            except Exception as e:
                print(f"  ✗ Error extracting graphics: {e}")

    except Exception as e:
        print(f"✗ Error during figure extraction: {e}")

    return extracted_count


def detect_tables_in_text(text: str) -> List[List[str]]:
    """Enhanced table detection based on text patterns."""
    tables = []
    lines = text.split('\n')
    current_table = []

    for line in lines:
        # Look for patterns that might indicate table rows
        # Enhanced detection for various table formats
        # Tabs, multiple spaces, commas, semicolons, or pipes
        if re.search(r'\t|  +|,|;|\|', line):
            # Split by common delimiters
            if '\t' in line:
                row = line.split('\t')
            # Multiple comma-separated values
            elif ',' in line and len(line.split(',')) > 2:
                row = line.split(',')
            # Multiple semicolon-separated values
            elif ';' in line and len(line.split(';')) > 2:
                row = line.split(';')
            # Multiple pipe-separated values
            elif '|' in line and len(line.split('|')) > 2:
                row = line.split('|')
            else:
                # Split by multiple spaces (at least 2 spaces)
                row = re.split(r'  +', line)

            # Clean up the row
            row = [cell.strip() for cell in row if cell.strip()]
            if len(row) > 1:  # At least 2 columns to be considered a table row
                current_table.append(row)
        elif current_table:
            # End of table
            if len(current_table) > 1:  # At least header + one row
                tables.append(current_table)
            current_table = []

    # Don't forget the last table
    if current_table and len(current_table) > 1:
        tables.append(current_table)

    return tables


def extract_tables_to_csv(doc: fitz.Document, page_numbers: List[int], output_dir: str) -> int:
    """Extract tables from specified pages and save as CSV using multiple detection methods."""
    extracted_count = 0

    try:
        for page_num in page_numbers:
            if page_num < 0 or page_num >= doc.page_count:
                print(f"⚠️  Page {page_num + 1} is out of range, skipping...")
                continue

            page = doc[page_num]
            print(f"\nProcessing page {page_num + 1} for tables...")

            # Method 1: Use PyMuPDF's built-in table extraction
            tables_found = 0

            try:
                # Extract tables using PyMuPDF's table finder
                table_finder = page.find_tables()

                if table_finder:
                    # Get the tables from the finder
                    tables = table_finder.tables

                    if tables:
                        print(
                            f"  Found {len(tables)} table(s) using PyMuPDF table finder")

                        for table_index, table in enumerate(tables):
                            try:
                                # Create CSV filename
                                csv_filename = f"page{page_num + 1}_table{table_index + 1}_pymupdf.csv"
                                csv_path = os.path.join(
                                    output_dir, csv_filename)

                                # Clean the table data
                                cleaned_table = clean_table_data_enhanced(
                                    table.extract())
                                cleaned_table = merge_split_cells_enhanced(
                                    cleaned_table)
                                cleaned_table = merge_partial_words_enhanced(
                                    cleaned_table)
                                cleaned_table = fix_line_break_artifacts_enhanced(
                                    cleaned_table)

                                # Write table to CSV
                                with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
                                    writer = csv.writer(csvfile)
                                    writer.writerows(cleaned_table)

                                extracted_count += 1
                                tables_found += 1
                                print(
                                    f"    ✓ Saved table: {csv_filename} ({len(cleaned_table)} rows)")

                            except Exception as e:
                                print(
                                    f"    ✗ Error saving table {table_index + 1}: {e}")
                    else:
                        print(f"  No tables found using PyMuPDF table finder")
                else:
                    print(f"  No table finder available")

            except Exception as e:
                print(f"  ✗ Error with PyMuPDF table finder: {e}")

            # Method 2: Extract text and try to detect tables in text
            if tables_found == 0:
                print(f"  Trying text-based table detection...")
                text = page.get_text("text")

                if text.strip():
                    print(f"  Extracted {len(text)} characters of text")

                    # Detect tables in the text using advanced method
                    tables = detect_tables_advanced(text)

                    if tables:
                        print(
                            f"  Found {len(tables)} potential table(s) in text")

                        for table_index, table in enumerate(tables):
                            try:
                                # Create CSV filename
                                csv_filename = f"page{page_num + 1}_table{table_index + 1}_text.csv"
                                csv_path = os.path.join(
                                    output_dir, csv_filename)

                                # Write table to CSV
                                with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
                                    writer = csv.writer(csvfile)
                                    writer.writerows(table)

                                extracted_count += 1
                                tables_found += 1
                                print(
                                    f"    ✓ Saved table: {csv_filename} ({len(table)} rows)")

                            except Exception as e:
                                print(
                                    f"    ✗ Error saving table {table_index + 1}: {e}")
                    else:
                        print(f"  No tables detected in text")
                else:
                    print(f"  No text found on page {page_num + 1}")

            # Method 3: Try to extract tables from HTML-like structure
            if tables_found == 0:
                print(f"  Trying HTML-based table detection...")
                try:
                    # Get text in HTML-like format
                    html_text = page.get_text("html")

                    if html_text:
                        # Look for table-like structures in HTML
                        tables = detect_tables_in_html(html_text)

                        if tables:
                            print(
                                f"  Found {len(tables)} potential table(s) in HTML structure")

                            for table_index, table in enumerate(tables):
                                try:
                                    # Create CSV filename
                                    csv_filename = f"page{page_num + 1}_table{table_index + 1}_html.csv"
                                    csv_path = os.path.join(
                                        output_dir, csv_filename)

                                    # Write table to CSV
                                    with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
                                        writer = csv.writer(csvfile)
                                        writer.writerows(table)

                                    extracted_count += 1
                                    tables_found += 1
                                    print(
                                        f"    ✓ Saved table: {csv_filename} ({len(table)} rows)")

                                except Exception as e:
                                    print(
                                        f"    ✗ Error saving table {table_index + 1}: {e}")
                        else:
                            print(f"  No tables detected in HTML structure")

                except Exception as e:
                    print(f"  ✗ Error with HTML-based detection: {e}")

            # Method 4: Try to detect tables using text blocks and positioning
            if tables_found == 0:
                print(f"  Trying text block analysis for table detection...")
                try:
                    # Get text blocks with their positions
                    blocks = page.get_text("dict")

                    if blocks and "blocks" in blocks:
                        tables = detect_tables_from_blocks(blocks["blocks"])

                        if tables:
                            print(
                                f"  Found {len(tables)} potential table(s) using text block analysis")

                            for table_index, table in enumerate(tables):
                                try:
                                    # Create CSV filename
                                    csv_filename = f"page{page_num + 1}_table{table_index + 1}_blocks.csv"
                                    csv_path = os.path.join(
                                        output_dir, csv_filename)

                                    # Write table to CSV
                                    with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
                                        writer = csv.writer(csvfile)
                                        writer.writerows(table)

                                    extracted_count += 1
                                    tables_found += 1
                                    print(
                                        f"    ✓ Saved table: {csv_filename} ({len(table)} rows)")

                                except Exception as e:
                                    print(
                                        f"    ✗ Error saving table {table_index + 1}: {e}")
                        else:
                            print(f"  No tables detected using text block analysis")

                except Exception as e:
                    print(f"  ✗ Error with text block analysis: {e}")

            if tables_found == 0:
                print(
                    f"  No tables found on page {page_num + 1} using any method")
                print(f"    (Tables may be rendered as images or have complex layouts)")
                print(
                    f"    Consider using OCR tools for better table extraction from complex layouts)")

    except Exception as e:
        print(f"✗ Error during table extraction: {e}")

    return extracted_count


def detect_tables_in_html(html_text: str) -> List[List[str]]:
    """Detect tables in HTML-like text structure."""
    tables = []

    # Look for patterns that might indicate table structures
    lines = html_text.split('\n')
    current_table = []
    in_table = False

    for line in lines:
        # Look for table-like patterns
        if re.search(r'<table|class="table"|border|cellpadding|cellspacing', line, re.IGNORECASE):
            in_table = True
            current_table = []
        elif re.search(r'</table>', line, re.IGNORECASE):
            in_table = False
            if current_table and len(current_table) > 1:
                tables.append(current_table)
            current_table = []
        elif in_table and re.search(r'<tr|</tr>', line, re.IGNORECASE):
            # Extract text between tags
            text_content = re.sub(r'<[^>]+>', '', line).strip()
            if text_content:
                # Split by common delimiters
                cells = re.split(r'\s{2,}|\t|,|;', text_content)
                cells = [cell.strip() for cell in cells if cell.strip()]
                if cells:
                    current_table.append(cells)

    return tables


def detect_tables_from_blocks(blocks: List[Dict]) -> List[List[str]]:
    """Detect tables in text blocks using positioning and text content."""
    tables = []
    current_table = []
    in_table = False

    for block in blocks:
        # Check if the block is a table-like structure
        if block.get("bbox") and block.get("lines"):
            # Simple check for common table-like patterns
            if any(re.search(r'<table|class="table"|border|cellpadding|cellspacing', line.get("spans", [])[0].get("text", ""), re.IGNORECASE) for line in block["lines"]):
                in_table = True
                current_table = []
            elif in_table and any(re.search(r'</table>', line.get("spans", [])[0].get("text", ""), re.IGNORECASE) for line in block["lines"]):
                in_table = False
                if current_table and len(current_table) > 1:
                    tables.append(current_table)
                current_table = []

        # If inside a table, add lines to the current table
        if in_table:
            for line in block["lines"]:
                text_content = line.get("spans", [])[0].get("text", "")
                if text_content:
                    # Simple cell detection (split by common delimiters)
                    cells = re.split(r'\s{2,}|\t|,|;', text_content)
                    cells = [cell.strip() for cell in cells if cell.strip()]
                    if cells:
                        current_table.append(cells)

    # Don't forget the last table
    if current_table and len(current_table) > 1:
        tables.append(current_table)

    return tables


def detect_tables_advanced(text: str) -> List[List[str]]:
    """Advanced table detection using multiple heuristics."""
    tables = []
    lines = text.split('\n')
    current_table = []

    # Look for table indicators
    table_indicators = [
        r'\|\s*[^|]+\s*\|',  # Pipe-separated content
        r'\t+',              # Tab-separated content
        r'[^,]+,[^,]+,[^,]+',  # Comma-separated with at least 3 columns
        r'[^;]+;[^;]+;[^;]+',  # Semicolon-separated with at least 3 columns
    ]

    consecutive_table_rows = 0
    min_table_rows = 2  # At least 2 rows to be considered a table

    for line in lines:
        line = line.strip()
        if not line:
            # Empty line might indicate end of table
            if consecutive_table_rows >= min_table_rows:
                if current_table:
                    tables.append(current_table)
                    current_table = []
            consecutive_table_rows = 0
            continue

        # Check if this line looks like a table row
        is_table_row = False
        for pattern in table_indicators:
            if re.search(pattern, line):
                is_table_row = True
                break

        # Additional check for aligned text (multiple spaces between words)
        if not is_table_row and re.search(r'\S+\s{3,}\S+', line):
            # Split by multiple spaces
            parts = re.split(r'\s{3,}', line)
            if len(parts) >= 2:
                is_table_row = True

        if is_table_row:
            consecutive_table_rows += 1

            # Parse the row
            if '|' in line:
                # Pipe-separated
                row = [cell.strip()
                       for cell in line.split('|') if cell.strip()]
            elif '\t' in line:
                # Tab-separated
                row = [cell.strip()
                       for cell in line.split('\t') if cell.strip()]
            elif ',' in line and len(line.split(',')) >= 3:
                # Comma-separated
                row = [cell.strip()
                       for cell in line.split(',') if cell.strip()]
            elif ';' in line and len(line.split(';')) >= 3:
                # Semicolon-separated
                row = [cell.strip()
                       for cell in line.split(';') if cell.strip()]
            else:
                # Space-separated (multiple spaces)
                row = [cell.strip()
                       for cell in re.split(r'\s{2,}', line) if cell.strip()]

            if len(row) >= 2:  # At least 2 columns
                current_table.append(row)
        else:
            # Not a table row
            if consecutive_table_rows >= min_table_rows:
                if current_table:
                    tables.append(current_table)
                    current_table = []
            consecutive_table_rows = 0

    # Don't forget the last table
    if consecutive_table_rows >= min_table_rows and current_table:
        tables.append(current_table)

    return tables


def clean_table_data_enhanced(table: List[List[str]]) -> List[List[str]]:
    """Enhanced cleaning function with better pattern recognition and artifact removal."""
    cleaned_table = []

    for row in table:
        cleaned_row = []
        for cell in row:
            # Handle None values and other edge cases
            if cell is None:
                continue

            # Convert to string if needed
            cell_str = str(cell) if cell is not None else ""

            # Remove common artifacts
            cleaned_cell = cell_str.strip()

            # Remove quotes at the beginning and end
            if cleaned_cell.startswith('"') and cleaned_cell.endswith('"'):
                cleaned_cell = cleaned_cell[1:-1]

            # Remove cells that are just punctuation or artifacts
            if cleaned_cell in ['', ' ', '  ', '   ']:
                continue

            # Enhanced artifact removal - more comprehensive list
            isolated_chars = ['F', 'o', 'r', 'e', 'i', 'w', 'O', 'l', 'y', 'n', 'g',
                              't', 'a', 's', 'd', 'h', 'u', 'c', 'm', 'p', 'v', 'k', 'j', 'x', 'q', 'z']
            if len(cleaned_cell) == 1 and cleaned_cell in isolated_chars:
                continue

            # Remove cells that are just single characters followed by newlines
            if '\n' in cleaned_cell and len(cleaned_cell.strip()) <= 2:
                continue

            # Remove cells that are just numbers or percentages without context
            if re.match(r'^[\d\s\.%]+$', cleaned_cell) and len(cleaned_cell.strip()) <= 5:
                continue

            cleaned_row.append(cleaned_cell)

        # Only add rows that have meaningful content
        if cleaned_row and any(cell.strip() for cell in cleaned_row):
            cleaned_table.append(cleaned_row)

    return cleaned_table


def merge_split_cells_enhanced(table: List[List[str]]) -> List[List[str]]:
    """Enhanced merge function with better pattern recognition for split words."""
    if not table:
        return table

    merged_table = []

    for row in table:
        merged_row = []
        i = 0
        while i < len(row):
            cell = row[i]

            # Handle None values
            if cell is None:
                i += 1
                continue

            cell_str = str(cell).strip()

            # Enhanced pattern recognition for split words
            should_merge = False

            # Check for common split patterns
            if len(cell_str) <= 3 and i + 1 < len(row) and row[i + 1] is not None:
                next_cell = str(row[i + 1]).strip()

                # Pattern 1: Single letters that are likely part of words
                if len(cell_str) == 1 and cell_str.isalpha() and len(next_cell) <= 4:
                    should_merge = True

                # Pattern 2: Short fragments followed by short fragments
                elif len(cell_str) <= 2 and len(next_cell) <= 3:
                    # Don't merge if next cell starts with numbers, brackets, or common separators
                    if not next_cell.startswith(('(', '[', '{', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '-', '+', '=')):
                        should_merge = True

                # Pattern 3: Handle specific known splits like "F\no\nMale" -> "Female"
                elif cell_str in ['F', 'o', 'r', 'e', 'i', 'w', 'O', 'l', 'y'] and len(next_cell) <= 4:
                    should_merge = True

            if should_merge:
                # Merge with next cell
                next_cell = str(row[i + 1]).strip()
                merged_cell = cell_str + next_cell  # No space for character-level merges
                merged_row.append(merged_cell)
                i += 2  # Skip the next cell since we merged it
            else:
                merged_row.append(cell_str)
                i += 1

        if merged_row:
            merged_table.append(merged_row)

    return merged_table


def merge_partial_words_enhanced(table: List[List[str]]) -> List[List[str]]:
    """Enhanced function to merge cells that contain partial words with better pattern recognition."""
    if not table:
        return table

    merged_table = []

    for row in table:
        merged_row = []
        i = 0
        while i < len(row):
            cell = row[i].strip()

            # Enhanced pattern recognition for partial words
            should_merge = False

            if i + 1 < len(row) and cell and row[i + 1].strip():
                next_cell = row[i + 1].strip()

                # Pattern 1: Very short cells (1-2 chars) followed by short cells
                if len(cell) <= 2 and len(next_cell) <= 4:
                    # Don't merge if next cell starts with numbers, brackets, or separators
                    if not next_cell.startswith(('(', '[', '{', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '-', '+', '=')):
                        should_merge = True

                # Pattern 2: Handle specific known word splits
                common_splits = {
                    'F': 'emale', 'o': 'ther', 'r': 'elapse', 'e': 'thnicity',
                    'i': 'nfection', 'w': 'hite', 'O': 'verall', 'l': 'evel',
                    'y': 'ear', 'n': 'umber', 'g': 'roup', 't': 'ype'
                }

                if cell in common_splits and next_cell.startswith(common_splits[cell]):
                    should_merge = True

            if should_merge:
                # Merge with next cell
                next_cell = row[i + 1].strip()
                merged_cell = cell + next_cell  # No space for word-level merges
                merged_row.append(merged_cell)
                i += 2  # Skip the next cell since we merged it
            else:
                merged_row.append(cell)
                i += 1

        if merged_row:
            merged_table.append(merged_row)

    return merged_table


def fix_line_break_artifacts(table: List[List[str]]) -> List[List[str]]:
    """Fix common line break artifacts in table cells."""
    if not table:
        return table

    fixed_table = []

    for row in table:
        fixed_row = []
        for cell in row:
            if cell is None:
                continue

            cell_str = str(cell).strip()

            # Fix common line break patterns
            # Pattern: "F\no\nMale" -> "Female"
            if '\n' in cell_str:
                # Remove newlines and merge characters
                lines = cell_str.split('\n')
                cleaned_lines = [line.strip()
                                 for line in lines if line.strip()]

                if len(cleaned_lines) >= 2:
                    # Try to reconstruct words from fragments
                    reconstructed = ''.join(cleaned_lines)

                    # Common word reconstructions
                    word_fixes = {
                        'Female': ['F', 'emale'],
                        'Male': ['M', 'ale'],
                        'Female': ['F', 'o', 'Male'],
                        'Primary': ['P', 'rimary'],
                        'Autosomal': ['A', 'utosomal'],
                        'Dominant': ['D', 'ominant'],
                        'Polycystic': ['P', 'olycystic'],
                        'Kidney': ['K', 'idney'],
                        'Ethnicity': ['E', 'thnicity'],
                        'Black': ['B', 'lack'],
                        'Caribbean': ['C', 'aribbean'],
                        'White': ['W', 'hite'],
                        'Other': ['O', 'ther'],
                        'Medical': ['M', 'edical'],
                        'comorbidities': ['c', 'omorbidities'],
                        'Immunosuppression': ['I', 'mmunosuppression'],
                        'Malignancy': ['M', 'alignancy'],
                        'Diabetes': ['D', 'iabetes'],
                        'Mellitus': ['M', 'ellitus'],
                        'High': ['H', 'igh'],
                        'blood': ['b', 'lood'],
                        'pressure': ['p', 'ressure'],
                        'Overall': ['O', 'verall'],
                        'UK': ['U', 'K'],
                        'ITA': ['I', 'T', 'A'],
                        'AVF': ['A', 'V', 'F'],
                        'creation': ['c', 'reation'],
                        'Non': ['N', 'on'],
                        'Kidney': ['K', 'idney'],
                        'transplantation': ['t', 'ransplantation'],
                        'Surgery': ['S', 'urgery'],
                        'refused': ['r', 'efused'],
                        'Unfavourable': ['U', 'nfavourable'],
                        'anatomy': ['a', 'natomy'],
                        'Infective': ['I', 'nfective'],
                        'complications': ['c', 'omplications'],
                        'Relapses': ['R', 'elapses'],
                        'GRAM+': ['G', 'R', 'A', 'M', '+'],
                        'GRAM-': ['G', 'R', 'A', 'M', '-'],
                        'CVC': ['C', 'V', 'C'],
                        'removal': ['r', 'emoval'],
                        'replacement': ['r', 'eplacement']
                    }

                    # Try to match reconstructed word with known patterns
                    for correct_word, fragments in word_fixes.items():
                        if reconstructed.lower() == ''.join(fragments).lower():
                            reconstructed = correct_word
                            break

                    cell_str = reconstructed
                else:
                    # If no meaningful reconstruction, just join without spaces
                    cell_str = ''.join(cleaned_lines)

            fixed_row.append(cell_str)

        if fixed_row:
            fixed_table.append(fixed_row)

    return fixed_table


def fix_line_break_artifacts_enhanced(table: List[List[str]]) -> List[List[str]]:
    """Enhanced function to fix common line break artifacts in table cells with better pattern recognition."""
    if not table:
        return table

    fixed_table = []

    for row in table:
        fixed_row = []
        for cell in row:
            if cell is None:
                continue

            cell_str = str(cell).strip()

            # Fix common line break patterns
            if '\n' in cell_str:
                # Remove newlines and merge characters
                lines = cell_str.split('\n')
                cleaned_lines = [line.strip()
                                 for line in lines if line.strip()]

                if len(cleaned_lines) >= 2:
                    # Try to reconstruct words from fragments
                    reconstructed = ''.join(cleaned_lines)

                    # Enhanced word reconstructions with more patterns
                    word_fixes = {
                        'Female': ['F', 'emale'],
                        'Male': ['M', 'ale'],
                        'Female': ['F', 'o', 'Male'],
                        'Primary': ['P', 'rimary'],
                        'Autosomal': ['A', 'utosomal'],
                        'Dominant': ['D', 'ominant'],
                        'Polycystic': ['P', 'olycystic'],
                        'Kidney': ['K', 'idney'],
                        'Ethnicity': ['E', 'thnicity'],
                        'Black': ['B', 'lack'],
                        'Caribbean': ['C', 'aribbean'],
                        'White': ['W', 'hite'],
                        'Other': ['O', 'ther'],
                        'Medical': ['M', 'edical'],
                        'comorbidities': ['c', 'omorbidities'],
                        'Immunosuppression': ['I', 'mmunosuppression'],
                        'Malignancy': ['M', 'alignancy'],
                        'Diabetes': ['D', 'iabetes'],
                        'Mellitus': ['M', 'ellitus'],
                        'High': ['H', 'igh'],
                        'blood': ['b', 'lood'],
                        'pressure': ['p', 'ressure'],
                        'Overall': ['O', 'verall'],
                        'UK': ['U', 'K'],
                        'ITA': ['I', 'T', 'A'],
                        'AVF': ['A', 'V', 'F'],
                        'creation': ['c', 'reation'],
                        'Non': ['N', 'on'],
                        'Kidney': ['K', 'idney'],
                        'transplantation': ['t', 'ransplantation'],
                        'Surgery': ['S', 'urgery'],
                        'refused': ['r', 'efused'],
                        'Unfavourable': ['U', 'nfavourable'],
                        'anatomy': ['a', 'natomy'],
                        'Infective': ['I', 'nfective'],
                        'complications': ['c', 'omplications'],
                        'Relapses': ['R', 'elapses'],
                        'GRAM+': ['G', 'R', 'A', 'M', '+'],
                        'GRAM-': ['G', 'R', 'A', 'M', '-'],
                        'CVC': ['C', 'V', 'C'],
                        'removal': ['r', 'emoval'],
                        'replacement': ['r', 'eplacement'],
                        # Additional patterns found in the data
                        'FMale': ['F', 'Male'],
                        'oPrimary': ['o', 'Primary'],
                        'eAutosomal': ['e', 'Autosomal'],
                        'eEthnicity': ['e', 'Ethnicity'],
                        'rBlack': ['r', 'Black'],
                        'RWhite': ['R', 'White'],
                        'Other': ['O', 'ther'],
                        'ieMedical': ['i', 'e', 'Medical'],
                        'PMK': ['P', 'M', 'K'],
                        'Immunosuppression': ['I', 'mmunosuppression'],
                        'Malignancy': ['M', 'alignancy'],
                        'Diabetes': ['D', 'iabetes'],
                        'Mellitus': ['M', 'ellitus'],
                        'High': ['H', 'igh'],
                        'blood': ['b', 'lood'],
                        'pressure': ['p', 'ressure'],
                        'Overall': ['O', 'verall'],
                        'UKITA': ['U', 'K', 'I', 'T', 'A'],
                        'F>': ['F', '>'],
                        'o>': ['o', '>'],
                        'rNon': ['r', 'Non'],
                        'e>': ['e', '>'],
                        'r>': ['r', '>'],
                        'GRAM+Relapse': ['G', 'R', 'A', 'M', '+', 'Relapse'],
                        'GRAM-Relapse': ['G', 'R', 'A', 'M', '-', 'Relapse']
                    }

                    # Try to match reconstructed word with known patterns
                    for correct_word, fragments in word_fixes.items():
                        if reconstructed.lower() == ''.join(fragments).lower():
                            reconstructed = correct_word
                            break

                    # Additional pattern matching for common medical terms
                    if reconstructed == 'FMale':
                        reconstructed = 'Female'
                    elif reconstructed == 'oPrimary':
                        reconstructed = 'Primary'
                    elif reconstructed == 'eAutosomal':
                        reconstructed = 'Autosomal'
                    elif reconstructed == 'eEthnicity':
                        reconstructed = 'Ethnicity'
                    elif reconstructed == 'rBlack':
                        reconstructed = 'Black'
                    elif reconstructed == 'RWhite':
                        reconstructed = 'White'
                    elif reconstructed == 'ieMedical':
                        reconstructed = 'Medical'
                    elif reconstructed == 'F>':
                        reconstructed = '>'
                    elif reconstructed == 'o>':
                        reconstructed = '>'
                    elif reconstructed == 'rNon':
                        reconstructed = 'Non'
                    elif reconstructed == 'e>':
                        reconstructed = '>'
                    elif reconstructed == 'r>':
                        reconstructed = '>'
                    elif reconstructed == 'GRAM+Relapse':
                        reconstructed = 'GRAM+ Relapse'
                    elif reconstructed == 'GRAM-Relapse':
                        reconstructed = 'GRAM- Relapse'

                    cell_str = reconstructed
                else:
                    # If no meaningful reconstruction, just join without spaces
                    cell_str = ''.join(cleaned_lines)

            fixed_row.append(cell_str)

        if fixed_row:
            fixed_table.append(fixed_row)

    return fixed_table


def parse_page_numbers(input_str: str, total_pages: int) -> List[int]:
    """Parse page numbers from user input."""
    page_numbers = []

    try:
        parts = input_str.split(',')

        for part in parts:
            part = part.strip()
            if '-' in part:
                # Handle range like "1-5"
                start, end = part.split('-')
                start = int(start.strip())
                end = int(end.strip())

                if start < 1 or end > total_pages or start > end:
                    print(f"⚠️  Invalid range: {start}-{end}")
                    continue

                # Convert to 0-based
                page_numbers.extend(range(start - 1, end))
            else:
                # Handle single page
                page_num = int(part)
                if 1 <= page_num <= total_pages:
                    page_numbers.append(page_num - 1)  # Convert to 0-based
                else:
                    print(
                        f"⚠️  Page {page_num} is out of range (1-{total_pages})")

        # Remove duplicates and sort
        return sorted(list(set(page_numbers)))

    except ValueError:
        print("⚠️  Invalid page number format. Please use numbers separated by commas (e.g., '1,3,5' or '1-5')")
        return []


def create_output_directory(output_dir: str) -> bool:
    """Create output directory if it doesn't exist."""
    try:
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            print(f"✓ Created output directory: {output_dir}")
        else:
            print(f"✓ Using existing directory: {output_dir}")
        return True
    except Exception as e:
        print(f"✗ Error creating directory: {e}")
        return False


def main():
    print("=" * 60)
    print("Comprehensive Document Processor")
    print("Based on PyMuPDF")
    print("=" * 60)

    # Step 1: Ask for file name
    while True:
        filepath = input(
            "\nWhat is the name of the file you want to process using PyMuPDF? ").strip()

        if not filepath:
            print("Please enter a file path.")
            continue

        if not os.path.exists(filepath):
            print(
                f"File '{filepath}' not found. Please check the path and try again.")
            continue

        break

    # Step 2: Report file type
    ext = get_file_extension(filepath)
    format_name = get_format_name(filepath)

    if not is_supported_format(filepath):
        print(
            f"⚠️  Warning: File extension '{ext}' may not be fully supported by PyMuPDF.")
        print("Supported formats include: PDF, XPS, EPUB, MOBI, FB2, CBZ, HTML, XML, SVG, and image formats.")
        proceed = input(
            "Do you want to continue anyway? (y/N): ").strip().lower()
        if proceed not in ['y', 'yes']:
            print("Operation cancelled.")
            return

    print(f"I see that it is a {format_name} file ({ext})")

    # Step 3: Ask for extraction options
    extract_text = input("\nExtract Text to Markdown? (Y/n): ").strip().lower()
    extract_text = extract_text not in ['n', 'no']

    extract_figures = input("Extract Figures to .png? (Y/n): ").strip().lower()
    extract_figures = extract_figures not in ['n', 'no']

    extract_tables = input("Extract Tables to .csv? (Y/n): ").strip().lower()
    extract_tables = extract_tables not in ['n', 'no']

    if not any([extract_text, extract_figures, extract_tables]):
        print("No extraction options selected. Exiting.")
        return

    # Step 4: Get page numbers for figures and tables
    figure_pages = []
    table_pages = []

    try:
        doc = fitz.open(filepath)
        total_pages = doc.page_count
        print(f"\nDocument has {total_pages} pages")

        if extract_figures:
            pages_input = input(
                "Which pages display Figures? (e.g., '1,3,5' or '1-5'): ").strip()
            figure_pages = parse_page_numbers(pages_input, total_pages)
            if not figure_pages:
                print(
                    "No valid pages specified for figures. Skipping figure extraction.")
                extract_figures = False

        if extract_tables:
            pages_input = input(
                "Which pages display Tables? (e.g., '1,3,5' or '1-5'): ").strip()
            table_pages = parse_page_numbers(pages_input, total_pages)
            if not table_pages:
                print("No valid pages specified for tables. Skipping table extraction.")
                extract_tables = False

        # Step 5: Get output directory
        while True:
            output_dir = input(
                "\nIn which folder should I create the output files? ").strip()

            if not output_dir:
                print("Please enter a folder name.")
                continue

            if create_output_directory(output_dir):
                break

        # Step 6: Perform extractions
        print(f"\n{'='*60}")
        print("Starting extraction process...")
        print(f"{'='*60}")

        results = {}

        # Extract text
        if extract_text:
            print("\n📄 Extracting text to markdown...")
            markdown_file = os.path.join(
                output_dir, f"{os.path.splitext(os.path.basename(filepath))[0]}.md")
            results['text'] = extract_text_to_markdown(doc, markdown_file)

        # Extract figures
        if extract_figures:
            print(
                f"\n🖼️  Extracting figures from pages {[p+1 for p in figure_pages]}...")
            results['figures'] = extract_figures_to_png(
                doc, figure_pages, output_dir)

        # Extract tables
        if extract_tables:
            print(
                f"\n📊 Extracting tables from pages {[p+1 for p in table_pages]}...")
            results['tables'] = extract_tables_to_csv(
                doc, table_pages, output_dir)

        # Summary
        print(f"\n{'='*60}")
        print("EXTRACTION COMPLETED")
        print(f"{'='*60}")
        print(f"Output directory: {output_dir}")

        if extract_text:
            status = "✓" if results.get('text', False) else "✗"
            print(
                f"{status} Text extraction: {'Success' if results.get('text', False) else 'Failed'}")

        if extract_figures:
            figure_count = results.get('figures', 0)
            print(f"✓ Figure extraction: {figure_count} figures extracted")

        if extract_tables:
            table_count = results.get('tables', 0)
            print(f"✓ Table extraction: {table_count} tables extracted")

        print(f"\nAll files have been saved to: {output_dir}")

    except Exception as e:
        print(f"✗ Error processing document: {e}")
        return 1
    finally:
        if 'doc' in locals():
            doc.close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
        sys.exit(1)
