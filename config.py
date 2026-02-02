"""
Configuration file for JobHunt AI Agent
"""
import os
from dotenv import load_dotenv

load_dotenv()

# AI API Configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
OPENAI_API_BASE = os.getenv('OPENAI_API_BASE', 'https://api.openai.com/v1')
MODEL_NAME = os.getenv('MODEL_NAME', 'gpt-3.5-turbo')

# OpenRouter Configuration (OpenAI-compatible)
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY', '')
OPENROUTER_API_BASE = os.getenv('OPENROUTER_API_BASE', 'https://openrouter.ai/api/v1')
OPENROUTER_MODEL = os.getenv('OPENROUTER_MODEL', 'moonshotai/kimi-k2:free')
OPENROUTER_SITE_URL = os.getenv('OPENROUTER_SITE_URL', '')
OPENROUTER_SITE_TITLE = os.getenv('OPENROUTER_SITE_TITLE', '')

# Job Search Parameters
TARGET_SALARY_LPA = int(os.getenv('TARGET_SALARY_LPA', '8'))
MIN_EXPERIENCE_YEARS = int(os.getenv('MIN_EXPERIENCE_YEARS', '1'))
MAX_EXPERIENCE_YEARS = int(os.getenv('MAX_EXPERIENCE_YEARS', '2'))
LOCATION = os.getenv('LOCATION', 'India')

# Job Scraping Configuration (with filters applied)
WELLFOUND_BASE_URL = 'https://wellfound.com'
WELLFOUND_JOBS_URL = 'https://wellfound.com/jobs'
# Indeed with filters: freshers, India, software roles, 1-2 years exp
INDEED_FRESHER_URL = 'https://in.indeed.com/jobs?q=software+engineer+1+year+experience&l=India&fromage=7&sc=0kf%3Aexplvl%28ENTRY_LEVEL%29%3B'
# Hirist with experience filter (0-2 years)
HIRIST_REACT_URL = 'https://www.hirist.tech/reactjs-jobs/0to2years-experience?ref=filter'
HIRIST_NODEJS_URL = 'https://www.hirist.tech/nodejs-jobs/0to2years-experience?ref=filter'
# FreshersWorld with software category filter
FRESHERSWORLD_URL = 'https://www.freshersworld.com/jobs/jobsearch/software-developer-jobs'
# TimesJobs with filters: Software, 0-2 years, India, freshness
TIMESJOBS_URL = 'https://www.timesjobs.com/candidate/job-search.html?searchType=personalizedSearch&from=submit&txtKeywords=software+engineer&txtLocation=India&cboWorkExp1=0&cboWorkExp2=2'

# Job Sources (public pages only; some sites require login and will be skipped)
JOB_SOURCES = [
    {'name': 'LinkedIn Jobs', 'url': 'https://www.linkedin.com/jobs/', 'public_only': False},
    {'name': 'Naukri', 'url': 'https://www.naukri.com/software-developer-jobs', 'public_only': False},
    {'name': 'Instahyre', 'url': 'https://www.instahyre.com/jobs/', 'public_only': False},
    {'name': 'PlacementDrive', 'url': 'https://placementdrive.in/category/fresher-jobs', 'public_only': True},
    {'name': 'FreshersWorld', 'url': FRESHERSWORLD_URL, 'public_only': True},
    {'name': 'Hirist-NodeJS', 'url': HIRIST_NODEJS_URL, 'public_only': True},
    {'name': 'Hirist-ReactJS', 'url': HIRIST_REACT_URL, 'public_only': True},
    {'name': 'TimesJobs', 'url': TIMESJOBS_URL, 'public_only': True},
    {'name': 'Indeed', 'url': INDEED_FRESHER_URL, 'public_only': True},
    {'name': 'Wellfound', 'url': WELLFOUND_JOBS_URL, 'public_only': True},
    {'name': 'TopHire', 'url': 'https://tophire.co/jobs', 'public_only': False},
    {'name': 'CutShort', 'url': 'https://cutshort.io/jobs', 'public_only': False},
]

# Target Job Titles
TARGET_JOB_TITLES = [
    'SDE-1',
    'Software Engineer',
    'Backend Engineer',
    'Full Stack Engineer',
    'Fullstack Engineer',
    'Software Development Engineer',
    'Software Developer',
    'Backend Developer',
    'Frontend Developer',
    'Frontend Engineer',
    'React Developer',
    'ReactJS Developer',
]

# Salary Estimation Keywords
HIGH_SALARY_KEYWORDS = [
    'sde-1', 'sde1',
    'software engineer',
    'backend engineer',
    'full stack engineer',
    'fullstack engineer',
    'product startup',
    'saas',
    'tech company',
]

EXPERIENCE_KEYWORDS = [
    '1-3 years',
    '2-4 years',
    '1-2 years',
    '0-2 years',
    '1+ years',
    '2+ years',
]

# Output Configuration
OUTPUT_DIR = 'output'
JOBS_OUTPUT_FILE = os.path.join(OUTPUT_DIR, 'jobs.json')
MATCHED_JOBS_FILE = os.path.join(OUTPUT_DIR, 'matched_jobs.json')
OUTREACH_CSV_FILE = os.path.join(OUTPUT_DIR, 'outreach.csv')

# Resume Configuration
RESUME_FILE = 'resume.txt'

# Matching Configuration
MIN_MATCH_SCORE = 0.4  # Minimum score to consider a job (0.4 = good match threshold)
