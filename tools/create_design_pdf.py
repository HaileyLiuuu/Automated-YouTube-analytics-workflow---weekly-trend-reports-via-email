#!/usr/bin/env python3
"""
Create a design-forward PDF from YouTube insights using canvas-design philosophy.
Implements "Algorithmic Momentum" aesthetic - data as geometric rhythm and spatial architecture.
"""

import json
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
from pathlib import Path

# Design palette - Algorithmic Momentum
COLORS = {
    'bg': HexColor('#FAFAFA'),
    'primary': HexColor('#0A0A0A'),
    'accent1': HexColor('#2962FF'),  # Strong blue for high engagement
    'accent2': HexColor('#00BFA5'),  # Teal for trends
    'accent3': HexColor('#FF6D00'),  # Orange for peaks
    'subtle': HexColor('#9E9E9E'),
    'grid': HexColor('#E0E0E0'),
}

def register_fonts():
    """Use built-in fonts for compatibility"""
    # Using built-in ReportLab fonts for reliability
    # Helvetica and Helvetica-Bold are standard and work everywhere
    print("✓ Using built-in fonts: Helvetica, Helvetica-Bold, Courier")
    return {
        'WorkSans': 'Helvetica',
        'WorkSansBold': 'Helvetica-Bold',
        'InstrumentSans': 'Helvetica',
        'DMMono': 'Courier',
        'GeistMono': 'Courier',
    }

def draw_modular_grid(c, insights):
    """Draw systematic background grid representing the data infrastructure"""
    width, height = letter

    # Subtle grid structure
    c.setStrokeColor(COLORS['grid'])
    c.setLineWidth(0.5)

    # Vertical rhythm - 50 videos = 50 subtle vertical marks
    total_videos = insights['summary']['total_videos']
    spacing = (width - 2*inch) / total_videos

    for i in range(total_videos):
        x = inch + (i * spacing)
        # Vary height based on relative views (get from top videos)
        c.line(x, height - 7*inch, x, height - 7.1*inch)

def draw_monumental_typography(c, insights):
    """Large sculptural numbers as visual anchors"""
    width, height = letter

    # "2026" as dominant presence - the most trending keyword
    c.setFont('Helvetica-Bold', 180)
    c.setFillColor(COLORS['primary'])
    c.setFillAlpha(0.08)

    # Place as watermark/architectural element
    c.drawString(0.5*inch, height - 3*inch, '2026')

    c.setFillAlpha(1.0)

    # Total views as primary metric - bold but contained
    c.setFont('Helvetica-Bold', 72)
    c.setFillColor(COLORS['accent1'])
    total_views = insights['summary']['total_views']
    views_text = f"{total_views:,.0f}"
    c.drawString(width - 4.5*inch, height - 2.2*inch, views_text)

    # Small label
    c.setFont('Helvetica', 9)
    c.setFillColor(COLORS['subtle'])
    c.drawString(width - 4.5*inch, height - 2.4*inch, 'TOTAL VIEWS')

    # Videos analyzed
    c.setFont('Helvetica-Bold', 48)
    c.setFillColor(COLORS['primary'])
    c.drawString(1*inch, height - 2.2*inch, str(insights['summary']['total_videos']))

    c.setFont('Helvetica', 9)
    c.setFillColor(COLORS['subtle'])
    c.drawString(1*inch, height - 2.4*inch, 'VIDEOS ANALYZED')

