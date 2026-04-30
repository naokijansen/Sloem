#!/usr/bin/env python3
"""
Poetry Extraction Script for Project Gutenberg Collections
Extracts individual short-form poems from poetry anthologies.
"""

import sqlite3
import re
import logging
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from gutenbergdammit.ziputils import retrieve_one, search, loadmetadata

# Configuration
ZIP_PATH = "/Users/naokikanado/data/gutenberg-dammit-files-v002.zip"
SCRIPTS_DIR = Path("/Users/naokikanado/xmy projects/claude-project/data/poetry/scripts")
DB_DIR = Path("/Users/naokikanado/xmy projects/claude-project/data/poetry/database")
LOGS_DIR = Path("/Users/naokikanado/xmy projects/claude-project/data/poetry/logs")
REVIEW_DIR = Path("/Users/naokikanado/xmy projects/claude-project/data/poetry/review")

# Ensure directories exist
DB_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)
REVIEW_DIR.mkdir(parents=True, exist_ok=True)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOGS_DIR / 'extraction.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Poetry keywords for filtering
POETRY_KEYWORDS = ['poetry', 'poems', 'sonnets', 'lyrics', 'verses', 'ballads']

# Delimiter patterns for splitting poems
DELIMITER_PATTERNS = {
    'caps_title': re.compile(r'\n\n([A-Z][A-Z\s,.\'-]+)\n\n'),
    'roman_numeral': re.compile(r'\n\n([IVXLCDM]+\.?)\n\n'),
    'numbered': re.compile(r'\n\n(\d+\.?)\n\n')
}

# Gutenberg text boundaries
START_MARKERS = ['*** START OF THIS PROJECT GUTENBERG', '*** START OF THE PROJECT GUTENBERG']
END_MARKERS = ['*** END OF THIS PROJECT GUTENBERG', '*** END OF THE PROJECT GUTENBERG']

# Filter thresholds
MIN_LINES = 4
MAX_LINES = 24
MAX_CHARS = 1400
MAX_WORDS = 180
MAX_AVG_LINE_LENGTH = 80
MIN_CONFIDENCE = 0.7


