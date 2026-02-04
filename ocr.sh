#!/bin/bash
# NDL Modern Print OCR Workflow
# Usage: ./ocr.sh <input_dir> [output_dir]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -z "$1" ]; then
    echo "NDL Modern Print OCR Workflow"
    echo "=============================="
    echo ""
    echo "Usage: ./ocr.sh <input_dir> [output_dir]"
    echo ""
    echo "Example:"
    echo "  ./ocr.sh /path/to/images"
    echo "  ./ocr.sh /path/to/images /path/to/output"
    echo ""
    echo "Input directory should contain an 'img' subdirectory with jpg/png images"
    exit 1
fi

python3 "$SCRIPT_DIR/run_ndlocr.py" "$@"
