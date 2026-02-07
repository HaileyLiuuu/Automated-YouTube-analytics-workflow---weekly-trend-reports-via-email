#!/usr/bin/env python3
"""
YouTube Analytics Automation - Master Orchestration Script

Purpose: Run all YouTube analytics tools in sequence.
Executes: search → statistics → analysis → presentation → email

Usage:
    python run_youtube_automation.py --query "AI automation" --max-results 50
"""

import os
import sys
import argparse
import subprocess
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def log_message(message, level="INFO"):
    """Log message with timestamp."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_line = f"[{timestamp}] [{level}] {message}"
    print(log_line)

    # Also write to log file
    log_file = '.tmp/automation_log.txt'
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    with open(log_file, 'a') as f:
        f.write(log_line + '\n')


def run_tool(script_name, args_list):
    """
    Run a Python tool and check for errors.

    Args:
        script_name (str): Name of the Python script to run
        args_list (list): List of command-line arguments

    Returns:
        bool: True if successful, False otherwise
    """
    script_path = os.path.join('tools', script_name)

    log_message(f"Running {script_name}...")

    try:
        # Build command
        cmd = [sys.executable, script_path] + args_list

        # Run command
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )

        # Print output
        if result.stdout:
            print(result.stdout)

        log_message(f"✓ {script_name} completed successfully", "SUCCESS")
        return True

    except subprocess.CalledProcessError as e:
        log_message(f"✗ {script_name} failed", "ERROR")
        if e.stdout:
            print(e.stdout)
        if e.stderr:
            print(e.stderr)
        return False

    except Exception as e:
        log_message(f"✗ {script_name} error: {str(e)}", "ERROR")
        return False


def validate_environment(skip_email=False):
    """Validate required environment variables and files."""
    log_message("Validating environment...")

    errors = []

    # Check for YouTube API key
    if not os.getenv('YOUTUBE_API_KEY'):
        errors.append("YOUTUBE_API_KEY not found in .env file")

    # Only check email-related requirements if not skipping email
    if not skip_email:
        # Check for default recipient email
        if not os.getenv('DEFAULT_RECIPIENT_EMAIL'):
            errors.append("DEFAULT_RECIPIENT_EMAIL not found in .env file")

        # Check for credentials.json
        if not os.path.exists('credentials.json'):
            errors.append(
                "credentials.json not found. Download from Google Cloud Console "
                "(https://console.cloud.google.com/)"
            )

    if errors:
        log_message("Environment validation failed:", "ERROR")
        for error in errors:
            log_message(f"  - {error}", "ERROR")
        return False

    log_message("✓ Environment validation passed", "SUCCESS")
    return True


def archive_results():
    """Archive results to history directory for trend tracking."""
    log_message("Archiving results...")

    # Create history directory
    history_dir = '.tmp/history'
    os.makedirs(history_dir, exist_ok=True)

    # Archive CSV with date
    date_str = datetime.now().strftime("%Y-%m-%d")
    source = '.tmp/youtube_analysis.csv'
    destination = os.path.join(history_dir, f'youtube_analysis_{date_str}.csv')

    if os.path.exists(source):
        import shutil
        shutil.copy(source, destination)
        log_message(f"✓ Archived to {destination}", "SUCCESS")
    else:
        log_message("Warning: No analysis CSV to archive", "WARNING")


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Run YouTube analytics automation end-to-end'
    )
    parser.add_argument(
        '--query',
        default='AI automation 2026',
        help='YouTube search query (default: "AI automation 2026")'
    )
    parser.add_argument(
        '--max-results',
        type=int,
        default=50,
        help='Maximum number of videos to analyze (default: 50)'
    )
    parser.add_argument(
        '--recipient',
        help='Email recipient (uses DEFAULT_RECIPIENT_EMAIL from .env if not specified)'
    )
    parser.add_argument(
        '--skip-email',
        action='store_true',
        help='Skip sending email (useful for testing)'
    )

    args = parser.parse_args()

    # Start automation
    log_message("="*60)
    log_message("Starting YouTube Analytics Automation")
    log_message(f"Query: {args.query}")
    log_message(f"Max results: {args.max_results}")
    log_message("="*60)

    start_time = datetime.now()

    # Validate environment
    if not validate_environment(skip_email=args.skip_email):
        log_message("Automation failed: Environment validation error", "ERROR")
        sys.exit(1)

    # Step 1: Search YouTube videos
    if not run_tool('youtube_search_videos.py', [
        '--query', args.query,
        '--max-results', str(args.max_results)
    ]):
        log_message("Automation failed at step 1: YouTube search", "ERROR")
        sys.exit(1)

    # Step 2: Get video statistics
    if not run_tool('youtube_get_statistics.py', []):
        log_message("Automation failed at step 2: Get statistics", "ERROR")
        sys.exit(1)

    # Step 3: Analyze trends
    if not run_tool('analyze_youtube_trends.py', []):
        log_message("Automation failed at step 3: Analyze trends", "ERROR")
        sys.exit(1)

    # Step 4: Create presentation
    if not run_tool('create_presentation.py', []):
        log_message("Automation failed at step 4: Create presentation", "ERROR")
        sys.exit(1)

    # Step 5: Send email (unless skipped)
    if not args.skip_email:
        email_args = []
        if args.recipient:
            email_args.extend(['--to', args.recipient])

        if not run_tool('send_gmail.py', email_args):
            log_message("Automation failed at step 5: Send email", "ERROR")
            sys.exit(1)
    else:
        log_message("Skipping email delivery (--skip-email flag set)")

    # Archive results
    archive_results()

    # Calculate duration
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    minutes = int(duration // 60)
    seconds = int(duration % 60)

    # Success summary
    log_message("="*60)
    log_message("✓ Automation completed successfully!", "SUCCESS")
    log_message(f"Duration: {minutes}m {seconds}s")
    log_message(f"Output: .tmp/youtube_analytics_report.pptx")
    if not args.skip_email:
        recipient = args.recipient or os.getenv('DEFAULT_RECIPIENT_EMAIL')
        log_message(f"Email sent to: {recipient}")
    log_message("="*60)


if __name__ == '__main__':
    main()
