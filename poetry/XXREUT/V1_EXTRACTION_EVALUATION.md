# V1 Poetry Extraction - Post-Mortem Evaluation

**Date**: February 11, 2026
**Status**: V1 Complete - Lessons Learned
**Outcome**: 11,106 EU-safe poems extracted, but with significant quality issues

---

## 📋 Original V1 Prompt

```
I need you to build a poetry database by extracting individual poems from Project Gutenberg poetry collections
using the gutenberg-dammit corpus.

SETUP:
- Source ZIP: /Users/naokikanado/data/gutenberg-dammit-files-v002.zip
- Scripts directory: /Users/naokikanado/xmy\ projects/claude-project/data/poetry/scripts
- Database directory: /Users/naokikanado/xmy\ projects/claude-project/data/poetry/database
- Logs directory: /Users/naokikanado/xmy\ projects/claude-project/data/poetry/logs
- Review directory: /Users/naokikanado/xmy\ projects/claude-project/data/poetry/review

Note: gutenbergdammit is already installed.

TASK:
Extract individual short-form poems from poetry collections/anthologies in Project Gutenberg.

REQUIREMENTS:

1. Query ZIP directly using gutenbergdammit.ziputils (don't unzip)

2. PHASE 1 - Identify poetry books:
   - Filter for English language (language='en')
   - Look for books with poetry-related keywords in title/subject: "poetry", "poems", "sonnets", "lyrics",
"verses", "ballads"
   - Log all candidate books found

3. PHASE 2 - Parse poems from books:

   a) Strip Project Gutenberg headers/footers:
      - Find text between "*** START OF" and "*** END OF" markers
      - Remove table of contents (usually before first poem)

   b) Split poems using multiple delimiter patterns:
      - ALL CAPS TITLES: \n\n([A-Z][A-Z\s,.\'-]+)\n\n
      - Roman numerals: \n\n([IVXLCDM]+\.?)\n\n
      - Numbered: \n\n(\d+\.?)\n\n
      - Try each pattern, use whichever yields best results per book

   c) For each candidate poem:
      - Extract title (the matched pattern, cleaned up)
      - Extract body (text until next delimiter)
      - Apply MVP filters:
        * Min 4 lines, max 24 lines
        * Max 1400 characters (including line breaks)
        * Max 180 words
      - Validate it looks like poetry (not prose):
        * Average line length < 80 chars
        * Has line breaks (not a single paragraph)
        * Not mostly numbers/punctuation
        * Skip if looks like table of contents entry

4. METADATA EXTRACTION:
   - title: extracted poem title (cleaned)
   - author: from book-level Gutenberg metadata
   - year: book publication year if available (NULL otherwise)
   - gutenberg_id: ebook ID from book
   - href: https://www.gutenberg.org/ebooks/{gutenberg_id}
   - gd_path: path in ZIP + ":poem_{index}" to identify position
   - line_count, char_count, word_count: calculate from poem text

5. DATABASE SCHEMA (SQLite in database/poems.db):

CREATE TABLE poems (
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
);

CREATE INDEX idx_author ON poems(author);
CREATE INDEX idx_line_count ON poems(line_count);
CREATE INDEX idx_confidence ON poems(extraction_confidence);

6. QUALITY CONTROLS:
   - Skip duplicates (same title + author + first 50 chars of text)
   - Add extraction_confidence score (0.0-1.0) based on:
     * Clear title pattern match
     * Passes validation heuristics
     * Reasonable line structure
   - Flag low-confidence poems (< 0.7) for manual review
   - Export flagged poems to review/ directory as JSON for inspection

7. ERROR HANDLING:
   - Handle encoding errors gracefully (try utf-8, then latin-1, then skip)
   - Log parsing failures with book ID and error details
   - Continue processing if one book fails

8. OUTPUT & LOGGING:
   - Create extraction script: scripts/extract_poems.py
   - Log to: logs/extraction.log with timestamps
   - Print progress: "Processing book X of Y..."
   - Final summary statistics:
     * Total books scanned
     * Total poems extracted
     * Poems inserted to DB (after deduplication)
     * Poems flagged for review
     * Filtering stats (how many filtered out at each stage)
   - Export sample of 20 random poems to logs/sample.txt for spot-checking

9. IMPLEMENTATION NOTES:
    - Start with 50-100 books as a test run
    - Check results before processing all books
    - Be conservative with validation (better fewer good poems than many bad ones)
    - Some books may have inconsistent formatting - that's OK, log and skip

Please implement this end-to-end, run it on a test subset first, show me the results, then ask if I want to
proceed with the full corpus.
```

---

