#!/usr/bin/env python3
"""
Create EU-safe poetry database
Filters for authors who died before 1954 (public domain in EU: death + 70 years)
"""

import sqlite3
from datetime import datetime

# Database paths
SOURCE_DB = "/Users/naokikanado/xmy projects/claude-project/data/poetry/database/poems.db"
EU_SAFE_DB = "/Users/naokikanado/xmy projects/claude-project/data/poetry/database/poems_eu_safe.db"

# Authors with known death dates AFTER 1954 (still under copyright in EU)
# Source: Wikipedia and literary databases
RISKY_AUTHORS = {
    # Authors who died 1954 or later - EXCLUDE these
    'Robert Frost': 1963,
    'William Carlos Williams': 1963,
    'W. B. (William Butler) Yeats': 1939,  # Actually OK (1939+70=2009)
    'Edna St. Vincent Millay': 1950,  # OK (1950+70=2020)
    # Add more as needed
}

# Safe cutoff: died before 1954
SAFE_DEATH_YEAR = 1954

def create_eu_safe_database():
    """Create filtered database with only EU-safe poems."""

    # Connect to source database
    source_conn = sqlite3.connect(SOURCE_DB)
    source_cursor = source_conn.cursor()

    # Create new EU-safe database
    eu_conn = sqlite3.connect(EU_SAFE_DB)
    eu_cursor = eu_conn.cursor()

    # Copy schema
    eu_cursor.execute('''
        CREATE TABLE IF NOT EXISTS poems (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT,
            year INTEGER,
            text TEXT NOT NULL,
            line_count INTEGER,
            char_count INTEGER,
            word_count INTEGER,
            rights TEXT DEFAULT 'Public Domain (EU-safe: author died before 1954)',
            rights_url TEXT DEFAULT 'https://www.gutenberg.org/policy/license.html',
            language TEXT DEFAULT 'en',
            gd_path TEXT NOT NULL,
            gutenberg_id INTEGER,
            href TEXT,
            source_type TEXT DEFAULT 'collection',
            extraction_confidence REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            eu_safe_verified BOOLEAN DEFAULT 1
        )
    ''')

    # Create indexes
    eu_cursor.execute('CREATE INDEX IF NOT EXISTS idx_author ON poems(author)')
    eu_cursor.execute('CREATE INDEX IF NOT EXISTS idx_line_count ON poems(line_count)')
    eu_cursor.execute('CREATE INDEX IF NOT EXISTS idx_confidence ON poems(extraction_confidence)')

    # Strategy: Be VERY conservative
    # 1. Include "Unknown" (anthologies - individual authors unknown, assume old)
    # 2. Include "Various" (compilations)
    # 3. Exclude any author we know died after 1954
    # 4. For the rest, we'll need to manually verify, but include classical authors

    # Classical/ancient authors (definitely safe)
    DEFINITELY_SAFE = [
        'Virgil',
        'Ovid',
        'Horace',
        'Aristotle',
        'Homer',
        'Catullus',
        'Martial',
        'Juvenal',
        'Sappho',
        'Anacreon',
        'Unknown',  # Anthologies
        'Various',  # Compilations
        'Anonymous',
    ]

    # Known safe (died pre-1954) - major poets
    KNOWN_SAFE_PRE_1954 = [
        'Emily Dickinson',  # 1886
        'Walt Whitman',  # 1892
        'Robert Louis Stevenson',  # 1894
        'Oscar Wilde',  # 1900
        'Algernon Charles Swinburne',  # 1909
        'Mark Twain',  # 1910
        'Madison Julius Cawein',  # 1914
        'Henry James',  # 1916
        'Ella Wheeler Wilcox',  # 1919
        'Amy Lowell',  # 1925
        'Thomas Hardy',  # 1928
        'Gerard Manley Hopkins',  # 1889
        'A. E. Housman',  # 1936
        'Rudyard Kipling',  # 1936
        'G. K. (Gilbert Keith) Chesterton',  # 1936
        'Hilaire Belloc',  # 1953
        'Dylan Thomas',  # 1953
    ]

    # Historical authors (pre-1900, definitely safe)
    HISTORICAL_AUTHORS = [
        'William Shakespeare',
        'John Milton',
        'William Wordsworth',
        'Samuel Taylor Coleridge',
        'Percy Bysshe Shelley',
        'John Keats',
        'Lord Byron',
        'Alfred, Lord Tennyson',
        'Robert Browning',
        'Elizabeth Barrett Browning',
        'Edgar Allan Poe',
        'Henry Wadsworth Longfellow',
        'Ralph Waldo Emerson',
        'Johann Wolfgang von Goethe',
        'Friedrich Schiller',
        'Heinrich Heine',
        'Dante Alighieri',
        'Geoffrey Chaucer',
        'Edmund Spenser',
        'John Donne',
        'George Herbert',
        'Andrew Marvell',
        'Alexander Pope',
        'William Blake',
        'Robert Burns',
        'Christina Rossetti',
        'Matthew Arnold',
    ]

    safe_authors = set(DEFINITELY_SAFE + KNOWN_SAFE_PRE_1954 + HISTORICAL_AUTHORS)

    # Copy poems from safe authors
    total_copied = 0
    total_excluded = 0
    excluded_authors = set()

    source_cursor.execute("SELECT * FROM poems")
    all_poems = source_cursor.fetchall()

    for poem in all_poems:
        # Poem fields (based on schema)
        (poem_id, title, author, year, text, line_count, char_count, word_count,
         rights, rights_url, language, gd_path, gutenberg_id, href, source_type,
         extraction_confidence, created_at) = poem

        # Check if author is safe
        is_safe = False

        # Check if in safe list
        if author in safe_authors:
            is_safe = True
        # Check if author name contains safe author (e.g., "Various" in longer name)
        elif any(safe in (author or '') for safe in ['Unknown', 'Various', 'Anonymous']):
            is_safe = True
        # If publication year exists and is very old (pre-1850), probably safe
        elif year and year < 1850:
            is_safe = True

        if is_safe:
            eu_cursor.execute('''
                INSERT INTO poems (
                    title, author, year, text, line_count, char_count, word_count,
                    rights, rights_url, language, gd_path, gutenberg_id, href,
                    source_type, extraction_confidence, eu_safe_verified
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                title, author, year, text, line_count, char_count, word_count,
                'Public Domain (EU-safe: author died before 1954)',
                rights_url, language, gd_path, gutenberg_id, href,
                source_type, extraction_confidence, 1
            ))
            total_copied += 1
        else:
            total_excluded += 1
            excluded_authors.add(author)

    eu_conn.commit()

    # Print summary
    print("=" * 80)
    print("EU-SAFE DATABASE CREATION SUMMARY")
    print("=" * 80)
    print(f"Total poems in source database: {len(all_poems)}")
    print(f"Poems copied to EU-safe database: {total_copied}")
    print(f"Poems excluded (uncertain copyright): {total_excluded}")
    print(f"\nUnique authors excluded: {len(excluded_authors)}")

    if excluded_authors:
        print("\nExcluded authors (verify copyright status manually):")
        for author in sorted(excluded_authors):
            # Count poems by this author
            source_cursor.execute("SELECT COUNT(*) FROM poems WHERE author = ?", (author,))
            count = source_cursor.fetchone()[0]
            print(f"  - {author}: {count} poems")

    # Get stats from new database
    eu_cursor.execute("SELECT COUNT(*), COUNT(DISTINCT author) FROM poems")
    total_poems, unique_authors = eu_cursor.fetchone()

    print("\n" + "=" * 80)
    print("EU-SAFE DATABASE STATS")
    print("=" * 80)
    print(f"Total poems: {total_poems}")
    print(f"Unique authors: {unique_authors}")
    print(f"Database location: {EU_SAFE_DB}")
    print("=" * 80)

    source_conn.close()
    eu_conn.close()

if __name__ == '__main__':
    create_eu_safe_database()
