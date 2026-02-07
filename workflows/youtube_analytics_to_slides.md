# YouTube Analytics to Slides Workflow

## Objective

Analyze YouTube videos in a specified niche, generate trend insights, create a professional slide deck, and deliver via Gmail. This workflow automates the entire process of tracking what's trending in your content space.

---

## Required Inputs

1. **Search Query**: YouTube search keywords (e.g., "AI automation tutorials 2026")
2. **Max Results**: Number of videos to analyze (10-50 recommended)
3. **Recipient Email**: Email address to send the report to
4. **YouTube API Key**: From Google Cloud Console (in `.env`)
5. **Gmail OAuth Credentials**: `credentials.json` from Google Cloud Console

---

## Tools Used (in sequence)

1. **tools/youtube_search_videos.py** - Search YouTube and collect video metadata
2. **tools/youtube_get_statistics.py** - Enrich with views, likes, comments, duration
3. **tools/analyze_youtube_trends.py** - Analyze data and generate insights
4. **tools/create_presentation.py** - Build 8-slide PPTX with charts
5. **tools/send_gmail.py** - Email the presentation

**Master Script**: `tools/run_youtube_automation.py` runs all tools in sequence

---

## Expected Outputs

### Primary Deliverable
- **PPTX file in email inbox**: Professional 8-slide presentation with:
  - Title slide
  - Executive summary
  - Top 10 videos table
  - View distribution chart
  - Engagement analysis scatter plot
  - Trending keywords chart
  - Publishing patterns line chart
  - Actionable recommendations

### Intermediate Files (in `.tmp/`)
- `youtube_raw_data.json` - Raw search results
- `youtube_enriched_data.json` - Full video metadata with stats
- `youtube_insights.json` - Structured insights for presentation
- `youtube_analysis.csv` - Tabular data for debugging
- `youtube_analytics_report.pptx` - Final presentation
- `chart_*.png` - Individual chart images (4 files)
- `automation_log.txt` - Execution log

### Historical Tracking
- `.tmp/history/youtube_analysis_YYYY-MM-DD.csv` - Archived results for trend tracking

---

## Step-by-Step Execution

### Initial Setup (First Time Only)

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create `.env` file**
   ```bash
   cp .env.example .env
   ```

3. **Add YouTube API Key to `.env`**
   - Go to https://console.cloud.google.com/
   - Create project or select existing
   - Enable "YouTube Data API v3"
   - Create API key
   - Add to `.env`: `YOUTUBE_API_KEY=your_key_here`

4. **Add Email to `.env`**
   - Add: `DEFAULT_RECIPIENT_EMAIL=your_email@example.com`

5. **Download Gmail OAuth Credentials**
   - In Google Cloud Console, enable "Gmail API"
   - Create OAuth 2.0 credentials (Desktop app)
   - Download as `credentials.json` in project root

### Running the Automation

**Option 1: Run Full Automation (Recommended)**
```bash
python tools/run_youtube_automation.py \
  --query "AI automation 2026" \
  --max-results 50
```

**Option 2: Run Individual Tools**
```bash
# Step 1: Search
python tools/youtube_search_videos.py --query "AI automation" --max-results 50

# Step 2: Get statistics
python tools/youtube_get_statistics.py

# Step 3: Analyze
python tools/analyze_youtube_trends.py

# Step 4: Create presentation
python tools/create_presentation.py

# Step 5: Send email
python tools/send_gmail.py
```

**Option 3: Skip Email (Testing)**
```bash
python tools/run_youtube_automation.py \
  --query "AI automation" \
  --max-results 10 \
  --skip-email
```

### First Gmail Authentication

On first run, Gmail API will:
1. Open your browser
2. Ask you to log in to Google
3. Request permission to send emails
4. Save `token.json` for future runs

This only happens once. Subsequent runs use the saved token.

---

## Edge Cases & Solutions

### 1. YouTube API Quota Exceeded
**Symptoms**: 403 error, "quotaExceeded" message

**Causes**:
- Daily quota limit reached (10,000 units/day)
- Using too many search queries

**Solutions**:
- Wait until midnight Pacific Time for quota reset
- Reduce `--max-results` to use fewer API units
- Use multiple API keys if analyzing frequently

**Prevention**:
- Monitor quota usage in `automation_log.txt`
- 50 videos uses ~600 units (6% of daily quota)

---

### 2. Search Returns 0 Results
**Symptoms**: "No videos found" warning

**Causes**:
- Query too specific
- No recent videos match query
- Typo in search query

**Solutions**:
- Broaden search query (e.g., "AI" instead of "AI automation with Claude 4")
- Remove year from query
- Try different keyword combinations

**Prevention**:
- Use common, broad keywords
- Test query manually on YouTube first

---

### 3. Gmail OAuth Token Expired
**Symptoms**: 401 error, "invalid_grant" message

**Causes**:
- Token expired after 7 days of inactivity
- User revoked access
- Token corrupted

**Solutions**:
- Delete `token.json` and re-authenticate
- Check Google Account security settings
- Re-run script - it will auto-refresh

**Prevention**:
- Run automation at least weekly
- Don't manually edit `token.json`

---

### 4. PPTX File Too Large (>25MB)
**Symptoms**: Email send fails, "Attachment too large" error

**Causes**:
- Too many high-resolution charts
- Very large dataset (100+ videos)

