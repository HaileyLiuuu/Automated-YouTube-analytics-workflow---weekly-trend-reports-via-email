#!/usr/bin/env python3
"""
Create Presentation Tool

Purpose: Generate professional 8-slide PPTX with charts from YouTube insights.
Inputs: .tmp/youtube_insights.json
Outputs: .tmp/youtube_analytics_report.pptx

Usage:
    python create_presentation.py --input .tmp/youtube_insights.json
"""

import os
import json
import argparse
from datetime import datetime
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Set seaborn style for professional charts
sns.set_style("whitegrid")
sns.set_palette("husl")


def create_bar_chart(data, title, xlabel, ylabel, output_path, top_n=10):
    """
    Create horizontal bar chart for top items.

    Args:
        data (dict or list): Data to plot
        title (str): Chart title
        xlabel (str): X-axis label
        ylabel (str): Y-axis label
        output_path (str): Path to save chart image
        top_n (int): Number of items to show
    """
    plt.figure(figsize=(10, 6), dpi=300)

    if isinstance(data, dict):
        # Sort and get top N
        sorted_items = sorted(data.items(), key=lambda x: x[1], reverse=True)[:top_n]
        labels = [item[0][:40] + '...' if len(item[0]) > 40 else item[0] for item, _ in sorted_items]
        values = [val for _, val in sorted_items]
    else:
        labels = [item[:40] + '...' if len(item) > 40 else item for item in data[:top_n]]
        values = list(range(len(labels), 0, -1))  # Reverse ranking

    # Create horizontal bar chart
    y_pos = np.arange(len(labels))
    plt.barh(y_pos, values, color=sns.color_palette("husl", len(labels)))

    plt.yticks(y_pos, labels)
    plt.xlabel(xlabel, fontsize=12, fontweight='bold')
    plt.ylabel(ylabel, fontsize=12, fontweight='bold')
    plt.title(title, fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()

    # Save chart
    plt.savefig(output_path, bbox_inches='tight', dpi=300)
    plt.close()


def create_scatter_plot(x_data, y_data, labels, title, xlabel, ylabel, output_path):
    """
    Create scatter plot for engagement analysis.

    Args:
        x_data (list): X-axis values
        y_data (list): Y-axis values
        labels (list): Point labels (for annotation)
        title (str): Chart title
        xlabel (str): X-axis label
        ylabel (str): Y-axis label
        output_path (str): Path to save chart image
    """
    plt.figure(figsize=(10, 6), dpi=300)

    # Create scatter plot
    plt.scatter(x_data, y_data, s=100, alpha=0.6, c=sns.color_palette("husl", 1)[0])

    # Add trend line
    if len(x_data) > 1:
        z = np.polyfit(x_data, y_data, 1)
        p = np.poly1d(z)
        plt.plot(x_data, p(x_data), "r--", alpha=0.5, linewidth=2, label='Trend')

    plt.xlabel(xlabel, fontsize=12, fontweight='bold')
    plt.ylabel(ylabel, fontsize=12, fontweight='bold')
    plt.title(title, fontsize=14, fontweight='bold', pad=20)

    # Format axes
    ax = plt.gca()
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.1%}'))

    if max(x_data) > 1000:
        ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x/1000:.0f}K' if x >= 1000 else f'{x:.0f}'))

    plt.legend()
    plt.tight_layout()

    # Save chart
    plt.savefig(output_path, bbox_inches='tight', dpi=300)
    plt.close()


