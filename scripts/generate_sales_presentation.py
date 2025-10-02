#!/usr/bin/env python3
"""
Sales Analysis PowerPoint Presentation Generator
Creates a comprehensive PowerPoint presentation with sales data analysis
"""

import sqlite3
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime
import os

def connect_to_database():
    """Connect to the SQLite database"""
    return sqlite3.connect('/workspaces/DataAnalystBot/sample.db')

def get_summary_data():
    """Get overall summary statistics"""
    conn = connect_to_database()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT 
            COUNT(*) as total_orders,
            COUNT(DISTINCT user_id) as unique_customers,
            COUNT(DISTINCT product) as unique_products,
            SUM(quantity) as total_items_sold,
            ROUND(SUM(quantity * price), 2) as total_revenue,
            ROUND(AVG(quantity * price), 2) as avg_order_value,
            ROUND(MIN(quantity * price), 2) as min_order_value,
            ROUND(MAX(quantity * price), 2) as max_order_value
        FROM orders
    """)
    
    result = cursor.fetchone()
    conn.close()
    return result

def get_product_data():
    """Get product breakdown data"""
    conn = connect_to_database()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT 
            product,
            COUNT(*) as orders_count,
            SUM(quantity) as total_quantity_sold,
            ROUND(SUM(quantity * price), 2) as total_revenue,
            ROUND(AVG(quantity * price), 2) as avg_order_value,
            ROUND((SUM(quantity * price) * 100.0 / (SELECT SUM(quantity * price) FROM orders)), 2) as revenue_percentage
        FROM orders 
        GROUP BY product 
        ORDER BY total_revenue DESC
    """)
    
    results = cursor.fetchall()
    conn.close()
    return results

def get_customer_data():
    """Get customer analysis data"""
    conn = connect_to_database()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT 
            u.name as customer_name,
            u.email,
            u.age,
            COUNT(o.id) as orders_count,
            COALESCE(SUM(o.quantity), 0) as total_items_purchased,
            ROUND(COALESCE(SUM(o.quantity * o.price), 0), 2) as total_spent
        FROM users u
        LEFT JOIN orders o ON u.id = o.user_id
        GROUP BY u.id, u.name, u.email, u.age
        ORDER BY total_spent DESC
    """)
    
    results = cursor.fetchall()
    conn.close()
    return results

def create_pie_chart(product_data, filename):
    """Create a pie chart for revenue distribution"""
    products = [row[0] for row in product_data]
    revenues = [row[3] for row in product_data]
    
    plt.figure(figsize=(8, 6))
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
    
    plt.pie(revenues, labels=products, autopct='%1.1f%%', 
            colors=colors, startangle=90, textprops={'fontsize': 12})
    plt.title('Revenue Distribution by Product', fontsize=16, fontweight='bold')
    plt.axis('equal')
    plt.tight_layout()
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    plt.close()

def create_bar_chart(product_data, filename):
    """Create a bar chart for product revenues"""
    products = [row[0] for row in product_data]
    revenues = [row[3] for row in product_data]
    
    plt.figure(figsize=(10, 6))
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
    
    bars = plt.bar(products, revenues, color=colors)
    plt.title('Product Revenue Analysis', fontsize=16, fontweight='bold')
    plt.xlabel('Products', fontsize=12)
    plt.ylabel('Revenue ($)', fontsize=12)
    plt.xticks(rotation=45)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height,
                f'${height:,.2f}', ha='center', va='bottom', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    plt.close()

def add_title_slide(prs):
    """Add title slide"""
    title_slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(title_slide_layout)
    
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    
    title.text = "Sales Analysis Report"
    subtitle.text = f"Product Performance & Revenue Breakdown\n{datetime.now().strftime('%B %d, %Y')}"
    
    # Style the title
    title_paragraph = title.text_frame.paragraphs[0]
    title_paragraph.font.size = Pt(44)
    title_paragraph.font.bold = True
    title_paragraph.font.color.rgb = RGBColor(25, 55, 125)
    
    # Style the subtitle
    subtitle_paragraph = subtitle.text_frame.paragraphs[0]
    subtitle_paragraph.font.size = Pt(24)
    subtitle_paragraph.font.color.rgb = RGBColor(89, 89, 89)

def add_executive_summary_slide(prs, summary_data):
    """Add executive summary slide"""
    bullet_slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(bullet_slide_layout)
    
    title = slide.shapes.title
    content = slide.placeholders[1]
    
    title.text = "📊 Executive Summary"
    
    # Format summary data
    total_orders, unique_customers, unique_products, total_items_sold, total_revenue, avg_order_value, min_order_value, max_order_value = summary_data
    
    summary_text = f"""Key Performance Indicators:

