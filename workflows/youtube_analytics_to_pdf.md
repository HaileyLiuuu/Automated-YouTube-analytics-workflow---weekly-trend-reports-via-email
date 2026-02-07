# YouTube Analytics to Design PDF Workflow

## Objective

Analyze YouTube videos in a specified niche, generate trend insights, then create a professional, aesthetically pleasing PDF using canvas-design principles. This workflow combines data analysis with high-end visual design to produce museum-quality deliverables.

---

## Required Inputs

1. **Search Query**: YouTube search keywords (e.g., "AI automation tutorials 2026")
2. **Max Results**: Number of videos to analyze (10-50 recommended)
3. **Recipient Email** (optional): Email address to send the PDF to
4. **YouTube API Key**: From Google Cloud Console (in `.env`)
5. **Gmail OAuth Credentials** (if emailing): `credentials.json` from Google Cloud Console

---

## Tools & Skills Used (in sequence)

### Phase 1: Data Collection & Analysis
1. **tools/youtube_search_videos.py** - Search YouTube and collect video metadata
2. **tools/youtube_get_statistics.py** - Enrich with views, likes, comments, duration
3. **tools/analyze_youtube_trends.py** - Analyze data and generate insights

### Phase 2: Visual Design Creation
4. **canvas-design skill** - Transform insights into professional PDF using:
   - Design philosophy creation (aesthetic movement)
   - Visual expression on canvas (PDF output)
   - Professional typography from `./canvas-fonts/`
   - Sophisticated layout and composition

### Phase 3: Delivery (Optional)
5. **tools/send_gmail.py** - Email the PDF

---

## Expected Outputs

### Primary Deliverable
- **Professional Design PDF**: Museum-quality visual document featuring:
  - Sophisticated design philosophy
  - Minimal, purposeful text
  - Data visualized through form, color, and composition
  - Expert-level craftsmanship
  - Aesthetically pleasing layout
  - Key insights and trends presented visually
  - Professional typography integration

### Intermediate Files (in `.tmp/`)
- `youtube_raw_data.json` - Raw search results
- `youtube_enriched_data.json` - Full video metadata with stats
- `youtube_insights.json` - Structured insights for design
- `youtube_analysis.csv` - Tabular data for reference
- `design_philosophy.md` - The aesthetic movement/philosophy
- `youtube_analytics_report.pdf` - Final design PDF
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

4. **Add Email to `.env`** (if sending via Gmail)
   - Add: `DEFAULT_RECIPIENT_EMAIL=your_email@example.com`

5. **Download Gmail OAuth Credentials** (if sending via Gmail)
   - In Google Cloud Console, enable "Gmail API"
   - Create OAuth 2.0 credentials (Desktop app)
   - Download as `credentials.json` in project root

6. **Verify canvas-design skill is installed**
   - Check that `.claude/skills/canvas-design/` exists
   - Verify canvas fonts are available in `.claude/skills/canvas-design/canvas-fonts/`

### Running the Workflow

**Recommended Approach: Agent Orchestration**

Since this workflow combines deterministic tools with AI-driven design, the best approach is to let the agent orchestrate:

```bash
# In Claude Code, request:
"Run YouTube analysis on [your query] and create a design PDF"
```

The agent will:
1. Execute the data collection tools
2. Review the insights
3. Invoke the canvas-design skill with appropriate design direction
4. Optionally email the result

**Manual Step-by-Step (if needed)**

```bash
# Step 1: Search
python tools/youtube_search_videos.py --query "AI automation" --max-results 50

# Step 2: Get statistics
python tools/youtube_get_statistics.py

# Step 3: Analyze
python tools/analyze_youtube_trends.py

# Step 4: Create design PDF
# (Use canvas-design skill through Claude Code - see Design Phase section below)

# Step 5: Send email (optional)
python tools/send_gmail.py --file .tmp/youtube_analytics_report.pdf
```

---

## Design Phase: Using Canvas-Design Skill

### How Canvas-Design Works

The canvas-design skill operates in two phases:

