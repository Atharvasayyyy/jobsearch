"""
Main orchestrator for JobHunt AI Agent
Runs all agents in sequence
"""
import sys
from datetime import datetime
import config
import utils
from resume_parser import ResumeParser
from job_scraper import JobScraper
from salary_estimator import SalaryEstimator
from job_matcher import JobMatcher
from message_generator import MessageGenerator


def main():
    """Main execution flow"""
    start_time = datetime.now()
    utils.print_header()
    
    try:
        # Step 1: Parse Resume
        print("\n[1/5] Parsing Resume...")
        parser = ResumeParser(config.RESUME_FILE)
        resume_data = parser.parse()
        
        # Step 2: Scrape Jobs
        print("\n[2/5] Scraping Jobs...")
        scraper = JobScraper()
        jobs = scraper.scrape_all(limit=200)  # Increased limit to get more jobs
        
        if not jobs:
            print("\n⚠ No jobs found. Please check your job sources.")
            print("💡 Tip: Create a 'jobs_data.json' file with manually collected jobs")
            return
        
        # Save raw jobs
        utils.save_json(jobs, 'jobs.json')
        
        # Step 3: Estimate Salaries
        print("\n[3/5] Estimating Salaries...")
        estimator = SalaryEstimator()
        filtered_jobs = estimator.filter_high_probability_jobs(jobs)
        
        if not filtered_jobs:
            print("\n⚠ No jobs passed salary filter.")
            print("💡 Try adjusting MIN_MATCH_SCORE in config.py")
            return
        
        # Step 4: Match Jobs to Resume
        print("\n[4/5] Matching Jobs to Resume...")
        matcher = JobMatcher(resume_data)
        matched_jobs = matcher.match_all_jobs(filtered_jobs)
        
        if not matched_jobs:
            print("\n⚠ No jobs matched your resume.")
            print("💡 Try lowering MIN_MATCH_SCORE in config.py")
            return
        
        # Save matched jobs
        utils.save_json(matched_jobs, 'matched_jobs.json')
        
        # Step 5: Generate Outreach Messages
        print("\n[5/5] Generating Outreach Messages...")
        generator = MessageGenerator(resume_data)
        final_jobs = generator.generate_all_messages(matched_jobs)
        
        # Save outputs
        utils.save_csv(final_jobs, 'outreach.csv')
        
        # Print summary
        utils.print_summary(final_jobs, "TOP MATCHED JOBS")
        utils.print_statistics(final_jobs)
        
        # Print footer
        utils.print_footer(start_time)
        
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Quick Fix:")
        print("   1. Create a 'resume.txt' file in the project directory")
        print("   2. Add your resume content (plain text)")
        print("   3. Run the script again")
        sys.exit(1)
        
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
