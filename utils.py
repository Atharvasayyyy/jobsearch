"""
Utility functions for JobHunt AI Agent
"""
import os
import json
import csv
import re
from typing import List, Dict
from datetime import datetime
import config


def ensure_output_directory():
    """Create output directory if it doesn't exist"""
    if not os.path.exists(config.OUTPUT_DIR):
        os.makedirs(config.OUTPUT_DIR)
        print(f"✓ Created output directory: {config.OUTPUT_DIR}")


def save_json(data: List[Dict], filename: str) -> None:
    """Save data to JSON file"""
    ensure_output_directory()
    filepath = os.path.join(config.OUTPUT_DIR, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Saved {len(data)} items to {filepath}")


def save_csv(data: List[Dict], filename: str) -> None:
    """Save data to CSV file"""
    if not data:
        print("⚠ No data to save to CSV")
        return
    
    ensure_output_directory()
    filepath = os.path.join(config.OUTPUT_DIR, filename)
    
    # Define CSV columns
    columns = [
        'company_name',
        'job_title',
        'job_link',
        'location',
        'experience_required',
        'match_score',
        'salary_probability',
        'matched_skills',
        'outreach_message',
        'status',
        'follow_up_date'
    ]
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction='ignore')
        writer.writeheader()
        
        for item in data:
            job_link = item.get('job_link', '').strip()
            formatted_message = _format_outreach_message(item.get('outreach_message', ''), job_link)

            # Prepare row
            row = {
                'company_name': item.get('company_name', ''),
                'job_title': item.get('job_title', ''),
                'job_link': f"{job_link} " if job_link else '',
                'location': f"{item.get('location', '').strip()} " if item.get('location') else '',
                'experience_required': item.get('experience_required', ''),
                'match_score': f"{item.get('match_score', 0):.2f}",
                'salary_probability': item.get('salary_estimate', {}).get('salary_probability', 'N/A'),
                'matched_skills': ', '.join(item.get('matched_skills', [])),
                'outreach_message': formatted_message,
                'status': '',  # Manual field
                'follow_up_date': ''  # Manual field
            }
            writer.writerow(row)
    
    print(f"✓ Saved {len(data)} items to {filepath}")


def _format_outreach_message(message: str, job_link: str) -> str:
    """Ensure consistent spacing around experience and job links."""
    if not message:
        return ''

    formatted = message.replace('\n', ' ').strip()

    # Add extra spacing before experience sentences
    formatted = re.sub(r"\.\s+(With\b)", ".    \\1", formatted)
    formatted = re.sub(r"\.\s+(I'm\b|I’m\b)", ".    \\1", formatted)

    # Normalize and append job link with spacing
    if job_link:
        if 'Job link:' in formatted:
            formatted = re.sub(r"Job link:\s*https?://\S+", f"Job link:   {job_link}    ", formatted)
        else:
            formatted = f"{formatted}  Job link:   {job_link}    "

    return formatted


def load_json(filename: str) -> List[Dict]:
    """Load data from JSON file"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"✓ Loaded {len(data)} items from {filename}")
        return data
    except FileNotFoundError:
        print(f"⚠ File not found: {filename}")
        return []
    except json.JSONDecodeError:
        print(f"⚠ Invalid JSON in file: {filename}")
        return []


def print_summary(jobs: List[Dict], title: str = "Job Summary") -> None:
    """Print summary of jobs"""
    print("\n" + "="*70)
    print(f"{title}")
    print("="*70)
    
    if not jobs:
        print("No jobs found.")
        print("="*70)
        return
    
    print(f"\nTotal Jobs: {len(jobs)}\n")
    
    # Show all jobs (no limit)
    display_count = len(jobs)
    print(f"All {display_count} Matches:\n")
    
    for i, job in enumerate(jobs, 1):
        match_score = job.get('match_score', 0)
        salary_prob = job.get('salary_estimate', {}).get('salary_probability', 'N/A')
        matched_skills = job.get('matched_skills', [])
        
        print(f"{i}. {job.get('job_title', 'N/A')} at {job.get('company_name', 'N/A')}")
        print(f"   Location: {job.get('location', 'N/A')}")
        print(f"   Match Score: {match_score:.2f} | Salary: {salary_prob}")
        print(f"   Skills: {', '.join(matched_skills[:4])}")
        print(f"   Link: {job.get('job_link', 'N/A')}")
        print()
    
    print("="*70)


def print_statistics(jobs: List[Dict]) -> None:
    """Print statistics about jobs"""
    if not jobs:
        return
    
    print("\n" + "="*50)
    print("STATISTICS")
    print("="*50)
    
    # Salary distribution
    salary_dist = {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0, 'N/A': 0}
    for job in jobs:
        prob = job.get('salary_estimate', {}).get('salary_probability', 'N/A')
        salary_dist[prob] = salary_dist.get(prob, 0) + 1
    
    print("\nSalary Probability Distribution:")
    for level, count in salary_dist.items():
        if count > 0:
            percentage = (count / len(jobs)) * 100
            print(f"  {level}: {count} ({percentage:.1f}%)")
    
    # Match score distribution
    high_match = sum(1 for j in jobs if j.get('match_score', 0) >= 0.7)
    medium_match = sum(1 for j in jobs if 0.5 <= j.get('match_score', 0) < 0.7)
    low_match = sum(1 for j in jobs if j.get('match_score', 0) < 0.5)
    
    print("\nMatch Score Distribution:")
    print(f"  High (≥0.7): {high_match}")
    print(f"  Medium (0.5-0.7): {medium_match}")
    print(f"  Low (<0.5): {low_match}")
    
    # Average match score
    avg_score = sum(j.get('match_score', 0) for j in jobs) / len(jobs)
    print(f"\nAverage Match Score: {avg_score:.2f}")
    
    print("="*50)


def format_timestamp() -> str:
    """Get formatted timestamp"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def print_header():
    """Print application header"""
    print("\n" + "="*70)
    print(" "*20 + "JobHunt AI Agent")
    print(" "*15 + "AI-Powered Job Search Automation")
    print("="*70)
    print(f"Started at: {format_timestamp()}")
    print("="*70)


def print_footer(start_time: datetime):
    """Print application footer with runtime"""
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    print("\n" + "="*70)
    print(f"Completed at: {format_timestamp()}")
    print(f"Total runtime: {duration:.2f} seconds")
    print("="*70)
    print("\n✓ Job hunt automation complete!")
    print(f"\nNext Steps:")
    print(f"  1. Review jobs in: {config.OUTREACH_CSV_FILE}")
    print(f"  2. Prioritize high-match jobs")
    print(f"  3. Customize messages if needed")
    print(f"  4. Start outreach manually (no automation)")
    print("="*70 + "\n")