def create_line_chart(data, title, xlabel, ylabel, output_path):
    """
    Create line chart for time-based trends.

    Args:
        data (dict): Data to plot {category: value}
        title (str): Chart title
        xlabel (str): X-axis label
        ylabel (str): Y-axis label
        output_path (str): Path to save chart image
    """
    plt.figure(figsize=(10, 6), dpi=300)

    # Sort by day of week order
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    sorted_data = {k: data.get(k, 0) for k in day_order if k in data}

    labels = list(sorted_data.keys())
    values = list(sorted_data.values())

    # Create line chart
    plt.plot(labels, values, marker='o', linewidth=2, markersize=8, color=sns.color_palette("husl", 1)[0])

    plt.xlabel(xlabel, fontsize=12, fontweight='bold')
    plt.ylabel(ylabel, fontsize=12, fontweight='bold')
    plt.title(title, fontsize=14, fontweight='bold', pad=20)
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    # Save chart
    plt.savefig(output_path, bbox_inches='tight', dpi=300)
    plt.close()


def create_presentation(insights, output_path):
    """
    Create 8-slide PowerPoint presentation with charts.

    Args:
        insights (dict): Insights data from analyze_youtube_trends.py
        output_path (str): Path to save PPTX file
    """
    print("Creating presentation...")

    # Create presentation
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # Define chart output directory
    chart_dir = '.tmp'
    os.makedirs(chart_dir, exist_ok=True)

    # Color scheme
    TITLE_COLOR = RGBColor(31, 78, 121)  # Dark blue
    TEXT_COLOR = RGBColor(64, 64, 64)    # Dark gray

    # -------------------------------------------------------------------
    # SLIDE 1: Title Slide
    # -------------------------------------------------------------------
    print("  Creating Slide 1: Title")
    slide1 = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout

    # Title
    title_box = slide1.shapes.add_textbox(Inches(1), Inches(2.5), Inches(8), Inches(1))
    title_frame = title_box.text_frame
    title_frame.text = "YouTube AI/Automation Trends"
    title_para = title_frame.paragraphs[0]
    title_para.alignment = PP_ALIGN.CENTER
    title_para.font.size = Pt(44)
    title_para.font.bold = True
    title_para.font.color.rgb = TITLE_COLOR

    # Subtitle
    subtitle_box = slide1.shapes.add_textbox(Inches(1), Inches(3.5), Inches(8), Inches(0.5))
    subtitle_frame = subtitle_box.text_frame
    week_date = datetime.now().strftime("%B %d, %Y")
    subtitle_frame.text = f"Weekly Analysis - {week_date}"
    subtitle_para = subtitle_frame.paragraphs[0]
    subtitle_para.alignment = PP_ALIGN.CENTER
    subtitle_para.font.size = Pt(24)
    subtitle_para.font.color.rgb = TEXT_COLOR

    # -------------------------------------------------------------------
    # SLIDE 2: Executive Summary
    # -------------------------------------------------------------------
    print("  Creating Slide 2: Executive Summary")
    slide2 = prs.slides.add_slide(prs.slide_layouts[1])  # Title and Content

    # Title
    title2 = slide2.shapes.title
    title2.text = "Executive Summary"
    title2.text_frame.paragraphs[0].font.color.rgb = TITLE_COLOR

    # Content
    body2 = slide2.placeholders[1]
    tf2 = body2.text_frame
    tf2.text = f"Videos Analyzed: {insights['summary']['total_videos']}"

    # Add key metrics
    p = tf2.add_paragraph()
    p.text = f"Total Views: {insights['summary']['total_views']:,}"
    p.level = 0

    p = tf2.add_paragraph()
    p.text = f"Average Engagement Rate: {insights['summary']['avg_engagement_rate']:.2%}"
    p.level = 0

    p = tf2.add_paragraph()
    p.text = f"Viral Videos Identified: {len(insights.get('viral_videos', []))}"
    p.level = 0

    # Add top recommendation
    if insights.get('recommendations'):
        p = tf2.add_paragraph()
        p.text = ""
        p = tf2.add_paragraph()
        p.text = "Key Insight:"
        p.level = 0
        p.font.bold = True

        p = tf2.add_paragraph()
        p.text = insights['recommendations'][0]
        p.level = 1

    # -------------------------------------------------------------------
    # SLIDE 3: Top 10 Videos Table
    # -------------------------------------------------------------------
    print("  Creating Slide 3: Top 10 Videos")
    slide3 = prs.slides.add_slide(prs.slide_layouts[5])  # Title only

    title3 = slide3.shapes.title
    title3.text = "Top 10 Videos by Views"
    title3.text_frame.paragraphs[0].font.color.rgb = TITLE_COLOR

    # Create table
    rows = min(11, len(insights['top_videos']) + 1)  # Header + data rows
    cols = 4
    left = Inches(0.5)
    top = Inches(1.5)
    width = Inches(9)
    height = Inches(5)

    table = slide3.shapes.add_table(rows, cols, left, top, width, height).table

    # Set column widths
    table.columns[0].width = Inches(4)  # Title
    table.columns[1].width = Inches(2)  # Channel
    table.columns[2].width = Inches(1.5)  # Views
    table.columns[3].width = Inches(1.5)  # Engagement

    # Header row
    headers = ['Title', 'Channel', 'Views', 'Engagement']
    for col_idx, header in enumerate(headers):
        cell = table.cell(0, col_idx)
        cell.text = header
        cell.text_frame.paragraphs[0].font.bold = True
        cell.text_frame.paragraphs[0].font.size = Pt(12)
        cell.fill.solid()
        cell.fill.fore_color.rgb = TITLE_COLOR
        cell.text_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)

    # Data rows
    for row_idx, video in enumerate(insights['top_videos'][:10], start=1):
        # Title (truncated)
        title_cell = table.cell(row_idx, 0)
        title_cell.text = video['title'][:50] + '...' if len(video['title']) > 50 else video['title']
        title_cell.text_frame.paragraphs[0].font.size = Pt(9)

        # Channel
        channel_cell = table.cell(row_idx, 1)
        channel_cell.text = video['channel_title'][:20]
        channel_cell.text_frame.paragraphs[0].font.size = Pt(9)

        # Views
        views_cell = table.cell(row_idx, 2)
        views_cell.text = f"{video['view_count']:,}"
        views_cell.text_frame.paragraphs[0].font.size = Pt(9)

        # Engagement
        eng_cell = table.cell(row_idx, 3)
        eng_cell.text = f"{video['engagement_rate']:.2%}"
        eng_cell.text_frame.paragraphs[0].font.size = Pt(9)

    # -------------------------------------------------------------------
    # SLIDE 4: View Distribution Chart
    # -------------------------------------------------------------------
    print("  Creating Slide 4: View Distribution")
    slide4 = prs.slides.add_slide(prs.slide_layouts[5])  # Title only

    title4 = slide4.shapes.title
    title4.text = "View Distribution - Top 10 Videos"
    title4.text_frame.paragraphs[0].font.color.rgb = TITLE_COLOR

    # Generate chart
    chart_path = os.path.join(chart_dir, 'chart_views.png')
    top_titles = [v['title'] for v in insights['top_videos'][:10]]
    top_views = [v['view_count'] for v in insights['top_videos'][:10]]
    views_data = dict(zip(top_titles, top_views))

    create_bar_chart(
        views_data,
        'Top Videos by View Count',
        'Views',
        'Video',
        chart_path,
        top_n=10
    )

    # Add chart to slide
    slide4.shapes.add_picture(chart_path, Inches(0.5), Inches(1.5), width=Inches(9))

    # -------------------------------------------------------------------
    # SLIDE 5: Engagement Analysis
    # -------------------------------------------------------------------
    print("  Creating Slide 5: Engagement Analysis")
    slide5 = prs.slides.add_slide(prs.slide_layouts[5])  # Title only

    title5 = slide5.shapes.title
    title5.text = "Engagement vs Views Analysis"
    title5.text_frame.paragraphs[0].font.color.rgb = TITLE_COLOR

    # Generate scatter plot
    chart_path = os.path.join(chart_dir, 'chart_engagement.png')
    views = [v['view_count'] for v in insights['top_videos'][:10]]
    engagement_rates = [v['engagement_rate'] for v in insights['top_videos'][:10]]
    labels = [v['title'][:30] for v in insights['top_videos'][:10]]

    create_scatter_plot(
        views,
        engagement_rates,
        labels,
        'Views vs Engagement Rate',
        'Views',
        'Engagement Rate',
        chart_path
    )

    # Add chart to slide
    slide5.shapes.add_picture(chart_path, Inches(0.5), Inches(1.5), width=Inches(9))

    # -------------------------------------------------------------------
    # SLIDE 6: Trending Topics
    # -------------------------------------------------------------------
    print("  Creating Slide 6: Trending Topics")
    slide6 = prs.slides.add_slide(prs.slide_layouts[5])  # Title only

    title6 = slide6.shapes.title
    title6.text = "Trending Keywords"
    title6.text_frame.paragraphs[0].font.color.rgb = TITLE_COLOR

    # Generate chart
    chart_path = os.path.join(chart_dir, 'chart_keywords.png')
    create_bar_chart(
        insights['trending_keywords'],
        'Most Frequent Keywords in Video Titles',
        'Frequency',
        'Keyword',
        chart_path,
        top_n=10
    )

    # Add chart to slide
    slide6.shapes.add_picture(chart_path, Inches(0.5), Inches(1.5), width=Inches(9))

    # -------------------------------------------------------------------
    # SLIDE 7: Publishing Patterns
    # -------------------------------------------------------------------
    print("  Creating Slide 7: Publishing Patterns")
    slide7 = prs.slides.add_slide(prs.slide_layouts[5])  # Title only

    title7 = slide7.shapes.title
    title7.text = "Publishing Patterns - Day of Week"
    title7.text_frame.paragraphs[0].font.color.rgb = TITLE_COLOR

    # Generate chart
    chart_path = os.path.join(chart_dir, 'chart_publishing.png')
    day_data = insights['publishing_patterns'].get('by_day_of_week', {})

    create_line_chart(
        day_data,
        'Videos Published by Day of Week',
        'Day of Week',
        'Number of Videos',
        chart_path
    )

    # Add chart to slide
    slide7.shapes.add_picture(chart_path, Inches(0.5), Inches(1.5), width=Inches(9))

    # -------------------------------------------------------------------
    # SLIDE 8: Recommendations
    # -------------------------------------------------------------------
    print("  Creating Slide 8: Recommendations")
    slide8 = prs.slides.add_slide(prs.slide_layouts[1])  # Title and Content

    title8 = slide8.shapes.title
    title8.text = "Actionable Recommendations"
    title8.text_frame.paragraphs[0].font.color.rgb = TITLE_COLOR

    # Add recommendations
    body8 = slide8.placeholders[1]
    tf8 = body8.text_frame
    tf8.clear()

    for i, rec in enumerate(insights['recommendations'], 1):
        if i == 1:
            tf8.text = f"{i}. {rec}"
        else:
            p = tf8.add_paragraph()
            p.text = f"{i}. {rec}"
            p.level = 0

    # Save presentation
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    prs.save(output_path)
    print(f"\nPresentation saved to {output_path}")

    return output_path


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Create PowerPoint presentation from YouTube insights'
    )
    parser.add_argument(
        '--input',
        default='.tmp/youtube_insights.json',
        help='Input insights JSON file'
    )
    parser.add_argument(
        '--output',
        default='.tmp/youtube_analytics_report.pptx',
        help='Output PowerPoint file path'
    )

    args = parser.parse_args()

    try:
        # Load insights
        print(f"Loading insights from {args.input}")
        with open(args.input, 'r', encoding='utf-8') as f:
            insights = json.load(f)

        # Create presentation
        output_path = create_presentation(insights, args.output)

        print("\n✓ Presentation created successfully")
        print(f"  Output: {output_path}")
        print(f"  Slides: 8")
        print(f"  Charts: 4")

    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)


if __name__ == '__main__':
    main()