## ❌ Everything That Went Wrong With V1

### 1. Validation Was Too Weak

**What We Checked:**
- ❌ Only line count (4-24)
- ❌ Only char count (<1400)
- ❌ Only word count (<180)
- ❌ Only average line length (<80)

**What We DIDN'T Check:**
- ❌ Prose paragraphs (long consecutive lines)
- ❌ Footnotes ("was born in", "see page")
- ❌ Illustrations ("[Illustration]")
- ❌ Editorial notes ("Editor's note", "published in")
- ❌ Table of contents entries
- ❌ Biographical text
- ❌ Non-poetry content

**Result**: Children's stories, biographies, and footnotes passed as "poems"

---

### 2. Gutenberg Artifact Removal Failed

**Problems:**
- ❌ Headers/footers not fully stripped
- ❌ Footnotes remained in text
- ❌ Illustration captions included
- ❌ Editorial prefaces included
- ❌ Table of contents parsed as poems

**Example of Bad Extraction:**
```
Title: JOHN RAMSAY
Text: John Ramsay was born in Kilmarnock in 1802...
```
*(This is a biography, not a poem!)*

---

### 3. Title Extraction Was Naive

**Issues:**
- ❌ Captured character names as titles (MEPHISTOPHELES, FAUST)
- ❌ Captured section markers as titles (CANTO XV, BOOK II)
- ❌ Captured numbers as titles (891, CCXCIV)
- ❌ Allowed multi-line titles (author name + title merged)
- ❌ No validation that title is actually a poem title

---

### 4. Author Extraction Failed

**Problem**: 65% "Unknown" authors (7,225 of 11,106 poems)

**Why?**
- ❌ Book-level author metadata not propagated correctly
- ❌ Authors embedded in titles not parsed
- ❌ Anthology books have no single author

**Should Have:**
- ✅ Parsed author from poem headers when present
- ✅ Kept book-level author as fallback
- ✅ Flagged anthology poems clearly

---

### 5. No Prose Detection

**Critical Missing Filter:**

```python
def is_poetry(text):
    lines = text.split('\n')

    # Poetry: short lines, stanzas, line breaks
    avg_line_len = sum(len(l) for l in lines) / len(lines)
    if avg_line_len > 60: return False  # Too long = prose

    # Poetry: consistent short lines
    long_lines = [l for l in lines if len(l) > 80]
    if len(long_lines) > len(lines) * 0.3: return False

    # Poetry: has stanza breaks
    blank_lines = [l for l in lines if l.strip() == '']
    if len(blank_lines) == 0 and len(lines) > 10: return False

    return True
```

**Didn't Check For:**
- ❌ Consecutive long lines (prose sentences)
- ❌ Paragraph structure vs line breaks
- ❌ Punctuation patterns (prose uses more commas)
- ❌ Capital letter patterns (prose capitalizes sentences)

**Result**: Children's stories, biographies, footnotes all passed as "poems"

---

### 6. Pattern Matching Was Too Greedy

**ALL CAPS Pattern Matched:**
- ❌ Character names in plays (HAMLET speaks:)
- ❌ Section headers (CHAPTER III)
- ❌ Table of contents entries
- ❌ Author attributions mixed with titles

**Roman Numeral Pattern Matched:**
- ❌ Page numbers
- ❌ Section markers
- ❌ Volume numbers

---

### 7. No Content Type Validation

**Didn't Verify:**
- ❌ Text has poetry structure (short lines, stanzas)
- ❌ Text has poetic language (not instructions/descriptions)
- ❌ Text is complete (not truncated mid-sentence)
- ❌ Text is in English only

**Result**: Spanish poems, French poems, pronunciation guides all included

---

### 8. Missing Famous Poems

**Classics Not Found:**
- ❌ Blake's "The Tyger"
- ❌ Poe's "The Raven"
- ❌ Frost's "The Road Not Taken"
- ❌ Wordsworth's "Daffodils" (the famous one)
- ❌ Dickinson's "Hope is the thing with feathers"

**Why?**
- Probably >24 lines and got filtered out
- OR extraction logic skipped their books entirely
- OR pattern matching failed to detect them

---

### 9. Duplicate Detection Was Weak

**Only Checked:**
- ❌ Same title + author + first 50 chars

**Should Have Checked:**
- ✅ Character-level similarity (fuzzy matching)
- ✅ Same text with different titles
- ✅ Same poem from different books

**Result**: Potential duplicates made it through (e.g., 657 Goethe poems - likely has duplicates)

---

### 10. No Quality Tiers

**All Poems Treated Equally:**
- ❌ Real poems mixed with footnotes
- ❌ High confidence vs low confidence not separated
- ❌ No "needs review" queue

