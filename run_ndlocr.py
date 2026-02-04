#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NDL Modern Print OCR Workflow (NDL近代活字OCR工作流)
Process images from NDL PDFs, run OCR and clean up output

Supports Windows and macOS.

Usage:
    python run_ndlocr.py <input_dir> [output_dir]

Example:
    python run_ndlocr.py "/path/to/images"
    python run_ndlocr.py "/path/to/images" "/path/to/output"
"""

import subprocess
import sys
import os
import re
import platform
from pathlib import Path

# Fix Windows console encoding
if platform.system() == 'Windows':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Docker image name
DOCKER_IMAGE = "ocr-v2-cli-py38"


def clean_ocr_text(text: str) -> str:
    """
    Clean OCR output text by removing NDL PDF export footer information.
    These are typically at the bottom of the page in formats like:
    - E13998034 成 高雅 2025/04/16 13:37:55
    - E1399834成高
    """
    lines = text.split('\n')
    cleaned_lines = []

    for line in lines:
        # Skip lines starting with E followed by 6+ digits (NDL ID)
        if re.match(r'^E\d{6,}', line.strip()):
            continue
        # Skip garbled date/time lines (often misrecognized)
        if line.strip().startswith('〓') and re.search(r'\d+[:/]\d+', line):
            continue
        cleaned_lines.append(line)

    # Remove trailing empty lines
    while cleaned_lines and not cleaned_lines[-1].strip():
        cleaned_lines.pop()

    return '\n'.join(cleaned_lines)


def get_docker_path(path: Path) -> str:
    """
    Convert path to Docker-compatible format.
    On Windows, converts backslashes and handles drive letters.
    """
    path_str = str(path.resolve())

    if platform.system() == 'Windows':
        # Convert C:\path to /c/path for Docker on Windows
        path_str = path_str.replace('\\', '/')
        if len(path_str) >= 2 and path_str[1] == ':':
            drive = path_str[0].lower()
            path_str = f'/{drive}{path_str[2:]}'

    return path_str


def check_docker() -> bool:
    """Check if Docker is running and image exists."""
    try:
        result = subprocess.run(['docker', 'info'], capture_output=True, timeout=10)
        if result.returncode != 0:
            print("Error: Docker is not running. Please start Docker Desktop.")
            return False

        result = subprocess.run(['docker', 'images', '-q', DOCKER_IMAGE],
                                capture_output=True, text=True, timeout=10)
        if not result.stdout.strip():
            print(f"Error: Docker image '{DOCKER_IMAGE}' not found.")
            print("Please build the image first. See README for instructions.")
            return False

        return True
    except FileNotFoundError:
        print("Error: Docker is not installed.")
        return False
    except subprocess.TimeoutExpired:
        print("Error: Docker command timed out.")
        return False


def run_ocr(input_dir: str, output_dir: str) -> bool:
    """
    Run Docker container for OCR processing.
    """
    input_path = Path(input_dir).resolve()
    output_path = Path(output_dir).resolve()

    if not input_path.exists():
        print(f"Error: Input directory does not exist: {input_path}")
        return False

    # Check for images
    img_dir = input_path / "img"
    if not img_dir.exists():
        print("Input directory has no 'img' subdirectory, using input directory directly")
        img_dir = input_path

    image_files = list(img_dir.glob("*.jpg")) + list(img_dir.glob("*.png")) + list(img_dir.glob("*.jpeg"))
    image_files += list(img_dir.glob("*.JPG")) + list(img_dir.glob("*.PNG")) + list(img_dir.glob("*.JPEG"))

    if not image_files:
        print("Error: No image files found (jpg/png/jpeg)")
        return False

    print(f"Found {len(image_files)} image file(s)")

    # Output subdirectory name
    ocr_output_name = "ocr_result"

    # Convert paths for Docker
    input_docker = get_docker_path(input_path)
    output_docker = get_docker_path(output_path)

    # Build Docker command
    cmd = [
        "docker", "run", "--gpus", "all", "--rm",
        "--entrypoint", "bash",
        "-v", f"{input_docker}:/workspace/input",
        "-v", f"{output_docker}:/workspace/output",
        DOCKER_IMAGE,
        "-c", f"cd /root/ocr_cli && python3 main.py infer /workspace/input /workspace/output/{ocr_output_name} -s s"
    ]

    print("Running OCR...")
    print(f"Docker command: {' '.join(cmd)}")

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        print(result.stdout)
        if result.returncode != 0:
            print(f"OCR error: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("Error: OCR processing timed out (>10 min)")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False

    return True


def post_process(output_dir: str) -> None:
    """
    Post-processing: clean OCR output text.
    """
    output_path = Path(output_dir)
    ocr_result_dir = output_path / "ocr_result"

    if not ocr_result_dir.exists():
        print(f"Warning: OCR result directory not found: {ocr_result_dir}")
        return

    txt_files = list(ocr_result_dir.rglob("*.txt"))

    if not txt_files:
        print("Warning: No OCR output txt files found")
        return

    # Create cleaned output directory
    cleaned_dir = output_path / "cleaned"
    cleaned_dir.mkdir(exist_ok=True)

    for txt_file in txt_files:
        print(f"Processing: {txt_file.name}")

        with open(txt_file, 'r', encoding='utf-8') as f:
            content = f.read()

        cleaned_content = clean_ocr_text(content)

        output_file = cleaned_dir / txt_file.name
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(cleaned_content)

        print(f"  -> Saved to: {output_file}")

    # Combine all _main.txt files
    main_files = sorted([f for f in txt_files if '_main.txt' in f.name])
    if main_files:
        combined_content = []
        for main_file in main_files:
            with open(main_file, 'r', encoding='utf-8') as f:
                content = f.read()
            cleaned = clean_ocr_text(content)
            if cleaned.strip():
                combined_content.append(f"=== {main_file.stem.replace('_main', '')} ===")
                combined_content.append(cleaned)
                combined_content.append("")

        combined_file = cleaned_dir / "combined_text.txt"
        with open(combined_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(combined_content))
        print(f"\nCombined text saved to: {combined_file}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    input_dir = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else str(Path(input_dir).parent / "ndlocr_output")

    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    print(f"Input directory: {input_dir}")
    print(f"Output directory: {output_dir}")
    print("=" * 50)

    # Check Docker
    if not check_docker():
        sys.exit(1)

    # Run OCR
    if run_ocr(input_dir, output_dir):
        print("\nOCR complete, starting post-processing...")
        post_process(output_dir)
        print("\nDone!")
    else:
        print("\nOCR processing failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