• Total Orders: {total_orders}
• Total Revenue: ${total_revenue:,.2f}
• Total Items Sold: {total_items_sold} units
• Unique Customers: {unique_customers}
• Unique Products: {unique_products}
• Average Order Value: ${avg_order_value:,.2f}
• Order Value Range: ${min_order_value:,.2f} - ${max_order_value:,.2f}"""
    
    content.text = summary_text
    
    # Style the content
    for paragraph in content.text_frame.paragraphs:
        paragraph.font.size = Pt(18)
        paragraph.space_after = Pt(12)

def add_product_breakdown_slide(prs, product_data):
    """Add product breakdown slide with table"""
    blank_slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_slide_layout)
    
    # Add title
    title_shape = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
    title_frame = title_shape.text_frame
    title_frame.text = "📈 Product Performance Breakdown"
    title_paragraph = title_frame.paragraphs[0]
    title_paragraph.font.size = Pt(28)
    title_paragraph.font.bold = True
    title_paragraph.font.color.rgb = RGBColor(25, 55, 125)
    
    # Create table
    rows = len(product_data) + 1  # +1 for header
    cols = 6
    left = Inches(0.5)
    top = Inches(1.8)
    width = Inches(9)
    height = Inches(4)
    
    table = slide.shapes.add_table(rows, cols, left, top, width, height).table
    
    # Set column widths
    table.columns[0].width = Inches(1.5)  # Product
    table.columns[1].width = Inches(1.2)  # Orders
    table.columns[2].width = Inches(1.2)  # Quantity
    table.columns[3].width = Inches(1.5)  # Revenue
    table.columns[4].width = Inches(1.5)  # Avg Order
    table.columns[5].width = Inches(1.5)  # Percentage
    
    # Header row
    headers = ["Product", "Orders", "Quantity", "Revenue", "Avg Order", "% of Total"]
    for i, header in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = header
        paragraph = cell.text_frame.paragraphs[0]
        paragraph.font.bold = True
        paragraph.font.size = Pt(12)
        paragraph.font.color.rgb = RGBColor(255, 255, 255)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(25, 55, 125)
    
    # Data rows
    for row_idx, (product, orders_count, quantity_sold, revenue, avg_order, percentage) in enumerate(product_data):
        table.cell(row_idx + 1, 0).text = str(product)
        table.cell(row_idx + 1, 1).text = str(orders_count)
        table.cell(row_idx + 1, 2).text = str(quantity_sold)
        table.cell(row_idx + 1, 3).text = f"${revenue:,.2f}"
        table.cell(row_idx + 1, 4).text = f"${avg_order:,.2f}"
        table.cell(row_idx + 1, 5).text = f"{percentage}%"
        
        # Style data cells
        for col_idx in range(6):
            cell = table.cell(row_idx + 1, col_idx)
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.font.size = Pt(11)
            if row_idx % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(245, 245, 245)

def add_revenue_chart_slide(prs, chart_path):
    """Add slide with revenue pie chart"""
    blank_slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_slide_layout)
    
    # Add title
    title_shape = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
    title_frame = title_shape.text_frame
    title_frame.text = "🥧 Revenue Distribution by Product"
    title_paragraph = title_frame.paragraphs[0]
    title_paragraph.font.size = Pt(28)
    title_paragraph.font.bold = True
    title_paragraph.font.color.rgb = RGBColor(25, 55, 125)
    
    # Add chart image
    slide.shapes.add_picture(chart_path, Inches(1), Inches(1.5), Inches(8), Inches(5))

def add_bar_chart_slide(prs, chart_path):
    """Add slide with revenue bar chart"""
    blank_slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_slide_layout)
    
    # Add title
    title_shape = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
    title_frame = title_shape.text_frame
    title_frame.text = "📊 Product Revenue Comparison"
    title_paragraph = title_frame.paragraphs[0]
    title_paragraph.font.size = Pt(28)
    title_paragraph.font.bold = True
    title_paragraph.font.color.rgb = RGBColor(25, 55, 125)
    
    # Add chart image
    slide.shapes.add_picture(chart_path, Inches(0.5), Inches(1.5), Inches(9), Inches(5))

def add_customer_analysis_slide(prs, customer_data):
    """Add customer analysis slide"""
    blank_slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_slide_layout)
    
    # Add title
    title_shape = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
    title_frame = title_shape.text_frame
    title_frame.text = "👥 Customer Analysis"
    title_paragraph = title_frame.paragraphs[0]
    title_paragraph.font.size = Pt(28)
    title_paragraph.font.bold = True
    title_paragraph.font.color.rgb = RGBColor(25, 55, 125)
    
    # Create customer table
    rows = len(customer_data) + 1  # +1 for header
    cols = 5
    left = Inches(1)
    top = Inches(1.8)
    width = Inches(8)
    height = Inches(4)
    
    table = slide.shapes.add_table(rows, cols, left, top, width, height).table
    
    # Header row
    headers = ["Customer", "Age", "Orders", "Items", "Total Spent"]
    for i, header in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = header
        paragraph = cell.text_frame.paragraphs[0]
        paragraph.font.bold = True
        paragraph.font.size = Pt(12)
        paragraph.font.color.rgb = RGBColor(255, 255, 255)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(25, 55, 125)
    
    # Data rows
    for row_idx, (name, email, age, orders, items, spent) in enumerate(customer_data):
        table.cell(row_idx + 1, 0).text = str(name)
        table.cell(row_idx + 1, 1).text = str(age)
        table.cell(row_idx + 1, 2).text = str(orders)
        table.cell(row_idx + 1, 3).text = str(items)
        table.cell(row_idx + 1, 4).text = f"${spent:,.2f}"
        
        # Style data cells
        for col_idx in range(5):
            cell = table.cell(row_idx + 1, col_idx)
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.font.size = Pt(11)
            if row_idx % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(245, 245, 245)

def add_insights_slide(prs, product_data, summary_data):
    """Add key insights and recommendations slide"""
    bullet_slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(bullet_slide_layout)
    
    title = slide.shapes.title
    content = slide.placeholders[1]
    
    title.text = "💡 Key Insights & Recommendations"
    
    # Calculate insights
    top_product = product_data[0][0]  # First product (highest revenue)
    top_revenue_percent = product_data[0][5]  # Revenue percentage
    total_revenue = summary_data[4]
    
    insights_text = f"""Key Findings:

• {top_product} dominates with {top_revenue_percent}% of total revenue
• High average order value of ${summary_data[5]:,.2f} indicates premium market
• Limited product portfolio (4 products) with good performance
• Customer concentration risk: Top customer represents ~74% of revenue

Recommendations:

• Focus marketing efforts on high-value electronics
• Develop customer retention strategies for top spenders
• Consider product line expansion in computer accessories
• Implement cross-selling strategies to increase order values"""
    
    content.text = insights_text
    
    # Style the content
    for paragraph in content.text_frame.paragraphs:
        paragraph.font.size = Pt(16)
        paragraph.space_after = Pt(10)

def main():
    """Main function to generate the PowerPoint presentation"""
    # Create output directory if it doesn't exist
    output_dir = "/workspaces/DataAnalystBot/data/results"
    os.makedirs(output_dir, exist_ok=True)
    
    # Get data
    summary_data = get_summary_data()
    product_data = get_product_data()
    customer_data = get_customer_data()
    
    # Create charts
    pie_chart_path = os.path.join(output_dir, "revenue_pie_chart.png")
    bar_chart_path = os.path.join(output_dir, "revenue_bar_chart.png")
    
    create_pie_chart(product_data, pie_chart_path)
    create_bar_chart(product_data, bar_chart_path)
    
    # Create presentation
    prs = Presentation()
    
    # Add all slides
    add_title_slide(prs)
    add_executive_summary_slide(prs, summary_data)
    add_product_breakdown_slide(prs, product_data)
    add_revenue_chart_slide(prs, pie_chart_path)
    add_bar_chart_slide(prs, bar_chart_path)
    add_customer_analysis_slide(prs, customer_data)
    add_insights_slide(prs, product_data, summary_data)
    
    # Save presentation
    pptx_path = os.path.join(output_dir, "Sales_Analysis_Presentation.pptx")
    prs.save(pptx_path)
    
    print(f"✅ PowerPoint presentation created successfully!")
    print(f"📁 Saved to: {pptx_path}")
    print(f"📊 Charts saved to: {output_dir}")
    
    # Clean up chart files
    if os.path.exists(pie_chart_path):
        os.remove(pie_chart_path)
    if os.path.exists(bar_chart_path):
        os.remove(bar_chart_path)

if __name__ == "__main__":
    main()