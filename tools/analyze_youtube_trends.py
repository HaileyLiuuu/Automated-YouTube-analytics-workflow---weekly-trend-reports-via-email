#!/usr/bin/env python3
"""
YouTube Trends Analysis Tool

Purpose: Transform raw video data into actionable insights.
Inputs: .tmp/youtube_enriched_data.json
Outputs: .tmp/youtube_insights.json, .tmp/youtube_analysis.csv

Usage:
    python analyze_youtube_trends.py --input .tmp/youtube_enriched_data.json
"""

import os
import json
import argparse
from datetime import datetime
from collections import Counter
import pandas as pd
import numpy as np

def extract_keywords(titles, top_n=20):
    """
    Extract trending keywords from video titles using word frequency.

    Args:
        titles (list): List of video titles
        top_n (int): Number of top keywords to return

    Returns:
        dict: {keyword: count}
    """
    # Common stop words to filter out
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'be', 'been',
        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'should',
        'could', 'can', 'may', 'might', 'this', 'that', 'these', 'those',
        'i', 'you', 'he', 'she', 'it', 'we', 'they', 'what', 'which', 'who',
        'when', 'where', 'why', 'how', 'your', 'my', 'their', 'our', 'its'
    }

    # Extract all words from titles
    all_words = []
    for title in titles:
        # Convert to lowercase and split
        words = title.lower().split()
        # Filter out short words and stop words
        words = [
            w.strip('.,!?()[]{}":;') for w in words
            if len(w) > 3 and w.lower() not in stop_words
        ]
        all_words.extend(words)

    # Count word frequency
    word_counts = Counter(all_words)

    # Return top N keywords
    return dict(word_counts.most_common(top_n))


def analyze_publishing_patterns(df):
    """
    Analyze when videos were published (day of week, hour).

    Args:
        df (DataFrame): Video data with 'publish_date' column

    Returns:
        dict: Publishing pattern insights
    """
    # Convert publish_date to datetime
    df['publish_datetime'] = pd.to_datetime(df['publish_date'])
    df['day_of_week'] = df['publish_datetime'].dt.day_name()
    df['hour_of_day'] = df['publish_datetime'].dt.hour

    # Count by day of week
    day_counts = df['day_of_week'].value_counts().to_dict()

    # Find most common publishing hour
    hour_counts = df['hour_of_day'].value_counts().to_dict()

    return {
        'by_day_of_week': day_counts,
        'by_hour_of_day': hour_counts
    }


def generate_recommendations(df, keywords):
    """
    Generate actionable recommendations based on analysis.

    Args:
        df (DataFrame): Video data
        keywords (dict): Trending keywords

    Returns:
        list: Recommendation strings
    """
    recommendations = []

    # Top performing video insights
    top_video = df.iloc[0]
    recommendations.append(
        f"Top video '{top_video['title'][:50]}...' has {top_video['view_count']:,} views "
        f"with {top_video['engagement_rate']:.2%} engagement"
    )

    # Trending topics
    top_3_keywords = list(keywords.keys())[:3]
    recommendations.append(
        f"Hottest topics: {', '.join(top_3_keywords)} - consider creating content around these"
    )

    # Engagement insights
    high_engagement = df[df['engagement_rate'] > df['engagement_rate'].quantile(0.75)]
    if not high_engagement.empty:
        avg_views_high_eng = high_engagement['view_count'].mean()
        recommendations.append(
            f"Videos with high engagement (top 25%) average {avg_views_high_eng:,.0f} views - "
            "focus on engagement-driving content"
        )

    # Duration insights
    if 'duration_seconds' in df.columns:
        popular_durations = df.nlargest(10, 'view_count')['duration_seconds'].median()
        minutes = popular_durations / 60
        recommendations.append(
            f"Top videos average {minutes:.1f} minutes - aim for this duration range"
        )

    # Channel concentration
    channel_counts = df['channel_title'].value_counts()
    if channel_counts.iloc[0] > 3:
        top_channel = channel_counts.index[0]
        recommendations.append(
            f"Channel '{top_channel}' dominates with {channel_counts.iloc[0]} videos - "
            "study their content strategy"
        )

    return recommendations


def parse_duration_to_seconds(duration_str):
    """Convert duration string to seconds (e.g., '4:13' -> 253)."""
    try:
        parts = duration_str.split(':')
        if len(parts) == 2:  # MM:SS
            return int(parts[0]) * 60 + int(parts[1])
        elif len(parts) == 3:  # HH:MM:SS
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
        else:
            return 0
    except:
        return 0


