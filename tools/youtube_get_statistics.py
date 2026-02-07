#!/usr/bin/env python3
"""
YouTube Get Statistics Tool

Purpose: Enrich video data with detailed statistics (views, likes, comments, duration).
API Calls: videos.list with statistics and contentDetails parts (1 unit per video, batched)
Inputs: .tmp/youtube_raw_data.json (from youtube_search_videos.py)
Outputs: .tmp/youtube_enriched_data.json

Usage:
    python youtube_get_statistics.py --input .tmp/youtube_raw_data.json
"""

import os
import json
import argparse
import re
from dotenv import load_dotenv
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Load environment variables
load_dotenv()


def parse_duration(duration):
    """
    Convert ISO 8601 duration format to readable format.

    Examples:
        PT4M13S -> 4:13
        PT1H2M3S -> 1:02:03
        PT15S -> 0:15

    Args:
        duration (str): ISO 8601 duration string

    Returns:
        str: Human-readable duration
    """
    # Parse using regex
    match = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', duration)
    if not match:
        return "0:00"

    hours = int(match.group(1) or 0)
    minutes = int(match.group(2) or 0)
    seconds = int(match.group(3) or 0)

    if hours > 0:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    else:
        return f"{minutes}:{seconds:02d}"


def get_video_statistics(video_ids, api_key):
    """
    Get detailed statistics for videos using YouTube API.

    Args:
        video_ids (list): List of video IDs
        api_key (str): YouTube API key

    Returns:
        dict: Dictionary mapping video_id to statistics
    """
    youtube = build('youtube', 'v3', developerKey=api_key)
    stats_map = {}

    # Batch video IDs (API allows up to 50 IDs per request)
    batch_size = 50
    total_batches = (len(video_ids) + batch_size - 1) // batch_size

    print(f"Fetching statistics for {len(video_ids)} videos in {total_batches} batch(es)")

    for i in range(0, len(video_ids), batch_size):
        batch = video_ids[i:i + batch_size]
        batch_num = (i // batch_size) + 1

        print(f"  Processing batch {batch_num}/{total_batches} ({len(batch)} videos)")

        try:
            # Request statistics and content details
            response = youtube.videos().list(
                part='statistics,contentDetails',
                id=','.join(batch)
            ).execute()

            # Extract statistics for each video
            for item in response.get('items', []):
                video_id = item['id']
                stats = item.get('statistics', {})
                details = item.get('contentDetails', {})

                # Calculate engagement rate (likes + comments) / views
                views = int(stats.get('viewCount', 0))
                likes = int(stats.get('likeCount', 0))
                comments = int(stats.get('commentCount', 0))

                engagement_rate = 0
                if views > 0:
                    engagement_rate = (likes + comments) / views

                stats_map[video_id] = {
                    'view_count': views,
                    'like_count': likes,
                    'comment_count': comments,
                    'engagement_rate': round(engagement_rate, 4),
                    'duration': parse_duration(details.get('duration', 'PT0S')),
                    'duration_raw': details.get('duration', 'PT0S')
                }

        except HttpError as e:
            print(f"  Warning: API error for batch {batch_num}: {e}")
            # Continue with next batch even if one fails
            continue

    print(f"Successfully retrieved statistics for {len(stats_map)} videos")
    return stats_map


def enrich_video_data(raw_data_path, output_path):
    """
    Load raw video data, enrich with statistics, and save.

    Args:
        raw_data_path (str): Path to youtube_raw_data.json
        output_path (str): Path to save enriched data
    """
    # Validate API key
    api_key = os.getenv('YOUTUBE_API_KEY')
    if not api_key:
        raise ValueError(
            "YOUTUBE_API_KEY not found in .env file. "
            "Please add your YouTube Data API v3 key to .env"
        )

    # Load raw video data
    print(f"Loading raw data from {raw_data_path}")
    with open(raw_data_path, 'r', encoding='utf-8') as f:
        videos = json.load(f)

    if not videos:
        raise ValueError("No videos found in input file")

    print(f"Loaded {len(videos)} videos")

    # Extract video IDs
    video_ids = [v['video_id'] for v in videos]

    # Get statistics
    stats_map = get_video_statistics(video_ids, api_key)

    # Enrich video data
    enriched_videos = []
    for video in videos:
        video_id = video['video_id']

        # Merge statistics with video data
        if video_id in stats_map:
            enriched_video = {**video, **stats_map[video_id]}
            enriched_videos.append(enriched_video)
        else:
            # Keep video even if stats failed, but add zero stats
            enriched_video = {
                **video,
                'view_count': 0,
                'like_count': 0,
                'comment_count': 0,
                'engagement_rate': 0,
                'duration': '0:00',
                'duration_raw': 'PT0S'
            }
            enriched_videos.append(enriched_video)
            print(f"  Warning: Missing statistics for video {video_id}")

    # Save enriched data
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(enriched_videos, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(enriched_videos)} enriched videos to {output_path}")

    return enriched_videos


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Enrich YouTube video data with detailed statistics'
    )
    parser.add_argument(
        '--input',
        default='.tmp/youtube_raw_data.json',
        help='Input JSON file from youtube_search_videos.py'
    )
    parser.add_argument(
        '--output',
        default='.tmp/youtube_enriched_data.json',
        help='Output JSON file path'
    )

    args = parser.parse_args()

    try:
        # Enrich video data
        enriched_videos = enrich_video_data(args.input, args.output)

        # Print summary statistics
        total_views = sum(v['view_count'] for v in enriched_videos)
        avg_views = total_views / len(enriched_videos) if enriched_videos else 0
        avg_engagement = sum(v['engagement_rate'] for v in enriched_videos) / len(enriched_videos) if enriched_videos else 0

        print("\n✓ Video enrichment completed successfully")
        print(f"  Total videos: {len(enriched_videos)}")
        print(f"  Total views: {total_views:,}")
        print(f"  Average views: {avg_views:,.0f}")
        print(f"  Average engagement rate: {avg_engagement:.2%}")
        print(f"  Output: {args.output}")

    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        exit(1)


if __name__ == '__main__':
    main()