**Phase 1: Design Philosophy Creation**
- Agent creates a visual philosophy/aesthetic movement
- Written as a 4-6 paragraph manifesto
- Emphasizes visual expression, spatial communication, minimal text
- Examples: "Brutalist Joy", "Chromatic Silence", "Geometric Order"
- Saved as `design_philosophy.md`

**Phase 2: Visual Expression**
- Agent interprets the philosophy and creates the PDF
- 90% visual design, 10% essential text
- Uses sophisticated typography from canvas-fonts
- Expert-level craftsmanship and composition
- Museum-quality output

### Design Direction for YouTube Analytics

When invoking canvas-design for YouTube trend analysis, provide direction like:

**Content to Include:**
- Key trending topics/keywords (visual hierarchy)
- Top performing video insights (data visualization through form)
- Engagement patterns (expressed through color, rhythm, scale)
- Actionable recommendations (minimal text, maximum impact)
- Publishing timing insights (temporal patterns shown spatially)

**Aesthetic Guidance:**
- Professional but not corporate
- Data-driven but artistic
- Sophisticated visual communication
- Clean, intentional composition
- Limited color palette that reinforces insights
- Typography as visual element, not just information carrier

**What NOT to Do:**
- Don't create dense text blocks
- Don't make it look like a traditional report
- Don't use cartoonish or amateur graphics
- Don't overcrowd the canvas
- Don't use default chart styles

### Example Design Philosophy Themes

For YouTube analytics, consider aesthetic movements like:

- **"Data Meditation"**: Quiet visual contemplation of metrics through breathing room and selective emphasis
- **"Chromatic Signals"**: Color as the primary system for showing engagement patterns and trends
- **"Architectural Insights"**: Bold geometric forms representing video performance as spatial structures
- **"Rhythmic Analytics"**: Visual rhythm and repetition to show publishing patterns and temporal trends

---

## Edge Cases & Solutions

### 1. YouTube API Quota Exceeded
**Symptoms**: 403 error, "quotaExceeded" message

**Solutions**:
- Wait until midnight Pacific Time for quota reset
- Reduce `--max-results` to use fewer API units
- Use multiple API keys if analyzing frequently

**Prevention**:
- Monitor quota usage in `automation_log.txt`
- 50 videos uses ~600 units (6% of daily quota)

---

### 2. Design PDF Too Abstract
**Symptoms**: PDF looks beautiful but insights are unclear

**Causes**:
- Design philosophy emphasized aesthetics over information
- Text too minimal for context
- Visual metaphors too subtle

**Solutions**:
- Provide clearer content requirements to canvas-design
- Request "information-forward" design philosophy
- Ask for small labels/annotations to anchor key data points
- Request a second pass with more contextual elements

**Prevention**:
- When invoking canvas-design, explicitly state key insights that MUST be communicated
- Request "sophisticated but clear" rather than "pure abstraction"
- Provide hierarchy of information importance

---

### 3. PDF File Too Large (>25MB)
**Symptoms**: Email send fails, "Attachment too large" error

**Causes**:
- High-resolution canvas output
- Complex visual elements

**Solutions**:
- Request lower resolution output from canvas-design
- Compress PDF using tools like `ghostscript`:
  ```bash
  gs -sDEVICE=pdfwrite -dCompatibilityLevel=1.4 -dPDFSETTINGS=/ebook \
     -dNOPAUSE -dQUIET -dBATCH \
     -sOutputFile=compressed.pdf youtube_analytics_report.pdf
  ```
- Upload to Google Drive and share link instead

**Prevention**:
- Specify "web-optimized" in design requirements
- Single-page designs are typically 2-5MB

---

### 4. Canvas-Design Skill Not Available
**Symptoms**: Skill invocation fails

**Causes**:
- Skill not installed
- Incorrect skill name

**Solutions**:
- Install via: `npx claude-code-templates@latest --skill=creative-design/canvas-design --yes`
- Verify installation: `ls .claude/skills/canvas-design/`
- Check skill documentation: `cat .claude/skills/canvas-design/SKILL.md`

---