**Solutions**:
- Reduce chart DPI from 300 to 150 in `create_presentation.py`
- Analyze fewer videos (use `--max-results 25`)
- Alternative: Upload to Google Drive and share link

**Prevention**:
- Stick to 50 videos or fewer
- Current implementation creates ~3-5MB files

---

### 5. Network Timeout
**Symptoms**: "Connection timeout" error

**Causes**:
- Slow internet connection
- YouTube API temporarily unavailable
- Firewall blocking requests

**Solutions**:
- Retry the automation
- Check internet connection
- Wait a few minutes and try again

**Prevention**:
- Run on stable network connection
- Automation includes automatic retries

---

### 6. Missing Chart Images in PPTX
**Symptoms**: PPTX opens but slides have placeholders instead of charts

**Causes**:
- Chart generation failed (matplotlib error)
- Missing data in insights JSON
- Permissions issue writing to `.tmp/`

**Solutions**:
- Check `automation_log.txt` for errors
- Verify `.tmp/youtube_insights.json` has data
- Ensure `.tmp/` directory exists and is writable

**Prevention**:
- Always run full automation (don't skip steps)
- Don't manually delete `.tmp/` files during execution

---

## Self-Improvement Notes

### When to Update This Workflow

1. **API Quota Issues**: If repeatedly hitting quota limits, document optimal `--max-results` value
2. **Poor Insights**: If recommendations aren't useful, refine analysis logic in `analyze_youtube_trends.py`
3. **Chart Clarity**: If charts are hard to read, adjust matplotlib styling in `create_presentation.py`
4. **Email Delivery**: If Gmail consistently fails, consider switching to SMTP or Google Drive links

### Tracking Performance

Monitor these metrics in `automation_log.txt`:
- **Execution time**: Should complete in < 5 minutes for 50 videos
- **API quota usage**: Should stay under 1000 units per run
- **Email delivery rate**: Should be 100% (failures indicate OAuth issues)

### Suggested Enhancements (Future)

1. **Comment Analysis**: Add sentiment analysis of video comments to gauge audience reaction
2. **Historical Trends**: Compare this week vs last 4 weeks to show trajectory
3. **Competitor Tracking**: Monitor specific channels automatically
4. **Scheduled Execution**: Set up cron job for weekly automated reports
5. **Slack Integration**: Send summary to Slack channel instead of/in addition to email
6. **Video Thumbnails**: Include thumbnail images in presentation for visual context

---

## Weekly Automation Setup (Optional)

To run this automation every Monday at 9 AM:

### macOS (launchd)

1. **Create plist file**: `~/Library/LaunchAgents/com.youtube.analytics.plist`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.youtube.analytics</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/bin/python3</string>
    <string>/Users/haileyliu/codex-hailey/nate-claude-code-tutorial/tools/run_youtube_automation.py</string>
    <string>--query</string>
    <string>AI automation tutorials 2026</string>
    <string>--max-results</string>
    <string>50</string>
  </array>
  <key>StartCalendarInterval</key>
  <dict>
    <key>Weekday</key>
    <integer>1</integer>
    <key>Hour</key>
    <integer>9</integer>
    <key>Minute</key>
    <integer>0</integer>
  </dict>
  <key>StandardOutPath</key>
  <string>/Users/haileyliu/codex-hailey/nate-claude-code-tutorial/.tmp/cron_log.txt</string>
  <key>StandardErrorPath</key>
  <string>/Users/haileyliu/codex-hailey/nate-claude-code-tutorial/.tmp/cron_error.txt</string>
</dict>
</plist>
```

2. **Load the job**:
```bash
launchctl load ~/Library/LaunchAgents/com.youtube.analytics.plist
```

3. **Verify it's loaded**:
```bash
launchctl list | grep youtube
```

4. **Manually trigger (for testing)**:
```bash
launchctl start com.youtube.analytics
```

5. **Unload (to disable)**:
```bash
launchctl unload ~/Library/LaunchAgents/com.youtube.analytics.plist
```

---

## Troubleshooting Checklist

If automation fails, check these in order:

- [ ] `.env` file exists and has `YOUTUBE_API_KEY` and `DEFAULT_RECIPIENT_EMAIL`
- [ ] `credentials.json` exists in project root
- [ ] `token.json` exists (or browser opened for first-time auth)
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] Internet connection is active
- [ ] YouTube API quota not exceeded (check https://console.cloud.google.com/)
- [ ] `.tmp/` directory exists and is writable
- [ ] No firewall blocking Google API requests
- [ ] Python 3.7+ is being used

---

## Quick Reference

**Run automation**:
```bash
python tools/run_youtube_automation.py --query "AI automation" --max-results 50
```

**Test without email**:
```bash
python tools/run_youtube_automation.py --query "AI automation" --max-results 10 --skip-email
```

**Check logs**:
```bash
cat .tmp/automation_log.txt
```

**View results**:
```bash
open .tmp/youtube_analytics_report.pptx
```

**Archive history**:
```bash
ls .tmp/history/
```

---

## Success Metrics

This workflow is successful when:
- ✅ Execution completes in < 5 minutes
- ✅ PPTX has 8 slides with readable charts
- ✅ Email arrives in inbox within 2 minutes
- ✅ Insights are actionable and relevant
- ✅ No manual intervention required
- ✅ Runs reliably on weekly schedule
