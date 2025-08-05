# Comprehensive Document Processor

A Python-based document processing tool that uses PyMuPDF to extract text, figures, and tables from various document formats with enhanced text formatting reliability.

## Features

- **Text Extraction**: Extract text content and save as Markdown files
- **Figure Extraction**: Extract embedded images and graphics as PNG files
- **Table Extraction**: Detect and extract tables as CSV files with enhanced cleaning
- **Multi-format Support**: Works with PDF, XPS, EPUB, MOBI, FB2, CBZ, HTML, XML, SVG, and image formats
- **Interactive Interface**: User-friendly command-line interface with guided prompts
- **Enhanced Text Formatting**: Advanced cleaning functions for better table extraction quality

## Project Structure

```
pymupdf-venv/
├── document_processor.py    # Main application script
├── requirements.txt         # Python dependencies
├── README.md               # This documentation
├── .gitignore              # Git ignore rules
└── bin/                    # Virtual environment (not in repo)
    ├── activate            # Virtual environment activation
    └── python             # Python interpreter
```

## Installation

### Prerequisites

- Python 3.7 or higher
- Git (for cloning the repository)

### Quick Start

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd pymupdf-venv
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   
   **On macOS/Linux**:
   ```bash
   source venv/bin/activate
   ```
   
   **On Windows**:
   ```bash
   venv\Scripts\activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Make the script executable** (macOS/Linux only):
   ```bash
   chmod +x document_processor.py
   ```

### Alternative Installation (without virtual environment)

If you prefer not to use a virtual environment:

```bash
pip install PyMuPDF==1.26.3
```

## Usage

### Basic Usage

Run the document processor:

```bash
python document_processor.py
```

The program will guide you through the following steps:

### Step 1: File Selection
```
What is the name of the file you want to process using PyMuPDF?
```
Enter the path to your document file.

### Step 2: Format Detection
The program will automatically detect and report the file format:
```
I see that it is a PDF file (.pdf)
```

### Step 3: Extraction Options
The program will ask three consecutive questions:

1. **Text Extraction**:
   ```
   Extract Text to Markdown? (Y/n):
   ```
   - Press Enter or type `Y` to extract text to markdown
   - Type `n` to skip text extraction

2. **Figure Extraction**:
   ```
   Extract Figures to .png? (Y/n):
   ```
   - Press Enter or type `Y` to extract figures to PNG
   - Type `n` to skip figure extraction

3. **Table Extraction**:
   ```
   Extract Tables to .csv? (Y/n):
   ```
   - Press Enter or type `Y` to extract tables to CSV
   - Type `n` to skip table extraction

### Step 4: Page Selection (if applicable)

If you selected figure or table extraction, you'll be asked to specify pages:

**For Figures**:
```
Which pages display Figures? (e.g., '1,3,5' or '1-5'):
```

**For Tables**:
```
Which pages display Tables? (e.g., '1,3,5' or '1-5'):
```

Page number formats supported:
- Single pages: `1,3,5`
- Page ranges: `1-5`
- Mixed: `1,3-5,7`

### Step 5: Output Directory
```
In which folder should I create the output files?
```
Enter the name of the folder where you want the extracted files to be saved.

## Enhanced Features

### Advanced Table Extraction

The document processor includes enhanced cleaning functions for better table extraction:

- **Line Break Artifact Fixing**: Automatically fixes artifacts like "F\no\nMale" → "Female"
- **Medical Terminology Support**: Proper handling of medical terms and abbreviations
- **Pattern Recognition**: Sophisticated detection of split words and fragments
- **Artifact Removal**: Comprehensive removal of isolated characters and noise

### Supported Formats

The program supports all formats that PyMuPDF can handle:

| Format | Extension | Description |
|--------|-----------|-------------|
| PDF | .pdf | Portable Document Format |
| XPS | .xps | XML Paper Specification |
| EPUB | .epub | Electronic Publication |
| MOBI | .mobi | Mobipocket eBook |
| FB2 | .fb2 | FictionBook 2.0 |
| CBZ | .cbz | Comic Book Archive |
| HTML | .html, .htm | HyperText Markup Language |
| XML | .xml | Extensible Markup Language |
| SVG | .svg | Scalable Vector Graphics |
| Images | .png, .jpg, .jpeg, .tiff, .tif, .bmp, .gif, .webp | Various image formats |

## Output Files

The program creates the following output files in your specified directory:

### Text Extraction
- `{document_name}.md` - Markdown file containing extracted text organized by pages

### Figure Extraction
- `page{page_number}_image{image_number}_{width}x{height}.png` - Embedded images
- `page{page_number}_graphics_{width}x{height}.png` - Page graphics/rasterized content

### Table Extraction
- `page{page_number}_table{table_number}_pymupdf.csv` - Extracted tables in CSV format with enhanced cleaning

## Examples

### Example 1: Extract everything from a PDF
```
What is the name of the file you want to process using PyMuPDF? document.pdf
I see that it is a PDF file (.pdf)

