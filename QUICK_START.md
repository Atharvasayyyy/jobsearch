# 🚀 Quick Start Guide - JobHunt AI Agent

## Installation (5 minutes)

### Step 1: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Configure (Optional - for AI messages)
```bash
# Copy the example file
copy .env.example .env

# Edit .env and add your OpenAI API key
# If you don't have one, the system will use templates instead
```

### Step 3: Add Your Resume
Edit `resume.txt` and replace with your resume content. Make sure to include:
- Your skills (Python, JavaScript, AWS, etc.)
- Years of experience ("1.5 years of professional experience")
- Education
- Projects

## Running the System

### Single Command
```bash
python main.py
```

That's it! The system will:
1. Parse your resume
2. Find jobs (using demo data or jobs_data.json)
3. Estimate salaries (8+ LPA filter)
4. Match jobs to your skills
5. Generate outreach messages
6. Save everything to `output/outreach.csv`

## Using the Output

### Open the CSV
```bash
# Open in Excel
start output\outreach.csv

# Or open in any spreadsheet app
```

### What You'll See
- **company_name** - Company hiring
- **job_title** - Position
- **job_link** - Application link
- **match_score** - How well it fits (0-1)
- **salary_probability** - HIGH/MEDIUM/LOW (8+ LPA)
- **matched_skills** - Skills you have that match
- **outreach_message** - Pre-written message
- **status** - For you to fill (Applied, Interview, etc.)
- **follow_up_date** - For you to track

### Workflow
1. **Sort by match_score** (highest first)
2. **Review top 10 jobs**
3. **Customize messages** if needed
4. **Reach out on LinkedIn** (manually)
5. **Track status** in the CSV
6. **Follow up** after 3-5 days

## Advanced: Real Job Data

### Option 1: Manual Export
1. Go to Wellfound.com
2. Search for jobs matching your criteria
3. Copy job details
4. Create `jobs_data.json`:

```json
[
  {
    "company_name": "YourCompany",
    "job_title": "Backend Engineer",
    "job_link": "https://...",
    "location": "Bangalore, India",
    "description": "Job description here...",
    "experience_required": "1-2 years",
    "skills": ["Python", "AWS", "Django"]
  }
]
```

5. Run `python main.py` again

### Option 2: Use the Sample Data
The system comes with 20 sample jobs that demonstrate the functionality. You can start using it immediately!

## Tips for Success

### Resume Tips
✅ Include specific years: "1.5 years of professional experience"  
✅ List all your tech skills  
✅ Mention projects and companies  
✅ Include graduation year  

### Job Search Tips
✅ Run daily to catch new postings  
✅ Focus on match_score ≥ 0.7  
✅ Prioritize HIGH salary probability  
✅ Customize messages for best results  
✅ Track everything in the CSV  

### Message Tips
✅ Personalize for top matches  
✅ Mention 2-3 specific skills  
✅ Keep it under 100 words  
✅ Show genuine interest  
✅ Be professional but friendly  

## Troubleshooting

### "No module named 'dotenv'"
```bash
pip install -r requirements.txt
```

### "Resume file not found"
Create `resume.txt` in the project folder with your resume.

### "No jobs found"
Create `jobs_data.json` with manually collected jobs (see Advanced section).

### "AI message generation failed"
No problem! The system automatically uses professional templates instead.

## Configuration Options

Edit `config.py` to customize:

```python
# Target parameters
TARGET_SALARY_LPA = 8          # Minimum salary
MIN_EXPERIENCE_YEARS = 1       # Your min experience
MAX_EXPERIENCE_YEARS = 2       # Your max experience

# Matching
MIN_MATCH_SCORE = 0.4          # Lower = more jobs
```

## What's Next?

After running the system:

1. **Today**: Review output/outreach.csv
2. **Day 1-2**: Reach out to top 5 matches
3. **Day 3-5**: Follow up on initial outreach
4. **Week 2**: Run again for new jobs
5. **Ongoing**: Track all activity in CSV

## Support

### Common Questions

**Q: Does this auto-apply to jobs?**  
A: No, all outreach is manual to respect LinkedIn policies.

**Q: Does it auto-message people?**  
A: No, you copy/paste messages manually.

**Q: Is my data safe?**  
A: Yes, everything runs locally on your computer.

**Q: Do I need an OpenAI API key?**  
A: No, templates work great without it.

**Q: How accurate is salary estimation?**  
A: It's a heuristic-based guess. Use as a guide, not gospel.

**Q: Can I customize messages?**  
A: Yes! Edit them in the CSV before sending.

## Success Metrics

Track these over time:
- Jobs applied: _____
- Responses received: _____
- Interviews scheduled: _____
- Offers received: _____

Aim for:
- 30% reply rate on outreach
- 3+ interviews per week
- 1+ offer per month

## Remember

✅ Quality > Quantity  
✅ Personalize top matches  
✅ Follow up consistently  
✅ Track everything  
✅ Be patient and persistent  

**Good luck with your job hunt! 🎯**

---

*Run `python main.py` to get started!*
