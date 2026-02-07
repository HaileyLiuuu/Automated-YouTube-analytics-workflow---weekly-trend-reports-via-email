#!/usr/bin/env python3
"""
YouTube Search Videos Tool

Purpose: Search YouTube by keyword and return video IDs with basic metadata.
API Calls: search.list (100 units) to get video IDs
Outputs: .tmp/youtube_raw_data.json

Usage:
    python youtube_search_videos.py --query "AI automation" --max-results 50
"""

import os
import json
import argparse
from dotenv import load_dotenv
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Load environment variables
load_dotenv()

def search_youtube_videos(query, max_results=50):
    """
    Search YouTube for videos matching the query.

    Args:
        query (str): Search query string
        max_results (int): Maximum number of results to return (10-50)

    Returns:
        list: List of video data dictionaries
    """
    # Validate API key exists
    api_key = os.getenv('YOUTUBE_API_KEY')
    if not api_key:
        raise ValueError(
            "YOUTUBE_API_KEY not found in .env file. "
            "Please add your YouTube Data API v3 key to .env"
        )

    # Validate max_results
    if max_results < 1 or max_results > 50:
        raise ValueError("max_results must be between 1 and 50")

    try:
        # Build YouTube API client
        youtube = build('youtube', 'v3', developerKey=api_key)

        print(f"Searching YouTube for: '{query}'")
        print(f"Max results: {max_results}")

        # Execute search
        search_response = youtube.search().list(
            q=query,
            part='id,snippet',
            type='video',  # Only return videos (not channels or playlists)
            order='relevance',  # Sort by relevance
            maxResults=max_results,
            relevanceLanguage='en'  # Prefer English results
        ).execute()

        # Extract video data
        videos = []
        for item in search_response.get('items', []):
            # Filter out any non-video results
            if item['id']['kind'] != 'youtube#video':
                continue

            video_data = {
                'video_id': item['id']['videoId'],
                'title': item['snippet']['title'],
                'description': item['snippet']['description'],
                'channel_title': item['snippet']['channelTitle'],
                'channel_id': item['snippet']['channelId'],
                'publish_date': item['snippet']['publishedAt'],
                'thumbnail_url': item['snippet']['thumbnails']['high']['url']
            }
            videos.append(video_data)

        print(f"Found {len(videos)} videos")

        if len(videos) == 0:
            print("WARNING: No videos found. Try refining your search query.")

        return videos

    except HttpError as e:
        if e.resp.status == 403:
            error_msg = (
                "YouTube API quota exceeded or API key invalid. "
                "Quota resets daily at midnight Pacific Time. "
                f"Error details: {e.content.decode('utf-8')}"
            )
            raise Exception(error_msg)
        else:
            raise Exception(f"YouTube API error: {e.content.decode('utf-8')}")

    except Exception as e:
        raise Exception(f"Error searching YouTube: {str(e)}")


def save_to_json(data, output_path):
    """Save video data to JSON file."""
    # Create .tmp directory if it doesn't exist
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(data)} videos to {output_path}")


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Search YouTube and collect video metadata'
    )
    parser.add_argument(
        '--query',
        required=True,
        help='Search query (e.g., "AI automation tutorials")'
    )
    parser.add_argument(
        '--max-results',
        type=int,
        default=50,
        help='Maximum number of results (1-50, default: 50)'
    )
    parser.add_argument(
        '--output',
        default='.tmp/youtube_raw_data.json',
        help='Output JSON file path (default: .tmp/youtube_raw_data.json)'
    )

    args = parser.parse_args()

    try:
        # Search for videos
        videos = search_youtube_videos(args.query, args.max_results)

        # Save to JSON
        save_to_json(videos, args.output)

        print("\n✓ YouTube search completed successfully")
        print(f"  Query: {args.query}")
        print(f"  Videos found: {len(videos)}")
        print(f"  Output: {args.output}")

    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        exit(1)


if __name__ == '__main__':
    main()