**Should Have:**
- ✅ Confidence scores actually used
- ✅ Flagged poems exported for review
- ✅ Human checkpoint before full extraction

---

### 11. Ran Full Corpus Too Soon

**What Happened:**
- ❌ Extracted 18,553 poems immediately (then filtered to 11,106)
- ❌ No test batch review
- ❌ No iteration on filters
- ❌ No quality checkpoint
- ❌ Garbage propagated to full dataset

**Should Have:**
1. ✅ Extracted 10 books
2. ✅ Reviewed quality
3. ✅ Iterated on filters
4. ✅ **Only then** ran full corpus

---

### 12. Copyright Filter Was Afterthought

**Applied AFTER Extraction:**
- ❌ Wasted time extracting poems that would be removed
- ❌ Lost track of what was removed and why

**Should Have:**
- ✅ Filtered authors upfront during book selection
- ✅ Only extracted from pre-1954 authors
- ✅ Saved time and complexity

---

### 13. No Structured Review Process

**Went Straight to Database:**
- ❌ Hard to review individual extractions
- ❌ Hard to trace which book a bad poem came from
- ❌ Hard to iterate on filters

**Should Have:**
- ✅ Saved to JSON first
- ✅ Human review at each stage
- ✅ Traceable lineage (book → poem)

---

### 14. Single Giant Prompt

**10 Requirements in One Prompt:**
- ❌ Too complex for LLM to handle perfectly
- ❌ No checkpoints
- ❌ Errors compounded

**Should Have:**
- ✅ Broken into 5-6 separate prompts
- ✅ Human review between each
- ✅ Iterative refinement

---

### 15. Author Death Date Unknown

**Problem:**
- ❌ Had to manually create list of safe authors
- ❌ Excluded 7,447 poems because couldn't verify copyright
- ❌ No automated way to check author death dates

**Should Have:**
- ✅ Scraped death dates from Wikipedia
- ✅ Built author metadata database first
- ✅ Only extracted from verified safe authors

---

## 📊 V1 Final Stats

| Metric | Count | Notes |
|--------|-------|-------|
| Books scanned | 738 | Poetry books only |
| Raw poems extracted | 18,553 | Before copyright filter |
| EU-safe poems | 11,106 | After copyright filter (60%) |
| "Unknown" authors | 7,225 | 65% of final dataset |
| Poems excluded (copyright) | 7,447 | 40% of extractions |
| Confidence > 0.9 | 74.9% | But confidence calc was flawed |

---

## 🎯 V2 Strategy: Multi-Step Approach

### Step 1: Extract Raw Poems
**Goal**: Get poems out of books

**Improvements:**
- ✅ **Stricter prose detection** (avg line length, stanza breaks)
- ✅ **Content type validation** (no footnotes, no biographies)
- ✅ **Better pattern matching** (exclude character names, section headers)
- ✅ **Test on 10 books first**, review, iterate
- ✅ **Only proceed when quality is good**

**Output**: `raw_extractions.jsonl` (one JSON per line)

---

### Step 2: Copyright Filtering
**Goal**: Remove post-1954 authors

**How:**
- ✅ **Build author death date database** (scrape Wikipedia)
- ✅ **Filter authors programmatically** (death year + 70 < 2025)
- ✅ **Separate step** so it's reversible
- ✅ **Keep removed poems** in `removed_copyright.jsonl` for later

**Output**: `eu_safe_poems.jsonl`

---

### Step 3: Quality Cleanup
**Goal**: Remove prose/footnotes/junk

**Improvements:**
- ✅ **Advanced prose detection** (sentence structure, punctuation)
- ✅ **Footnote removal** (regex patterns for "born in", "see page")
- ✅ **Illustration removal** ("[Illustration]", "[Figure]")
- ✅ **Editorial note removal** ("Editor's note", "published in")
- ✅ **Human spot-checks** at each stage

**Output**: `clean_poems.jsonl`

---

### Step 4: Deduplication
**Goal**: Remove duplicates

**Method:**
- ✅ **Fuzzy text matching** (Levenshtein distance)
- ✅ **Same poem, different titles** (compare text similarity)
- ✅ **Cross-book duplicates** (same poem in multiple books)

**Output**: `deduplicated_poems.jsonl`

---

### Step 5: Database Import
**Goal**: Load into SQLite

**Improvements:**
- ✅ **Import only after all cleaning**
- ✅ **Traceable lineage** (book → extraction → cleaning → DB)
- ✅ **Quality tiers** (high/medium/low confidence as separate tables)

**Output**: `poems.db`

---

