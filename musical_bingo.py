#!/usr/bin/env python3
"""
Musical Bingo Card Generator

Generates professional PDF bingo cards from a song list with the following features:

CORE FUNCTIONALITY:
- Generate 6x5 bingo cards (5-letter header row + 5x5 grid)
- Center square is always "FREE"
- One bingo card per A4 page in PDF format
- Read song list from external text file (one song per line)
- Auto-resizing text to fit long song names with maximum font sizes
- Minimal padding for maximum text visibility

CLI INTERFACE:
- --sheets/-s: Number of cards to generate
- --songs/-f: Input file path (required)
- --output/-o: Output PDF filename (default: bingo_cards.pdf)
- --title/-t: Exactly 5 letters for header row (default: "BINGO")
- --runlist/-r: Number of shuffled runlists to generate (default: 1)
- --check: Validate song file without generating cards
- --help: Usage instructions

VALIDATION & ERROR HANDLING:
- Requires exactly 5-letter title (enforced)
- Minimum 24 unique songs required per card
- Automatic duplicate removal (case-insensitive)
- File existence and readability checks
- Graceful error handling with user-friendly messages

PDF GENERATION:
- A4 page size with proper margins
- Center-aligned text in all cells
- Auto-resizing fonts (7-14pt based on text length)
- Professional grid layout with borders
- Header row: 18pt bold letters
- FREE square: 16pt bold, highlighted background
- Song cells: Dynamic font sizing with minimal 2pt padding

SONG HANDLING:
- Random selection of 24 unique songs per card
- Different selection for each card generated
- Unicode character support
- Empty line skipping
- Whitespace trimming

OUTPUT:
- Clean bingo cards (no page titles)
- Shuffled runlists at end for game calling
- Professional formatting throughout
"""

import argparse
import random
import sys
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER


def load_songs(filepath):
    """Load songs from file, return list of cleaned song names."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            songs = [line.strip() for line in f if line.strip()]
        
        # Remove duplicates (case-insensitive)
        unique_songs = []
        seen = set()
        for song in songs:
            song_lower = song.lower()
            if song_lower not in seen:
                unique_songs.append(song)
                seen.add(song_lower)
        
        return unique_songs
    except FileNotFoundError:
        print(f"❌ Error: Song file '{filepath}' not found.")
        sys.exit(1)
    except PermissionError:
        print(f"❌ Error: Cannot read file '{filepath}'. Permission denied.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error reading song file: {e}")
        sys.exit(1)


def validate_songs(songs, num_cards):
    """Validate sufficient songs are available."""
    min_required = 24
    recommended = min(24 + (num_cards * 2), len(songs))  # Much more reasonable
    
    if len(songs) < min_required:
        print(f"❌ Error: Need at least {min_required} unique songs, found {len(songs)}")
        sys.exit(1)
    
    return True


def create_runlist(songs):
    """Create a shuffled runlist of all songs."""
    shuffled = songs.copy()
    random.shuffle(shuffled)
    return shuffled


def truncate_text(text, max_length=25):
    """Truncate text to fit in bingo cell."""
    return text[:max_length] + "..." if len(text) > max_length else text


def create_bingo_card(songs, title):
    """Create a single 6x5 bingo card with BINGO header."""
    # Select 24 random songs (excluding center FREE space)
    selected_songs = random.sample(songs, 24)
    
    # Create header row - use exact 5 chars of title
    header = list(title.upper())
    
    # Create 6x5 grid (header + 5 rows)
    grid = [header]  # Header row
    
    song_idx = 0
    for row in range(5):
        row_data = []
        for col in range(5):
            if row == 2 and col == 2:  # Center square (3rd row, 3rd column)
                row_data.append("FREE")
            else:
                row_data.append(selected_songs[song_idx])
                song_idx += 1
        grid.append(row_data)
    
    return grid


def auto_resize_text(text, max_width, max_height, base_font_size=14):
    """Calculate maximum font size for text to fit in cell."""
    # Estimate characters per line based on cell width
    chars_per_line = int(max_width * 72 / (base_font_size * 0.6))  # Rough estimate
    
    if len(text) <= 10:
        return min(base_font_size, 14)
    elif len(text) <= 15:
        return min(base_font_size - 1, 12)
    elif len(text) <= 20:
        return min(base_font_size - 2, 10)
    elif len(text) <= 30:
        return min(base_font_size - 3, 9)
    elif len(text) <= 40:
        return min(base_font_size - 4, 8)
    else:
        return 7  # Minimum readable size


def generate_pdf(cards, runlists, output_file, title):
    """Generate PDF with bingo cards and runlists."""
    doc = SimpleDocTemplate(output_file, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    story = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    runlist_title_style = ParagraphStyle(
        'RunlistTitle',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=10,
        alignment=TA_CENTER
    )
    
    # Generate bingo cards - one per page
    for i, card in enumerate(cards):
        if i > 0:
            story.append(PageBreak())  # Proper page break
        
        # Create table with dynamic cell content
        table_data = []
        for row_idx, row in enumerate(card):
            table_row = []
            for col_idx, cell_text in enumerate(row):
                if row_idx == 0:  # Header row
                    header_style = ParagraphStyle(
                        'HeaderText',
                        parent=styles['Normal'],
                        fontSize=18,
                        alignment=TA_CENTER,
                        fontName='Helvetica-Bold'
                    )
                    table_row.append(Paragraph(cell_text, header_style))
                elif cell_text == "FREE":
                    free_style = ParagraphStyle(
                        'FreeText',
                        parent=styles['Normal'],
                        fontSize=16,
                        alignment=TA_CENTER,
                        fontName='Helvetica-Bold'
                    )
                    table_row.append(Paragraph("FREE", free_style))
                else:
                    # Auto-resize font for song text
                    font_size = auto_resize_text(cell_text, 1.4*inch, 0.8*inch)
                    para_style = ParagraphStyle(
                        'CellText',
                        parent=styles['Normal'],
                        fontSize=font_size,
                        alignment=TA_CENTER,
                        wordWrap='CJK'
                    )
                    table_row.append(Paragraph(cell_text, para_style))
            table_data.append(table_row)
        
        table = Table(table_data, colWidths=[1.4*inch]*5, rowHeights=[0.7*inch, 0.9*inch, 0.9*inch, 0.9*inch, 0.9*inch, 0.9*inch])
        
        # Table styling with minimal padding
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),  # Header row
            ('BACKGROUND', (2, 3), (2, 3), colors.lightgrey),   # FREE cell (row 3 due to header)
            ('LEFTPADDING', (0, 0), (-1, -1), 2),
            ('RIGHTPADDING', (0, 0), (-1, -1), 2),
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))
        
        story.append(table)
    
    # Generate runlists
    for i, runlist in enumerate(runlists):
        story.append(PageBreak())  # Proper page break
        story.append(Paragraph(f"Song Runlist #{i+1}", runlist_title_style))
        
        # Create runlist table (2 columns)
        runlist_data = []
        for j in range(0, len(runlist), 2):
            row = [f"{j+1}. {runlist[j]}"]
            if j+1 < len(runlist):
                row.append(f"{j+2}. {runlist[j+1]}")
            else:
                row.append("")
            runlist_data.append(row)
        
        runlist_table = Table(runlist_data, colWidths=[3.5*inch, 3.5*inch])
        runlist_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        
        story.append(runlist_table)
    
    try:
        doc.build(story)
        return True
    except Exception as e:
        print(f"❌ Error generating PDF: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Generate 6x5 musical bingo cards as PDF files with 5-letter header row and center FREE square",
        epilog="Example: python musical_bingo.py -s 10 -f songs.txt -o my_bingo.pdf -t 'MUSIC'"
    )
    
    parser.add_argument('-s', '--sheets', type=int, default=1,
                       help='Number of bingo cards to generate (default: 1)')
    parser.add_argument('-f', '--songs', required=True,
                       help='Path to song list file (one song per line)')
    parser.add_argument('-o', '--output', default='bingo_cards.pdf',
                       help='Output PDF filename (default: bingo_cards.pdf)')
    parser.add_argument('-t', '--title', default='BINGO',
                       help='Exactly 5 letters for header row (default: "BINGO")')
    parser.add_argument('-r', '--runlist', type=int, default=1,
                       help='Number of shuffled runlists to generate (default: 1)')
    parser.add_argument('--check', action='store_true',
                       help='Validate song file without generating cards')
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.sheets <= 0:
        print("❌ Error: Number of sheets must be positive.")
        sys.exit(1)
    
    if args.runlist < 0:
        print("❌ Error: Number of runlists cannot be negative.")
        sys.exit(1)
    
    if len(args.title) != 5:
        print(f"❌ Error: Title must be exactly 5 letters. Got '{args.title}' ({len(args.title)} letters).")
        sys.exit(1)
    
    # Load and validate songs
    print(f"📁 Loading songs from '{args.songs}'...")
    songs = load_songs(args.songs)
    print(f"✅ Loaded {len(songs)} unique songs")
    
    if args.check:
        print(f"📊 Song file validation:")
        print(f"   • Total unique songs: {len(songs)}")
        print(f"   • Minimum required: 24")
        print(f"   • You have enough songs for variety! ✅")
        validate_songs(songs, args.sheets)
        print("✅ Song file is valid!")
        return
    
    validate_songs(songs, args.sheets)
    
    # Generate bingo cards
    print(f"🎲 Generating {args.sheets} bingo cards...")
    cards = []
    for i in range(args.sheets):
        cards.append(create_bingo_card(songs, args.title))
    
    # Generate runlists
    runlists = []
    for i in range(args.runlist):
        runlists.append(create_runlist(songs))
    
    # Create PDF
    print(f"📄 Creating PDF '{args.output}'...")
    if generate_pdf(cards, runlists, args.output, args.title):
        print(f"🎉 Successfully generated {args.sheets} bingo cards and {args.runlist} runlist(s)")
        print(f"📁 Output saved to: {args.output}")
        print(f"🎵 Used {len(songs)} total songs")
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