def analyze_trends(input_path, output_insights_path, output_csv_path):
    """
    Analyze YouTube video data and generate insights.

    Args:
        input_path (str): Path to enriched JSON data
        output_insights_path (str): Path to save insights JSON
        output_csv_path (str): Path to save analysis CSV
    """
    # Load enriched data
    print(f"Loading enriched data from {input_path}")
    with open(input_path, 'r', encoding='utf-8') as f:
        videos = json.load(f)

    if not videos:
        raise ValueError("No videos found in input file")

    # Convert to DataFrame for analysis
    df = pd.DataFrame(videos)

    print(f"Analyzing {len(df)} videos")

    # Add duration in seconds for easier analysis
    df['duration_seconds'] = df['duration'].apply(parse_duration_to_seconds)

    # Sort by views (most popular first)
    df = df.sort_values('view_count', ascending=False).reset_index(drop=True)

    # Calculate summary statistics
    summary = {
        'total_videos': len(df),
        'total_views': int(df['view_count'].sum()),
        'total_likes': int(df['like_count'].sum()),
        'total_comments': int(df['comment_count'].sum()),
        'avg_views': float(df['view_count'].mean()),
        'median_views': float(df['view_count'].median()),
        'avg_engagement_rate': float(df['engagement_rate'].mean()),
        'max_views': int(df['view_count'].max()),
        'min_views': int(df['view_count'].min())
    }

    # Top performers (top 10 videos)
    top_videos = df.head(10)[['title', 'channel_title', 'view_count', 'like_count', 'engagement_rate', 'duration']].to_dict('records')

    # Extract trending keywords
    print("Extracting trending keywords from titles")
    keywords = extract_keywords(df['title'].tolist())

    # Analyze publishing patterns
    print("Analyzing publishing patterns")
    publishing_patterns = analyze_publishing_patterns(df)

    # Channel distribution
    channel_distribution = df['channel_title'].value_counts().head(10).to_dict()

    # Identify outliers (viral videos)
    mean_views = df['view_count'].mean()
    std_views = df['view_count'].std()
    outlier_threshold = mean_views + (2 * std_views)
    viral_videos = df[df['view_count'] > outlier_threshold][['title', 'view_count', 'channel_title']].to_dict('records')

    # Generate recommendations
    print("Generating recommendations")
    recommendations = generate_recommendations(df, keywords)

    # Compile insights
    insights = {
        'analysis_date': datetime.now().isoformat(),
        'summary': summary,
        'top_videos': top_videos,
        'trending_keywords': keywords,
        'publishing_patterns': publishing_patterns,
        'channel_distribution': channel_distribution,
        'viral_videos': viral_videos,
        'recommendations': recommendations
    }

    # Save insights JSON
    os.makedirs(os.path.dirname(output_insights_path), exist_ok=True)
    with open(output_insights_path, 'w', encoding='utf-8') as f:
        json.dump(insights, f, indent=2, ensure_ascii=False)

    print(f"Saved insights to {output_insights_path}")

    # Save CSV for debugging/historical tracking
    os.makedirs(os.path.dirname(output_csv_path), exist_ok=True)
    df.to_csv(output_csv_path, index=False, encoding='utf-8')
    print(f"Saved analysis CSV to {output_csv_path}")

    return insights


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Analyze YouTube trends and generate insights'
    )
    parser.add_argument(
        '--input',
        default='.tmp/youtube_enriched_data.json',
        help='Input JSON file from youtube_get_statistics.py'
    )
    parser.add_argument(
        '--output-insights',
        default='.tmp/youtube_insights.json',
        help='Output insights JSON file'
    )
    parser.add_argument(
        '--output-csv',
        default='.tmp/youtube_analysis.csv',
        help='Output analysis CSV file'
    )

    args = parser.parse_args()

    try:
        # Analyze trends
        insights = analyze_trends(
            args.input,
            args.output_insights,
            args.output_csv
        )

        # Print summary
        print("\n✓ Trend analysis completed successfully")
        print(f"  Total videos: {insights['summary']['total_videos']}")
        print(f"  Total views: {insights['summary']['total_views']:,}")
        print(f"  Average engagement: {insights['summary']['avg_engagement_rate']:.2%}")
        print(f"  Top keyword: {list(insights['trending_keywords'].keys())[0]}")
        print(f"  Viral videos identified: {len(insights['viral_videos'])}")
        print(f"\n  Recommendations:")
        for i, rec in enumerate(insights['recommendations'], 1):
            print(f"    {i}. {rec}")

    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        exit(1)


if __name__ == '__main__':
    main()