class PoemExtractor:
    def __init__(self, zip_path: str, test_mode: bool = True, max_books: int = 100):
        self.zip_path = zip_path
        self.test_mode = test_mode
        self.max_books = max_books
        self.db_path = DB_DIR / 'poems.db'
        self.stats = {
            'books_scanned': 0,
            'poems_extracted': 0,
            'poems_inserted': 0,
            'poems_flagged': 0,
            'filtered_out': {
                'too_short': 0,
                'too_long': 0,
                'too_many_chars': 0,
                'too_many_words': 0,
                'avg_line_too_long': 0,
                'not_poetry': 0,
                'duplicate': 0
            }
        }
        self.seen_poems = set()  # For deduplication
        self.flagged_poems = []

    def setup_database(self):
        """Create database and tables if they don't exist."""
        logger.info(f"Setting up database at {self.db_path}")
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS poems (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT,
                year INTEGER,
                text TEXT NOT NULL,
                line_count INTEGER,
                char_count INTEGER,
                word_count INTEGER,
                rights TEXT DEFAULT 'Project Gutenberg Terms of Use',
                rights_url TEXT DEFAULT 'https://www.gutenberg.org/policy/license.html',
                language TEXT DEFAULT 'en',
                gd_path TEXT NOT NULL,
                gutenberg_id INTEGER,
                href TEXT,
                source_type TEXT DEFAULT 'collection',
                extraction_confidence REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        cursor.execute('CREATE INDEX IF NOT EXISTS idx_author ON poems(author)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_line_count ON poems(line_count)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_confidence ON poems(extraction_confidence)')

        conn.commit()
        conn.close()
        logger.info("Database setup complete")

    def find_poetry_books(self) -> List[Dict]:
        """Phase 1: Identify poetry books in the Gutenberg corpus."""
        logger.info("Phase 1: Identifying poetry books...")
        poetry_books = []

        try:
            # Load metadata first
            logger.info("Loading Gutenberg metadata...")
            metadata = loadmetadata(self.zip_path)
            logger.info(f"Loaded {len(metadata)} books from metadata")

            # Search for books with poetry keywords
            for keyword in POETRY_KEYWORDS:
                logger.info(f"Searching for keyword: {keyword}")
                # Search in Title field (English only)
                search_fields = {
                    'Title': keyword,
                    'Language': 'English'
                }
                results = search(metadata, search_fields, op=all)

                for book in results:
                    poetry_books.append(book)
                    title_list = book.get('Title', ['Unknown'])
                    title = title_list[0] if isinstance(title_list, list) and title_list else 'Unknown'
                    author_list = book.get('Author', ['Unknown'])
                    author = author_list[0] if isinstance(author_list, list) and author_list else 'Unknown'
                    logger.info(f"Found: {title} by {author} (ID: {book.get('Num')})")

                # Also search in Subject field (English only)
                search_fields = {
                    'Subject': keyword,
                    'Language': 'English'
                }
                results = search(metadata, search_fields, op=all)

                for book in results:
                    poetry_books.append(book)
                    title_list = book.get('Title', ['Unknown'])
                    title = title_list[0] if isinstance(title_list, list) and title_list else 'Unknown'
                    author_list = book.get('Author', ['Unknown'])
                    author = author_list[0] if isinstance(author_list, list) and author_list else 'Unknown'
                    logger.info(f"Found: {title} by {author} (ID: {book.get('Num')})")

            # Remove duplicates based on Num (book ID)
            unique_books = {book['Num']: book for book in poetry_books}.values()
            poetry_books = list(unique_books)

            logger.info(f"Total unique poetry books found: {len(poetry_books)}")

            # Limit for test mode
            if self.test_mode:
                poetry_books = poetry_books[:self.max_books]
                logger.info(f"Test mode: limiting to {len(poetry_books)} books")

            return poetry_books

        except Exception as e:
            logger.error(f"Error finding poetry books: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return []

    def strip_gutenberg_headers(self, text: str) -> str:
        """Remove Project Gutenberg headers and footers."""
        # Find start marker
        start_pos = -1
        for marker in START_MARKERS:
            pos = text.find(marker)
            if pos != -1:
                # Find end of line after marker
                start_pos = text.find('\n', pos)
                break

        # Find end marker
        end_pos = len(text)
        for marker in END_MARKERS:
            pos = text.find(marker)
            if pos != -1:
                end_pos = pos
                break

        if start_pos != -1:
            text = text[start_pos:end_pos]

        return text.strip()

    def remove_table_of_contents(self, text: str) -> str:
        """Attempt to remove table of contents from the beginning."""
        # Look for common TOC patterns
        toc_patterns = [
            r'CONTENTS.*?\n\n',
            r'TABLE OF CONTENTS.*?\n\n',
            r'INDEX.*?\n\n'
        ]

        for pattern in toc_patterns:
            # Find the pattern and remove everything before the next double newline section
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                # Try to find where TOC ends (usually before first poem)
                # Look for a section with actual poem-like content
                toc_end = match.end()
                # Simple heuristic: TOC usually has short lines with page numbers
                lines = text[toc_end:].split('\n')
                for i, line in enumerate(lines[:50]):  # Check first 50 lines
                    # If we find a longer block of text, assume TOC ended
                    if len(line) > 50 and not re.search(r'\d+$', line.strip()):
                        text = '\n'.join(lines[i:])
                        break
                break

        return text

    def try_split_patterns(self, text: str) -> Tuple[str, List[Tuple[str, str]]]:
        """Try different delimiter patterns and return best split."""
        best_pattern = None
        best_splits = []
        max_poems = 0

        for pattern_name, pattern in DELIMITER_PATTERNS.items():
            splits = []
            matches = list(pattern.finditer(text))

            if len(matches) > max_poems:
                for i, match in enumerate(matches):
                    title = match.group(1).strip()
                    start = match.end()
                    end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
                    body = text[start:end].strip()
                    splits.append((title, body))

                best_pattern = pattern_name
                best_splits = splits
                max_poems = len(matches)

        return best_pattern or 'none', best_splits

    def calculate_confidence(self, title: str, text: str, lines: List[str]) -> float:
        """Calculate extraction confidence score (0.0-1.0)."""
        score = 0.5  # Base score

        # Clear title pattern (not just numbers)
        if title and not re.match(r'^\d+\.?$', title):
            score += 0.2

        # Reasonable line structure
        if 4 <= len(lines) <= 24:
            score += 0.1

        # Has some lines that look like poetry (short, varied)
        line_lengths = [len(line) for line in lines if line.strip()]
        if line_lengths:
            avg_len = sum(line_lengths) / len(line_lengths)
            if avg_len < 60:
                score += 0.1
            # Variation in line length (not all same)
            if len(set(line_lengths)) > 1:
                score += 0.1

        return min(1.0, score)

    def validate_poem(self, title: str, text: str) -> Tuple[bool, Optional[str]]:
        """Validate if text looks like a poem. Returns (is_valid, reason)."""
        lines = [line for line in text.split('\n') if line.strip()]

        # Min/max lines
        if len(lines) < MIN_LINES:
            return False, 'too_short'
        if len(lines) > MAX_LINES:
            return False, 'too_long'

        # Character count
        if len(text) > MAX_CHARS:
            return False, 'too_many_chars'

        # Word count
        word_count = len(text.split())
        if word_count > MAX_WORDS:
            return False, 'too_many_words'

        # Average line length
        line_lengths = [len(line) for line in lines]
        avg_line_len = sum(line_lengths) / len(line_lengths) if line_lengths else 0
        if avg_line_len > MAX_AVG_LINE_LENGTH:
            return False, 'avg_line_too_long'

        # Check if it's mostly numbers/punctuation (likely TOC)
        alpha_chars = sum(c.isalpha() for c in text)
        if alpha_chars / len(text) < 0.5:
            return False, 'not_poetry'

        # Check if it looks like a table of contents entry
        if re.search(r'\.\s*\.\s*\.', text) or re.search(r'\d+\s*$', text):
            return False, 'not_poetry'

        return True, None

    def is_duplicate(self, title: str, author: str, text: str) -> bool:
        """Check if poem is a duplicate."""
        # Create fingerprint: title + author + first 50 chars
        fingerprint = f"{title}|{author}|{text[:50]}"
        if fingerprint in self.seen_poems:
            return True
        self.seen_poems.add(fingerprint)
        return False

    def extract_poems_from_book(self, book: Dict) -> List[Dict]:
        """Phase 2: Extract poems from a single book."""
        poems = []
        book_id = book.get('Num')
        # Extract author from list if present
        author_list = book.get('Author', ['Unknown'])
        author = author_list[0] if isinstance(author_list, list) and author_list else 'Unknown'
        year = None  # Year not readily available in this metadata format
        gd_path = book.get('gd-path', '')

        try:
            # Retrieve book text using the gd-path
            text = retrieve_one(self.zip_path, gd_path)

            # Try different encodings
            if isinstance(text, bytes):
                for encoding in ['utf-8', 'latin-1']:
                    try:
                        text = text.decode(encoding)
                        break
                    except UnicodeDecodeError:
                        continue
                else:
                    logger.warning(f"Could not decode book {book_id}, skipping")
                    return poems

            # Strip headers/footers
            text = self.strip_gutenberg_headers(text)
            text = self.remove_table_of_contents(text)

            # Try splitting with different patterns
            pattern_name, splits = self.try_split_patterns(text)

            if not splits:
                logger.warning(f"No poems found in book {book_id} (pattern: {pattern_name})")
                return poems

            logger.info(f"Book {book_id}: Found {len(splits)} potential poems using pattern '{pattern_name}'")

            # Process each split
            for i, (title, body) in enumerate(splits):
                # Validate poem
                is_valid, reason = self.validate_poem(title, body)

                if not is_valid:
                    self.stats['filtered_out'][reason] += 1
                    continue

                # Check for duplicates
                if self.is_duplicate(title, author, body):
                    self.stats['filtered_out']['duplicate'] += 1
                    continue

                # Calculate metrics
                lines = [line for line in body.split('\n') if line.strip()]
                line_count = len(lines)
                char_count = len(body)
                word_count = len(body.split())

                # Calculate confidence
                confidence = self.calculate_confidence(title, body, lines)

                # Create poem record
                poem = {
                    'title': title,
                    'author': author,
                    'year': year,
                    'text': body,
                    'line_count': line_count,
                    'char_count': char_count,
                    'word_count': word_count,
                    'gd_path': f"{gd_path}:poem_{i}",
                    'gutenberg_id': book_id,
                    'href': f"https://www.gutenberg.org/ebooks/{book_id}",
                    'extraction_confidence': confidence
                }

                poems.append(poem)
                self.stats['poems_extracted'] += 1

                # Flag low-confidence poems
                if confidence < MIN_CONFIDENCE:
                    self.flagged_poems.append(poem)
                    self.stats['poems_flagged'] += 1

        except Exception as e:
            logger.error(f"Error processing book {book_id}: {e}")

        return poems

    def insert_poems(self, poems: List[Dict]):
        """Insert poems into database."""
        if not poems:
            return

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        for poem in poems:
            try:
                cursor.execute('''
                    INSERT INTO poems (
                        title, author, year, text, line_count, char_count, word_count,
                        gd_path, gutenberg_id, href, extraction_confidence
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    poem['title'],
                    poem['author'],
                    poem['year'],
                    poem['text'],
                    poem['line_count'],
                    poem['char_count'],
                    poem['word_count'],
                    poem['gd_path'],
                    poem['gutenberg_id'],
                    poem['href'],
                    poem['extraction_confidence']
                ))
                self.stats['poems_inserted'] += 1
            except Exception as e:
                logger.error(f"Error inserting poem '{poem['title']}': {e}")

        conn.commit()
        conn.close()

    def export_flagged_poems(self):
        """Export flagged poems to review directory."""
        if not self.flagged_poems:
            return

        output_path = REVIEW_DIR / f'flagged_poems_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        with open(output_path, 'w') as f:
            json.dump(self.flagged_poems, f, indent=2)

        logger.info(f"Exported {len(self.flagged_poems)} flagged poems to {output_path}")

    def export_sample_poems(self):
        """Export sample of 20 random poems to logs."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT title, author, text, line_count, word_count, extraction_confidence
            FROM poems
            ORDER BY RANDOM()
            LIMIT 20
        ''')

        samples = cursor.fetchall()
        conn.close()

        output_path = LOGS_DIR / 'sample.txt'
        with open(output_path, 'w') as f:
            f.write("=" * 80 + "\n")
            f.write("SAMPLE POEMS (20 random selections)\n")
            f.write("=" * 80 + "\n\n")

            for i, (title, author, text, line_count, word_count, confidence) in enumerate(samples, 1):
                f.write(f"\n{'=' * 80}\n")
                f.write(f"POEM {i}\n")
                f.write(f"Title: {title}\n")
                f.write(f"Author: {author}\n")
                f.write(f"Lines: {line_count} | Words: {word_count} | Confidence: {confidence:.2f}\n")
                f.write(f"{'-' * 80}\n")
                f.write(f"{text}\n")

        logger.info(f"Exported sample poems to {output_path}")

    def print_summary(self):
        """Print final summary statistics."""
        logger.info("\n" + "=" * 80)
        logger.info("EXTRACTION SUMMARY")
        logger.info("=" * 80)
        logger.info(f"Books scanned: {self.stats['books_scanned']}")
        logger.info(f"Poems extracted: {self.stats['poems_extracted']}")
        logger.info(f"Poems inserted to DB: {self.stats['poems_inserted']}")
        logger.info(f"Poems flagged for review: {self.stats['poems_flagged']}")
        logger.info("\nFiltering statistics:")
        for reason, count in self.stats['filtered_out'].items():
            logger.info(f"  {reason}: {count}")
        logger.info("=" * 80)

    def run(self):
        """Main extraction pipeline."""
        logger.info("Starting poetry extraction pipeline...")

        # Setup database
        self.setup_database()

        # Find poetry books
        poetry_books = self.find_poetry_books()
        if not poetry_books:
            logger.error("No poetry books found!")
            return

        # Process each book
        for i, book in enumerate(poetry_books, 1):
            logger.info(f"\nProcessing book {i} of {len(poetry_books)}: {book.get('title')}")
            self.stats['books_scanned'] += 1

            poems = self.extract_poems_from_book(book)
            if poems:
                self.insert_poems(poems)
                logger.info(f"  Inserted {len(poems)} poems")

        # Export flagged poems
        self.export_flagged_poems()

        # Export sample poems
        if self.stats['poems_inserted'] > 0:
            self.export_sample_poems()

        # Print summary
        self.print_summary()

        logger.info("\nExtraction complete!")


if __name__ == '__main__':
    # Run full extraction on all poetry books
    extractor = PoemExtractor(ZIP_PATH, test_mode=False, max_books=None)
    extractor.run()
