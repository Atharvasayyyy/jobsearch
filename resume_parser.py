"""
Resume Parser Agent
Extracts skills, tech stack, and keywords from resume.txt
"""
import re
from typing import Dict, List
import config


class ResumeParser:
    """Parses resume text and extracts relevant information"""
    
    # Common programming languages
    PROGRAMMING_LANGUAGES = [
        'python', 'javascript', 'typescript', 'java', 'c++', 'c#', 'go', 'golang',
        'rust', 'ruby', 'php', 'swift', 'kotlin', 'scala', 'r', 'sql'
    ]
    
    # Common frameworks and libraries
    FRAMEWORKS = [
        'react', 'angular', 'vue', 'node.js', 'nodejs', 'express', 'django', 
        'flask', 'fastapi', 'spring', 'spring boot', 'hibernate', '.net', 'dotnet',
        'laravel', 'rails', 'next.js', 'nextjs', 'nest.js', 'nestjs'
    ]
    
    # Databases
    DATABASES = [
        'mysql', 'postgresql', 'postgres', 'mongodb', 'redis', 'elasticsearch',
        'cassandra', 'dynamodb', 'oracle', 'sql server', 'sqlite', 'mariadb'
    ]
    
    # Cloud and DevOps
    CLOUD_DEVOPS = [
        'aws', 'azure', 'gcp', 'google cloud', 'docker', 'kubernetes', 'k8s',
        'jenkins', 'gitlab', 'github actions', 'terraform', 'ansible', 'ci/cd'
    ]
    
    # Other technologies
    OTHER_TECH = [
        'rest api', 'restful', 'graphql', 'microservices', 'git', 'linux',
        'rabbitmq', 'kafka', 'websocket', 'oauth', 'jwt', 'agile', 'scrum'
    ]
    
    def __init__(self, resume_file: str = config.RESUME_FILE):
        self.resume_file = resume_file
        self.resume_text = ""
        self.parsed_data = {}
        
    def load_resume(self) -> str:
        """Load resume from text file"""
        try:
            with open(self.resume_file, 'r', encoding='utf-8') as f:
                self.resume_text = f.read()
            print(f"✓ Resume loaded: {len(self.resume_text)} characters")
            return self.resume_text
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Resume file not found: {self.resume_file}\n"
                "Please create a resume.txt file in the project root."
            )
    
    def extract_skills(self) -> List[str]:
        """Extract technical skills from resume"""
        text_lower = self.resume_text.lower()
        skills = set()
        
        # Check all skill categories
        all_skills = (
            self.PROGRAMMING_LANGUAGES + 
            self.FRAMEWORKS + 
            self.DATABASES + 
            self.CLOUD_DEVOPS + 
            self.OTHER_TECH
        )
        
        for skill in all_skills:
            # Use word boundaries for better matching
            pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            if re.search(pattern, text_lower):
                skills.add(skill.title() if len(skill) > 3 else skill.upper())
        
        return sorted(list(skills))
    
    def extract_experience_years(self) -> float:
        """Extract years of experience from resume"""
        # Look for patterns like "X years", "X+ years", "X-Y years"
        patterns = [
            r'(\d+\.?\d*)\+?\s*years?\s+(?:of\s+)?(?:professional\s+)?experience',
            r'experience:?\s*(\d+\.?\d*)\+?\s*years?',
            r'(\d+\.?\d*)\s*yoe',
            r'with\s+(\d+\.?\d*)\s+years',
            r'(\d+)-(\d+)\s*years?',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, self.resume_text.lower())
            if match:
                # If range, take the first number
                years = float(match.group(1))
                print(f"✓ Found experience: {years} years")
                return years
        
        # Default to MIN_EXPERIENCE_YEARS if not found
        print(f"⚠ Experience not found, using default: {config.MIN_EXPERIENCE_YEARS} years")
        return config.MIN_EXPERIENCE_YEARS
    
    def extract_education(self) -> Dict[str, str]:
        """Extract education information"""
        education = {
            'degree': '',
            'graduation_year': ''
        }
        
        # Look for degree
        degree_patterns = [
            r'b\.?tech', r'bachelor', r'b\.?e\.?', r'm\.?tech', r'master',
            r'bca', r'mca', r'b\.?sc', r'm\.?sc'
        ]
        
        for pattern in degree_patterns:
            match = re.search(pattern, self.resume_text.lower())
            if match:
                education['degree'] = match.group(0).upper()
                break
        
        # Look for graduation year
        year_pattern = r'(?:graduation|graduated|class\s+of)\s*:?\s*(\d{4})'
        match = re.search(year_pattern, self.resume_text.lower())
        if match:
            education['graduation_year'] = match.group(1)
        else:
            # Look for any 4-digit year near education keywords
            year_pattern = r'(?:20\d{2})'
            matches = re.findall(year_pattern, self.resume_text)
            if matches:
                education['graduation_year'] = matches[0]
        
        return education
    
    def extract_keywords(self) -> List[str]:
        """Extract important keywords from resume"""
        # Remove common words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
            'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
            'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that'
        }
        
        # Extract words (alphabetic only, 3+ characters)
        words = re.findall(r'\b[a-zA-Z]{3,}\b', self.resume_text.lower())
        
        # Filter and count
        keywords = {}
        for word in words:
            if word not in stop_words:
                keywords[word] = keywords.get(word, 0) + 1
        
        # Return top 20 keywords
        sorted_keywords = sorted(keywords.items(), key=lambda x: x[1], reverse=True)
        return [kw[0] for kw in sorted_keywords[:20]]
    
    def parse(self) -> Dict:
        """Parse resume and return structured data"""
        print("\n" + "="*50)
        print("RESUME PARSER AGENT")
        print("="*50)
        
        # Load resume
        self.load_resume()
        
        # Extract information
        skills = self.extract_skills()
        experience = self.extract_experience_years()
        education = self.extract_education()
        keywords = self.extract_keywords()
        
        self.parsed_data = {
            'skills': skills,
            'experience_years': experience,
            'education': education,
            'keywords': keywords,
            'resume_text': self.resume_text,
            'tech_stack': skills  # Alias for compatibility
        }
        
        # Print summary
        print(f"\n✓ Skills found: {len(skills)}")
        print(f"  {', '.join(skills[:10])}{'...' if len(skills) > 10 else ''}")
        print(f"\n✓ Experience: {experience} years")
        print(f"✓ Education: {education.get('degree', 'N/A')} ({education.get('graduation_year', 'N/A')})")
        print(f"✓ Keywords: {', '.join(keywords[:10])}...")
        print("="*50)
        
        return self.parsed_data


if __name__ == '__main__':
    # Test the parser
    parser = ResumeParser()
    result = parser.parse()
    print("\nParsed Data:")
    print(result)
