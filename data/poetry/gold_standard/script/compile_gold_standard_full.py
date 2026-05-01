#!/usr/bin/env python3
"""
Compile Gold Standard Dataset from Accept/Reject Lists

Generates gold_standard_v1.0.xml with full poem data from database.
"""

import sqlite3
import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime

def load_decision_lists():
    """Load accept and reject poem IDs."""
    with open('../gold-standard/accepts.txt', 'r') as f:
        accepts = [int(x) for x in f.read().strip().split(',')]
    
    with open('../gold-standard/rejects.txt', 'r') as f:
        rejects = [int(x) for x in f.read().strip().split(',')]
    
    return accepts, rejects

def fetch_poem_data(db_path, poem_ids):
    """Fetch full poem data from database for given IDs."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    poems = []
    for poem_id in poem_ids:
        cursor.execute("""
            SELECT id, poem_title, poem_author, book_title, book_author,
                   gutenberg_id, text, line_count, word_count, char_count,
                   extraction_confidence, poetry_score, prose_score,
                   attribution_confidence, poem_tier
            FROM poems
            WHERE id = ?
        """, (poem_id,))
        
        row = cursor.fetchone()
        if row:
            poems.append(dict(row))
        else:
            print(f"WARNING: Poem ID {poem_id} not found in database")
    
    conn.close()
    return poems

def create_xml(accepts, rejects, output_path):
    """Generate gold standard XML file."""
    root = ET.Element('gold_standard')
    root.set('version', '1.0')
    root.set('created', datetime.now().isoformat())
    root.set('description', 'Poetry extraction quality benchmark dataset')
    
    # Metadata
    meta = ET.SubElement(root, 'metadata')
    ET.SubElement(meta, 'total_reviewed').text = str(len(accepts) + len(rejects))
    ET.SubElement(meta, 'positive_examples').text = str(len(accepts))
    ET.SubElement(meta, 'negative_examples').text = str(len(rejects))
    
    # Positive examples
    positives = ET.SubElement(root, 'positive_examples')
    positives.set('count', str(len(accepts)))
    
    for poem in accepts:
        poem_elem = ET.SubElement(positives, 'poem')
        poem_elem.set('id', str(poem['id']))
        
        ET.SubElement(poem_elem, 'title').text = poem['poem_title']
        ET.SubElement(poem_elem, 'author').text = poem['poem_author']
        ET.SubElement(poem_elem, 'book_title').text = poem['book_title']
        ET.SubElement(poem_elem, 'book_author').text = poem['book_author']
        ET.SubElement(poem_elem, 'gutenberg_id').text = str(poem['gutenberg_id'])
        
        # Metrics
        metrics = ET.SubElement(poem_elem, 'metrics')
        ET.SubElement(metrics, 'line_count').text = str(poem['line_count'])
        ET.SubElement(metrics, 'word_count').text = str(poem['word_count'])
        ET.SubElement(metrics, 'extraction_confidence').text = f"{poem['extraction_confidence']:.3f}"
        ET.SubElement(metrics, 'poetry_score').text = f"{poem['poetry_score']:.3f}"
        ET.SubElement(metrics, 'prose_score').text = f"{poem['prose_score']:.3f}"
        ET.SubElement(metrics, 'attribution_confidence').text = f"{poem['attribution_confidence']:.3f}"
        
        # Full text
        ET.SubElement(poem_elem, 'text').text = poem['text']
    
    # Negative examples
    negatives = ET.SubElement(root, 'negative_examples')
    negatives.set('count', str(len(rejects)))
    
    for poem in rejects:
        poem_elem = ET.SubElement(negatives, 'poem')
        poem_elem.set('id', str(poem['id']))
        
        ET.SubElement(poem_elem, 'title').text = poem['poem_title']
        ET.SubElement(poem_elem, 'author').text = poem['poem_author']
        ET.SubElement(poem_elem, 'book_title').text = poem['book_title']
        ET.SubElement(poem_elem, 'gutenberg_id').text = str(poem['gutenberg_id'])
        
        metrics = ET.SubElement(poem_elem, 'metrics')
        ET.SubElement(metrics, 'line_count').text = str(poem['line_count'])
        ET.SubElement(metrics, 'extraction_confidence').text = f"{poem['extraction_confidence']:.3f}"
        
        ET.SubElement(poem_elem, 'text').text = poem['text']
    
    # Pretty print
    xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")
    
    with open(output_path, 'w') as f:
        f.write(xml_str)

def generate_summary(accepts, rejects, output_path):
    """Generate human-readable summary statistics."""
    with open(output_path, 'w') as f:
        f.write("# Gold Standard v1.0 - Summary Statistics\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        f.write("## Overview\n")
        f.write(f"Total poems reviewed: {len(accepts) + len(rejects)}\n")
        f.write(f"Positive examples (ACCEPT): {len(accepts)}\n")
        f.write(f"Negative examples (REJECT): {len(rejects)}\n")
        f.write(f"Acceptance rate: {len(accepts)/(len(accepts)+len(rejects))*100:.1f}%\n\n")
        
        f.write("## Confidence Distribution (Accepts)\n")
        confidence_bands = {
            '0.73+': [p for p in accepts if p['extraction_confidence'] >= 0.73],
            '0.70-0.72': [p for p in accepts if 0.70 <= p['extraction_confidence'] < 0.73],
            '0.65-0.69': [p for p in accepts if 0.65 <= p['extraction_confidence'] < 0.70],
            '0.60-0.64': [p for p in accepts if 0.60 <= p['extraction_confidence'] < 0.65],
        }
        
        for band, poems in confidence_bands.items():
            f.write(f"  {band}: {len(poems)} poems\n")
        
        f.write("\n## Line Count Distribution (Accepts)\n")
        line_ranges = {
            '4-8': [p for p in accepts if 4 <= p['line_count'] <= 8],
            '9-12': [p for p in accepts if 9 <= p['line_count'] <= 12],
            '13-16': [p for p in accepts if 13 <= p['line_count'] <= 16],
            '17-24': [p for p in accepts if 17 <= p['line_count'] <= 24],
        }
        
        for range_name, poems in line_ranges.items():
            f.write(f"  {range_name} lines: {len(poems)} poems\n")
        
        f.write("\n## Top Authors (Accepts)\n")
        authors = {}
        for p in accepts:
            author = p['poem_author'] or 'Unknown'
            authors[author] = authors.get(author, 0) + 1
        
        for author, count in sorted(authors.items(), key=lambda x: x[1], reverse=True)[:10]:
            f.write(f"  {author}: {count} poems\n")

if __name__ == '__main__':
    print("Compiling Gold Standard Dataset...")
    print("=" * 60)
    
    # Load decision lists
    print("\n1. Loading accept/reject lists...")
    accept_ids, reject_ids = load_decision_lists()
    print(f"   Found {len(accept_ids)} accepts, {len(reject_ids)} rejects")
    
    # Fetch poem data
    print("\n2. Fetching poem data from database...")
    accept_poems = fetch_poem_data('../../database/poems.db', accept_ids)
    reject_poems = fetch_poem_data('../../database/poems.db', reject_ids)
    print(f"   Retrieved {len(accept_poems)} accept poems, {len(reject_poems)} reject poems")
    
    # Generate XML
    print("\n3. Generating gold_standard_v1.0.xml...")
    create_xml(accept_poems, reject_poems, '../gold-standard/gold_standard_v1.0.xml')
    print("   ✓ XML file created")
    
    # Generate summary
    print("\n4. Generating summary statistics...")
    generate_summary(accept_poems, reject_poems, '../gold-standard/SUMMARY_STATS.txt')
    print("   ✓ Summary file created")
    
    print("\n" + "=" * 60)
    print("✅ Gold Standard v1.0 compilation complete!")
    print("\nFiles created:")
    print("  - gold_standard/gold-standard/gold_standard_v1.0.xml")
    print("  - gold_standard/gold-standard/SUMMARY_STATS.txt")
