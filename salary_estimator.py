"""
Salary Estimator Agent
Infers if a job is likely to pay 8+ LPA using heuristics
"""
import re
from typing import Dict, List
import config


class SalaryEstimator:
    """Estimates if a job meets the target salary using heuristics"""
    
    # Job titles that typically pay 8+ LPA for 1-2 YOE
    HIGH_SALARY_TITLES = [
        'sde-1', 'sde 1', 'sde1',
        'software development engineer',
        'software engineer',
        'backend engineer',
        'full stack engineer',
        'fullstack engineer',
        'frontend engineer',
        'devops engineer',
        'data engineer',
    ]
    
    # Company types that typically pay well
    GOOD_COMPANY_TYPES = [
        'product', 'saas', 'fintech', 'b2b', 'enterprise',
        'funded', 'series a', 'series b', 'series c',
        'unicorn', 'tech company', 'startup'
    ]
    
    # Negative indicators (likely low salary)
    LOW_SALARY_INDICATORS = [
        'fresher', 'trainee', 'intern', 'internship',
        'entry level', 'junior developer', 'associate',
        'service based', 'outsourcing', 'consulting'
    ]
    
    # Experience ranges that match our target
    GOOD_EXPERIENCE_RANGES = [
        '0-2', '1-2', '1-3', '2-4', '1+', '2+',
        '0 to 2', '1 to 2', '1 to 3', '2 to 4'
    ]
    
    def __init__(self):
        self.target_salary = config.TARGET_SALARY_LPA
    
    def estimate_salary(self, job: Dict) -> Dict:
        """
        Estimate if job meets salary requirements
        Returns: {'salary_probability': 'HIGH|MEDIUM|LOW', 'score': float, 'reasons': []}
        """
        score = 0.0
        reasons = []
        
        # Combine all text for analysis
        job_text = ' '.join([
            job.get('job_title', ''),
            job.get('description', ''),
            job.get('company_name', ''),
            job.get('location', ''),
            job.get('experience_required', '')
        ]).lower()
        
        # Check 1: Job Title (30 points)
        title_score = self._check_job_title(job.get('job_title', ''))
        score += title_score
        if title_score > 0:
            reasons.append(f"Good job title (+{title_score})")
        
        # Check 2: Company Type (25 points)
        company_score = self._check_company_type(job_text)
        score += company_score
        if company_score > 0:
            reasons.append(f"Good company type (+{company_score})")
        
        # Check 3: Experience Match (20 points)
        exp_score = self._check_experience_match(job.get('experience_required', ''))
        score += exp_score
        if exp_score > 0:
            reasons.append(f"Experience match (+{exp_score})")
        
        # Check 4: Skills Requirement (15 points)
        skills_score = self._check_skills_level(job_text)
        score += skills_score
        if skills_score > 0:
            reasons.append(f"Good skills required (+{skills_score})")
        
        # Check 5: Location (10 points)
        location_score = self._check_location(job.get('location', ''))
        score += location_score
        if location_score > 0:
            reasons.append(f"Good location (+{location_score})")
        
        # Negative checks
        negative_score = self._check_negative_indicators(job_text)
        score += negative_score
        if negative_score < 0:
            reasons.append(f"Negative indicators ({negative_score})")
        
        # Normalize score to 0-100
        score = max(0, min(100, score))
        
        # Determine probability
        if score >= 70:
            probability = 'HIGH'
        elif score >= 50:
            probability = 'MEDIUM'
        else:
            probability = 'LOW'
        
        return {
            'salary_probability': probability,
            'score': round(score, 2),
            'reasons': reasons
        }
    
    def _check_job_title(self, title: str) -> float:
        """Check if job title indicates good salary"""
        title_lower = title.lower()
        
        # Direct matches
        for good_title in self.HIGH_SALARY_TITLES:
            if good_title in title_lower:
                return 30.0
        
        # Partial matches
        if any(word in title_lower for word in ['engineer', 'developer']):
            return 20.0
        
        return 0.0
    
    def _check_company_type(self, text: str) -> float:
        """Check company type indicators"""
        score = 0.0
        
        for company_type in self.GOOD_COMPANY_TYPES:
            if company_type in text:
                score += 8.0
                break  # Only count once
        
        # Additional boost for specific keywords
        if 'product' in text and 'startup' in text:
            score += 5.0
        
        if 'funded' in text or 'series' in text:
            score += 5.0
        
        return min(25.0, score)  # Cap at 25
    
    def _check_experience_match(self, exp_required: str) -> float:
        """Check if experience requirement matches our target"""
        if not exp_required:
            return 10.0  # Neutral if not specified
        
        exp_lower = exp_required.lower()
        
        # Check for good ranges
        for good_range in self.GOOD_EXPERIENCE_RANGES:
            if good_range in exp_lower:
                return 20.0
        
        # Check for year patterns
        if re.search(r'[1-2]\s*(?:\+|to)?\s*(?:years?|yoe)', exp_lower):
            return 20.0
        
        # Check for 0 years or freshers (lower probability)
        if 'fresher' in exp_lower or '0 year' in exp_lower:
            return 5.0
        
        # Check for too high experience
        if re.search(r'[5-9]\+?\s*years?', exp_lower):
            return 0.0
        
        return 10.0  # Default
    
    def _check_skills_level(self, text: str) -> float:
        """Check if required skills indicate senior/good position"""
        score = 0.0
        
        # Modern tech stack indicates good salary
        modern_tech = [
            'microservices', 'kubernetes', 'docker', 'aws', 'gcp', 'azure',
            'react', 'node.js', 'golang', 'typescript', 'graphql',
            'kafka', 'redis', 'elasticsearch', 'mongodb'
        ]
        
        matches = sum(1 for tech in modern_tech if tech in text)
        score = min(15.0, matches * 3.0)  # 3 points per match, max 15
        
        return score
    
    def _check_location(self, location: str) -> float:
        """Check location (tier-1 cities pay better)"""
        location_lower = location.lower()
        
        tier1_cities = ['bangalore', 'bengaluru', 'mumbai', 'delhi', 'ncr', 
                       'gurgaon', 'hyderabad', 'pune', 'chennai']
        
        if 'remote' in location_lower:
            return 10.0
        
        for city in tier1_cities:
            if city in location_lower:
                return 10.0
        
        return 5.0  # Other cities
    
    def _check_negative_indicators(self, text: str) -> float:
        """Check for red flags that indicate low salary"""
        penalty = 0.0
        
        for indicator in self.LOW_SALARY_INDICATORS:
            if indicator in text:
                penalty -= 15.0
                break  # Only count once
        
        return penalty
    
    def filter_high_probability_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """Filter jobs to only HIGH and MEDIUM salary probability"""
        print("\n" + "="*50)
        print("SALARY ESTIMATOR AGENT")
        print("="*50)
        print(f"Target Salary: ₹{self.target_salary}+ LPA")
        
        filtered_jobs = []
        stats = {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
        
        for job in jobs:
            estimate = self.estimate_salary(job)
            job['salary_estimate'] = estimate
            
            probability = estimate['salary_probability']
            stats[probability] += 1
            
            # Keep ALL jobs (removed filter)
            filtered_jobs.append(job)
        
        print(f"\n✓ Jobs analyzed: {len(jobs)}")
        print(f"  HIGH probability: {stats['HIGH']}")
        print(f"  MEDIUM probability: {stats['MEDIUM']}")
        print(f"  LOW probability: {stats['LOW']}")
        print(f"\n✓ Jobs passing filter: {len(filtered_jobs)}")
        print("="*50)
        
        return filtered_jobs


if __name__ == '__main__':
    # Test the estimator
    estimator = SalaryEstimator()
    
    test_jobs = [
        {
            'job_title': 'SDE-1',
            'company_name': 'TechStartup',
            'location': 'Bangalore, India',
            'description': 'Looking for SDE-1 with Node.js, AWS, Microservices. Product startup.',
            'experience_required': '1-2 years'
        },
        {
            'job_title': 'Trainee Developer',
            'company_name': 'IT Services',
            'location': 'Noida, India',
            'description': 'Fresher position for trainee developer.',
            'experience_required': '0 years'
        }
    ]
    
    for job in test_jobs:
        estimate = estimator.estimate_salary(job)
        print(f"\nJob: {job['job_title']}")
        print(f"Estimate: {estimate}")