Extract Text to Markdown? (Y/n): Y
Extract Figures to .png? (Y/n): Y
Extract Tables to .csv? (Y/n): Y

Document has 10 pages

Which pages display Figures? (e.g., '1,3,5' or '1-5'): 1-5
Which pages display Tables? (e.g., '1,3,5' or '1-5'): 2,4,6

In which folder should I create the output files? output_folder
```

### Example 2: Extract only text from an EPUB
```
What is the name of the file you want to process using PyMuPDF? book.epub
I see that it is a EPUB file (.epub)

Extract Text to Markdown? (Y/n): Y
Extract Figures to .png? (Y/n): n
Extract Tables to .csv? (Y/n): n

In which folder should I create the output files? book_text
```

## Error Handling

The program includes comprehensive error handling:

- **File not found**: Prompts to re-enter file path
- **Unsupported format**: Warns and asks for confirmation to continue
- **Invalid page numbers**: Skips invalid pages and continues
- **Extraction errors**: Reports errors but continues processing other items
- **Directory creation**: Handles permission issues gracefully

## Technical Details

### Text Extraction
- Uses PyMuPDF's `get_text("text")` method for natural reading order
- Organizes content by page in markdown format
- Handles UTF-8 encoding for international characters

### Figure Extraction
- Extracts embedded images using `page.get_images()`
- Creates high-quality rasterized graphics using `page.get_pixmap()`
- Skips images with alpha channels for PNG compatibility
- Uses descriptive filenames with dimensions

### Table Extraction
- Uses PyMuPDF's built-in table finder for reliable detection
- Enhanced cleaning functions for better text formatting
- Exports to standard CSV format
- Handles complex table structures with medical terminology support

## Dependencies

- **PyMuPDF==1.26.3**: Core document processing library
- **Standard Python libraries**: os, sys, csv, re, pathlib, typing

## Troubleshooting

### Common Issues

1. **"File not found"**: Check the file path and ensure the file exists
2. **"Unsupported format"**: The file format may not be fully supported by PyMuPDF
3. **"No figures found"**: The specified pages may not contain extractable images
4. **"No tables detected"**: The table detection algorithm may not recognize the table format
5. **Virtual environment issues**: Make sure to activate the virtual environment before running

### Performance Tips

- For large documents, processing may take some time
- Figure extraction is memory-intensive for high-resolution images
- Consider processing specific page ranges for better performance
- Use virtual environments to avoid dependency conflicts

## Development

### Setting up for Development

1. Clone the repository
2. Create a virtual environment
3. Install dependencies: `pip install -r requirements.txt`
4. Activate the virtual environment
5. Run the script: `python document_processor.py`

### Project Structure for Development

```
pymupdf-venv/
├── document_processor.py    # Main application
├── requirements.txt         # Dependencies
├── README.md               # Documentation
├── .gitignore              # Git ignore rules
└── venv/                   # Virtual environment (not in repo)
```

## License

This tool is provided as-is for educational and research purposes.

## Contributing

Feel free to submit issues and enhancement requests!

## Version History

- **v1.0.0**: Initial release with basic extraction features
- **v1.1.0**: Added enhanced text formatting reliability for table extraction
- **v1.2.0**: Improved medical terminology support and artifact removal
