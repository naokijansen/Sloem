#!/usr/bin/env python3
"""
Interactive terminal-based poem review tool for building gold standard dataset.

Usage:
    python3 review_poems.py [--sample N]

Controls:
    a = accept (good poem)
    r = reject (not a real poem / bad extraction)
    s = skip (unsure, don't record)
    q = quit and save
"""

import sqlite3
import random
import sys
import tty
import termios
from pathlib import Path

# Paths
DB_PATH = Path('/Users/naokikanado/xmy projects/claude-project/data/poetry/database/poems.db')
GOLD_STANDARD_DIR = Path('/Users/naokikanado/xmy projects/claude-project/data/poetry/gold-standard')
ACCEPTS_FILE = GOLD_STANDARD_DIR / 'accepts.txt'
REJECTS_FILE = GOLD_STANDARD_DIR / 'rejects.txt'


def getch():
    """Get a single character from stdin without requiring Enter."""
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch


class ReviewSession:
    def __init__(self, sample_size=75):
        self.sample_size = sample_size
        self.accepts = set()
        self.rejects = set()
        self.session_accepts = []
        self.session_rejects = []
        self.skipped = 0
        self.reviewed_count = 0

    def load_existing_reviews(self):
        """Load existing gold standard files to skip already-reviewed poems."""
        GOLD_STANDARD_DIR.mkdir(parents=True, exist_ok=True)

        if ACCEPTS_FILE.exists():
            content = ACCEPTS_FILE.read_text().strip()
            if content:
                self.accepts = set(int(x) for x in content.split(','))

        if REJECTS_FILE.exists():
            content = REJECTS_FILE.read_text().strip()
            if content:
                self.rejects = set(int(x) for x in content.split(','))

        print(f"Loaded {len(self.accepts)} accepts and {len(self.rejects)} rejects from gold standard")

    def get_unreviewed_poems(self):
        """Get random sample of poems not yet reviewed."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Get all poem IDs
        cursor.execute("SELECT id FROM poems")
        all_ids = [row[0] for row in cursor.fetchall()]
        conn.close()

        # Filter out already reviewed
        reviewed = self.accepts | self.rejects
        unreviewed = [pid for pid in all_ids if pid not in reviewed]

        # Sample randomly
        sample_size = min(self.sample_size, len(unreviewed))
        return random.sample(unreviewed, sample_size)

    def get_poem_details(self, poem_id):
        """Fetch full poem details from database."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                id,
                poem_title,
                poem_author,
                book_title,
                gutenberg_id,
                line_count,
                word_count,
                extraction_confidence,
                poetry_score,
                text
            FROM poems
            WHERE id = ?
        """, (poem_id,))

        row = cursor.fetchone()
        conn.close()
        return row

    def display_poem(self, poem_data, current_idx, total):
        """Display poem with metadata."""
        (pid, title, author, book, gid, lines, words, conf, poetry, text) = poem_data

        # Clear screen
        print("\033[2J\033[H", end='')

        # Header
        print("=" * 80)
        print(f"POEM REVIEW - Progress: {current_idx}/{total}")
        print("=" * 80)
        print()

        # Metadata
        print(f"ID: {pid}")
        print(f"Title: {title or '(Untitled)'}")
        print(f"Author: {author or 'Unknown'}")
        print(f"Book: {book}")
        print(f"Gutenberg ID: {gid}")
        print(f"Lines: {lines} | Words: {words}")
        print(f"Confidence: {conf:.3f} | Poetry Score: {poetry:.3f}")
        print()
        print("-" * 80)
        print()

        # Poem text
        print(text)
        print()
        print("-" * 80)
        print()
        print("Controls: [a]ccept | [r]eject | [s]kip | [q]uit")
        print("> ", end='', flush=True)

    def save_decision(self, poem_id, decision):
        """Auto-save decision immediately."""
        if decision == 'accept':
            self.session_accepts.append(poem_id)
            self._write_to_file(ACCEPTS_FILE, poem_id)
        elif decision == 'reject':
            self.session_rejects.append(poem_id)
            self._write_to_file(REJECTS_FILE, poem_id)

    def _write_to_file(self, filepath, poem_id):
        """Append poem ID to file (no duplicates)."""
        # Read existing
        existing = set()
        if filepath.exists():
            content = filepath.read_text().strip()
            if content:
                existing = set(int(x) for x in content.split(','))

        # Add new ID
        existing.add(poem_id)

        # Write back (sorted for consistency)
        filepath.write_text(','.join(str(x) for x in sorted(existing)))

    def run(self):
        """Main review loop."""
        print("=" * 80)
        print("POETRY GOLD STANDARD REVIEW TOOL")
        print("=" * 80)
        print()

        # Load existing reviews
        self.load_existing_reviews()

        # Get unreviewed poems
        print(f"\nSampling {self.sample_size} unreviewed poems...")
        poem_ids = self.get_unreviewed_poems()

        if not poem_ids:
            print("\n✅ No unreviewed poems available!")
            return

        print(f"Found {len(poem_ids)} poems to review")
        print("\nPress any key to start reviewing...")
        getch()

        # Review loop
        for idx, poem_id in enumerate(poem_ids, 1):
            poem_data = self.get_poem_details(poem_id)
            if not poem_data:
                continue

            self.display_poem(poem_data, idx, len(poem_ids))

            # Get user input (single keypress)
            while True:
                try:
                    choice = getch().lower()

                    if choice == 'a':
                        self.save_decision(poem_id, 'accept')
                        self.reviewed_count += 1
                        break
                    elif choice == 'r':
                        self.save_decision(poem_id, 'reject')
                        self.reviewed_count += 1
                        break
                    elif choice == 's':
                        self.skipped += 1
                        break
                    elif choice == 'q':
                        self.print_summary()
                        return
                    elif choice == '\x03':  # Ctrl+C
                        raise KeyboardInterrupt
                    # Ignore other keys, stay in loop

                except KeyboardInterrupt:
                    print("\n\nInterrupted. Saving progress...")
                    self.print_summary()
                    return

        # All poems reviewed
        self.print_summary()

    def print_summary(self):
        """Print review session summary."""
        print("\n\n")
        print("=" * 80)
        print("REVIEW SESSION SUMMARY")
        print("=" * 80)
        print()
        print(f"This session:")
        print(f"  - Accepted: {len(self.session_accepts)}")
        print(f"  - Rejected: {len(self.session_rejects)}")
        print(f"  - Skipped: {self.skipped}")
        print()
        print(f"Gold standard totals:")
        print(f"  - Total accepts: {len(self.accepts) + len(self.session_accepts)}")
        print(f"  - Total rejects: {len(self.rejects) + len(self.session_rejects)}")
        print()
        print("✅ All decisions auto-saved to:")
        print(f"   {ACCEPTS_FILE}")
        print(f"   {REJECTS_FILE}")
        print()


def main():
    import argparse

    parser = argparse.ArgumentParser(description='Review poems for gold standard dataset')
    parser.add_argument('--sample', type=int, default=75,
                       help='Number of poems to review (default: 75)')
    args = parser.parse_args()

    session = ReviewSession(sample_size=args.sample)
    session.run()


if __name__ == '__main__':
    main()