def draw_engagement_architecture(c, insights):
    """Geometric forms representing engagement patterns"""
    width, height = letter

    # Get top videos and create spatial representation
    top_videos = insights['top_videos'][:10]

    start_y = height - 3.5*inch
    bar_height = 0.15*inch
    spacing = 0.25*inch
    max_width = 5*inch

    # Find max views for scaling
    max_views = max(v['view_count'] for v in top_videos)

    c.setFont('Courier', 7)

    for i, video in enumerate(top_videos):
        y_pos = start_y - (i * spacing)

        # Scale bar width to views
        bar_width = (video['view_count'] / max_views) * max_width

        # Color based on engagement rate
        engagement = video['engagement_rate']
        if engagement > 0.045:
            color = COLORS['accent3']  # High engagement - orange
        elif engagement > 0.035:
            color = COLORS['accent1']  # Medium - blue
        else:
            color = COLORS['accent2']  # Lower - teal

        # Draw bar
        c.setFillColor(color)
        c.setFillAlpha(0.85)
        c.rect(1.5*inch, y_pos, bar_width, bar_height, fill=1, stroke=0)

        c.setFillAlpha(1.0)

        # Minimal label - just view count
        c.setFillColor(COLORS['primary'])
        c.drawRightString(1.4*inch, y_pos + 0.03*inch, f"{i+1}")

        # View count at end
        c.setFillColor(COLORS['subtle'])
        view_text = f"{video['view_count']:,}"
        c.drawString(1.5*inch + bar_width + 0.1*inch, y_pos + 0.03*inch, view_text)

def draw_keyword_clusters(c, insights):
    """Circular forms showing trending keywords - systematic clustering"""
    width, height = letter

    keywords = insights['trending_keywords']
    top_keywords = sorted(keywords.items(), key=lambda x: x[1], reverse=True)[:8]  # Reduced to 8 for space

    # Position higher up, away from insights section
    start_x = 1*inch
    start_y = 3.2*inch

    c.setFont('Helvetica', 7)
    c.setFillColor(COLORS['subtle'])
    c.drawString(start_x, start_y + 0.3*inch, 'TRENDING KEYWORDS')

    c.setFont('Helvetica', 8)

    for i, (keyword, count) in enumerate(top_keywords):
        # Calculate circle radius based on frequency
        radius = 12 + (count * 0.8)

        # Position in grid - 4 columns
        col = i % 4
        row = i // 4
        x = start_x + (col * 1.4*inch)
        y = start_y - (row * 0.6*inch)

        # Draw circle
        c.setFillColor(COLORS['accent2'])
        c.setFillAlpha(0.15)
        c.circle(x, y, radius, fill=1, stroke=0)

        c.setFillAlpha(1.0)

        # Keyword text centered
        c.setFillColor(COLORS['primary'])
        text_width = c.stringWidth(keyword, 'Helvetica', 8)
        c.drawString(x - text_width/2, y - 3, keyword)

        # Count below
        c.setFont('Courier', 6)
        c.setFillColor(COLORS['subtle'])
        count_text = str(count)
        count_width = c.stringWidth(count_text, 'Courier', 6)
        c.drawString(x - count_width/2, y - 12, count_text)

        c.setFont('Helvetica', 8)

def draw_temporal_rhythm(c, insights):
    """Publishing patterns as rhythmic marks"""
    width, height = letter

    # Day of week pattern
    days = insights['publishing_patterns']['by_day_of_week']
    days_ordered = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

    # Position next to keywords, top right area
    start_x = width - 6*inch
    start_y = 3.2*inch

    c.setFont('Helvetica', 7)
    c.setFillColor(COLORS['subtle'])
    c.drawString(start_x, start_y + 0.3*inch, 'PUBLISHING RHYTHM')

    max_count = max(days.values())

    for i, day in enumerate(days_ordered):
        count = days.get(day, 0)
        x = start_x + (i * 0.75*inch)

        # Height based on count
        bar_height = (count / max_count) * 0.5*inch

        # Draw as stacked modules
        c.setFillColor(COLORS['accent1'])
        c.setFillAlpha(0.7)
        c.rect(x, start_y - bar_height, 0.35*inch, bar_height, fill=1, stroke=0)

        c.setFillAlpha(1.0)

        # Day abbreviation
        c.setFont('Courier', 6)
        c.setFillColor(COLORS['primary'])
        day_abbr = day[:3].upper()
        c.drawString(x + 0.03*inch, start_y - bar_height - 0.15*inch, day_abbr)

