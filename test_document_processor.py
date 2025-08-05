#!/usr/bin/env python3
"""
Simple test script for the Document Processor
This script tests basic functionality without requiring actual document files.
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test that all required modules can be imported."""
    try:
        import fitz
        print("✓ PyMuPDF imported successfully")
        print(f"  Version: {fitz.version}")
    except ImportError as e:
        print(f"✗ Failed to import PyMuPDF: {e}")
        return False
    
    try:
        import document_processor
        print("✓ Document processor module imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import document_processor: {e}")
        return False
    
    return True

def test_file_structure():
    """Test that all required files exist."""
    required_files = [
        "document_processor.py",
        "requirements.txt",
        "README.md",
        ".gitignore"
    ]
    
    missing_files = []
    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)
        else:
            print(f"✓ {file} exists")
    
    if missing_files:
        print(f"✗ Missing files: {missing_files}")
        return False
    
    return True

def test_virtual_environment():
    """Test that we're in a virtual environment."""
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✓ Running in virtual environment")
        return True
    else:
        print("⚠ Not running in virtual environment (this is okay for testing)")
        return True

def test_dependencies():
    """Test that dependencies are installed."""
    try:
        import fitz
        # Test basic PyMuPDF functionality
        doc = fitz.open()
        doc.close()
        print("✓ PyMuPDF basic functionality works")
        return True
    except Exception as e:
        print(f"✗ PyMuPDF test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("Document Processor Health Check")
    print("=" * 40)
    
    tests = [
        ("File Structure", test_file_structure),
        ("Virtual Environment", test_virtual_environment),
        ("Imports", test_imports),
        ("Dependencies", test_dependencies),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        if test_func():
            passed += 1
        else:
            print(f"  {test_name} test failed")
    
    print(f"\n{'=' * 40}")
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("✓ All tests passed! The project is ready for GitHub.")
        return 0
    else:
        print("✗ Some tests failed. Please fix the issues before pushing to GitHub.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 