#!/usr/bin/env python3
"""
Evaluate Poetry Extraction Pipeline Against Gold Standard

Measures precision, recall, and F1 score by comparing current database
extraction results against manually reviewed gold standard dataset.
"""

import sqlite3
from datetime import datetime

def load_gold_standard():
    """Load gold standard poem IDs from files."""
    with open('../gold-standard/accepts.txt', 'r') as f:
        accepts = set(int(x) for x in f.read().strip().split(','))
    
    with open('../gold-standard/rejects.txt', 'r') as f:
        rejects = set(int(x) for x in f.read().strip().split(','))
    
    return accepts, rejects

def check_database_extraction(db_path, gold_accepts, gold_rejects):
    """Check which gold standard poems are in current database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all poem IDs currently in database
    cursor.execute("SELECT id FROM poems")
    db_ids = set(row[0] for row in cursor.fetchall())
    
    conn.close()
    
    # Calculate metrics
    true_positives = gold_accepts & db_ids  # Should be in DB, are in DB
    false_negatives = gold_accepts - db_ids  # Should be in DB, not in DB
    true_negatives = gold_rejects - db_ids   # Shouldn't be in DB, not in DB
    false_positives = gold_rejects & db_ids  # Shouldn't be in DB, are in DB
    
    return {
        'true_positives': true_positives,
        'false_negatives': false_negatives,
        'true_negatives': true_negatives,
        'false_positives': false_positives,
    }

def calculate_metrics(results):
    """Calculate precision, recall, and F1 score."""
    tp = len(results['true_positives'])
    fp = len(results['false_positives'])
    fn = len(results['false_negatives'])
    tn = len(results['true_negatives'])
    
    # Precision: Of poems extracted, how many should have been?
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    
    # Recall: Of poems that should be extracted, how many were?
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    
    # F1 Score: Harmonic mean of precision and recall
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    # Accuracy: Overall correctness
    accuracy = (tp + tn) / (tp + fp + fn + tn) if (tp + fp + fn + tn) > 0 else 0
    
    return {
        'precision': precision,
        'recall': recall,
        'f1_score': f1,
        'accuracy': accuracy,
        'true_positives': tp,
        'false_positives': fp,
        'false_negatives': fn,
        'true_negatives': tn,
    }

def generate_report(metrics, results, output_path):
    """Generate evaluation report."""
    with open(output_path, 'w') as f:
        f.write("# Poetry Extraction Pipeline - Evaluation Report\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Gold Standard: v1.0\n\n")
        
        f.write("## Overall Metrics\n")
        f.write(f"Precision: {metrics['precision']:.1%} ({metrics['true_positives']}/{metrics['true_positives']+metrics['false_positives']})\n")
        f.write(f"Recall:    {metrics['recall']:.1%} ({metrics['true_positives']}/{metrics['true_positives']+metrics['false_negatives']})\n")
        f.write(f"F1 Score:  {metrics['f1_score']:.1%}\n")
        f.write(f"Accuracy:  {metrics['accuracy']:.1%}\n\n")
        
        f.write("## Confusion Matrix\n")
        f.write(f"True Positives (correctly extracted):  {metrics['true_positives']}\n")
        f.write(f"False Negatives (missed good poems):   {metrics['false_negatives']}\n")
        f.write(f"True Negatives (correctly rejected):   {metrics['true_negatives']}\n")
        f.write(f"False Positives (extracted bad poems): {metrics['false_positives']}\n\n")
        
        f.write("## Interpretation\n")
        if metrics['precision'] >= 0.95:
            f.write("✅ Precision: Excellent - Very few bad poems extracted\n")
        elif metrics['precision'] >= 0.85:
            f.write("⚠️  Precision: Good - Some bad poems slip through\n")
        else:
            f.write("❌ Precision: Needs improvement - Too many bad poems extracted\n")
        
        if metrics['recall'] >= 0.95:
            f.write("✅ Recall: Excellent - Capturing nearly all good poems\n")
        elif metrics['recall'] >= 0.85:
            f.write("⚠️  Recall: Good - Missing some good poems\n")
        else:
            f.write("❌ Recall: Needs improvement - Missing too many good poems\n")
        
        if metrics['f1_score'] >= 0.90:
            f.write("✅ F1 Score: Excellent overall performance\n\n")
        elif metrics['f1_score'] >= 0.80:
            f.write("⚠️  F1 Score: Good overall performance\n\n")
        else:
            f.write("❌ F1 Score: Needs improvement\n\n")
        
        # List failures
        if results['false_negatives']:
            f.write("## False Negatives (Good poems missed)\n")
            f.write(f"IDs: {sorted(results['false_negatives'])}\n\n")
        
        if results['false_positives']:
            f.write("## False Positives (Bad poems extracted)\n")
            f.write(f"IDs: {sorted(results['false_positives'])}\n\n")

def print_console_summary(metrics):
    """Print summary to console."""
    print("\n" + "=" * 60)
    print("EVALUATION RESULTS")
    print("=" * 60)
    print(f"\nPrecision: {metrics['precision']:.1%}")
    print(f"Recall:    {metrics['recall']:.1%}")
    print(f"F1 Score:  {metrics['f1_score']:.1%}")
    print(f"Accuracy:  {metrics['accuracy']:.1%}")
    print("\nConfusion Matrix:")
    print(f"  True Positives:  {metrics['true_positives']}")
    print(f"  False Negatives: {metrics['false_negatives']}")
    print(f"  True Negatives:  {metrics['true_negatives']}")
    print(f"  False Positives: {metrics['false_positives']}")
    print("=" * 60)

if __name__ == '__main__':
    print("Evaluating extraction pipeline against gold standard...")
    print("=" * 60)
    
    # Load gold standard
    print("\n1. Loading gold standard...")
    gold_accepts, gold_rejects = load_gold_standard()
    print(f"   {len(gold_accepts)} positive examples (should extract)")
    print(f"   {len(gold_rejects)} negative examples (should reject)")
    
    # Check database
    print("\n2. Checking current database...")
    results = check_database_extraction('../../database/poems.db', gold_accepts, gold_rejects)
    
    # Calculate metrics
    print("\n3. Calculating metrics...")
    metrics = calculate_metrics(results)
    
    # Generate report
    print("\n4. Generating evaluation report...")
    generate_report(metrics, results, '../gold-standard/EVALUATION_REPORT.txt')
    print("   ✓ Report saved to: gold_standard/gold-standard/EVALUATION_REPORT.txt")
    
    # Print summary
    print_console_summary(metrics)
    
    print("\n✅ Evaluation complete!")
