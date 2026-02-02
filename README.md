# JobHunt AI Agent

AI-Powered Job Hunt Automation System for Software Engineers in India (8+ LPA)

## Overview

JobHunt AI Agent automates 70% of your job search by:
- ✅ Scraping public job listings from Wellfound and other sources
- ✅ Matching jobs to your resume based on skills and experience
- ✅ Estimating salary probability (8+ LPA filter)
- ✅ Generating personalized referral messages using AI
- ✅ Outputting CSV for manual outreach and tracking

**Important**: All messaging and follow-ups remain **human-controlled** to avoid platform violations.

## Features

### 1. Resume Parser Agent
- Extracts skills, tech stack, and keywords from `resume.txt`
- Identifies years of experience
- Captures education details

### 2. Job Scraper Agent
- Scrapes Wellfound (AngelList Talent) for India-based jobs
- Filters for relevant job titles (SDE-1, Backend Engineer, Full Stack, etc.)
- Supports manual job data import via `jobs_data.json`

### 3. Salary Estimator Agent
- Uses heuristics to estimate 8+ LPA probability
- Analyzes job title, company type, experience range, tech stack
- Filters out low-probability jobs

### 4. Job Matcher Agent
- Calculates match score (0-1) based on skills overlap
- Considers experience compatibility
- Prioritizes high-relevance jobs

### 5. Message Generator Agent
- Generates personalized LinkedIn referral messages
- Uses OpenAI API (or compatible) for natural language
- Falls back to smart templates if API unavailable
- Professional tone, no "fresher" language

## Installation

### Prerequisites
- Python 3.10 or higher
- pip package manager
- OpenAI API key (optional, for AI message generation)

### Setup Steps

1. **Clone or download this repository**

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment variables**
```bash
# Copy the example file
copy .env.example .env

# Edit .env and add your API key
# OPENAI_API_KEY=your_api_key_here
```

4. **Add your resume**
   - Edit `resume.txt` with your resume content (plain text)
   - Include: skills, experience, education, projects

## Usage

### Quick Start

Run the complete pipeline:
```bash
python main.py
```

### What Happens

1. **Parses your resume** → Extracts skills and experience
2. **Scrapes jobs** → Finds India-based engineering jobs
3. **Estimates salaries** → Filters for 8+ LPA jobs
4. **Matches jobs** → Scores based on your profile
5. **Generates messages** → Creates personalized outreach

### Output Files

All outputs are saved in the `output/` directory:

- **`jobs.json`** - All scraped jobs
- **`matched_jobs.json`** - Jobs matching your profile
- **`outreach.csv`** - Ready-to-use spreadsheet with:
  - Company name
  - Job title and link
  - Match score
  - Salary probability
  - Matched skills
  - Pre-written message
  - Status tracking columns (manual)

### Using the Output

1. Open `output/outreach.csv` in Excel or Google Sheets
2. Sort by match_score (highest first)
3. Review top matches
4. Customize messages if needed
5. **Manually** reach out on LinkedIn
6. Track status in the CSV

## Configuration

Edit `config.py` to customize:

```python
# Target parameters
TARGET_SALARY_LPA = 8
MIN_EXPERIENCE_YEARS = 1
MAX_EXPERIENCE_YEARS = 2

# Matching threshold
MIN_MATCH_SCORE = 0.4  # 0-1 scale

# AI Model
MODEL_NAME = 'gpt-3.5-turbo'
```

## Advanced Usage

### Running Individual Agents

Test each agent separately:

```bash
# Test resume parser
python resume_parser.py

# Test job scraper
python job_scraper.py

# Test salary estimator
python salary_estimator.py

# Test job matcher
python job_matcher.py

# Test message generator
python message_generator.py
```

### Manual Job Data Import

If web scraping doesn't work, manually create `jobs_data.json`:

```json
[
  {
    "company_name": "TechStartup",
    "job_title": "Backend Engineer",
    "job_link": "https://...",
    "location": "Bangalore, India",
    "description": "Looking for backend engineer...",
    "experience_required": "1-2 years",
    "skills": ["Python", "AWS", "PostgreSQL"]
  }
]
```

The system will automatically load this file.

## Project Structure

```
job-search/
├── main.py                  # Main orchestrator
├── config.py               # Configuration
├── utils.py                # Helper functions
├── resume_parser.py        # Resume parsing agent
├── job_scraper.py          # Job scraping agent
├── salary_estimator.py     # Salary estimation agent
├── job_matcher.py          # Job matching agent
├── message_generator.py    # Message generation agent
├── resume.txt              # Your resume (plain text)
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (create from .env.example)
└── output/                 # Generated outputs
    ├── jobs.json
    ├── matched_jobs.json
    └── outreach.csv
```

## Troubleshooting

### "Resume file not found"
- Create `resume.txt` in the project root directory
- Add your resume as plain text

### "No jobs found"
- Create `jobs_data.json` with manually collected jobs
- Or check your internet connection for web scraping

### "AI message generation failed"
- Check your `.env` file has valid `OPENAI_API_KEY`
- System will fall back to template messages automatically

### "No jobs matched"
- Lower `MIN_MATCH_SCORE` in `config.py` (try 0.3)
- Ensure your `resume.txt` has enough skills listed

## Important Notes

### ⚠️ Compliance & Ethics

- **No automated messaging**: All outreach is manual to respect LinkedIn policies
- **Public data only**: Scrapes only publicly accessible job listings
- **No authentication bypass**: Doesn't log in to platforms
- **Human in the loop**: You review and send all messages

### 🎯 Best Practices

1. **Update resume.txt regularly** with new skills
2. **Review messages before sending** - personalization matters
3. **Track your outreach** using the CSV status column
4. **Follow up manually** after 3-5 days
5. **Run daily** to catch new postings

### 💡 Tips for Success

- **Customize top matches**: Edit generated messages for best results
- **Target high match scores**: Focus on jobs with score ≥ 0.7
- **Research companies**: Use salary probability as a guide, not gospel
- **Build referrals**: Connect with employees before applying
- **Track everything**: Use the CSV to monitor your pipeline

## Target User Profile

- **Role**: Software Engineer (SDE-1, Backend, Full Stack)
- **Experience**: 1-2 years
- **Location**: India
- **Target Salary**: ₹8 LPA+
- **Graduation**: 2026 or recent

## Success Metrics

- ≥20 relevant jobs identified per day
- ≥30% reply rate on outreach
- ≥3 interview calls per week

## Future Enhancements

Planned features (not yet implemented):
- Hiring manager identification
- Company reputation scoring
- Interview probability prediction
- Daily cron automation
- Notion / Google Sheets sync
- Email campaign integration

## License

MIT License - Use freely for personal job search

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review your configuration in `config.py`
3. Test individual agents to isolate issues

## Disclaimer

This tool is for **personal use only**. Always respect:
- Platform terms of service
- Rate limiting
- Privacy policies
- Professional networking etiquette

**Good luck with your job hunt! 🚀**
