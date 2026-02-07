#!/bin/bash
# VPS Setup Script - YouTube Analytics Automation
# This script automates the entire VPS deployment

set -e  # Exit on any error

echo "=================================================="
echo "YouTube Analytics Automation - VPS Setup"
echo "=================================================="
echo ""

# Step 1: Update system
echo "[1/8] Updating system packages..."
apt update -y
apt install -y python3 python3-pip python3-venv git

# Step 2: Verify Python version
echo "[2/8] Verifying Python installation..."
python3 --version

# Step 3: Clone repository
echo "[3/8] Cloning GitHub repository..."
cd ~
if [ -d "youtube-automation" ]; then
    echo "Directory already exists. Removing..."
    rm -rf youtube-automation
fi
git clone https://github.com/HaileyLiuuu/Automated-YouTube-analytics-workflow---weekly-trend-reports-via-email.git youtube-automation
cd youtube-automation

# Step 4: Install Python dependencies
echo "[4/8] Installing Python dependencies..."
pip3 install -r requirements.txt

# Step 5: Check for credential files
echo "[5/8] Checking for credential files..."
if [ ! -f ".env" ] || [ ! -f "token.json" ] || [ ! -f "credentials.json" ]; then
    echo ""
    echo "⚠️  CREDENTIAL FILES MISSING!"
    echo ""
    echo "You need to upload these files from your Mac:"
    echo "  - .env"
    echo "  - token.json"
    echo "  - credentials.json"
    echo ""
    echo "Run these commands on your LOCAL MAC (in a new terminal):"
    echo ""
    echo "  cd /Users/haileyliu/codex-hailey/nate-claude-code-tutorial"
    echo "  scp .env root@170.106.101.128:~/youtube-automation/"
    echo "  scp token.json root@170.106.101.128:~/youtube-automation/"
    echo "  scp credentials.json root@170.106.101.128:~/youtube-automation/"
    echo ""
    echo "After uploading, run this script again."
    exit 1
fi

# Step 6: Secure permissions
echo "[6/8] Setting secure file permissions..."
chmod 600 .env token.json credentials.json
ls -l .env token.json credentials.json

# Step 7: Test the automation
echo "[7/8] Running test automation (5 videos)..."
python3 tools/run_youtube_automation.py --query "test" --max-results 5

# Step 8: Set up cron job
echo "[8/8] Setting up weekly cron job (Monday 9:30 AM)..."

# Remove any existing YouTube automation cron jobs
crontab -l 2>/dev/null | grep -v "youtube_automation" | crontab - 2>/dev/null || true

# Add new cron job
(crontab -l 2>/dev/null; echo "30 9 * * 1 cd /root/youtube-automation && /usr/bin/python3 tools/run_youtube_automation.py --query 'AI automation 2026' --max-results 50 >> /root/youtube-automation/.tmp/cron.log 2>&1") | crontab -

echo ""
echo "=================================================="
echo "✅ SETUP COMPLETE!"
echo "=================================================="
echo ""
echo "Your weekly automation is now configured:"
echo "  • Runs every Monday at 9:30 AM"
echo "  • Searches for: AI automation 2026"
echo "  • Analyzes: 50 videos"
echo "  • Sends to: zhuojunliu0708@gmail.com"
echo ""
echo "Check your email - you should have received a test report!"
echo ""
echo "To verify cron job:"
echo "  crontab -l"
echo ""
echo "To check logs:"
echo "  tail -50 ~/youtube-automation/.tmp/automation_log.txt"
echo "  tail -50 ~/youtube-automation/.tmp/cron.log"
echo ""
echo "Next Monday after 9:30 AM, check your email for the report!"
echo "=================================================="