### 5. Design Doesn't Match YouTube Content
**Symptoms**: PDF is generic, doesn't feel connected to YouTube insights

**Causes**:
- Insufficient context provided to canvas-design
- Design philosophy too abstract
- Agent didn't deduce the conceptual thread

**Solutions**:
- Explicitly mention "YouTube trends" and key topics in design brief
- Share specific insights (e.g., "short-form video dominance, 60% engagement spike")
- Request design elements that subtly reference video/content themes
- Ask for visual metaphors related to video, trends, audience

**Prevention**:
- Include `.tmp/youtube_insights.json` summary in design brief
- Mention the niche/topic being analyzed
- Provide 2-3 key takeaways that should drive visual direction

---

## Self-Improvement Notes

### When to Update This Workflow

1. **Design Quality Issues**: If PDFs don't meet aesthetic standards, refine design brief template
2. **Information Loss**: If insights get lost in design, adjust guidance on text minimums
3. **Turnaround Time**: If design phase takes too long, document optimal prompting strategies
4. **Style Consistency**: If designs vary too much, create reusable design philosophy templates

### Tracking Performance

Monitor these aspects:
- **Data collection time**: Should complete in < 3 minutes for 50 videos
- **Design quality**: Subjective but should feel professional, intentional, expert-level
- **Information clarity**: Test with someone unfamiliar with the data
- **File size**: Should be 2-8MB for single-page PDF
- **Email delivery**: 100% success rate if file size controlled

### Design Philosophy Library (Build Over Time)

As you run this workflow, save successful design philosophies:

```
.tmp/design_library/
├── chromatic_signals.md (works well for engagement metrics)
├── data_meditation.md (good for trend overview)
├── architectural_insights.md (strong for performance comparisons)
└── rhythmic_analytics.md (excellent for temporal patterns)
```

Reuse and adapt these for faster iteration.

---

## Suggested Enhancements (Future)

1. **Multi-Page Deep Dive**: Request 3-5 page PDF exploring different aspects (overview, top videos, trends, recommendations)
2. **Brand Consistency**: Develop signature design philosophy for recurring reports
3. **Interactive Elements**: Explore animated PDF features for digital viewing
4. **Comparison Reports**: Side-by-side designs showing week-over-week changes
5. **Custom Color Palettes**: Match design colors to YouTube channel branding
6. **Typography Customization**: Add custom fonts to canvas-fonts for unique voice

---

## Quick Reference

**Run full workflow (through agent)**:
```
"Analyze YouTube for [query] and create a design PDF"
```

**Manual data collection only**:
```bash
python tools/youtube_search_videos.py --query "AI automation" --max-results 50
python tools/youtube_get_statistics.py
python tools/analyze_youtube_trends.py
```

**Then request design**:
```
"Create a professional design PDF from the YouTube insights using canvas-design"
```

**Check insights**:
```bash
cat .tmp/youtube_insights.json
```

**View PDF**:
```bash
open .tmp/youtube_analytics_report.pdf
```

**Send via email**:
```bash
python tools/send_gmail.py --file .tmp/youtube_analytics_report.pdf
```

---

## Success Metrics

This workflow is successful when:
- ✅ Data collection completes in < 3 minutes
- ✅ PDF is visually stunning and professionally designed
- ✅ Key insights are communicated clearly despite minimal text
- ✅ Design feels intentional, sophisticated, expert-level
- ✅ File size is manageable (< 10MB for single page)
- ✅ Someone unfamiliar with data can grasp main takeaways
- ✅ You'd be proud to share this with stakeholders/clients
- ✅ Design philosophy is reusable for future reports

---

## Philosophy vs. PowerPoint

**When to use this workflow:**
- Client-facing deliverables
- Executive presentations
- Portfolio pieces
- Social media sharing
- When aesthetics matter as much as data

**When to use traditional slides:**
- Internal team reports
- Quick data dumps
- Detailed analysis requiring many charts
- When speed matters more than beauty
- Presenting to data-focused audiences

This workflow transforms insights into art. Use it when you want to make an impression.
