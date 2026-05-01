#!/usr/bin/env python3
"""
Poetry Extraction Pipeline v2
Phase 1: Candidate selection with content pre-scan

Usage:
  python extract_poems_v2.py --zip_path /path/to/gutenberg.zip \
    --db_path /path/to/poems.db \
    --logs_dir /path/to/logs \
    --review_dir /path/to/review \
    --mode candidates \
    --limit_books 100
"""

import argparse
import json
import logging
import random
import re
import sqlite3
import statistics
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    from gutenbergdammit.ziputils import retrieve_one as retrieve_one_book, loadmetadata as get_metadata
except ImportError:
    print("ERROR: gutenbergdammit not found. Install with: pip install gutenbergdammit")
    sys.exit(1)


# ============================================================================
# COPYRIGHT SAFETY - EU COMPLIANCE
# ============================================================================

# Authors who died after 1953 are still under copyright in the EU (70 years rule)
# These poems should be excluded from extraction for EU deployment
RISKY_AUTHORS_EU = {
    "Edgar A. (Edgar Albert) Guest",      # died 1959
    "Robert W. (Robert William) Service",  # died 1958
}


def strip_metadata_from_poem(text: str) -> str:
    """
    Remove epigraphs, dedications, and metadata blocks from poem text.
    
    Removes:
    - Epigraphs (quoted text before poem)
    - "Written for..." blocks
    - Date/location stamps (e.g., "Baltimore, February 22d, 1875.")
    - "Poem:" prefixes
    - ____ separator pattern followed by location/date
    """
    import re
    
    lines = text.split("\n")
    cleaned_lines = []
    skip_next = False
    found_underscores = False
    
    for i, line in enumerate(lines):
        stripped = line.strip()
        
        # Detect ____ separator pattern (4+ underscores)
        if re.match(r'^_{4,}$', stripped):
            found_underscores = True
            continue
        
        # If we found ____ separator, skip the next line if it looks like location/date metadata
        # Pattern: "Location, Date" or "Location, Month Day, Year"
        if found_underscores:
            # Check if line contains location/date pattern (comma + digits)
            if stripped and ',' in stripped and any(c.isdigit() for c in stripped):
                found_underscores = False  # Reset flag
                continue
            # If line doesn't match metadata pattern, keep it and reset flag
            found_underscores = False
        
        # Skip "Written for..." and similar metadata
        if stripped.startswith(("Written for", "Written in", "Dedicated to")):
            skip_next = True
            continue
        
        # Skip date/location stamps (e.g., "Baltimore, February 22d, 1875.")
        if skip_next and (not stripped or ("," in stripped and any(c.isdigit() for c in stripped))):
            skip_next = False
            continue
        
        # Skip "Poem:" prefixes
        if stripped.startswith("Poem:") and len(stripped) < 50:
            continue
        
        # Skip epigraphs (quoted lines at the start)
        if i < 3 and (stripped.startswith('"') or stripped.startswith("'")):
            continue
        
        cleaned_lines.append(line)
    
    return "\n".join(cleaned_lines)


# ============================================================================
# LOGGING SETUP
# ============================================================================

def setup_logging(logs_dir: Path, mode: str) -> logging.Logger:
    """Configure structured logging to file and console."""
    logs_dir.mkdir(parents=True, exist_ok=True)

    log_file = logs_dir / "extraction.log"

    # Create logger
    logger = logging.getLogger("poetry_extraction")
    logger.setLevel(logging.DEBUG)

    # File handler - detailed
    fh = logging.FileHandler(log_file, encoding='utf-8')
    fh.setLevel(logging.DEBUG)
    fh_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    fh.setFormatter(fh_formatter)

    # Console handler - less verbose
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch_formatter = logging.Formatter('%(levelname)s: %(message)s')
    ch.setFormatter(ch_formatter)

    logger.addHandler(fh)
    logger.addHandler(ch)

    logger.info(f"=" * 80)
    logger.info(f"Starting poetry extraction pipeline - Mode: {mode}")
    logger.info(f"Timestamp: {datetime.now().isoformat()}")
    logger.info(f"=" * 80)

    return logger


# ============================================================================
# DATABASE SETUP
# ============================================================================