def draw_header(c):
    """Minimal header with title"""
    width, height = letter

    c.setFont('Helvetica', 11)
    c.setFillColor(COLORS['primary'])
    c.drawString(1*inch, height - 0.8*inch, 'AI AUTOMATION TRENDS')

    c.setFont('Helvetica', 8)
    c.setFillColor(COLORS['subtle'])
    c.drawString(1*inch, height - 1*inch, 'YouTube Analysis — February 2026')

    # Thin separator line
    c.setStrokeColor(COLORS['grid'])
    c.setLineWidth(0.5)
    c.line(1*inch, height - 1.15*inch, width - 1*inch, height - 1.15*inch)

def draw_insights_section(c, insights):
    """Key recommendations as minimal text elements - PROMINENT"""
    width, height = letter

    recommendations = insights['recommendations'][:3]

    # Position in lower section with plenty of space
    start_x = 1*inch
    start_y = 1.8*inch

    # Bold header
    c.setFont('Helvetica-Bold', 12)
    c.setFillColor(COLORS['primary'])
    c.drawString(start_x, start_y + 0.35*inch, 'KEY INSIGHTS')

    # Thin separator line under header
    c.setStrokeColor(COLORS['accent1'])
    c.setLineWidth(2)
    c.line(start_x, start_y + 0.25*inch, start_x + 1.2*inch, start_y + 0.25*inch)

    # Insights with better spacing and larger text
    c.setFont('Helvetica', 9)
    c.setFillColor(COLORS['primary'])

    line_height = 0.28*inch

    for i, rec in enumerate(recommendations):
        y = start_y - (i * line_height)

        # Larger bullet point
        c.setFillColor(COLORS['accent1'])
        c.circle(start_x + 0.05*inch, y + 0.06*inch, 2.5, fill=1, stroke=0)

        # Text - allow longer lines
        c.setFillColor(COLORS['primary'])

        # Word wrap if too long
        if len(rec) > 85:
            # Split into two lines
            words = rec.split()
            line1 = []
            line2 = []
            char_count = 0

            for word in words:
                if char_count + len(word) < 80:
                    line1.append(word)
                    char_count += len(word) + 1
                else:
                    line2.append(word)

            c.drawString(start_x + 0.2*inch, y + 0.06*inch, ' '.join(line1))
            if line2:
                c.drawString(start_x + 0.2*inch, y - 0.08*inch, ' '.join(line2))
        else:
            c.drawString(start_x + 0.2*inch, y + 0.06*inch, rec)

def create_pdf(insights_path, output_path):
    """Main function to create the design PDF"""

    print("🎨 Creating design PDF: Algorithmic Momentum")

    # Load insights
    with open(insights_path, 'r') as f:
        insights = json.load(f)

    # Register fonts (returns mapping)
    font_map = register_fonts()

    # Create canvas
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter

    # Background
    c.setFillColor(COLORS['bg'])
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # Build the composition
    print("  → Drawing modular grid infrastructure")
    draw_modular_grid(c, insights)

    print("  → Placing monumental typography")
    draw_monumental_typography(c, insights)

    print("  → Creating engagement architecture")
    draw_engagement_architecture(c, insights)

    print("  → Drawing keyword clusters")
    draw_keyword_clusters(c, insights)

    print("  → Adding temporal rhythm")
    draw_temporal_rhythm(c, insights)

    print("  → Drawing header")
    draw_header(c)

    print("  → Adding insights section")
    draw_insights_section(c, insights)

    # Finalize
    c.save()

    print(f"✅ PDF created: {output_path}")

    # Get file size
    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"   File size: {size_mb:.2f} MB")

if __name__ == '__main__':
    insights_path = '.tmp/youtube_insights.json'
    output_path = '.tmp/youtube_analytics_design.pdf'

    if not os.path.exists(insights_path):
        print(f"❌ Error: {insights_path} not found")
        print("   Run YouTube analysis first")
        exit(1)

    create_pdf(insights_path, output_path)
    print("\n📄 Design PDF ready for review")
