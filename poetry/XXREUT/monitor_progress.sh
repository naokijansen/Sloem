#!/bin/bash
# Monitor poetry extraction progress

LOG_FILE="/Users/naokikanado/xmy projects/claude-project/data/poetry/logs/full_extraction.log"
DB_FILE="/Users/naokikanado/xmy projects/claude-project/data/poetry/database/poems.db"

echo "=== Poetry Extraction Progress Monitor ==="
echo ""

# Check if extraction is running
if pgrep -f "extract_poems.py" > /dev/null; then
    echo "✓ Extraction is RUNNING"
else
    echo "✗ Extraction is NOT running (may be complete)"
fi

echo ""

# Get current book progress from log
if [ -f "$LOG_FILE" ]; then
    LAST_BOOK=$(tail -100 "$LOG_FILE" | grep "Processing book" | tail -1)
    echo "Last book processed: $LAST_BOOK"

    # Count poems inserted
    INSERTED=$(grep "Inserted.*poems" "$LOG_FILE" | tail -20)
    echo ""
    echo "Recent insertions:"
    echo "$INSERTED" | tail -10
fi

echo ""

# Check database stats
if [ -f "$DB_FILE" ]; then
    echo "=== Current Database Stats ==="
    sqlite3 "$DB_FILE" << 'EOF'
.mode line
SELECT COUNT(*) as total_poems FROM poems;
SELECT COUNT(DISTINCT author) as unique_authors FROM poems;
SELECT MAX(created_at) as last_insertion FROM poems;
EOF

    echo ""
    echo "Top 5 authors by poem count:"
    sqlite3 "$DB_FILE" << 'EOF'
.mode column
.headers on
SELECT author, COUNT(*) as count FROM poems GROUP BY author ORDER BY count DESC LIMIT 5;
EOF
else
    echo "Database not created yet"
fi

echo ""
echo "To watch live progress: tail -f $LOG_FILE"
