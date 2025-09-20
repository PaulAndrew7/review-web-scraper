import os
import json
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

def generate_report(input_file=None):
    """
    Generate a summary report from scraped Google reviews data.
    
    Args:
        input_file: Path to the JSON file containing review data. If None, uses the most recent file.
    """
    # Find the most recent JSON file if not specified
    if not input_file:
        output_dir = 'output'
        if not os.path.exists(output_dir):
            print(f"Error: Output directory '{output_dir}' not found.")
            return
            
        json_files = [f for f in os.listdir(output_dir) if f.endswith('.json')]
        if not json_files:
            print(f"Error: No JSON files found in '{output_dir}'.")
            return
            
        # Sort by modification time (most recent first)
        json_files.sort(key=lambda x: os.path.getmtime(os.path.join(output_dir, x)), reverse=True)
        input_file = os.path.join(output_dir, json_files[0])
    
    # Load the review data
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            reviews = json.load(f)
    except Exception as e:
        print(f"Error loading JSON file: {e}")
        return
    
    if not reviews:
        print("No reviews found in the file.")
        return
    
    # Convert to DataFrame for easier analysis
    df = pd.DataFrame(reviews)
    
    # Extract business information from the first review
    business_name = df['business_name'].iloc[0] if 'business_name' in df else 'Unknown Business'
    address = df['address'].iloc[0] if 'address' in df else 'Unknown Address'
    overall_rating = df['overall_rating'].iloc[0] if 'overall_rating' in df else 'N/A'
    total_reviews = df['total_reviews'].iloc[0] if 'total_reviews' in df else 'N/A'
    
    # Create output directory for reports
    reports_dir = 'reports'
    os.makedirs(reports_dir, exist_ok=True)
    
    # Generate timestamp for report filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_filename = f"{reports_dir}/{business_name.replace(' ', '_')}_{timestamp}_report.txt"
    
    # Calculate statistics
    review_count = len(df)
    
    # Convert review_rating to numeric if it's not already
    if 'review_rating' in df:
        df['review_rating'] = pd.to_numeric(df['review_rating'], errors='coerce')
        avg_rating = df['review_rating'].mean()
        rating_counts = df['review_rating'].value_counts().sort_index()
    else:
        avg_rating = 'N/A'
        rating_counts = None
    
    # Generate the report
    with open(report_filename, 'w', encoding='utf-8') as f:
        f.write(f"Google Reviews Report for {business_name}\n")
        f.write(f"{'=' * 50}\n\n")
        
        f.write("Business Information:\n")
        f.write(f"  Name: {business_name}\n")
        f.write(f"  Address: {address}\n")
        f.write(f"  Overall Rating: {overall_rating}\n")
        f.write(f"  Total Reviews (Google): {total_reviews}\n\n")
        
        f.write("Review Statistics:\n")
        f.write(f"  Reviews Collected: {review_count}\n")
        f.write(f"  Average Rating: {avg_rating if avg_rating != 'N/A' else 'N/A'}\n\n")
        
        if rating_counts is not None:
            f.write("Rating Distribution:\n")
            for rating, count in rating_counts.items():
                f.write(f"  {rating} stars: {count} reviews ({count/review_count*100:.1f}%)\n")
        
        f.write("\nTop 5 Most Recent Reviews:\n")
        for i, review in enumerate(reviews[:5], 1):
            f.write(f"\n--- Review {i} ---\n")
            f.write(f"Reviewer: {review.get('reviewer_name', 'Anonymous')}\n")
            f.write(f"Date: {review.get('review_date', 'Unknown')}\n")
            f.write(f"Rating: {review.get('review_rating', 'N/A')} stars\n")
            f.write(f"Comment: {review.get('review_text', 'No comment')}\n")
    
    # Generate rating distribution chart if we have ratings
    if rating_counts is not None:
        plt.figure(figsize=(10, 6))
        plt.bar(rating_counts.index.astype(str), rating_counts.values)
        plt.title(f'Rating Distribution for {business_name}')
        plt.xlabel('Rating (stars)')
        plt.ylabel('Number of Reviews')
        plt.xticks(range(1, 6))
        plt.tight_layout()
        
        chart_filename = f"{reports_dir}/{business_name.replace(' ', '_')}_{timestamp}_chart.png"
        plt.savefig(chart_filename)
        
    print(f"Report generated: {report_filename}")
    if rating_counts is not None:
        print(f"Chart generated: {chart_filename}")

if __name__ == "__main__":
    generate_report()