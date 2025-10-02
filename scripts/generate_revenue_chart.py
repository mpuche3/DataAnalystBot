#!/usr/bin/env python3
"""
Script to generate a bar chart showing products sold and their revenue.
Saves the chart as a PDF in A4 size format.
"""

import sqlite3
import matplotlib.pyplot as plt
import matplotlib.backends.backend_pdf as pdf_backend
from pathlib import Path
import os

def get_product_revenue():
    """
    Query the database to get product revenue data.
    Returns lists of products and their corresponding revenues.
    """
    # Database path relative to the script location
    db_path = Path(__file__).parent.parent / "sample.db"
    
    # Connect to the database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Query to get product revenue (price * quantity) grouped by product
    query = """
    SELECT product, SUM(price * quantity) as revenue 
    FROM orders 
    GROUP BY product 
    ORDER BY revenue DESC
    """
    
    cursor.execute(query)
    results = cursor.fetchall()
    
    # Close the connection
    conn.close()
    
    # Separate products and revenues
    products = [row[0] for row in results]
    revenues = [row[1] for row in results]
    
    return products, revenues

def create_bar_chart(products, revenues, output_path):
    """
    Create a bar chart and save it as a PDF.
    
    Args:
        products (list): List of product names
        revenues (list): List of revenue values
        output_path (str): Path where the PDF will be saved
    """
    # Set up the figure with A4 size (8.27 x 11.69 inches)
    fig, ax = plt.subplots(figsize=(8.27, 11.69))
    
    # Create the bar chart
    bars = ax.bar(products, revenues, color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'])
    
    # Customize the chart
    ax.set_title('Product Revenue Analysis', fontsize=16, fontweight='bold', pad=20)
    ax.set_xlabel('Products', fontsize=12, fontweight='bold')
    ax.set_ylabel('Revenue ($)', fontsize=12, fontweight='bold')
    
    # Add value labels on top of each bar
    for bar, revenue in zip(bars, revenues):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                f'${revenue:.2f}', ha='center', va='bottom', fontweight='bold')
    
    # Rotate x-axis labels for better readability
    plt.xticks(rotation=45, ha='right')
    
    # Add grid for better readability
    ax.grid(True, alpha=0.3, axis='y')
    
    # Adjust layout to prevent label cutoff
    plt.tight_layout()
    
    # Save as PDF
    with pdf_backend.PdfPages(output_path) as pdf:
        pdf.savefig(fig, bbox_inches='tight')
        
    plt.close()
    print(f"Chart saved successfully to: {output_path}")

def main():
    """
    Main function to generate the revenue chart.
    """
    try:
        # Get the data from database
        print("Querying database for product revenue data...")
        products, revenues = get_product_revenue()
        
        if not products:
            print("No data found in the database!")
            return
            
        print(f"Found {len(products)} products in the database")
        
        # Create output directory if it doesn't exist
        output_dir = Path(__file__).parent.parent / "data" / "results"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Define output file path
        output_path = output_dir / "product_revenue_chart.pdf"
        
        # Create and save the chart
        print("Creating bar chart...")
        create_bar_chart(products, revenues, str(output_path))
        
        # Display summary
        print("\nRevenue Summary:")
        print("-" * 30)
        for product, revenue in zip(products, revenues):
            print(f"{product}: ${revenue:.2f}")
        print("-" * 30)
        print(f"Total Revenue: ${sum(revenues):.2f}")
        
    except Exception as e:
        print(f"Error occurred: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)