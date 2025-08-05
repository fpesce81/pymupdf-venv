# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Enhanced text formatting reliability for table extraction
- Medical terminology support in table cleaning functions
- Improved artifact removal for better table quality
- Comprehensive error handling for various document formats

### Changed
- Updated PyMuPDF dependency to version 1.26.3
- Improved table extraction algorithm with better pattern recognition
- Enhanced figure extraction with better filename generation

### Fixed
- Fixed line break artifacts in table extraction
- Improved handling of split words and fragments
- Better error messages for unsupported file formats

## [1.2.0] - 2024-01-XX

### Added
- Medical terminology support in table cleaning functions
- Enhanced pattern recognition for split words
- Improved artifact removal algorithms

### Changed
- Updated table extraction to handle complex medical documents
- Enhanced cleaning functions for better text formatting

## [1.1.0] - 2024-01-XX

### Added
- Enhanced text formatting reliability for table extraction
- Advanced cleaning functions for better table quality
- Line break artifact fixing

### Changed
- Improved table extraction algorithm
- Better handling of complex table structures

## [1.0.0] - 2024-01-XX

### Added
- Initial release with basic extraction features
- Text extraction to Markdown format
- Figure extraction to PNG format
- Table extraction to CSV format
- Support for multiple document formats (PDF, EPUB, XPS, etc.)
- Interactive command-line interface
- Comprehensive error handling

### Supported Formats
- PDF (.pdf)
- XPS (.xps)
- EPUB (.epub)
- MOBI (.mobi)
- FB2 (.fb2)
- CBZ (.cbz)
- HTML (.html, .htm)
- XML (.xml)
- SVG (.svg)
- Image formats (.png, .jpg, .jpeg, .tiff, .tif, .bmp, .gif, .webp) 