def create_database(db_path: Path, logger: logging.Logger) -> None:
    """Create SQLite database with poems schema if it doesn't exist."""
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create poems table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS poems (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            poem_title TEXT NOT NULL,
            poem_author TEXT,
            book_title TEXT,
            book_author TEXT,
            gutenberg_id INTEGER,
            href TEXT,
            gd_path TEXT NOT NULL,
            language TEXT DEFAULT 'en',
            text TEXT NOT NULL,
            line_count INTEGER,
            word_count INTEGER,
            char_count INTEGER,
            poem_tier TEXT,
            poetry_score REAL,
            prose_score REAL,
            extraction_confidence REAL,
            attribution_confidence REAL,
            rights TEXT DEFAULT 'Project Gutenberg Terms of Use',
            rights_url TEXT DEFAULT 'https://www.gutenberg.org/policy/license.html',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create indexes
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_poem_author
        ON poems(poem_author)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_gutenberg_id
        ON poems(gutenberg_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_poetry_score
        ON poems(poetry_score)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_extraction_confidence
        ON poems(extraction_confidence)
    """)

    conn.commit()
    conn.close()

    logger.info(f"Database initialized at: {db_path}")


# ============================================================================
# CHECKPOINT MANAGEMENT
# ============================================================================

class CheckpointManager:
    """Manage checkpoints for resumable processing."""

    def __init__(self, logs_dir: Path, mode: str, logger: logging.Logger):
        self.checkpoint_dir = logs_dir / "checkpoints"
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        self.checkpoint_file = self.checkpoint_dir / f"{mode}.jsonl"
        self.logger = logger
        self.processed_ids = set()

        # Load existing checkpoints
        if self.checkpoint_file.exists():
            with open(self.checkpoint_file, 'r') as f:
                for line in f:
                    record = json.loads(line)
                    self.processed_ids.add(record['gutenberg_id'])
            self.logger.info(f"Loaded {len(self.processed_ids)} checkpoints from {self.checkpoint_file}")

    def has(self, gutenberg_id: int) -> bool:
        """Check if a book has been processed."""
        return gutenberg_id in self.processed_ids

    def add(self, gutenberg_id: int, status: str = "completed", **metadata) -> None:
        """Add a checkpoint for a processed book."""
        if gutenberg_id in self.processed_ids:
            return

        record = {
            'gutenberg_id': gutenberg_id,
            'status': status,
            'timestamp': datetime.now().isoformat(),
            **metadata
        }

        with open(self.checkpoint_file, 'a') as f:
            f.write(json.dumps(record) + '\n')

        self.processed_ids.add(gutenberg_id)
        self.logger.debug(f"Checkpointed book {gutenberg_id}: {status}")


# ============================================================================
# BOOK REPORT MANAGEMENT
# ============================================================================

def write_book_report(logs_dir: Path, gutenberg_id: int, report_data: Dict, logger: logging.Logger) -> None:
    """Write per-book JSON report."""
    books_dir = logs_dir / "books"
    books_dir.mkdir(parents=True, exist_ok=True)

    report_path = books_dir / f"{gutenberg_id}.json"

    report = {
        'gutenberg_id': gutenberg_id,
        'timestamp': datetime.now().isoformat(),
        **report_data
    }

    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    logger.debug(f"Wrote report for book {gutenberg_id} to {report_path}")


# ============================================================================
# UTILITY FUNCTIONS (STUBS FOR PHASE 0)
# ============================================================================

def open_gd_text(zip_path: Path, book_record: Dict, logger: logging.Logger) -> Optional[str]:
    """
    Open and return text from a Gutenberg Dammit book record.

    Args:
        zip_path: Path to the gutenberg-dammit ZIP file
        book_record: Book metadata dictionary from get_metadata
        logger: Logger instance

    Returns:
        Book text as string, or None if failed
    """
    try:
        gd_num = book_record.get('gd-num-padded') or book_record.get('Num')
        if not gd_num:
            logger.warning(f"Book record missing gd_num: {book_record}")
            return None

        # Retrieve text from ZIP using gutenbergdammit
        text = retrieve_one_book(str(zip_path), book_record.get('gd-path'))

        if text:
            logger.debug(f"Retrieved text for gd_num {gd_num}: {len(text)} chars")
            return text
        else:
            logger.warning(f"Empty text for gd_num {gd_num}")
            return None

    except Exception as e:
        logger.error(f"Failed to retrieve text for {book_record.get('gd_num')}: {e}")
        return None


def compute_counts(text: str) -> Tuple[int, int, int]:
    """
    Compute basic text statistics.

    Returns:
        (line_count, word_count, char_count)
    """
    if not text:
        return 0, 0, 0

    lines = text.split('\n')
    line_count = len(lines)

    words = text.split()
    word_count = len(words)

    char_count = len(text)

    return line_count, word_count, char_count


def normalize_for_dedup(title: Optional[str], author: Optional[str], text: str) -> str:
    """
    Normalize title, author, and text for deduplication.

    Returns:
        Normalized string for comparison
    """
    # Stub implementation - will be enhanced in later phases
    parts = []

    if title:
        parts.append(title.lower().strip())

    if author:
        parts.append(author.lower().strip())

    # Use first 500 chars of text as fingerprint
    if text:
        parts.append(text[:500].lower().strip())

    return "|||".join(parts)


# ============================================================================
# PHASE 1: CANDIDATE SELECTION - KEYWORD DEFINITIONS
# ============================================================================

POSITIVE_KEYWORDS = {
    'strong': {  # +3 points each
        'poems', 'poetry', 'sonnets', 'ballads', 'verses'
    },
    'medium': {  # +2 points each
        'verse', 'lyrics', 'lyric', 'odes', 'elegies', 'elegy', 'ode', 'sonnet', 'ballad'
    }
}

NEGATIVE_KEYWORDS = {
    'exclude_hard': {  # -10 points (effectively exclude)
        'criticism', 'critical', 'analysis', 'handbook', 'guide to',
        'history of', 'introduction to', 'study of', 'grammar',
        'biography', 'letters', 'correspondence', 'essays on'
    },
    'drama': {  # -8 points (usually exclude)
        'play', 'plays', 'drama', 'dramatic', 'tragedy', 'comedy',
        'act i', 'scene', 'dramatis personae'
    }
}


# ============================================================================
# PHASE 1: METADATA SCORING
# ============================================================================

def compute_metadata_score(book_record: Dict, logger: logging.Logger) -> Tuple[float, List[str]]:
    """
    Compute metadata score based on keywords in title/subjects/bookshelves.

    Returns:
        (score, reasons) - score is float, reasons is list of matched keywords
    """
    score = 0.0
    reasons = []

    # Gather searchable text from metadata (Title, Author, Subject are lists in gutenberg-dammit)
    searchable_parts = []

    title = book_record.get('Title', [])
    if isinstance(title, list) and title:
        searchable_parts.extend([t.lower() for t in title if isinstance(t, str)])
    elif isinstance(title, str):
        searchable_parts.append(title.lower())

    subjects = book_record.get('Subject', [])
    if isinstance(subjects, list) and subjects:
        searchable_parts.extend([s.lower() for s in subjects if isinstance(s, str)])
    elif isinstance(subjects, str):
        searchable_parts.append(subjects.lower())

    # bookshelves field does not exist in gutenberg-dammit metadata - commented out
    # bookshelves = book_record.get('bookshelves', [])
    # if isinstance(bookshelves, str):
    #     searchable_parts.append(bookshelves.lower())
    # elif isinstance(bookshelves, list):
    #     searchable_parts.extend([b.lower() for b in bookshelves if isinstance(b, str)])

    # Combine into single searchable string
    searchable_text = ' '.join(searchable_parts)

    # Check positive keywords
    for keyword in POSITIVE_KEYWORDS['strong']:
        if keyword in searchable_text:
            score += 3.0
            reasons.append(f"keyword:strong:{keyword}")

    for keyword in POSITIVE_KEYWORDS['medium']:
        if keyword in searchable_text:
            score += 2.0
            reasons.append(f"keyword:medium:{keyword}")

    # Check negative keywords
    for keyword in NEGATIVE_KEYWORDS['exclude_hard']:
        if keyword in searchable_text:
            score -= 10.0
            reasons.append(f"exclude:hard:{keyword}")

    for keyword in NEGATIVE_KEYWORDS['drama']:
        if keyword in searchable_text:
            score -= 8.0
            reasons.append(f"exclude:drama:{keyword}")

    title_preview = ' '.join(searchable_parts)[:50] if searchable_parts else '(no metadata)'
    logger.debug(f"Metadata score for '{title_preview}': {score} | Reasons: {reasons}")

    return score, reasons


# ============================================================================
# PHASE 1: BOILERPLATE STRIPPING
# ============================================================================

def strip_gutenberg_boilerplate(text: str) -> str:
    """
    Remove basic Gutenberg START/END markers.

    Simple version for Phase 1 - just removes common headers/footers.
    """
    if not text:
        return text

    lines = text.split('\n')

    # Find START marker
    start_idx = 0
    for i, line in enumerate(lines):
        line_upper = line.upper()
        if '***START' in line_upper or 'START OF TH' in line_upper:
            start_idx = i + 1
            break

    # Find END marker
    end_idx = len(lines)
    for i in range(len(lines) - 1, -1, -1):
        line_upper = lines[i].upper()
        if '***END' in line_upper or 'END OF TH' in line_upper:
            end_idx = i
            break

    # Return stripped text
    stripped = '\n'.join(lines[start_idx:end_idx])
    return stripped.strip()


# ============================================================================
# PHASE 1: CONTENT FEATURE EXTRACTION
# ============================================================================

def extract_content_features(text: str, sample_chars: int = 20000) -> Dict:
    """
    Extract content features from text sample for poetry detection.

    Args:
        text: Book text (already stripped of boilerplate)
        sample_chars: Number of characters to sample (default: 20000)

    Returns:
        Dictionary with features:
        - newline_density: ratio of newlines to total chars
        - avg_line_length: mean line length in chars
        - paragraph_ratio: ratio of long lines (>80 chars) to total lines
    """
    if not text:
        return {
            'newline_density': 0.0,
            'avg_line_length': 0.0,
            'paragraph_ratio': 0.0,
            'sample_size': 0
        }

    # Take first N chars
    sample = text[:sample_chars]

    # Compute newline density
    newline_count = sample.count('\n')
    newline_density = newline_count / len(sample) if len(sample) > 0 else 0.0

    # Compute average line length
    lines = sample.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]

    if non_empty_lines:
        avg_line_length = sum(len(line) for line in non_empty_lines) / len(non_empty_lines)
    else:
        avg_line_length = 0.0

    # Compute paragraph ratio (lines > 80 chars)
    if non_empty_lines:
        long_lines = sum(1 for line in non_empty_lines if len(line) > 80)
        paragraph_ratio = long_lines / len(non_empty_lines)
    else:
        paragraph_ratio = 0.0

    return {
        'newline_density': round(newline_density, 4),
        'avg_line_length': round(avg_line_length, 2),
        'paragraph_ratio': round(paragraph_ratio, 3),
        'sample_size': len(sample)
    }


# ============================================================================
# PHASE 1: POETRY LIKENESS SCORING
# ============================================================================

def compute_poetry_likeness(features: Dict) -> Tuple[float, List[str]]:
    """
    Compute poetry likeness score from content features.

    Poetry signals:
    - High newline density (> 0.02)
    - Short average line length (< 60)
    - Low paragraph ratio (< 0.30)

    Returns:
        (poetry_likeness_score, reasons)
    """
    score = 0.0
    reasons = []

    newline_density = features.get('newline_density', 0.0)
    avg_line_length = features.get('avg_line_length', 0.0)
    paragraph_ratio = features.get('paragraph_ratio', 0.0)

    # Newline density scoring (0.0 - 0.4 scale)
    if newline_density > 0.02:
        # Good poetry signal
        newline_score = min(0.4, newline_density * 10)  # Cap at 0.4
        score += newline_score
        reasons.append(f"high_newline_density:{newline_density:.4f}")
    else:
        reasons.append(f"low_newline_density:{newline_density:.4f}")

    # Average line length scoring (0.0 - 0.4 scale)
    if avg_line_length < 60 and avg_line_length > 0:
        # Shorter lines = more poetry-like
        line_score = 0.4 * (60 - avg_line_length) / 60
        score += line_score
        reasons.append(f"short_avg_line:{avg_line_length:.2f}")
    else:
        reasons.append(f"long_avg_line:{avg_line_length:.2f}")

    # Paragraph ratio scoring (0.0 - 0.2 scale)
    if paragraph_ratio < 0.30:
        # Fewer long lines = more poetry-like
        para_score = 0.2 * (0.30 - paragraph_ratio) / 0.30
        score += para_score
        reasons.append(f"low_paragraph_ratio:{paragraph_ratio:.3f}")
    else:
        reasons.append(f"high_paragraph_ratio:{paragraph_ratio:.3f}")

    # Score is on 0.0 to 1.0 scale
    return round(score, 3), reasons


# ============================================================================
# PHASE 2: MULTI-STAGE CLEANING
# ============================================================================

# Stage 1: START/END patterns (in priority order)
START_PATTERNS = [
    r'\*{3,}\s*START OF (THIS |THE )?PROJECT GUTENBERG EBOOK',
    r'\*{3,}\s*START OF',
    r'START OF (THIS |THE )?PROJECT GUTENBERG',
    r'\*+\s*END\s*\*+\s*THE SMALL PRINT',  # pre-1990s
    r'<<THIS ELECTRONIC VERSION OF'
]

END_PATTERNS = [
    r'\*{3,}\s*END OF (THIS |THE )?PROJECT GUTENBERG EBOOK',
    r'\*{3,}\s*END OF',
    r'End of (the )?Project Gutenberg'
]


def stage1_robust_start_end(text: str, logger: logging.Logger) -> Tuple[str, Dict]:
    """
    Stage 1: Robust START/END marker detection and removal.

    Handles multiple markers, tries patterns in order, uses LAST start marker.

    Returns:
        (cleaned_text, metadata_dict)
    """
    metadata = {
        'start_marker_used': None,
        'start_position': 0,
        'end_marker_used': None,
        'end_position': len(text),
        'marker_missing': False,
        'multiple_starts_found': False
    }

    if not text:
        metadata['marker_missing'] = True
        return text, metadata

    # Find START markers
    start_matches = []
    for pattern in START_PATTERNS:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            start_matches.append({
                'pattern': pattern,
                'position': match.end(),
                'match_text': match.group()
            })

    # Use LAST start marker if multiple found
    if start_matches:
        if len(start_matches) > 1:
            metadata['multiple_starts_found'] = True
            logger.debug(f"Found {len(start_matches)} START markers, using LAST one")

        # Sort by position and take last
        start_matches.sort(key=lambda x: x['position'])
        chosen_start = start_matches[-1]

        # Verify substantial text follows (>1000 chars)
        remaining_text = text[chosen_start['position']:]
        if len(remaining_text) > 1000:
            metadata['start_marker_used'] = chosen_start['match_text']
            metadata['start_position'] = chosen_start['position']
            text = remaining_text
            logger.debug(f"START marker: '{chosen_start['match_text'][:50]}' at position {chosen_start['position']}")
        else:
            logger.warning(f"START marker found but insufficient text follows ({len(remaining_text)} chars)")
            metadata['marker_missing'] = True
    else:
        logger.warning("No START marker found, using full text")
        metadata['marker_missing'] = True

    # Find END markers
    end_matches = []
    for pattern in END_PATTERNS:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            end_matches.append({
                'pattern': pattern,
                'position': match.start(),
                'match_text': match.group()
            })

    # Use FIRST end marker
    if end_matches:
        end_matches.sort(key=lambda x: x['position'])
        chosen_end = end_matches[0]

        metadata['end_marker_used'] = chosen_end['match_text']
        metadata['end_position'] = metadata['start_position'] + chosen_end['position']
        text = text[:chosen_end['position']]
        logger.debug(f"END marker: '{chosen_end['match_text'][:50]}' at position {chosen_end['position']}")
    else:
        logger.warning("No END marker found")
        if not metadata['marker_missing']:
            metadata['marker_missing'] = True

    return text, metadata


def stage2_remove_front_matter(text: str, logger: logging.Logger) -> Tuple[str, List[Dict]]:
    """
    Stage 2: Remove front matter (TOC, PREFACE, BIOGRAPHICAL sections).

    Returns:
        (cleaned_text, spans_removed)
    """
    spans_removed = []
    lines = text.split('\n')

    # Track sections to remove
    remove_ranges = []

    # 1. TABLE OF CONTENTS detection
    toc_pattern = re.compile(r'^(CONTENTS|TABLE OF CONTENTS)', re.IGNORECASE)
    for i, line in enumerate(lines):
        if toc_pattern.search(line.strip()):
            # Check next 50 lines for TOC indicators
            toc_indicators = 0
            toc_end = i + 1

            for j in range(i + 1, min(i + 51, len(lines))):
                line_text = lines[j].strip()
                # Look for page numbers or dotted leaders
                if re.search(r'\d+\s*$', line_text) or '...' in line_text or '· · ·' in line_text:
                    toc_indicators += 1
                    toc_end = j + 1

            # If >50% of lines look like TOC entries
            if toc_indicators > 25:
                remove_ranges.append((i, toc_end))
                spans_removed.append({
                    'type': 'toc',
                    'start_line': i,
                    'end_line': toc_end,
                    'reason': f'dotted_leaders_detected ({toc_indicators} indicators)'
                })
                logger.debug(f"TOC detected at lines {i}-{toc_end}")
                break

    # 2. PREFACE/INTRODUCTION blocks
    preface_pattern = re.compile(
        r'^(PREFACE|FOREWORD|INTRODUCTION|DEDICATION|AUTHOR\'S NOTE|EDITOR\'S NOTE|TRANSLATOR\'S NOTE)',
        re.IGNORECASE
    )

    for i, line in enumerate(lines):
        # Skip if already in a remove range
        if any(start <= i < end for start, end in remove_ranges):
            continue

        if preface_pattern.search(line.strip()):
            # Find end: next major section OR 50+ consecutive short content
            section_end = i + 1

            # Look for next section header or sustained verse
            blank_run = 0
            for j in range(i + 1, min(i + 500, len(lines))):
                line_text = lines[j].strip()

                # Check for blank line runs
                if not line_text:
                    blank_run += 1
                    if blank_run > 50:
                        section_end = j
                        break
                else:
                    blank_run = 0

                # Check for next major section header (all caps, short)
                if len(line_text) > 0 and line_text.isupper() and len(line_text) < 50:
                    section_end = j
                    break

                section_end = j + 1

            remove_ranges.append((i, section_end))
            spans_removed.append({
                'type': 'preface',
                'start_line': i,
                'end_line': section_end,
                'reason': f'{line.strip()[:30]}_header'
            })
            logger.debug(f"PREFACE detected at lines {i}-{section_end}")

    # 3. BIOGRAPHICAL/HISTORICAL blocks
    bio_pattern = re.compile(r'^(BIOGRAPHICAL|LIFE OF|ABOUT THE|MEMOIR)', re.IGNORECASE)

    for i, line in enumerate(lines):
        # Skip if already in a remove range
        if any(start <= i < end for start, end in remove_ranges):
            continue

        if bio_pattern.search(line.strip()):
            # Check next 20 lines for biographical keywords
            has_bio_content = False
            section_end = i + 1

            for j in range(i + 1, min(i + 100, len(lines))):
                line_text = lines[j].lower()
                if any(keyword in line_text for keyword in ['born', 'died', '18', '19']):
                    has_bio_content = True

                # Find end similar to preface
                if lines[j].strip() and lines[j].strip().isupper() and len(lines[j].strip()) < 50:
                    section_end = j
                    break
                section_end = j + 1

            if has_bio_content:
                remove_ranges.append((i, section_end))
                spans_removed.append({
                    'type': 'biographical',
                    'start_line': i,
                    'end_line': section_end,
                    'reason': 'biographical_content_detected'
                })
                logger.debug(f"BIOGRAPHICAL detected at lines {i}-{section_end}")

    # Apply removals (in reverse order to maintain line numbers)
    remove_ranges.sort(reverse=True)
    for start, end in remove_ranges:
        del lines[start:end]

    cleaned_text = '\n'.join(lines)
    return cleaned_text, spans_removed


def stage3_remove_back_matter(text: str, logger: logging.Logger) -> Tuple[str, List[Dict]]:
    """
    Stage 3: Remove back matter (APPENDIX, NOTES, GLOSSARY, etc.).

    Returns:
        (cleaned_text, spans_removed)
    """
    spans_removed = []
    lines = text.split('\n')

    # Pattern for back matter sections
    back_matter_pattern = re.compile(
        r'^(APPENDIX|NOTES|GLOSSARY|INDEX|BIBLIOGRAPHY|NOTES TO)',
        re.IGNORECASE
    )

    # Find last occurrence of back matter marker
    back_matter_start = None
    for i in range(len(lines) - 1, -1, -1):
        if back_matter_pattern.search(lines[i].strip()):
            # Verify this is in the back (at least 70% through the text)
            if i > len(lines) * 0.7:
                back_matter_start = i
                break

    if back_matter_start is not None:
        removed_type = lines[back_matter_start].strip()
        spans_removed.append({
            'type': 'back_matter',
            'start_line': back_matter_start,
            'end_line': len(lines),
            'reason': f'{removed_type}_marker'
        })
        logger.debug(f"Back matter detected at line {back_matter_start}: {removed_type}")

        # Remove from marker to end
        lines = lines[:back_matter_start]

    cleaned_text = '\n'.join(lines)
    return cleaned_text, spans_removed


def stage4_remove_inline_annotations(text: str, logger: logging.Logger) -> Tuple[str, Dict]:
    """
    Stage 4: Remove inline annotations (illustrations, footnotes, page numbers).

    Returns:
        (cleaned_text, counts_dict)
    """
    counts = {
        'illustrations': 0,
        'footnotes': 0,
        'page_numbers': 0
    }

    # 1. Remove bracketed editorial content
    illustration_pattern = r'\[Illustration:.*?\]'
    text, count = re.subn(illustration_pattern, '', text, flags=re.IGNORECASE | re.DOTALL)
    counts['illustrations'] += count

    footnote_pattern = r'\[Footnote:.*?\]'
    text, count = re.subn(footnote_pattern, '', text, flags=re.IGNORECASE | re.DOTALL)
    counts['footnotes'] += count

    editor_pattern = r'\[Editor.*?\]'
    text, count = re.subn(editor_pattern, '', text, flags=re.IGNORECASE | re.DOTALL)
    counts['illustrations'] += count

    # 2. Remove footnote markers [1], [2], etc.
    footnote_marker_pattern = r'\[\d+\]'
    text, count = re.subn(footnote_marker_pattern, '', text)
    counts['footnotes'] += count

    # 3. Remove page numbers (standalone lines)
    lines = text.split('\n')
    filtered_lines = []

    for line in lines:
        stripped = line.strip()
        # Remove lines that are just "Page N" or just a number
        if re.match(r'^Page\s+\d+$', stripped, re.IGNORECASE):
            counts['page_numbers'] += 1
            continue
        if re.match(r'^\d+$', stripped) and len(stripped) < 5:
            counts['page_numbers'] += 1
            continue
        filtered_lines.append(line)

    text = '\n'.join(filtered_lines)

    logger.debug(f"Inline removals: {counts}")

    return text, counts


def multi_stage_clean(text: str, gutenberg_id: int, logger: logging.Logger) -> Tuple[str, Dict]:
    """
    Orchestrate all cleaning stages.

    Returns:
        (cleaned_text, full_metadata)
    """
    logger.info(f"  Stage 1: START/END detection")
    text, stage1_meta = stage1_robust_start_end(text, logger)

    logger.info(f"  Stage 2: Front matter removal")
    text, stage2_spans = stage2_remove_front_matter(text, logger)

    logger.info(f"  Stage 3: Back matter removal")
    text, stage3_spans = stage3_remove_back_matter(text, logger)

    logger.info(f"  Stage 4: Inline annotations removal")
    text, stage4_counts = stage4_remove_inline_annotations(text, logger)

    # Combine all metadata
    all_spans = stage2_spans + stage3_spans

    # Compute stats on cleaned text
    lines = text.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]

    if non_empty_lines:
        line_lengths = [len(line) for line in non_empty_lines]
        median_line_len = sorted(line_lengths)[len(line_lengths) // 2]
        newline_density = text.count('\n') / len(text) if len(text) > 0 else 0.0
    else:
        median_line_len = 0
        newline_density = 0.0

    metadata = {
        **stage1_meta,
        'spans_removed': all_spans,
        'inline_removed': stage4_counts,
        'cleaned_stats': {
            'newline_density': round(newline_density, 4),
            'median_line_len': round(median_line_len, 2),
            'char_count': len(text),
            'line_count': len(lines)
        }
    }

    logger.info(f"  Cleaned: {len(text):,} chars, {len(lines):,} lines, "
               f"{len(all_spans)} spans removed, {sum(stage4_counts.values())} inline annotations removed")

    return text, metadata


# ============================================================================
# PHASE 3: WORK-TYPE DETECTION & SEGMENTATION
# ============================================================================

# Character name blacklist (common play characters to exclude)
CHARACTER_BLACKLIST = {
    'HAMLET', 'OPHELIA', 'CLAUDIUS', 'GERTRUDE', 'POLONIUS', 'LAERTES', 'HORATIO',
    'MACBETH', 'LADY MACBETH', 'BANQUO', 'DUNCAN', 'MACDUFF', 'MALCOLM',
    'OTHELLO', 'IAGO', 'DESDEMONA', 'CASSIO', 'EMILIA', 'RODERIGO',
    'ROMEO', 'JULIET', 'MERCUTIO', 'TYBALT', 'BENVOLIO', 'NURSE', 'FRIAR LAWRENCE',
    'PROSPERO', 'MIRANDA', 'ARIEL', 'CALIBAN', 'FERDINAND', 'ANTONIO',
    'LEAR', 'CORDELIA', 'GONERIL', 'REGAN', 'GLOUCESTER', 'EDMUND', 'EDGAR', 'KENT',
    'PORTIA', 'SHYLOCK', 'BASSANIO', 'ANTONIO', 'GRATIANO', 'LORENZO', 'JESSICA',
    'OBERON', 'TITANIA', 'PUCK', 'BOTTOM', 'HELENA', 'HERMIA', 'LYSANDER', 'DEMETRIUS',
    'BRUTUS', 'CAESAR', 'CASSIUS', 'ANTONY', 'MARK ANTONY', 'CASCA', 'PORTIA',
    'CLEOPATRA', 'ENOBARBUS', 'OCTAVIUS', 'LEPIDUS',
    'PERICLES', 'THAISA', 'MARINA', 'LEONTES', 'HERMIONE', 'PERDITA', 'FLORIZEL',
    'FALSTAFF', 'PRINCE HAL', 'HOTSPUR', 'KING HENRY', 'MISTRESS QUICKLY',
    'PETRUCHIO', 'KATHERINA', 'BIANCA', 'BAPTISTA', 'TRANIO', 'LUCENTIO',
    'ROSALIND', 'ORLANDO', 'CELIA', 'TOUCHSTONE', 'JAQUES', 'OLIVER',
    'BEATRICE', 'BENEDICK', 'HERO', 'CLAUDIO', 'DON PEDRO', 'DON JOHN',
    'VIOLA', 'ORSINO', 'OLIVIA', 'MALVOLIO', 'FESTE', 'SIR TOBY', 'MARIA',
    'CHORUS', 'MESSENGER', 'SERVANT', 'SOLDIER', 'GUARD', 'CAPTAIN', 'LORD', 'LADY'
}

# Structural terms that are NOT poem titles
STRUCTURAL_BLACKLIST = {
    'NOTES', 'APPENDIX', 'CONTENTS', 'INDEX', 'GLOSSARY', 'PREFACE',
    'INTRODUCTION', 'DEDICATION', 'EPILOGUE', 'PROLOGUE', 'ARGUMENT'
}


def detect_work_type(text: str, logger: logging.Logger) -> Tuple[str, Optional[str]]:
    """
    Detect work type: verse_drama, long_narrative, or anthology_collection.

    Returns:
        (work_type, exclusion_reason or None)
    """
    # VERSE_DRAMA detection
    verse_drama_signals = 0

    # Signal 1: ACT/SCENE markers
    if re.search(r'\bACT\s+[IVX]+', text, re.IGNORECASE):
        verse_drama_signals += 1
        logger.debug("Found ACT marker")
    if re.search(r'\bSCENE\s+[IVX]+', text, re.IGNORECASE):
        verse_drama_signals += 1
        logger.debug("Found SCENE marker")

    # Signal 2: DRAMATIS PERSONAE
    if re.search(r'\bDRAMATIS PERSONAE\b', text, re.IGNORECASE):
        verse_drama_signals += 1
        logger.debug("Found DRAMATIS PERSONAE")

    # Signal 3: Speaker labels (NAME:)
    speaker_pattern = re.compile(r'^[A-Z][A-Z\s]+:\s', re.MULTILINE)
    speaker_matches = speaker_pattern.findall(text[:50000])  # Check first 50k chars
    if len(speaker_matches) > 10:
        verse_drama_signals += 1
        logger.debug(f"Found {len(speaker_matches)} speaker labels")

    if verse_drama_signals >= 2:
        return 'verse_drama', 'contains_dramatic_elements'

    # LONG_NARRATIVE detection
    long_narrative_signals = 0

    # Signal 1: Sequential CANTOs
    canto_pattern = re.compile(r'\bCANTO\s+([IVX]+|\d+)', re.IGNORECASE)
    canto_matches = canto_pattern.findall(text)
    if len(canto_matches) >= 3:
        long_narrative_signals += 1
        logger.debug(f"Found {len(canto_matches)} CANTO markers")

    # Signal 2: Sequential BOOKs
    book_pattern = re.compile(r'\bBOOK\s+([IVX]+|\d+)', re.IGNORECASE)
    book_matches = book_pattern.findall(text)
    if len(book_matches) >= 3:
        long_narrative_signals += 1
        logger.debug(f"Found {len(book_matches)} BOOK markers")

    # Signal 3: ARGUMENT near start
    if re.search(r'\bARGUMENT\b', text[:10000], re.IGNORECASE):
        long_narrative_signals += 1
        logger.debug("Found ARGUMENT near start")

    # Signal 4: Very long with few clear boundaries
    if len(text) > 100000:
        # Quick check for title-like patterns
        title_pattern = re.compile(r'\n\n([A-Z][A-Z\s,.\'-]{2,60})\n\n')
        title_matches = title_pattern.findall(text)
        if len(title_matches) < 10:
            long_narrative_signals += 1
            logger.debug(f"Very long text ({len(text)} chars) with few titles ({len(title_matches)})")

    if long_narrative_signals >= 2:
        return 'long_narrative', 'long_form_narrative_poem'

    # Default: anthology/collection
    return 'anthology_collection', None


def is_verse_like_block(text: str, min_lines: int = 4) -> bool:
    """
    Check if a text block looks like verse (short lines, high newline density).
    """
    lines = text.split('\n')
    non_empty = [line for line in lines if line.strip()]

    if len(non_empty) < min_lines:
        return False

    # Check average line length
    avg_len = sum(len(line) for line in non_empty) / len(non_empty)
    if avg_len > 80:
        return False

    # Check newline density
    newline_density = text.count('\n') / len(text) if len(text) > 0 else 0
    if newline_density < 0.015:
        return False

    return True


def is_toc_like(text: str) -> bool:
    """
    Check if text looks like a table of contents.
    """
    lines = text.split('\n')
    non_empty = [line for line in lines if line.strip()]

    if len(non_empty) < 3:
        return False

    # Check for TOC indicators: dotted leaders, page numbers
    toc_indicators = 0
    for line in non_empty[:20]:  # Check first 20 lines
        if '...' in line or '· · ·' in line:
            toc_indicators += 1
        if re.search(r'\d+\s*$', line):
            toc_indicators += 1

    return toc_indicators > len(non_empty) * 0.3


def detector_all_caps(text: str, logger: logging.Logger) -> List[Dict]:
    r"""
    DETECTOR 1: All caps titles.

    Pattern: \n\n([A-Z][A-Z\s,.\'-]{2,60})\n\n
    """
    segments = []
    pattern = re.compile(r'\n\n([A-Z][A-Z\s,.\'-]{2,60})\n\n')

    matches = list(pattern.finditer(text))
    logger.debug(f"All caps detector: Found {len(matches)} potential titles")

    for i, match in enumerate(matches):
        title_raw = match.group(1).strip()

        # Skip structural terms
        if title_raw.upper() in STRUCTURAL_BLACKLIST:
            continue

        # Skip character names from plays
        if title_raw.upper() in CHARACTER_BLACKLIST:
            continue

        # Extract body (from end of title to next title or end of text)
        start_pos = match.end()
        if i + 1 < len(matches):
            end_pos = matches[i + 1].start()
        else:
            end_pos = len(text)

        body = text[start_pos:end_pos].strip()

        # Skip if TOC-like
        if is_toc_like(body[:1000]):
            continue

        # Skip if not verse-like
        if not is_verse_like_block(body[:2000]):
            continue

        segments.append({
            'title_raw': title_raw,
            'start_pos': start_pos,
            'end_pos': end_pos,
            'body': body
        })

    return segments


def detector_title_case(text: str, logger: logging.Logger) -> List[Dict]:
    r"""
    DETECTOR 2: Title case titles.

    Pattern: \n\n([A-Z][a-z][A-Za-z\s,.\'-]{2,60})\n\n
    """
    segments = []
    pattern = re.compile(r'\n\n([A-Z][a-z][A-Za-z\s,.\'-]{2,60})\n\n')

    matches = list(pattern.finditer(text))
    logger.debug(f"Title case detector: Found {len(matches)} potential titles")

    for i, match in enumerate(matches):
        title_raw = match.group(1).strip()

        # Skip structural terms
        if title_raw.upper() in STRUCTURAL_BLACKLIST:
            continue

        # Skip character names
        if title_raw.upper() in CHARACTER_BLACKLIST:
            continue

        # Extract body
        start_pos = match.end()
        if i + 1 < len(matches):
            end_pos = matches[i + 1].start()
        else:
            end_pos = len(text)

        body = text[start_pos:end_pos].strip()

        # Validation
        if is_toc_like(body[:1000]):
            continue

        if not is_verse_like_block(body[:2000]):
            continue

        segments.append({
            'title_raw': title_raw,
            'start_pos': start_pos,
            'end_pos': end_pos,
            'body': body
        })

    return segments


def detector_roman_numerals(text: str, logger: logging.Logger) -> List[Dict]:
    r"""
    DETECTOR 3: Roman numeral titles.

    Pattern: \n\n([IVXLCDM]+\.?)\n\n
    """
    segments = []
    pattern = re.compile(r'\n\n([IVXLCDM]+\.?)\n\n')

    matches = list(pattern.finditer(text))
    logger.debug(f"Roman numerals detector: Found {len(matches)} potential titles")

    # Need at least 5 sequential numerals
    if len(matches) < 5:
        return segments

    for i, match in enumerate(matches):
        title_raw = match.group(1).strip()

        # Extract body
        start_pos = match.end()
        if i + 1 < len(matches):
            end_pos = matches[i + 1].start()
        else:
            end_pos = len(text)

        body = text[start_pos:end_pos].strip()

        # Validation
        if is_toc_like(body[:1000]):
            continue

        if not is_verse_like_block(body[:2000]):
            continue

        segments.append({
            'title_raw': title_raw,
            'start_pos': start_pos,
            'end_pos': end_pos,
            'body': body
        })

    return segments


def detector_arabic_numerals(text: str, logger: logging.Logger) -> List[Dict]:
    r"""
    DETECTOR 4: Arabic numeral titles.

    Pattern: \n\n(\d+\.?)\n\n
    """
    segments = []
    pattern = re.compile(r'\n\n(\d+\.?)\n\n')

    matches = list(pattern.finditer(text))
    logger.debug(f"Arabic numerals detector: Found {len(matches)} potential titles")

    # Need at least 5 sequential numerals
    if len(matches) < 5:
        return segments

    for i, match in enumerate(matches):
        title_raw = match.group(1).strip()

        # Extract body
        start_pos = match.end()
        if i + 1 < len(matches):
            end_pos = matches[i + 1].start()
        else:
            end_pos = len(text)

        body = text[start_pos:end_pos].strip()

        # Validation
        if is_toc_like(body[:1000]):
            continue

        if not is_verse_like_block(body[:2000]):
            continue

        segments.append({
            'title_raw': title_raw,
            'start_pos': start_pos,
            'end_pos': end_pos,
            'body': body
        })

    return segments


def detector_separator_lines(text: str, logger: logging.Logger) -> List[Dict]:
    r"""
    DETECTOR 5: Separator lines (*** or ---).

    Pattern: \n\n(\*\s*\*\s*\*|---+)\n\n
    """
    segments = []
    pattern = re.compile(r'\n\n(\*\s*\*\s*\*|---+)\n\n')

    matches = list(pattern.finditer(text))
    logger.debug(f"Separator detector: Found {len(matches)} separators")

    for i, match in enumerate(matches):
        separator = match.group(1).strip()

        # Extract body (use separator as untitled marker)
        start_pos = match.end()
        if i + 1 < len(matches):
            end_pos = matches[i + 1].start()
        else:
            end_pos = len(text)

        body = text[start_pos:end_pos].strip()

        # Validation
        if not is_verse_like_block(body[:2000]):
            continue

        segments.append({
            'title_raw': f'[Untitled {i + 1}]',
            'start_pos': start_pos,
            'end_pos': end_pos,
            'body': body
        })

    return segments


def validate_segment(body: str) -> Tuple[bool, List[str]]:
    """
    Validate a segment to ensure it's a poem, not TOC or prose.

    Returns:
        (is_valid, validation_flags)
    """
    flags = []

    lines = body.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]

    # Check 1: Line count (4-300)
    if len(non_empty_lines) < 4:
        flags.append('too_few_lines')
        return False, flags
    if len(non_empty_lines) > 300:
        flags.append('too_many_lines')
        return False, flags

    # Check 2: Average line length (<80 chars)
    avg_line_len = sum(len(line) for line in non_empty_lines) / len(non_empty_lines)
    if avg_line_len > 80:
        flags.append('long_avg_line')
        return False, flags

    # Check 3: Newline density (>0.015)
    newline_density = body.count('\n') / len(body) if len(body) > 0 else 0
    if newline_density < 0.015:
        flags.append('low_newline_density')
        return False, flags

    # Check 4: Not TOC-like
    if is_toc_like(body):
        flags.append('toc_like')
        return False, flags

    # Check 5: Not prose-like (sentence count / line count < 0.7)
    sentence_count = body.count('.') + body.count('!') + body.count('?')
    if len(non_empty_lines) > 0:
        sentence_ratio = sentence_count / len(non_empty_lines)
        if sentence_ratio > 0.7:
            flags.append('prose_like')
            return False, flags

    # Check 6: Reject fragments starting with lowercase (mid-sentence extraction)
    first_line = non_empty_lines[0].strip()
    if first_line and first_line[0].islower():
        flags.append('lowercase_start')
        return False, flags

    return True, flags


def score_segmentation(segments: List[Dict], logger: logging.Logger) -> Dict:
    """
    Score a segmentation strategy.

    Returns:
        {
            'segment_count': int,
            'valid_count': int,
            'valid_ratio': float,
            'length_variance': float,
            'title_quality': float,
            'score': float
        }
    """
    if not segments:
        return {
            'segment_count': 0,
            'valid_count': 0,
            'valid_ratio': 0.0,
            'length_variance': 0.0,
            'title_quality': 0.0,
            'score': 0.0
        }

    # Validate each segment
    valid_count = 0
    lengths = []

    for seg in segments:
        is_valid, flags = validate_segment(seg['body'])
        if is_valid:
            valid_count += 1
        lengths.append(len(seg['body']))

    # Compute metrics
    valid_ratio = valid_count / len(segments) if len(segments) > 0 else 0.0

    # Length variance (normalized)
    if len(lengths) > 1:
        variance = statistics.variance(lengths)
        mean_length = statistics.mean(lengths)
        length_variance = variance / (mean_length ** 2) if mean_length > 0 else 1.0
    else:
        length_variance = 0.0

    # Title quality (% not in blacklists)
    quality_count = 0
    for seg in segments:
        title_upper = seg['title_raw'].upper()
        if title_upper not in STRUCTURAL_BLACKLIST and title_upper not in CHARACTER_BLACKLIST:
            quality_count += 1

    title_quality = quality_count / len(segments) if len(segments) > 0 else 0.0

    # Compute final score
    score = (valid_ratio * 0.5) + (title_quality * 0.3) - (min(length_variance, 1.0) * 0.2)

    return {
        'segment_count': len(segments),
        'valid_count': valid_count,
        'valid_ratio': round(valid_ratio, 3),
        'length_variance': round(length_variance, 3),
        'title_quality': round(title_quality, 3),
        'score': round(score, 3)
    }


def segment_book(cleaned_text: str, gutenberg_id: int, logger: logging.Logger) -> Dict:
    """
    Orchestrate segmentation: detect work type, run detectors, score, choose best.

    Returns:
        Full segmentation metadata dictionary
    """
    logger.info(f"  Detecting work type...")
    work_type, exclusion_reason = detect_work_type(cleaned_text, logger)
    logger.info(f"  Work type: {work_type}")

    if work_type in ['verse_drama', 'long_narrative']:
        logger.info(f"  ❌ Excluded: {exclusion_reason}")
        return {
            'gutenberg_id': gutenberg_id,
            'work_type': work_type,
            'excluded': True,
            'exclusion_reason': exclusion_reason,
            'detectors_tried': {},
            'chosen_strategy': None,
            'chosen_score': 0.0,
            'segments': []
        }

    # Run all detectors
    logger.info(f"  Running segmentation detectors...")

    detectors = {
        'all_caps': detector_all_caps,
        'title_case': detector_title_case,
        'roman': detector_roman_numerals,
        'arabic': detector_arabic_numerals,
        'separator': detector_separator_lines
    }

    detector_results = {}
    detector_segments = {}

    for name, detector_func in detectors.items():
        logger.debug(f"  Running {name} detector...")
        segments = detector_func(cleaned_text, logger)
        score_data = score_segmentation(segments, logger)

        detector_results[name] = score_data
        detector_segments[name] = segments

        logger.info(f"  {name}: {score_data['segment_count']} segments, score={score_data['score']}")

    # Choose best detector
    best_strategy = max(detector_results.keys(), key=lambda k: detector_results[k]['score'])
    best_score = detector_results[best_strategy]['score']
    best_segments = detector_segments[best_strategy]

    logger.info(f"  ✅ Chosen strategy: {best_strategy} (score={best_score})")

    # Convert segments to final format with line numbers
    final_segments = []
    text_lines = cleaned_text.split('\n')

    for i, seg in enumerate(best_segments):
        # Find line numbers
        start_char_pos = seg['start_pos']
        end_char_pos = seg['end_pos']

        # Count lines up to start_pos
        start_line = cleaned_text[:start_char_pos].count('\n')
        end_line = cleaned_text[:end_char_pos].count('\n')

        # Validate segment
        is_valid, validation_flags = validate_segment(seg['body'])

        # Clean title
        title_cleaned = seg['title_raw'].strip()
        if not title_cleaned.startswith('['):
            # Convert to title case if all caps
            if title_cleaned.isupper():
                title_cleaned = title_cleaned.title()

        final_segments.append({
            'index': i,
            'title_raw': seg['title_raw'],
            'title_cleaned': title_cleaned,
            'start_line': start_line,
            'end_line': end_line,
            'line_count': len(seg['body'].split('\n')),
            'char_count': len(seg['body']),
            'valid': is_valid,
            'validation_flags': validation_flags
        })

    return {
        'gutenberg_id': gutenberg_id,
        'work_type': work_type,
        'excluded': False,
        'exclusion_reason': None,
        'detectors_tried': detector_results,
        'chosen_strategy': best_strategy,
        'chosen_score': best_score,
        'segments': final_segments
    }


# ============================================================================
# PHASE 4: POEM EXTRACTION & CLASSIFICATION
# ============================================================================

# Function words for vocabulary feature
FUNCTION_WORDS = {'the', 'a', 'an', 'is', 'was', 'of', 'to', 'in', 'and', 'or', 'but', 'for', 'on', 'at', 'by'}


def compute_poem_features(text: str) -> Dict:
    """
    Compute multi-feature classification scores for poetry vs prose.

    Returns:
        Dictionary with all features and scores
    """
    lines = text.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]

    if not non_empty_lines:
        return {
            'line_count': 0,
            'features': {},
            'poetry_score': 0.0,
            'prose_score': 1.0
        }

    # Basic counts
    line_count = len(non_empty_lines)
    char_count = len(text)
    words = text.split()
    word_count = len(words)

    # PUNCTUATION FEATURES
    # Line-end punctuation ratio
    line_end_punct = sum(1 for line in non_empty_lines if line.rstrip() and line.rstrip()[-1] in '.!?;:')
    line_end_punct_ratio = line_end_punct / line_count

    # Comma density
    comma_count = text.count(',')
    comma_density = comma_count / line_count if line_count > 0 else 0

    # CAPITALIZATION FEATURES
    # Line-initial capital ratio
    line_initial_cap = sum(1 for line in non_empty_lines if line.strip() and line.strip()[0].isupper())
    line_initial_cap_ratio = line_initial_cap / line_count

    # SENTENCE vs LINE FEATURES
    # Sentence count (approximate)
    sentence_count = text.count('.') + text.count('!') + text.count('?')
    sentence_to_line_ratio = sentence_count / line_count if line_count > 0 else 0

    # VOCABULARY FEATURES
    # Function word density
    words_lower = [w.lower().strip('.,!?;:()[]{}"-') for w in words]
    function_word_count = sum(1 for w in words_lower if w in FUNCTION_WORDS)
    function_word_density = function_word_count / word_count if word_count > 0 else 0

    # SCORING
    poetry_points = 0.0
    prose_points = 0.0
    max_points = 0.0

    # Punctuation scoring (weight: 3.0)
    if line_end_punct_ratio < 0.30:
        poetry_points += 3.0
    elif line_end_punct_ratio < 0.55:
        poetry_points += 1.0
    else:
        prose_points += 3.0
    max_points += 3.0

    if comma_density < 0.8:
        poetry_points += 2.0
    elif comma_density < 1.5:
        poetry_points += 1.0
    else:
        prose_points += 2.0
    max_points += 2.0

    # Capitalization scoring (weight: 2.5)
    if line_initial_cap_ratio > 0.85:
        poetry_points += 3.0
    elif line_initial_cap_ratio >= 0.40:
        poetry_points += 2.0
    elif line_initial_cap_ratio < 0.35:
        prose_points += 2.0
    max_points += 3.0

    # Sentence/line scoring (weight: 2.0)
    if sentence_to_line_ratio > 0.9:
        poetry_points += 2.0
    elif sentence_to_line_ratio >= 0.6:
        poetry_points += 1.0
    else:
        prose_points += 2.0
    max_points += 2.0

    # Vocabulary scoring (weight: 1.5)
    if function_word_density < 0.20:
        poetry_points += 1.5
    elif function_word_density < 0.25:
        poetry_points += 0.5
    else:
        prose_points += 1.5
    max_points += 1.5

    # Normalize scores
    poetry_score = poetry_points / max_points if max_points > 0 else 0.0
    prose_score = prose_points / max_points if max_points > 0 else 0.0

    # Average line length
    avg_line_length = sum(len(line) for line in non_empty_lines) / line_count

    return {
        'line_count': line_count,
        'char_count': char_count,
        'word_count': word_count,
        'avg_line_length': round(avg_line_length, 2),
        'features': {
            'line_end_punct_ratio': round(line_end_punct_ratio, 3),
            'comma_density': round(comma_density, 3),
            'line_initial_cap_ratio': round(line_initial_cap_ratio, 3),
            'sentence_to_line_ratio': round(sentence_to_line_ratio, 3),
            'function_word_density': round(function_word_density, 3)
        },
        'poetry_score': round(poetry_score, 3),
        'prose_score': round(prose_score, 3)
    }


def check_anti_patterns(text: str) -> Tuple[bool, Optional[str]]:
    """
    Check for anti-patterns that immediately reject a poem.

    Returns:
        (has_anti_pattern, reason)
    """
    # Biographical pattern
    if re.search(r'born in.*\d{4}', text, re.IGNORECASE):
        return True, 'biographical_pattern'

    # Page number pattern
    if text.count('page ') > 3 or re.findall(r'Page\s+\d+', text, re.IGNORECASE):
        return True, 'toc_pattern'

    # Dotted leaders (TOC)
    if '. . . . ' in text or '· · · ·' in text:
        return True, 'toc_pattern'

    # List/bibliography pattern (kills "Some Books by <Author>" and similar back-matter lists)
    head = text[:1200]
    if re.search(r'(^|\n)\s*Some\s+Books\s+by\b', head, re.IGNORECASE):
        return True, 'list_pattern'
    # Generic list detector: lots of short lines + lots of lines without ending punctuation
    lines0 = [ln.strip() for ln in head.splitlines() if ln.strip()]
    if len(lines0) >= 6:
        short = sum(1 for ln in lines0 if len(ln) <= 35)
        no_punct = sum(1 for ln in lines0 if ln and ln[-1] not in ".?!;:,—-\"'")
        bullets = sum(1 for ln in lines0 if re.match(r"^[-*•]\s+", ln))
        if (short/len(lines0) >= 0.55 and no_punct/len(lines0) >= 0.55) or bullets >= 2:
            return True, 'list_pattern'

    # Explicit "CONTENTS" blocks (even without dotted leaders/page numbers)
    # Scan a larger prefix because some books put "By <Author>" and other header noise before CONTENTS.
    head = text[:2000]

    # If a segment contains a CONTENTS header near the top, it's almost never a poem segment.
    if re.search(r'(^|\n)\s*CONTENTS\s*(\n|$)', head, re.IGNORECASE):
        return True, 'toc_pattern'

    # Also catch common "Contents" layout: many short lines / roman numerals near the top
    # (prevents "Contents\n\n I. ..." from sneaking through)
    head_lines = [ln.strip() for ln in head.splitlines() if ln.strip()]
    if head_lines:
        contents_like = sum(1 for ln in head_lines[:40] if re.match(r'^(?:[IVXLCDM]+\.|\d+\.|[IVXLCDM]+)$', ln))
        if contents_like >= 2 and any(ln.lower() == "contents" for ln in head_lines[:15]):
            return True, 'toc_pattern'

    # TOC teaser/sample blocks (many ALLCAPS titles + one-line teasers)
    if is_toc_teaser_block(text):
        return True, 'toc_teaser_block'

    # Missed cleaning artifacts
    if '[Footnote' in text or '[Illustration' in text:
        return True, 'cleaning_artifact'

    # Line count bounds
    lines = [line for line in text.split('\n') if line.strip()]
    if len(lines) < 4:
        return True, 'too_few_lines'
    if len(lines) > 500:
        return True, 'too_many_lines'

    # Average line length
    if lines:
        avg_len = sum(len(line) for line in lines) / len(lines)
        if avg_len > 90:
            return True, 'avg_line_too_long'

    return False, None


def is_toc_teaser_block(text: str, min_caps: int = 8, min_ratio: float = 0.70) -> bool:
    """
    Detect "TOC/sample teaser" blocks like:
      TITLE
        first line...
      TITLE
        first line...
    i.e., many ALLCAPS-ish lines followed by short teaser lines.
    """
    lines = text.splitlines()
    # ALLCAPS-ish title line, not too short, allow punctuation
    caps_re = re.compile(r'^[A-Z0-9][A-Z0-9 \'"!?,.;:\-\(\)]{5,}$')

    caps = 0
    pairs = 0
    teaser = 0

    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s:
            continue
        if caps_re.match(s):
            caps += 1
            # next non-empty line
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j >= len(lines):
                continue
            pairs += 1
            nxt = lines[j]
            nxts = nxt.strip()
            looks_teaser = (
                (nxt.startswith("  ") or nxt.startswith("\t") or nxts.startswith('"')) and
                10 <= len(nxts) <= 140
            )
            if looks_teaser:
                teaser += 1

    ratio = (teaser / pairs) if pairs else 0.0
    return (caps >= min_caps) and (ratio >= min_ratio)


def classify_poem(features: Dict) -> Tuple[str, List[str]]:
    """
    Classify text as POEM, REJECT, or BORDERLINE.

    Returns:
        (classification, reasons)
    """
    poetry_score = features['poetry_score']
    prose_score = features['prose_score']
    reasons = []

    if poetry_score >= 0.60 and prose_score <= 0.40:
        return 'POEM', ['high_poetry_score', 'low_prose_score']
    elif 0.50 <= poetry_score < 0.60:
        reasons.append('borderline_poetry_score')
        return 'BORDERLINE', reasons
    else:
        if poetry_score < 0.50:
            reasons.append('low_poetry_score')
        if prose_score > 0.40:
            reasons.append('high_prose_score')
        return 'REJECT', reasons


def determine_tier(features: Dict, poetry_score: float) -> Optional[str]:
    """
    Determine poem tier: 'short' only (Daily Poems app constraint: max 24 lines).

    Returns:
        tier name or None if out of bounds
    """
    line_count = features['line_count']
    char_count = features['char_count']
    word_count = features['word_count']

    # SHORT tier — synchronized with 24-line hard cap in extract_mode
    if 4 <= line_count <= 24 and char_count <= 2500 and word_count <= 350:
        return 'short'

    return None


def extract_poem_author(segment_text: str, title: str, book_author: Optional[str], logger: logging.Logger, book_title: Optional[str] = None) -> Tuple[Optional[str], float]:
    """
    Extract poem-level author attribution with confidence.

    Returns:
        (poem_author, attribution_confidence)
    """
    # LEVEL 1 - Explicit BY pattern near title
    by_pattern = re.compile(r"^BY\s+([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){1,4})\s*$", re.MULTILINE)
    match = by_pattern.search(segment_text[:500])  # Check first 500 chars
    if match:
        author = match.group(1).strip()
        logger.debug(f"Found BY attribution: {author}")
        return author, 0.95

    # LEVEL 2 - Dash attribution after title
    # LEVEL 2 - Dash attribution after title (strict: standalone name-like line)
    dash_pattern = re.compile(r"^[—–-]\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})\s*$", re.MULTILINE)
    match = dash_pattern.search(segment_text[:500])
    if match:
        author = match.group(1).strip()
        logger.debug(f"Found dash attribution: {author}")
        return author, 0.85

# LEVEL 3 - Trailing signature (strict: standalone name-like line)
    tail_lines = [ln.strip() for ln in segment_text.strip().splitlines() if ln.strip()]
    last = tail_lines[-1] if tail_lines else ""

    # Must be a short, name-like signature line (2-4 capitalized words), not starting with 'the'
    # Accepts: "John McCrae", "Emily Dickinson", "Robert Louis Stevenson"
    sig_re = re.compile(r'^(?![Tt]he\b)([A-Z][a-z]+)(\s+[A-Z][a-z]+){1,3}$')

    if sig_re.match(last):
        logger.debug(f"Found trailing signature line: {last}")
        return last, 0.70

# LEVEL 4 - Book-level fallback
    # Disable fallback for anthologies/collections — book_author is likely an editor
    anthology_keywords = ['anthology', 'treasury', 'collection', 'selected', 'best of',
                          'oxford book of', 'book of verse', 'poems by various']
    if book_title and any(kw in book_title.lower() for kw in anthology_keywords):
        logger.debug(f"Skipping book author fallback — title suggests anthology: {book_title}")
        return None, 0.20

    if book_author and book_author not in ['Various', 'Unknown', 'Editor']:
        if not book_author.endswith('(ed.)') and not book_author.endswith('(Editor)'):
            logger.debug(f"Using book author: {book_author}")
            return book_author, 0.60

    # LEVEL 5 - Unknown
    logger.debug("No author attribution found")
    return None, 0.20


def normalize_for_dedup_v2(title: Optional[str], author: Optional[str], text: str) -> str:
    """
    Create normalized dedup key.

    Returns:
        Normalized string for deduplication
    """
    parts = []

    # Normalize title
    if title:
        title_norm = re.sub(r'[^\w\s]', '', title.lower())
        title_norm = ' '.join(title_norm.split())
        parts.append(title_norm)

    # Normalize author
    if author:
        author_norm = re.sub(r'[^\w\s]', '', author.lower())
        author_norm = ' '.join(author_norm.split())
        parts.append(author_norm)

    # Normalize first 80 chars of text
    text_sample = text[:80]
    text_norm = re.sub(r'[^\w\s]', '', text_sample.lower())
    text_norm = ' '.join(text_norm.split())
    parts.append(text_norm)

    return '|||'.join(parts)


def compute_extraction_confidence(poetry_score: float, prose_score: float,
                                  attribution_confidence: float, has_tier: bool) -> float:
    """
    Compute overall extraction confidence.

    Returns:
        Confidence score (0.0-1.0)
    """
    confidence = (
        poetry_score * 0.40 +
        (1 - prose_score) * 0.30 +
        attribution_confidence * 0.20 +
        (1.0 if has_tier else 0.0) * 0.10
    )
    return round(confidence, 3)


def check_duplicate_in_db(db_path: Path, dedup_key: str, gutenberg_id: int, logger: logging.Logger) -> bool:
    """
    Check if a poem with this dedup_key already exists in the database.

    Returns:
        True if duplicate exists
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # For simplicity, we'll check if identical text exists from same gutenberg_id
        # In production, you'd store dedup_key in DB or use more sophisticated matching
        cursor.execute("""
            SELECT COUNT(*) FROM poems
            WHERE gutenberg_id = ?
        """, (gutenberg_id,))

        # For now, just return False (no dedup implemented in schema)
        # Real implementation would require adding dedup_key column to schema
        conn.close()
        return False

    except Exception as e:
        logger.error(f"Failed to check duplicate: {e}")
        return False


def insert_poem_to_db(db_path: Path, poem_data: Dict, logger: logging.Logger) -> bool:
    """
    Insert a poem into the database.

    Returns:
        True if successful
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO poems (
                poem_title, poem_author, book_title, book_author,
                gutenberg_id, gd_path, language, text,
                line_count, word_count, char_count,
                poem_tier, poetry_score, prose_score,
                extraction_confidence, attribution_confidence
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            poem_data['poem_title'],
            poem_data['poem_author'],
            poem_data['book_title'],
            poem_data['book_author'],
            poem_data['gutenberg_id'],
            poem_data['gd_path'],
            poem_data['language'],
            poem_data['text'],
            poem_data['line_count'],
            poem_data['word_count'],
            poem_data['char_count'],
            poem_data['poem_tier'],
            poem_data['poetry_score'],
            poem_data['prose_score'],
            poem_data['extraction_confidence'],
            poem_data['attribution_confidence']
        ))

        conn.commit()
        conn.close()
        return True

    except Exception as e:
        logger.error(f"Failed to insert poem to DB: {e}")
        return False


# ============================================================================
# PIPELINE MODES
# ============================================================================

def run_candidates_mode(args, logger: logging.Logger, checkpoint_mgr: CheckpointManager) -> None:
    """
    Phase 1: Candidate selection with metadata scoring and content pre-scan.

    Filters books to likely poetry collections using:
    1. Metadata scoring (keywords in title/subjects/bookshelves)
    2. Content features (newline density, line length, etc.)

    Outputs:
    - logs/candidates.jsonl (one book per line)
    - logs/candidates_summary.txt (summary stats)
    - logs/books/{id}.json (per-book reports for included books)
    """
    logger.info("Running CANDIDATES mode (Phase 1: Metadata + Content scoring)")

    zip_path = Path(args.zip_path)
    if not zip_path.exists():
        logger.error(f"ZIP file not found: {zip_path}")
        return

    logs_dir = Path(args.logs_dir)

    logger.info(f"Accessing ZIP: {zip_path}")

    try:
        # Get metadata from ZIP
        all_metadata = get_metadata(str(zip_path))
        logger.info(f"Found {len(all_metadata)} total books in ZIP")

        # Filter to English books only
        english_books = [b for b in all_metadata if 'English' in b.get('Language', [])]
        logger.info(f"Filtered to {len(english_books)} English books")

        # Apply book_ids filter if provided
        if args.book_ids:
            target_ids = [int(x.strip()) for x in args.book_ids.split(',')]
            books_to_process = [b for b in english_books if int(b.get('Num', 0)) in target_ids]
            logger.info(f"Filtered to {len(books_to_process)} books matching IDs: {target_ids}")
        elif args.limit_books:
            books_to_process = english_books[:args.limit_books]
            logger.info(f"Limited to first {len(books_to_process)} English books")
        else:
            books_to_process = english_books
            logger.info(f"Processing all {len(books_to_process)} English books")

        # Initialize counters
        stats = {
            'total_scanned': 0,
            'included': 0,
            'excluded': 0,
            'exclusion_reasons': {
                'low_metadata_score': 0,
                'low_content_score': 0,
                'text_retrieval_failed': 0,
                'about_poetry_criticism': 0,
                'drama_plays': 0
            }
        }

        included_books = []
        excluded_books = []

        # Process each book
        logger.info(f"\n{'=' * 80}")
        logger.info(f"PROCESSING BOOKS")
        logger.info(f"{'=' * 80}\n")

        for i, book in enumerate(books_to_process, 1):
            stats['total_scanned'] += 1

            gutenberg_id = book.get('Num', 0)
            title = book.get('Title', ['Unknown Title'])[0] if book.get('Title') else 'Unknown Title'
            author = book.get('Author', ['Unknown Author'])[0] if book.get('Author') else 'Unknown Author'
            gd_num_padded = book.get('gd-num-padded', 'unknown')

            # Check if already processed
            if checkpoint_mgr.has(gutenberg_id):
                logger.info(f"[{i}/{len(books_to_process)}] Skipping {gutenberg_id} (already processed)")
                continue

            logger.info(f"[{i}/{len(books_to_process)}] Processing: [{gutenberg_id}] {title[:60]}")

            # Step 1: Compute metadata score
            metadata_score, metadata_reasons = compute_metadata_score(book, logger)
            logger.info(f"  Metadata score: {metadata_score} | {metadata_reasons[:3]}")

            # Early exit if metadata score too low
            if metadata_score < 3.0:
                logger.info(f"  ❌ EXCLUDED: Low metadata score ({metadata_score} < 3.0)")
                stats['excluded'] += 1
                stats['exclusion_reasons']['low_metadata_score'] += 1

                # Track specific exclusion reasons
                if any('exclude:hard' in r for r in metadata_reasons):
                    stats['exclusion_reasons']['about_poetry_criticism'] += 1
                if any('exclude:drama' in r for r in metadata_reasons):
                    stats['exclusion_reasons']['drama_plays'] += 1

                excluded_books.append({
                    'gutenberg_id': gutenberg_id,
                    'title': title,
                    'score_meta': metadata_score,
                    'reason': 'low_metadata_score'
                })

                if not args.dry_run:
                    checkpoint_mgr.add(gutenberg_id, status='excluded', reason='low_metadata_score')

                continue

            # Step 2: Retrieve text for content analysis
            text = open_gd_text(zip_path, book, logger)

            if not text:
                logger.warning(f"  ❌ EXCLUDED: Failed to retrieve text")
                stats['excluded'] += 1
                stats['exclusion_reasons']['text_retrieval_failed'] += 1

                excluded_books.append({
                    'gutenberg_id': gutenberg_id,
                    'title': title,
                    'score_meta': metadata_score,
                    'reason': 'text_retrieval_failed'
                })

                if not args.dry_run:
                    checkpoint_mgr.add(gutenberg_id, status='excluded', reason='text_retrieval_failed')

                continue

            # Step 3: Strip boilerplate
            stripped_text = strip_gutenberg_boilerplate(text)
            logger.debug(f"  Stripped text: {len(text)} -> {len(stripped_text)} chars")

            # Step 4: Extract content features
            features = extract_content_features(stripped_text, sample_chars=20000)
            logger.info(f"  Features: newline={features['newline_density']}, "
                       f"avg_line={features['avg_line_length']:.1f}, "
                       f"para_ratio={features['paragraph_ratio']:.2f}")

            # Step 5: Compute poetry likeness
            poetry_likeness, content_reasons = compute_poetry_likeness(features)
            logger.info(f"  Poetry likeness: {poetry_likeness} | {content_reasons[:2]}")

            # Step 6: Compute total score
            score_total = metadata_score + poetry_likeness

            # Decision: include or exclude
            if score_total >= 3.5 and poetry_likeness >= 0.3:
                logger.info(f"  ✅ INCLUDED: Total score {score_total:.2f} (meta={metadata_score}, content={poetry_likeness})")
                stats['included'] += 1

                candidate_record = {
                    'gutenberg_id': gutenberg_id,
                    'title': title,
                    'book_author': author,
                    'language': 'en',
                    'score_meta': round(metadata_score, 2),
                    'score_content': poetry_likeness,
                    'score_total': round(score_total, 2),
                    'reasons_included': metadata_reasons + content_reasons,
                    'reasons_excluded': [],
                    'quick_features': features
                }

                included_books.append(candidate_record)

                # Write candidates.jsonl
                if not args.dry_run:
                    candidates_file = logs_dir / "candidates.jsonl"
                    with open(candidates_file, 'a') as f:
                        f.write(json.dumps(candidate_record, ensure_ascii=False) + '\n')

                    # Write per-book report
                    write_book_report(logs_dir, gutenberg_id, candidate_record, logger)

                    # Checkpoint
                    checkpoint_mgr.add(gutenberg_id, status='included', score_total=score_total)

            else:
                logger.info(f"  ❌ EXCLUDED: Total score {score_total:.2f} (threshold=3.5) or poetry_likeness {poetry_likeness} < 0.3")
                stats['excluded'] += 1
                stats['exclusion_reasons']['low_content_score'] += 1

                excluded_books.append({
                    'gutenberg_id': gutenberg_id,
                    'title': title,
                    'score_meta': metadata_score,
                    'score_content': poetry_likeness,
                    'score_total': score_total,
                    'reason': 'low_total_score'
                })

                if not args.dry_run:
                    checkpoint_mgr.add(gutenberg_id, status='excluded', reason='low_total_score')

            logger.info("")

        # Generate summary
        logger.info(f"\n{'=' * 80}")
        logger.info(f"CANDIDATE SELECTION COMPLETE")
        logger.info(f"{'=' * 80}\n")

        logger.info(f"Total English books scanned: {stats['total_scanned']}")
        logger.info(f"Books included: {stats['included']}")
        logger.info(f"Books excluded: {stats['excluded']}")
        logger.info(f"\nExclusion reasons:")
        for reason, count in stats['exclusion_reasons'].items():
            logger.info(f"  - {reason}: {count}")

        # Write summary file
        if not args.dry_run:
            summary_file = logs_dir / "candidates_summary.txt"
            with open(summary_file, 'w') as f:
                f.write("=" * 80 + "\n")
                f.write("CANDIDATE SELECTION SUMMARY\n")
                f.write("=" * 80 + "\n\n")

                f.write(f"Total English books scanned: {stats['total_scanned']}\n")
                f.write(f"Books included: {stats['included']}\n")
                f.write(f"Books excluded: {stats['excluded']}\n\n")

                f.write("Exclusion reasons:\n")
                for reason, count in stats['exclusion_reasons'].items():
                    f.write(f"  - {reason}: {count}\n")

                # Top 30 included by score
                f.write("\n" + "=" * 80 + "\n")
                f.write(f"TOP {min(30, len(included_books))} INCLUDED BOOKS BY SCORE\n")
                f.write("=" * 80 + "\n\n")

                # Sort by score_total descending
                sorted_included = sorted(included_books, key=lambda x: x['score_total'], reverse=True)

                for i, book in enumerate(sorted_included[:30], 1):
                    f.write(f"{i}. [{book['gutenberg_id']}] {book['title']}\n")
                    f.write(f"   Author: {book['book_author']}\n")
                    f.write(f"   Score: {book['score_total']} (meta={book['score_meta']}, content={book['score_content']})\n\n")

            logger.info(f"\nSummary written to: {summary_file}")
            logger.info(f"Candidates written to: {logs_dir / 'candidates.jsonl'}")

        logger.info(f"\n{'=' * 80}\n")

    except Exception as e:
        logger.error(f"Failed during candidate selection: {e}", exc_info=True)
        return


def run_clean_mode(args, logger: logging.Logger, checkpoint_mgr: CheckpointManager) -> None:
    """
    Phase 2: Multi-stage cleaning of candidate books.

    Reads from logs/candidates.jsonl and produces:
    - logs/cleaned/{id}.txt (cleaned text files)
    - logs/books/{id}.json (updated with cleaning metadata)
    - logs/cleaning_samples.txt (samples from 10 random books)
    """
    logger.info("Running CLEAN mode (Phase 2: Multi-stage cleaning)")

    logs_dir = Path(args.logs_dir)
    zip_path = Path(args.zip_path)

    # Check if candidates.jsonl exists
    candidates_file = logs_dir / "candidates.jsonl"
    if not candidates_file.exists():
        logger.error(f"Candidates file not found: {candidates_file}")
        logger.error("Run --mode candidates first to generate candidate list")
        return

    # Load candidates
    candidates = []
    with open(candidates_file, 'r') as f:
        for line in f:
            candidates.append(json.loads(line))

    logger.info(f"Loaded {len(candidates)} candidates from {candidates_file}")

    # Apply filters
    if args.book_ids:
        target_ids = [int(x.strip()) for x in args.book_ids.split(',')]
        candidates = [c for c in candidates if int(c['gutenberg_id']) in target_ids]
        logger.info(f"Filtered to {len(candidates)} books matching IDs: {target_ids}")
    elif args.limit_books:
        candidates = candidates[:args.limit_books]
        logger.info(f"Limited to first {len(candidates)} candidates")

    # Create cleaned directory
    cleaned_dir = logs_dir / "cleaned"
    cleaned_dir.mkdir(parents=True, exist_ok=True)

    # Get all metadata for lookups
    logger.info("Loading metadata from ZIP...")
    all_metadata = get_metadata(str(zip_path))
    metadata_by_id = {book.get('Num'): book for book in all_metadata}

    # Process candidates
    logger.info(f"\n{'=' * 80}")
    logger.info(f"CLEANING BOOKS")
    logger.info(f"{'=' * 80}\n")

    stats = {
        'processed': 0,
        'skipped_checkpoint': 0,
        'skipped_no_text': 0,
        'total_spans_removed': 0,
        'total_annotations_removed': 0
    }

    cleaned_samples = []

    for i, candidate in enumerate(candidates, 1):
        gutenberg_id = candidate['gutenberg_id']
        title = candidate['title']

        # Check checkpoint
        if checkpoint_mgr.has(gutenberg_id):
            logger.info(f"[{i}/{len(candidates)}] Skipping {gutenberg_id} (already cleaned)")
            stats['skipped_checkpoint'] += 1
            continue

        logger.info(f"[{i}/{len(candidates)}] Cleaning: [{gutenberg_id}] {title[:60]}")

        # Get book record for text retrieval
        book_record = metadata_by_id.get(str(gutenberg_id))
        if not book_record:
            logger.warning(f"  Book {gutenberg_id} not found in metadata, skipping")
            stats['skipped_no_text'] += 1
            continue

        # Retrieve raw text
        raw_text = open_gd_text(zip_path, book_record, logger)
        if not raw_text:
            logger.warning(f"  Failed to retrieve text for {gutenberg_id}")
            stats['skipped_no_text'] += 1
            continue

        logger.info(f"  Raw text: {len(raw_text):,} chars")

        # Apply multi-stage cleaning
        try:
            cleaned_text, cleaning_metadata = multi_stage_clean(raw_text, gutenberg_id, logger)

            # Update stats
            stats['processed'] += 1
            stats['total_spans_removed'] += len(cleaning_metadata['spans_removed'])
            stats['total_annotations_removed'] += sum(cleaning_metadata['inline_removed'].values())

            # Write cleaned text
            if not args.dry_run:
                cleaned_file = cleaned_dir / f"{gutenberg_id}.txt"
                with open(cleaned_file, 'w', encoding='utf-8') as f:
                    f.write(cleaned_text)
                logger.debug(f"  Wrote cleaned text to {cleaned_file}")

                # Update book report
                report_data = {
                    'gutenberg_id': gutenberg_id,
                    'title': title,
                    'book_author': candidate.get('book_author'),
                    'cleaning': cleaning_metadata
                }
                write_book_report(logs_dir, gutenberg_id, report_data, logger)

                # Add checkpoint
                checkpoint_mgr.add(
                    gutenberg_id,
                    status='cleaned',
                    char_count=cleaning_metadata['cleaned_stats']['char_count']
                )

            # Collect sample for cleaning_samples.txt
            if len(cleaned_samples) < 10:
                cleaned_samples.append({
                    'gutenberg_id': gutenberg_id,
                    'title': title,
                    'text_sample': cleaned_text[:2000]
                })

        except Exception as e:
            logger.error(f"  Failed to clean book {gutenberg_id}: {e}", exc_info=True)
            continue

        logger.info("")

    # Write cleaning_samples.txt
    if cleaned_samples and not args.dry_run:
        samples_file = logs_dir / "cleaning_samples.txt"
        with open(samples_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("CLEANING SAMPLES - First 2000 chars from random books\n")
            f.write("=" * 80 + "\n\n")

            # Shuffle for randomness
            random.shuffle(cleaned_samples)

            for sample in cleaned_samples[:10]:
                f.write(f"=== Book {sample['gutenberg_id']}: {sample['title']} ===\n\n")
                f.write(sample['text_sample'])
                f.write("\n\n" + "=" * 80 + "\n\n")

        logger.info(f"Wrote cleaning samples to: {samples_file}")

    # Summary
    logger.info(f"\n{'=' * 80}")
    logger.info(f"CLEANING COMPLETE")
    logger.info(f"{'=' * 80}\n")

    logger.info(f"Processed: {stats['processed']}")
    logger.info(f"Skipped (checkpoint): {stats['skipped_checkpoint']}")
    logger.info(f"Skipped (no text): {stats['skipped_no_text']}")
    logger.info(f"Total spans removed: {stats['total_spans_removed']}")
    logger.info(f"Total annotations removed: {stats['total_annotations_removed']}")
    logger.info(f"\nCleaned files written to: {cleaned_dir}")
    logger.info(f"{'=' * 80}\n")


def run_segment_mode(args, logger: logging.Logger, checkpoint_mgr: CheckpointManager) -> None:
    """
    Phase 3: Work-type detection and segmentation strategy selection.

    Reads from logs/cleaned/ and produces:
    - logs/segments/{id}.json (segmentation metadata)
    - logs/segment_samples.txt (samples from 10 books)
    - Updates logs/books/{id}.json
    """
    logger.info("Running SEGMENT mode (Phase 3: Work-type detection & segmentation)")

    logs_dir = Path(args.logs_dir)
    cleaned_dir = logs_dir / "cleaned"

    # Check if cleaned directory exists
    if not cleaned_dir.exists():
        logger.error(f"Cleaned directory not found: {cleaned_dir}")
        logger.error("Run --mode clean first to generate cleaned texts")
        return

    # Get list of cleaned books
    cleaned_files = list(cleaned_dir.glob("*.txt"))
    if not cleaned_files:
        logger.error(f"No cleaned text files found in {cleaned_dir}")
        return

    logger.info(f"Found {len(cleaned_files)} cleaned text files")

    # Extract gutenberg_ids from filenames
    cleaned_books = []
    for file in cleaned_files:
        try:
            gutenberg_id = int(file.stem)
            cleaned_books.append(gutenberg_id)
        except ValueError:
            logger.warning(f"Skipping non-numeric filename: {file.name}")

    cleaned_books.sort()

    # Apply filters
    if args.book_ids:
        target_ids = [int(x.strip()) for x in args.book_ids.split(',')]
        cleaned_books = [gid for gid in cleaned_books if gid in target_ids]
        logger.info(f"Filtered to {len(cleaned_books)} books matching IDs: {target_ids}")
    elif args.limit_books:
        cleaned_books = cleaned_books[:args.limit_books]
        logger.info(f"Limited to first {len(cleaned_books)} books")

    # Create segments directory
    segments_dir = logs_dir / "segments"
    segments_dir.mkdir(parents=True, exist_ok=True)

    # Process books
    logger.info(f"\n{'=' * 80}")
    logger.info(f"SEGMENTING BOOKS")
    logger.info(f"{'=' * 80}\n")

    stats = {
        'processed': 0,
        'skipped_checkpoint': 0,
        'excluded_verse_drama': 0,
        'excluded_long_narrative': 0,
        'segmented': 0,
        'total_segments': 0,
        'total_valid_segments': 0
    }

    segment_samples = []

    for i, gutenberg_id in enumerate(cleaned_books, 1):
        # Check checkpoint
        if checkpoint_mgr.has(gutenberg_id):
            logger.info(f"[{i}/{len(cleaned_books)}] Skipping {gutenberg_id} (already segmented)")
            stats['skipped_checkpoint'] += 1
            continue

        logger.info(f"[{i}/{len(cleaned_books)}] Segmenting book {gutenberg_id}")

        # Load cleaned text
        cleaned_file = cleaned_dir / f"{gutenberg_id}.txt"
        try:
            with open(cleaned_file, 'r', encoding='utf-8') as f:
                cleaned_text = f.read()
        except Exception as e:
            logger.error(f"  Failed to read {cleaned_file}: {e}")
            continue

        logger.info(f"  Loaded {len(cleaned_text):,} chars")

        # Run segmentation
        try:
            segmentation_data = segment_book(cleaned_text, gutenberg_id, logger)

            stats['processed'] += 1

            # Update stats
            if segmentation_data['excluded']:
                if segmentation_data['exclusion_reason'] == 'contains_dramatic_elements':
                    stats['excluded_verse_drama'] += 1
                elif segmentation_data['exclusion_reason'] == 'long_form_narrative_poem':
                    stats['excluded_long_narrative'] += 1
            else:
                stats['segmented'] += 1
                stats['total_segments'] += len(segmentation_data['segments'])
                stats['total_valid_segments'] += sum(
                    1 for seg in segmentation_data['segments'] if seg['valid']
                )

            # Write segments JSON
            if not args.dry_run:
                segments_file = segments_dir / f"{gutenberg_id}.json"
                with open(segments_file, 'w', encoding='utf-8') as f:
                    json.dump(segmentation_data, f, indent=2, ensure_ascii=False)
                logger.debug(f"  Wrote segmentation to {segments_file}")

                # Update book report
                write_book_report(logs_dir, gutenberg_id, {
                    'gutenberg_id': gutenberg_id,
                    'segmentation': segmentation_data
                }, logger)

                # Checkpoint
                checkpoint_mgr.add(
                    gutenberg_id,
                    status='segmented',
                    work_type=segmentation_data['work_type'],
                    excluded=segmentation_data['excluded'],
                    segment_count=len(segmentation_data['segments'])
                )

            # Collect sample for segment_samples.txt
            if len(segment_samples) < 10 and not segmentation_data['excluded']:
                # Get first 3 segments
                sample_segments = []
                for seg_idx, seg in enumerate(segmentation_data['segments'][:3]):
                    # Get actual text
                    start_line = seg['start_line']
                    end_line = min(seg['start_line'] + 20, seg['end_line'])  # First 20 lines

                    lines = cleaned_text.split('\n')
                    seg_text = '\n'.join(lines[start_line:end_line])

                    sample_segments.append({
                        'index': seg_idx + 1,
                        'title': seg['title_cleaned'],
                        'line_count': seg['line_count'],
                        'text': seg_text
                    })

                segment_samples.append({
                    'gutenberg_id': gutenberg_id,
                    'title': f"Book {gutenberg_id}",  # Will be enhanced with actual title
                    'strategy': segmentation_data['chosen_strategy'],
                    'score': segmentation_data['chosen_score'],
                    'segments': sample_segments
                })

        except Exception as e:
            logger.error(f"  Failed to segment book {gutenberg_id}: {e}", exc_info=True)
            continue

        logger.info("")

    # Write segment_samples.txt
    if segment_samples and not args.dry_run:
        samples_file = logs_dir / "segment_samples.txt"
        with open(samples_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("SEGMENTATION SAMPLES - First 3 segments from 10 books\n")
            f.write("=" * 80 + "\n\n")

            for sample in segment_samples:
                f.write(f"=== Book {sample['gutenberg_id']}: {sample['title']} ===\n")
                f.write(f"Strategy: {sample['strategy']} (score: {sample['score']})\n\n")

                for seg in sample['segments']:
                    f.write(f"[Segment {seg['index']}] {seg['title']} ({seg['line_count']} lines)\n")
                    f.write(seg['text'])
                    f.write("\n\n")

                f.write("=" * 80 + "\n\n")

        logger.info(f"Wrote segmentation samples to: {samples_file}")

    # Summary
    logger.info(f"\n{'=' * 80}")
    logger.info(f"SEGMENTATION COMPLETE")
    logger.info(f"{'=' * 80}\n")

    logger.info(f"Processed: {stats['processed']}")
    logger.info(f"Skipped (checkpoint): {stats['skipped_checkpoint']}")
    logger.info(f"Excluded (verse drama): {stats['excluded_verse_drama']}")
    logger.info(f"Excluded (long narrative): {stats['excluded_long_narrative']}")
    logger.info(f"Successfully segmented: {stats['segmented']}")
    logger.info(f"Total segments found: {stats['total_segments']}")
    logger.info(f"Valid segments: {stats['total_valid_segments']}")
    logger.info(f"\nSegmentation files written to: {segments_dir}")
    logger.info(f"{'=' * 80}\n")


def run_extract_mode(args, logger: logging.Logger, checkpoint_mgr: CheckpointManager) -> None:
    """
    Phase 4: Poem extraction with classification, scoring, and DB insertion.

    Reads from logs/segments/ and produces:
    - Database insertions
    - logs/extraction_summary.txt
    - logs/sample_good.txt
    - logs/sample_flagged.txt
    - review/{id}_flagged.json for low-confidence cases
    """
    logger.info("Running EXTRACT mode (Phase 4: Classification, scoring, DB insertion)")

    logs_dir = Path(args.logs_dir)
    review_dir = Path(args.review_dir)
    db_path = Path(args.db_path)
    cleaned_dir = logs_dir / "cleaned"
    segments_dir = logs_dir / "segments"

    # Check prerequisites
    if not segments_dir.exists():
        logger.error(f"Segments directory not found: {segments_dir}")
        logger.error("Run --mode segment first")
        return

    if not cleaned_dir.exists():
        logger.error(f"Cleaned directory not found: {cleaned_dir}")
        logger.error("Run --mode clean first")
        return

    # Get segment files
    segment_files = list(segments_dir.glob("*.json"))
    if not segment_files:
        logger.error(f"No segment files found in {segments_dir}")
        return

    logger.info(f"Found {len(segment_files)} segment files")

    # Load all metadata for book info
    zip_path = Path(args.zip_path)
    all_metadata = get_metadata(str(zip_path))
    metadata_by_id = {book.get('Num'): book for book in all_metadata}

    # Apply filters
    segment_files_filtered = segment_files
    if args.book_ids:
        target_ids = [int(x.strip()) for x in args.book_ids.split(',')]
        segment_files_filtered = [
            f for f in segment_files
            if int(f.stem) in target_ids
        ]
        logger.info(f"Filtered to {len(segment_files_filtered)} books matching IDs")
    elif args.limit_books:
        segment_files_filtered = segment_files[:args.limit_books]
        logger.info(f"Limited to first {len(segment_files_filtered)} books")

    # Statistics
    stats = {
        'books_processed': 0,
        'segments_analyzed': 0,
        'poems_extracted': 0,
        'poems_short': 0,
        'poems_medium_long': 0,
        'rejected': 0,
        'rejection_reasons': {},
        'duplicates_skipped': 0,
        'inserted_to_db': 0,
        'flagged_for_review': 0
    }

    good_samples = []
    flagged_samples = []
    review_exports = []

    # Process each book
    logger.info(f"\n{'=' * 80}")
    logger.info(f"EXTRACTING POEMS")
    logger.info(f"{'=' * 80}\n")

    for i, segment_file in enumerate(segment_files_filtered, 1):
        gutenberg_id = int(segment_file.stem)

        # Check checkpoint
        if checkpoint_mgr.has(gutenberg_id):
            logger.info(f"[{i}/{len(segment_files_filtered)}] Skipping {gutenberg_id} (already extracted)")
            continue

        logger.info(f"[{i}/{len(segment_files_filtered)}] Extracting from book {gutenberg_id}")

        # Load segmentation data
        try:
            with open(segment_file, 'r') as f:
                seg_data = json.load(f)
        except Exception as e:
            logger.error(f"  Failed to load {segment_file}: {e}")
            continue

        # Skip if excluded
        if seg_data.get('excluded', False):
            logger.info(f"  Skipped: {seg_data.get('exclusion_reason')}")
            continue

        # Load cleaned text
        cleaned_file = cleaned_dir / f"{gutenberg_id}.txt"
        if not cleaned_file.exists():
            logger.warning(f"  Cleaned file not found: {cleaned_file}")
            continue

        with open(cleaned_file, 'r', encoding='utf-8') as f:
            cleaned_text = f.read()

        text_lines = cleaned_text.split('\n')

        # Get book metadata
        book_record = metadata_by_id.get(str(gutenberg_id))
        book_title = None
        book_author = None
        gd_path = None

        if book_record:
            book_title = book_record.get('Title', ['Unknown'])[0] if book_record.get('Title') else 'Unknown'
            book_author = book_record.get('Author', ['Unknown'])[0] if book_record.get('Author') else 'Unknown'
            gd_path = book_record.get('gd-path', '')

        stats['books_processed'] += 1
        book_poems_extracted = 0
        book_flagged_poems = []

        # Process each segment
        for segment in seg_data['segments']:
            if not segment.get('valid', False):
                continue

            stats['segments_analyzed'] += 1

            # Extract segment text
            start_line = segment['start_line']
            end_line = segment['end_line']
            segment_text = '\n'.join(text_lines[start_line:end_line+1])

            # Strip metadata (epigraphs, dedications, "Written for..." blocks)
            segment_text = strip_metadata_from_poem(segment_text)

            # Hard cap for Daily Poems: reject if any line is too long (likely to wrap on phones)
            _lines_for_len = [ln.strip() for ln in segment_text.splitlines() if ln.strip()]
            _max_len = max((len(ln) for ln in _lines_for_len), default=0)
            if _max_len > 60:
                stats['rejected'] += 1
                stats['rejection_reasons']['max_line_length_over_limit'] = stats['rejection_reasons'].get('max_line_length_over_limit', 0) + 1
                logger.debug(f"    Rejected: max_line_length_over_limit (max={_max_len})")
                continue


            # internal_caps_truncation_v1:
            # If a segment accidentally contains multiple poems (e.g., internal ALLCAPS titles),
            # truncate at the first internal ALLCAPS title *after* the poem has started.
            # This fixes cases like Amy Lowell "To John Keats" bleeding into "THE BOSTON ATHENAEUM".
            import re
            caps_re = re.compile(r'^[A-Z0-9][A-Z0-9 \'"!?,.;:\-\(\)]{9,}$')

            raw_lines = segment_text.splitlines()
            nonempty_seen = 0
            cut_at = None

            for i, ln in enumerate(raw_lines):
                s = ln.strip()
                if not s:
                    continue
                nonempty_seen += 1
                # don't trigger on early header/title area
                if nonempty_seen <= 6:
                    continue
                if caps_re.match(s):
                    cut_at = i
                    break

            if cut_at is not None:
                kept = raw_lines[:cut_at]
                while kept and not kept[-1].strip():
                    kept.pop()
                kept_nonempty = [ln for ln in kept if ln.strip()]
                if len(kept_nonempty) >= 4:
                    segment_text = "\n".join(kept)

            poem_title = segment['title_cleaned']

            # Reject TOC segments whose *title* carries "Contents" (title line is not in segment_text)
            if 'contents' in (poem_title or '').lower():
                stats['rejected'] += 1
                stats['rejection_reasons']['toc_title_contains_contents'] = stats['rejection_reasons'].get('toc_title_contains_contents', 0) + 1
                logger.debug("    Rejected: toc_title_contains_contents")
                continue


            logger.debug(f"  Analyzing: {poem_title[:50]}")

            # Check anti-patterns
            has_anti_pattern, anti_reason = check_anti_patterns(segment_text)
            if has_anti_pattern:
                stats['rejected'] += 1
                stats['rejection_reasons'][anti_reason] = stats['rejection_reasons'].get(anti_reason, 0) + 1
                logger.debug(f"    Rejected: {anti_reason}")
                continue

            # Compute features
            features = compute_poem_features(segment_text)

            # Hard cap for Daily Poems: reject anything over 24 lines
            if features.get('line_count', 0) > 24:
                stats['rejected'] += 1
                stats['rejection_reasons']['line_count_over_24'] = stats['rejection_reasons'].get('line_count_over_24', 0) + 1
                logger.debug("    Rejected: line_count_over_24")
                continue


            # Classify
            classification, class_reasons = classify_poem(features)

            if classification == 'REJECT':
                stats['rejected'] += 1
                for reason in class_reasons:
                    stats['rejection_reasons'][reason] = stats['rejection_reasons'].get(reason, 0) + 1
                logger.debug(f"    Rejected: {', '.join(class_reasons)}")
                continue

            # Determine tier
            tier = determine_tier(features, features['poetry_score'])
            if tier is None:
                stats['rejected'] += 1
                stats['rejection_reasons']['out_of_tier_bounds'] = stats['rejection_reasons'].get('out_of_tier_bounds', 0) + 1
                logger.debug(f"    Rejected: out of tier bounds")
                continue

            # Extract poem author
            poem_author, attr_confidence = extract_poem_author(segment_text, poem_title, book_author, logger, book_title=book_title)

            # Copyright safety check - skip EU-risky authors
            if poem_author in RISKY_AUTHORS_EU:
                stats['rejected'] += 1
                stats['rejection_reasons']['copyright_risky_eu'] = stats['rejection_reasons'].get('copyright_risky_eu', 0) + 1
                logger.debug(f"    Rejected: Author {poem_author} not safe for EU copyright (died after 1953)")
                continue

            # Compute extraction confidence
            extraction_confidence = compute_extraction_confidence(
                features['poetry_score'],
                features['prose_score'],
                attr_confidence,
                tier is not None
            )

            # Minimum confidence filter (gold standard threshold)
            MIN_CONFIDENCE = 0.60
            if extraction_confidence < MIN_CONFIDENCE:
                stats['rejected'] += 1
                stats['rejection_reasons']['low_confidence'] = stats['rejection_reasons'].get('low_confidence', 0) + 1
                logger.debug(f"    Rejected: low_confidence ({extraction_confidence:.3f} < {MIN_CONFIDENCE})")
                continue

            # Check for deduplication
            dedup_key = normalize_for_dedup_v2(poem_title, poem_author, segment_text)

            # For now, skip actual DB dedup check (would require schema change)
            # is_duplicate = check_duplicate_in_db(db_path, dedup_key, gutenberg_id, logger)


            # Strip leading whitespace from all lines for consistent mobile display
            poem_lines = segment_text.split('\n')
            poem_lines_stripped = [line.lstrip() for line in poem_lines]
            segment_text = '\n'.join(poem_lines_stripped)
            # Prepare poem data
            poem_data = {
                'poem_title': poem_title,
                'poem_author': poem_author,
                'book_title': book_title,
                'book_author': book_author,
                'gutenberg_id': gutenberg_id,
                'gd_path': gd_path or '',
                'language': 'en',
                'text': segment_text,
                'line_count': features['line_count'],
                'word_count': features['word_count'],
                'char_count': features['char_count'],
                'poem_tier': tier,
                'poetry_score': features['poetry_score'],
                'prose_score': features['prose_score'],
                'extraction_confidence': extraction_confidence,
                'attribution_confidence': attr_confidence
            }

            # Insert to database
            if not args.dry_run:
                success = insert_poem_to_db(db_path, poem_data, logger)
                if success:
                    stats['inserted_to_db'] += 1
                    logger.debug(f"    Inserted: {poem_title[:50]}")
                else:
                    logger.error(f"    Failed to insert: {poem_title[:50]}")
                    continue

            stats['poems_extracted'] += 1
            book_poems_extracted += 1

            if tier == 'short':
                stats['poems_short'] += 1
            else:
                stats['poems_medium_long'] += 1

            # Check if should be flagged for review
            flag_reasons = []
            if extraction_confidence < 0.70:
                flag_reasons.append('low_extraction_confidence')
            if classification == 'BORDERLINE':
                flag_reasons.append('borderline_poetry_score')
            if poem_author is None and book_author in ['Various', 'Unknown', 'Editor']:
                flag_reasons.append('missing_author')

            if flag_reasons:
                stats['flagged_for_review'] += 1
                book_flagged_poems.append({
                    'segment_index': segment['index'],
                    'poem_title': poem_title,
                    'poem_author': poem_author,
                    'extraction_confidence': extraction_confidence,
                    'poetry_score': features['poetry_score'],
                    'prose_score': features['prose_score'],
                    'flag_reasons': flag_reasons,
                    'preview': segment_text[:500]
                })

                # Collect for flagged samples
                if len(flagged_samples) < 20:
                    flagged_samples.append({
                        'poem_title': poem_title,
                        'poem_author': poem_author or 'Unknown',
                        'confidence': extraction_confidence,
                        'poetry_score': features['poetry_score'],
                        'prose_score': features['prose_score'],
                        'flags': flag_reasons,
                        'text': segment_text[:500]
                    })
            else:
                # Collect for good samples
                if len(good_samples) < 20 and extraction_confidence >= 0.85:
                    good_samples.append({
                        'poem_title': poem_title,
                        'poem_author': poem_author or 'Unknown',
                        'confidence': extraction_confidence,
                        'poetry_score': features['poetry_score'],
                        'prose_score': features['prose_score'],
                        'text': segment_text
                    })

        # Write review export if any flagged poems
        if book_flagged_poems and not args.dry_run:
            review_dir.mkdir(parents=True, exist_ok=True)
            review_file = review_dir / f"{gutenberg_id}_flagged.json"
            with open(review_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'gutenberg_id': gutenberg_id,
                    'book_title': book_title,
                    'flagged_poems': book_flagged_poems
                }, f, indent=2, ensure_ascii=False)

        logger.info(f"  Extracted {book_poems_extracted} poems from this book")

        # Checkpoint
        if not args.dry_run:
            checkpoint_mgr.add(
                gutenberg_id,
                status='extracted',
                poems_extracted=book_poems_extracted
            )

        logger.info("")

    # Write extraction_summary.txt
    if not args.dry_run:
        summary_file = logs_dir / "extraction_summary.txt"
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("EXTRACTION SUMMARY\n")
            f.write("=" * 80 + "\n\n")

            f.write(f"Books processed: {stats['books_processed']}\n")
            f.write(f"Total segments analyzed: {stats['segments_analyzed']}\n\n")

            f.write(f"Poems extracted: {stats['poems_extracted']}\n")
            f.write(f"  - Short tier: {stats['poems_short']}\n")
            f.write(f"  - Medium/long tier: {stats['poems_medium_long']}\n\n")

            f.write(f"Rejected: {stats['rejected']}\n")
            f.write(f"Duplicates skipped: {stats['duplicates_skipped']}\n\n")

            f.write(f"Inserted to DB: {stats['inserted_to_db']}\n")
            f.write(f"Flagged for review: {stats['flagged_for_review']}\n\n")

            f.write("Top rejection reasons:\n")
            sorted_reasons = sorted(stats['rejection_reasons'].items(), key=lambda x: x[1], reverse=True)
            for reason, count in sorted_reasons[:10]:
                f.write(f"  - {reason}: {count}\n")

        logger.info(f"Wrote extraction summary to: {summary_file}")

    # Write sample_good.txt
    if good_samples and not args.dry_run:
        good_file = logs_dir / "sample_good.txt"
        with open(good_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("HIGH-CONFIDENCE POEMS (20 random samples, confidence >= 0.85)\n")
            f.write("=" * 80 + "\n\n")

            random.shuffle(good_samples)
            for sample in good_samples[:20]:
                f.write(f"=== {sample['poem_title']} by {sample['poem_author']} ===\n")
                f.write(f"[Confidence: {sample['confidence']}, Poetry: {sample['poetry_score']}, Prose: {sample['prose_score']}]\n\n")
                f.write(sample['text'])
                f.write("\n\n" + "---" + "\n\n")

        logger.info(f"Wrote good samples to: {good_file}")

    # Write sample_flagged.txt
    if flagged_samples and not args.dry_run:
        flagged_file = logs_dir / "sample_flagged.txt"
        with open(flagged_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("FLAGGED POEMS (20 random samples, confidence < 0.70)\n")
            f.write("=" * 80 + "\n\n")

            random.shuffle(flagged_samples)
            for sample in flagged_samples[:20]:
                f.write(f"=== {sample['poem_title']} by {sample['poem_author']} ===\n")
                f.write(f"[Confidence: {sample['confidence']}, Poetry: {sample['poetry_score']}, Prose: {sample['prose_score']}]\n")
                f.write(f"Flags: {', '.join(sample['flags'])}\n\n")
                f.write(sample['text'])
                f.write("\n\n" + "---" + "\n\n")

        logger.info(f"Wrote flagged samples to: {flagged_file}")

    # Summary
    logger.info(f"\n{'=' * 80}")
    logger.info(f"EXTRACTION COMPLETE")
    logger.info(f"{'=' * 80}\n")

    logger.info(f"Books processed: {stats['books_processed']}")
    logger.info(f"Segments analyzed: {stats['segments_analyzed']}")
    logger.info(f"Poems extracted: {stats['poems_extracted']}")
    logger.info(f"  - Short tier: {stats['poems_short']}")
    logger.info(f"  - Medium/long tier: {stats['poems_medium_long']}")
    logger.info(f"Rejected: {stats['rejected']}")
    logger.info(f"Inserted to DB: {stats['inserted_to_db']}")
    logger.info(f"Flagged for review: {stats['flagged_for_review']}")
    logger.info(f"\n{'=' * 80}\n")


def run_full_mode(args, logger: logging.Logger, checkpoint_mgr: CheckpointManager) -> None:
    """Phase 0 stub: Full pipeline mode."""
    logger.info("FULL mode not implemented yet (Phase 0)")


# ============================================================================
# MAIN CLI
# ============================================================================

def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Poetry Extraction Pipeline v2",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Phase 0: Test with 5 books
  python extract_poems_v2.py --zip_path /path/to/gutenberg.zip \\
    --mode candidates --limit_books 5

  # Extract from specific books
  python extract_poems_v2.py --zip_path /path/to/gutenberg.zip \\
    --mode extract --book_ids "123,456,789"

  # Dry run (no writes)
  python extract_poems_v2.py --zip_path /path/to/gutenberg.zip \\
    --mode candidates --dry_run
        """
    )

    parser.add_argument(
        '--zip_path',
        type=str,
        required=True,
        help='Path to gutenberg-dammit-files ZIP'
    )

    parser.add_argument(
        '--db_path',
        type=str,
        default='database/poems.db',
        help='Path to SQLite database (default: database/poems.db)'
    )

    parser.add_argument(
        '--logs_dir',
        type=str,
        default='logs',
        help='Directory for logs and reports (default: logs)'
    )

    parser.add_argument(
        '--review_dir',
        type=str,
        default='review',
        help='Directory for review samples (default: review)'
    )

    parser.add_argument(
        '--mode',
        type=str,
        choices=['candidates', 'clean', 'segment', 'extract', 'full'],
        default='candidates',
        help='Pipeline mode to run (default: candidates)'
    )

    parser.add_argument(
        '--limit_books',
        type=int,
        default=None,
        help='Limit number of books to process (default: all)'
    )

    parser.add_argument(
        '--book_ids',
        type=str,
        default=None,
        help='Comma-separated list of specific Gutenberg IDs to process'
    )

    parser.add_argument(
        '--dry_run',
        action='store_true',
        help='Dry run mode (no writes to DB or checkpoints)'
    )

    parser.add_argument(
        '--seed',
        type=int,
        default=42,
        help='Random seed for reproducibility (default: 42)'
    )

    return parser.parse_args()


def main():
    """Main entry point."""
    args = parse_args()

    # Setup directories
    logs_dir = Path(args.logs_dir)
    review_dir = Path(args.review_dir)
    db_path = Path(args.db_path)

    # Create directories
    logs_dir.mkdir(parents=True, exist_ok=True)
    review_dir.mkdir(parents=True, exist_ok=True)

    # Setup logging
    logger = setup_logging(logs_dir, args.mode)

    # Log configuration
    logger.info(f"Configuration:")
    logger.info(f"  ZIP path: {args.zip_path}")
    logger.info(f"  Database: {db_path}")
    logger.info(f"  Logs dir: {logs_dir}")
    logger.info(f"  Review dir: {review_dir}")
    logger.info(f"  Mode: {args.mode}")
    logger.info(f"  Limit books: {args.limit_books or 'None'}")
    logger.info(f"  Book IDs: {args.book_ids or 'None'}")
    logger.info(f"  Dry run: {args.dry_run}")
    logger.info(f"  Seed: {args.seed}")
    logger.info("")

    # Create database
    if not args.dry_run:
        create_database(db_path, logger)
    else:
        logger.info("Dry run: Skipping database creation")

    # Initialize checkpoint manager
    checkpoint_mgr = CheckpointManager(logs_dir, args.mode, logger)

    # Run selected mode
    mode_functions = {
        'candidates': run_candidates_mode,
        'clean': run_clean_mode,
        'segment': run_segment_mode,
        'extract': run_extract_mode,
        'full': run_full_mode
    }

    mode_func = mode_functions[args.mode]

    try:
        mode_func(args, logger, checkpoint_mgr)
        logger.info(f"\n{'=' * 80}")
        logger.info(f"Pipeline completed successfully")
        logger.info(f"{'=' * 80}\n")
    except Exception as e:
        logger.error(f"Pipeline failed with error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
