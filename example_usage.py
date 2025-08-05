#!/usr/bin/env python3
"""
Example usage of the Document Processor
This script demonstrates how to use the document processor programmatically.
"""

import os
import sys
from pathlib import Path

# Add the current directory to the path so we can import document_processor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def example_basic_usage():
    """Example of basic usage with a sample PDF."""
    print("Document Processor - Example Usage")
    print("=" * 50)
    
    # This is a demonstration of how the script would work
    # In a real scenario, you would have an actual document file
    
    print("Example workflow:")
    print("1. User runs: python document_processor.py")
    print("2. Script prompts: 'What is the name of the file you want to process?'")
    print("3. User enters: 'sample.pdf'")
    print("4. Script detects: 'I see that it is a PDF file (.pdf)'")
    print("5. Script asks: 'Extract Text to Markdown? (Y/n):'")
    print("6. User enters: 'Y'")
    print("7. Script asks: 'Extract Figures to .png? (Y/n):'")
    print("8. User enters: 'Y'")
    print("9. Script asks: 'Extract Tables to .csv? (Y/n):'")
    print("10. User enters: 'Y'")
    print("11. Script asks: 'Which pages display Figures? (e.g., '1,3,5' or '1-5'):'")
    print("12. User enters: '1-3'")
    print("13. Script asks: 'Which pages display Tables? (e.g., '1,3,5' or '1-5'):'")
    print("14. User enters: '2,4'")
    print("15. Script asks: 'In which folder should I create the output files?'")
    print("16. User enters: 'output'")
    print("17. Script processes the document and creates output files")
    
    print("\nOutput files created:")
    print("- sample.md (extracted text)")
    print("- page1_image1_800x600.png (extracted figures)")
    print("- page2_table1_pymupdf.csv (extracted tables)")
    
    print("\nTo run the actual script:")
    print("python document_processor.py")

def example_programmatic_usage():
    """Example of how to use the document processor programmatically."""
    print("\nProgrammatic Usage Example:")
    print("=" * 50)
    
    print("You can also import and use the functions directly:")
    print("""
import document_processor

# Example of programmatic usage:
def process_document(file_path, output_dir):
    # This would be the actual implementation
    # using the functions from document_processor.py
    pass
    """)

def main():
    """Run the example."""
    example_basic_usage()
    example_programmatic_usage()
    
    print("\n" + "=" * 50)
    print("For more information, see README.md")
    print("To run the actual script: python document_processor.py")

if __name__ == "__main__":
    main() 