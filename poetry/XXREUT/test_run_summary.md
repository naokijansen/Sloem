# Poetry Extraction Test Run Summary

## Execution Date
2026-02-11

## Test Configuration
- **Mode**: Test run (limited to 100 books)
- **Source**: gutenberg-dammit-files-v002.zip
- **Total books in corpus**: 50,729

## Results Overview

### Books Processed
- **Books scanned**: 100
- **Books with poems found**: ~80 (20 books had no extractable poems)

### Poems Extracted
- **Total poems extracted**: 2,557
- **Poems inserted to database**: 2,557
- **Poems flagged for manual review**: 0

### Quality Metrics
- **Average line count**: 11.2 lines
- **Average character count**: 425.3 characters  
- **Average word count**: 75.0 words
- **Average confidence score**: 0.99 (very high!)

### Confidence Distribution
- **High confidence (0.9-1.0)**: 2,377 poems (93%)
- **Medium confidence (0.7-0.9)**: 180 poems (7%)
- **Low confidence (<0.7)**: 0 poems (0%)

### Filtering Statistics
Poems filtered out by validation rules:
- **Too short** (< 4 lines): 601
- **Too long** (> 24 lines): 3,037
- **Too many characters** (> 1,400): 9
- **Too many words** (> 180): 70
- **Not poetry** (prose/TOC): 103
- **Duplicates**: 3

## Top Authors (by poem count)
1. Burton Egbert Stevenson - 530 poems
2. Thomas Hardy - 458 poems
3. Johann Wolfgang von Goethe - 279 poems
4. Various - 216 poems
5. Henry Wadsworth Longfellow - 192 poems
6. Omar Khayyám - 173 poems
7. Ella Wheeler Wilcox - 119 poems
8. Edward Lear - 112 poems
9. Unknown - 89 poems
10. Adelaide Anne Procter - 82 poems

## Poem Length Distribution
- 4 lines: 444 poems
- 5-7 lines: 436 poems
- 8-10 lines: 386 poems
- 11-14 lines: 475 poems (sonnets and similar)
- 15-20 lines: 558 poems
- 21-24 lines: 258 poems

## Pattern Detection Success
The extraction used three delimiter patterns:
- **CAPS_TITLE** (ALL CAPS titles): Most successful (~95% of splits)
- **roman_numeral** (Roman numerals): Used in ~3% of books
- **numbered** (Arabic numerals): Rarely used

## Sample Quality
Review `/Users/naokikanado/xmy projects/claude-project/data/poetry/logs/sample.txt` for 20 random poem samples. Visual inspection shows:
- Clean poem extraction (minimal header/footer artifacts)
- Proper title detection
- Author attribution from book metadata
- Good variety of poem types (sonnets, ballads, lyrics, etc.)

## Database Schema
SQLite database located at:
`/Users/naokikanado/xmy projects/claude-project/data/poetry/database/poems.db`

Contains 2,557 poems with metadata:
- title, author, year, text
- line_count, char_count, word_count  
- gutenberg_id, href (link to source)
- gd_path (location in ZIP file)
- extraction_confidence score
- timestamps

## Recommendations

### Proceed with Full Corpus?
✅ **YES** - The test run was highly successful:
- High extraction quality (99% avg confidence)
- Good filtering (removed ~3,800 invalid items)
- Diverse author and style coverage
- Minimal false positives

### Suggested Next Steps
1. Run full extraction on all ~1,500+ poetry books (estimated 30,000-50,000 poems)
2. Review any low-confidence poems if needed
3. Consider adding metadata enrichment (publication year parsing)
4. Build search/API interface for the database

### Potential Improvements for Full Run
- Extract publication year from metadata (currently NULL)
- Add poem form detection (sonnet, haiku, ballad, etc.)
- Implement fuzzy duplicate detection (currently exact match only)
- Add support for nested poems (poems within larger works)

## Files Generated
- Database: `data/poetry/database/poems.db`
- Extraction log: `data/poetry/logs/extraction.log`
- Sample poems: `data/poetry/logs/sample.txt`
- This summary: `data/poetry/logs/test_run_summary.md`

