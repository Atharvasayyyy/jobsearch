"""
Job Matcher Agent
Matches jobs to resume based on skills, experience, and relevance
"""
from typing import Dict, List
import re
import config


class JobMatcher:
    """Matches jobs to candidate resume"""
    
    def __init__(self, resume_data: Dict):
        self.resume_data = resume_data
        self.resume_skills = set(skill.lower() for skill in resume_data.get('skills', []))
        self.resume_keywords = set(resume_data.get('keywords', []))
        self.experience_years = resume_data.get('experience_years', config.MIN_EXPERIENCE_YEARS)
    
    def calculate_match_score(self, job: Dict) -> Dict:
        """
        Calculate how well a job matches the resume
        Returns: {'match_score': float, 'matched_skills': [], 'match_breakdown': {}}
        """
        scores = {
            'skills_match': 0.0,
            'title_match': 0.0,
            'experience_match': 0.0,
            'description_match': 0.0
        }
        
        matched_skills = []
        
        # Extract job skills
        job_skills = set(skill.lower() for skill in job.get('skills', []))
        job_text = ' '.join([
            job.get('job_title', ''),
            job.get('description', '')
        ]).lower()
        
        # 1. Skills Match (40% weight)
        if job_skills:
            # Direct skill matches
            direct_matches = self.resume_skills.intersection(job_skills)
            matched_skills = list(direct_matches)
            
            if len(job_skills) > 0:
                scores['skills_match'] = (len(direct_matches) / len(job_skills)) * 40
        else:
            # If no explicit skills, check description
            skill_count = 0
            for skill in self.resume_skills:
                if skill in job_text:
                    matched_skills.append(skill)
                    skill_count += 1
            
            if len(self.resume_skills) > 0:
                scores['skills_match'] = min(40, (skill_count / len(self.resume_skills)) * 40)
        
        # 2. Job Title Relevance (25% weight)
        scores['title_match'] = self._calculate_title_match(job.get('job_title', ''))
        
        # 3. Experience Match (20% weight)
        scores['experience_match'] = self._calculate_experience_match(
            job.get('experience_required', '')
        )
        
        # 4. Description Keyword Match (15% weight)
        scores['description_match'] = self._calculate_description_match(job_text)
        
        # Total score (0-100)
        total_score = sum(scores.values())
        total_score = round(total_score / 100, 2)  # Normalize to 0-1
        
        return {
            'match_score': total_score,
            'matched_skills': matched_skills,
            'match_breakdown': {k: round(v, 2) for k, v in scores.items()},
            'total_matched_skills': len(matched_skills)
        }
    
    def _calculate_title_match(self, job_title: str) -> float:
        """Calculate how well job title matches resume"""
        title_lower = job_title.lower()
        score = 0.0
        
        # Check for target job titles
        target_keywords = [
            'software engineer', 'backend', 'full stack', 'fullstack',
            'sde', 'developer', 'engineer'
        ]
        
        for keyword in target_keywords:
            if keyword in title_lower:
                score += 10.0
                if score >= 25:  # Cap at 25
                    break
        
        # Check if any resume skills appear in title
        for skill in self.resume_skills:
            if skill in title_lower:
                score += 5.0
                if score >= 25:
                    break
        
        return min(25.0, score)
    
    def _calculate_experience_match(self, exp_required: str) -> float:
        """Check if candidate's experience matches requirement"""
        if not exp_required:
            return 15.0  # Neutral if not specified
        
        exp_lower = exp_required.lower()
        
        # Extract years from requirement
        patterns = [
            r'(\d+)\s*-\s*(\d+)\s*years?',
            r'(\d+)\+\s*years?',
            r'(\d+)\s*years?',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, exp_lower)
            if match:
                if '-' in exp_required:
                    # Range
                    min_exp = int(match.group(1))
                    max_exp = int(match.group(2))
                    
                    if min_exp <= self.experience_years <= max_exp:
                        return 20.0  # Perfect match
                    elif min_exp <= self.experience_years <= max_exp + 1:
                        return 15.0  # Close match
                    else:
                        return 5.0
                else:
                    # Single number or +
                    required_exp = int(match.group(1))
                    
                    if abs(self.experience_years - required_exp) <= 1:
                        return 20.0
                    elif abs(self.experience_years - required_exp) <= 2:
                        return 12.0
                    else:
                        return 5.0
        
        return 10.0  # Default if can't parse
    
    def _calculate_description_match(self, job_text: str) -> float:
        """Match keywords from resume to job description"""
        if not self.resume_keywords:
            return 10.0
        
        matches = 0
        for keyword in self.resume_keywords:
            if keyword in job_text:
                matches += 1
        
        # Score based on percentage of keywords matched
        percentage = min(1.0, matches / len(self.resume_keywords))
        return percentage * 15.0
    
    def match_all_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """Match all jobs and add match scores"""
        print("\n" + "="*50)
        print("JOB MATCHER AGENT")
        print("="*50)
        print(f"Resume Skills: {len(self.resume_skills)}")
        print(f"Experience: {self.experience_years} years")
        
        matched_jobs = []
        
        for job in jobs:
            match_result = self.calculate_match_score(job)
            
            # Add match data to job
            job['match_score'] = match_result['match_score']
            job['matched_skills'] = match_result['matched_skills']
            job['match_breakdown'] = match_result['match_breakdown']
            
            # Only include jobs above minimum threshold
            if match_result['match_score'] >= config.MIN_MATCH_SCORE:
                matched_jobs.append(job)
        
        # Sort by match score (descending)
        matched_jobs.sort(key=lambda x: x['match_score'], reverse=True)
        
        print(f"\n✓ Jobs analyzed: {len(jobs)}")
        print(f"✓ Jobs matched (score ≥ {config.MIN_MATCH_SCORE}): {len(matched_jobs)}")
        
        if matched_jobs:
            print(f"\nTop match:")
            top = matched_jobs[0]
            print(f"  {top['job_title']} at {top['company_name']}")
            print(f"  Score: {top['match_score']:.2f}")
            print(f"  Matched skills: {', '.join(top['matched_skills'][:5])}")
        
        print("="*50)
        
        return matched_jobs


if __name__ == '__main__':
    # Test the matcher
    sample_resume = {
        'skills': ['Python', 'Node.js', 'AWS', 'PostgreSQL', 'React'],
        'keywords': ['api', 'backend', 'development', 'microservices'],
        'experience_years': 1.5
    }
    
    sample_jobs = [
        {
            'job_title': 'Backend Engineer',
            'company_name': 'TechCorp',
            'description': 'Looking for backend engineer with Python and AWS experience.',
            'skills': ['Python', 'AWS', 'PostgreSQL'],
            'experience_required': '1-2 years'
        },
        {
            'job_title': 'Frontend Developer',
            'company_name': 'WebCo',
            'description': 'React developer needed.',
            'skills': ['React', 'JavaScript'],
            'experience_required': '2-3 years'
        }
    ]
    
    matcher = JobMatcher(sample_resume)
    matched = matcher.match_all_jobs(sample_jobs)
    
    for job in matched:
        print(f"\n{job['job_title']}: Score = {job['match_score']:.2f}")
        print(f"Matched skills: {job['matched_skills']}")
