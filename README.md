# NDL Modern Print OCR Workflow

OCR workflow for modern Japanese printed materials using the National Diet Library's NDLOCR system.

[日本語説明は下記](#日本語)

## Features

- Process images exported from NDL Digital Collection PDFs
- Automatic removal of NDL PDF export footer (E-number, name, timestamp)
- Combines all pages into a single text file
- Cross-platform support (Windows & macOS)

## Requirements

- Docker Desktop (with GPU support)
- NVIDIA GPU with drivers
- Python 3.x

## Installation

### 1. Clone this repository

```bash
git clone https://github.com/YOUR_USERNAME/ndlocr_workflow.git
cd ndlocr_workflow
```

### 2. Build Docker Image

You need to build the NDLOCR Docker image first.

```bash
# Clone the official ndlocr_cli repository
git clone --recursive https://github.com/ndl-lab/ndlocr_cli.git
cd ndlocr_cli

# Build Docker image
# Linux/macOS:
sh ./docker/dockerbuild.sh

# Windows:
docker\dockerbuild.bat
```

After building, rename or tag the image:
```bash
docker tag ndlocr_cli ocr-v2-cli-py38
```

## Usage

### Prepare Input

Place images in an `img` subdirectory:
```
your_folder/
└── img/
    ├── page_01.jpg
    ├── page_02.jpg
    └── ...
```

### Run OCR

**macOS/Linux:**
```bash
./ocr.sh /path/to/your_folder
# or
python3 run_ndlocr.py /path/to/your_folder
```

**Windows:**
```batch
ocr.bat "C:\path\to\your_folder"
# or
python run_ndlocr.py "C:\path\to\your_folder"
```

### Output

```
output/
├── ocr_result/          # Raw OCR output
│   └── input/
│       └── txt/
│           ├── page_01_main.txt   # Main text
│           ├── page_01_ruby.txt   # With furigana
│           └── page_01_cap.txt    # Captions
└── cleaned/             # Cleaned text (NDL footer removed)
    ├── page_01_main.txt
    ├── page_01_ruby.txt
    ├── page_01_cap.txt
    └── combined_text.txt  # All pages combined
```

## NDL Footer Removal

The script automatically removes footer information added when exporting PDFs from NDL Digital Collection:
- Lines starting with `E` followed by 6+ digits (e.g., `E13998034 成 高雅 2025/04/16 13:37:55`)
- Misrecognized date/time patterns

## Related Tools

- **ndlocr_cli**: Modern printed materials (this tool uses it)
- **ndlkotenocr-lite**: Classical/handwritten materials (pre-Edo period)

## License

This workflow script is provided as-is. The underlying NDLOCR system is provided by the National Diet Library of Japan under CC BY 4.0.

---

# 日本語

## NDL近代活字OCR工作流

国立国会図書館のNDLOCRシステムを使用して、近代日本語印刷資料のOCRを行うワークフローです。

### 特徴

- NDLデジタルコレクションからエクスポートしたPDF画像を処理
- NDL PDFエクスポート時のフッター（E番号、名前、タイムスタンプ）を自動削除
- 全ページを1つのテキストファイルに結合
- クロスプラットフォーム対応（Windows・macOS）

### 使用方法

```bash
# macOS/Linux
./ocr.sh /path/to/images

# Windows
ocr.bat "C:\path\to\images"
```

入力ディレクトリには`img`サブディレクトリを作成し、その中にjpg/png画像を配置してください。
