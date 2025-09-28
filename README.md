# Musical Bingo Card Generator

A Python script that generates musical bingo cards as PDF files from a song list.

## Features

- Generate 6x5 bingo cards (5-letter header + 5x5 grid)
- Center square is always "FREE"
- Read songs from external text file
- Auto-resizing text to fit long song names
- One card per PDF page
- Create shuffled runlists for game calling
- Command-line interface with multiple options
- Proper error handling and validation
- A4 PDF output with professional formatting

## Quick Start

Simply run the script - it handles the Python environment automatically:

```bash
./run.sh -f sample_songs.txt -s 5
```

The `run.sh` script will:
1. Create a Python virtual environment (first run only)
2. Install dependencies (first run only)
3. Run the musical bingo generator with your arguments

## Usage Examples

```bash
# Generate 5 cards with default settings
./run.sh -f sample_songs.txt -s 5

# Check if song file is valid
./run.sh -f sample_songs.txt --check

# Generate cards with custom title and multiple runlists
./run.sh -f sample_songs.txt -s 8 -t "MUSIC" -r 3 -o 80s_bingo.pdf

# Show help
./run.sh --help
```

## Command Line Arguments

- `-s, --sheets`: Number of bingo cards to generate (default: 1)
- `-f, --songs`: Path to song list file (required)
- `-o, --output`: Output PDF filename (default: bingo_cards.pdf)
- `-t, --title`: Exactly 5 letters for header row (default: "BINGO")
- `-r, --runlist`: Number of shuffled runlists to generate (default: 1)
- `--check`: Validate song file without generating cards
- `--help`: Show help message

## Song File Format

Create a text file with one song per line:
```
Bohemian Rhapsody - Queen
Hotel California - Eagles
Stairway to Heaven - Led Zeppelin
```

## File Organization

```
musical_bingo/
├── run.sh               # Main runner script
├── musical_bingo.py     # Core application
├── requirements.txt     # Python dependencies
├── sample_songs.txt     # Sample song list
├── songs/              # Place your song files here
├── output/             # Generated PDFs will be saved here
└── README.md           # This file
```

## Requirements

- Python 3.6+
- Minimum 24 unique songs required
- More songs = more variety between cards
- Songs can contain Unicode characters
- Empty lines in song files are ignored
- Duplicate songs (case-insensitive) are automatically removed

## Output

- PDF file with bingo cards (one per page)
- Runlist pages at the end for game calling
- Professional formatting with borders and clear fonts
- Center "FREE" square highlighted