## 🔍 Key Lessons Learned

### ✅ DO:
1. **Test on small batch first** (10-20 books)
2. **Human review at each stage**
3. **Iterate on filters** before full extraction
4. **Multi-step pipeline** (raw → copyright → clean → dedupe → DB)
5. **Traceable lineage** (save intermediate outputs as JSON)
6. **Strict prose detection** (multiple heuristics)
7. **Content type validation** (no footnotes, biographies, etc.)

### ❌ DON'T:
1. **Don't run full corpus without testing**
2. **Don't use single giant prompt**
3. **Don't skip human checkpoints**
4. **Don't trust naive pattern matching**
5. **Don't apply copyright filter as afterthought**
6. **Don't ignore "Unknown" author problem**
7. **Don't accept weak validation**

---

## 📋 V2 Checklist

### Phase 0: Preparation
- [ ] Build author death date database (Wikipedia scraping)
- [ ] Define strict prose detection heuristics
- [ ] Create content type validation rules
- [ ] Set up JSONL pipeline (not direct to DB)

### Phase 1: Raw Extraction (Test)
- [ ] Extract from 10 books only
- [ ] Review all extractions manually
- [ ] Iterate on filters until quality is high
- [ ] Calculate precision/recall metrics

### Phase 2: Raw Extraction (Full)
- [ ] Run on all books with validated filters
- [ ] Save to `raw_extractions.jsonl`
- [ ] Generate extraction report

### Phase 3: Copyright Filter
- [ ] Apply death date filter (pre-1954)
- [ ] Save removed poems to `removed_copyright.jsonl`
- [ ] Save EU-safe to `eu_safe_poems.jsonl`

### Phase 4: Quality Cleanup
- [ ] Remove prose (multi-heuristic check)
- [ ] Remove footnotes (regex patterns)
- [ ] Remove editorial notes
- [ ] Human spot-check 100 random samples
- [ ] Save to `clean_poems.jsonl`

### Phase 5: Deduplication
- [ ] Fuzzy text matching
- [ ] Cross-book duplicate detection
- [ ] Save to `deduplicated_poems.jsonl`

### Phase 6: Database Import
- [ ] Load into SQLite
- [ ] Create quality tier tables
- [ ] Generate final report
- [ ] Human review of random 100 samples

---

## 🎯 Success Criteria for V2

### Minimum Acceptable Quality:
- ✅ <5% "Unknown" authors (vs 65% in V1)
- ✅ <1% prose/footnotes (vs ~20% estimated in V1)
- ✅ >90% famous poems included (Blake, Poe, Wordsworth, etc.)
- ✅ <2% duplicates (vs unknown in V1)
- ✅ >95% extraction confidence (vs 75% in V1)

### Process Quality:
- ✅ Human review at each stage
- ✅ Traceable lineage (poem → book)
- ✅ Iterative filter improvement
- ✅ Test batch before full run
- ✅ Separate copyright/quality steps

---

## 📝 Notes for Future

**V1 Was Not a Failure:**
- ✅ Proved the concept works
- ✅ Identified all the edge cases
- ✅ Built working extraction infrastructure
- ✅ Created EU-safe database (11,106 poems)
- ✅ Learned what NOT to do

**V1 Database Status:**
- **Use case**: Good enough for personal projects, testing, demos
- **NOT suitable for**: Production apps, publications, anything requiring high quality
- **Recommend**: Wait for V2 before serious use

---

## 🚀 V2 Timeline Estimate

| Phase | Estimated Time | Deliverable |
|-------|---------------|-------------|
| Phase 0: Prep | 2-3 hours | Author DB, rules |
| Phase 1: Test | 2-3 hours | 10-book validation |
| Phase 2: Full extraction | 1 hour | raw_extractions.jsonl |
| Phase 3: Copyright | 30 min | eu_safe_poems.jsonl |
| Phase 4: Cleanup | 2-3 hours | clean_poems.jsonl |
| Phase 5: Dedupe | 1 hour | deduplicated_poems.jsonl |
| Phase 6: Import | 30 min | poems.db |
| **Total** | **8-12 hours** | **High-quality DB** |

---

## 🔗 Related Documents

- `PRODUCTION_READY.md` - V1 database documentation
- `EU_COPYRIGHT_GUIDE.md` - Copyright compliance guide
- `FINAL_EXTRACTION_REPORT.md` - V1 extraction report
- `scripts/extract_poems.py` - V1 extraction script

---

**Evaluation Date**: February 11, 2026
**Evaluator**: User + Claude Code
**Status**: V2 planning in progress
**V1 Outcome**: Educational success, production quality insufficient
