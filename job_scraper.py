"""
Job Scraper Agent
Scrapes public job listings from Wellfound (AngelList Talent) and other sources
"""
import requests
from bs4 import BeautifulSoup
import time
import json
import os
import re
from typing import List, Dict
import config


class JobScraper:
    """Scrapes job listings from public sources"""
    
    def __init__(self):
        self.jobs = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.sources = config.JOB_SOURCES

    def scrape_placementdrive(self, limit: int = 50, pages: int = 1) -> List[Dict]:
        """
        Scrape PlacementDrive fresher jobs (no login required)
        Source: https://placementdrive.in/category/fresher-jobs
        """
        print("\n" + "="*50)
        print("JOB SCRAPER AGENT - PlacementDrive")
        print("="*50)

        base_url = 'https://placementdrive.in/category/fresher-jobs'
        jobs = []
        seen_links = set()

        for page in range(1, pages + 1):
            if len(jobs) >= limit:
                break

            page_url = base_url if page == 1 else f"{base_url}/page/{page}"
            try:
                response = requests.get(page_url, headers=self.headers, timeout=20)
                response.raise_for_status()
            except requests.RequestException as exc:
                print(f"⚠ Failed to fetch {page_url}: {exc}")
                continue

            soup = BeautifulSoup(response.text, 'html.parser')

            # Collect job links (WordPress posts use /job/ in URL)
            for anchor in soup.select('a[href*="/job/"]'):
                link = anchor.get('href', '').strip()
                title = anchor.get_text(strip=True)

                if not link or not title or link in seen_links:
                    continue

                seen_links.add(link)

                if not self._is_url_working(link):
                    continue

                # Deep scrape: Visit the actual job page to get full details
                job_details = self._scrape_placementdrive_job_page(link, title)
                
                if job_details:
                    jobs.append(job_details)
                    print(f"  ✓ Scraped: {job_details['company_name']} - {len(job_details['skills'])} skills found")
                    
                if len(jobs) >= limit:
                    break

            time.sleep(1)

        print(f"\n✓ PlacementDrive jobs scraped: {len(jobs)}")
        self.jobs.extend(jobs)
        return jobs
    
    def scrape_wellfound(self, limit: int = 50) -> List[Dict]:
        """
        Scrape Wellfound for jobs
        Note: Wellfound requires authentication for most job listings.
        This is a fallback implementation that demonstrates the structure.
        """
        print("\n" + "="*50)
        print("JOB SCRAPER AGENT - Wellfound")
        print("="*50)
        
        # Since Wellfound requires auth, we'll create a structure for demo
        # In production, you'd use their API or authenticated scraping
        print("\n⚠ NOTE: Wellfound requires authentication for job listings.")
        print("Using demo data structure. For production:")
        print("  1. Use Wellfound API (if available)")
        print("  2. Or manually export jobs and place in jobs_data.json")
        print("  3. Or use authenticated scraping (not recommended)")
        
        # Try to load from a manual export file if it exists
        try:
            with open('jobs_data.json', 'r', encoding='utf-8') as f:
                manual_jobs = json.load(f)
                print(f"\n✓ Loaded {len(manual_jobs)} jobs from jobs_data.json")
                self.jobs.extend(manual_jobs)
                return manual_jobs
        except FileNotFoundError:
            print("\n⚠ jobs_data.json not found. Skipping Wellfound sample data.")
            return []

    def scrape_indeed(self, url: str, limit: int = 50, pages: int = 1) -> List[Dict]:
        """
        Scrape Indeed search results for relevant fresher software roles.
        """
        print("\n" + "="*50)
        print("JOB SCRAPER AGENT - Indeed")
        print("="*50)

        jobs = []
        seen_links = set()

        for page in range(pages):
            if len(jobs) >= limit:
                break

            page_url = url if page == 0 else f"{url}&start={page * 10}"
            try:
                response = requests.get(page_url, headers=self.headers, timeout=20)
                response.raise_for_status()
            except requests.RequestException as exc:
                print(f"⚠ Failed to fetch {page_url}: {exc}")
                continue

            soup = BeautifulSoup(response.text, 'html.parser')

            for anchor in soup.select('a.jcs-JobTitle, a[href*="/rc/clk"], a[href*="/viewjob"]'):
                title = anchor.get_text(strip=True)
                link = anchor.get('href', '').strip()

                if not title or not link:
                    continue

                if link.startswith('/'):
                    link = f"https://in.indeed.com{link}"

                if link in seen_links or not self._is_relevant_title(title):
                    continue

                if not self._is_url_working(link):
                    continue

                seen_links.add(link)

                container = anchor.find_parent('div', attrs={'data-testid': 'jobsearch-SerpJobCard'})
                if container is None:
                    container = anchor.find_parent('div', class_='job_seen_beacon')

                company = None
                location = None
                if container:
                    company_el = container.select_one('.companyName')
                    location_el = container.select_one('.companyLocation')
                    company = company_el.get_text(strip=True) if company_el else None
                    location = location_el.get_text(strip=True) if location_el else None

                company_name = company or self._extract_company_from_title(title)
                location = location or 'India'
                role_title = self._infer_role_title(title)
                skills = self._guess_skills_from_title(title)

                job = {
                    'company_name': company_name,
                    'job_title': role_title,
                    'job_link': link,
                    'location': location,
                    'description': f"Source: Indeed. {title}",
                    'experience_required': '0-2 years',
                    'skills': skills
                }

                jobs.append(job)
                if len(jobs) >= limit:
                    break

            time.sleep(1)

        print(f"\n✓ Indeed jobs scraped: {len(jobs)}")
        self.jobs.extend(jobs)
        return jobs

    def scrape_hirist(self, url: str, limit: int = 50) -> List[Dict]:
        """
        Scrape Hirist ReactJS jobs (best-effort, public listing page).
        """
        print("\n" + "="*50)
        print("JOB SCRAPER AGENT - Hirist")
        print("="*50)

        jobs = []
        seen_links = set()

        try:
            response = requests.get(url, headers=self.headers, timeout=20, allow_redirects=True)
            response.raise_for_status()
        except requests.RequestException as exc:
            print(f"⚠ Failed to fetch {url}: {exc}")
            return jobs

        if 'doubleclick.net' in response.url:
            print("⚠ Hirist redirected to tracking URL; skipping.")
            return jobs

        soup = BeautifulSoup(response.text, 'html.parser')

        for anchor in soup.select('a[href*="/j/"] , a[href*="/job/"] , a[href*="/jobs/"]'):
            title = anchor.get_text(strip=True)
            link = anchor.get('href', '').strip()

            if not title or not link:
                continue

            if link.startswith('/'):
                link = f"https://www.hirist.tech{link}"

            if link in seen_links or not self._is_relevant_title(title):
                continue

            if not self._is_url_working(link):
                continue

            seen_links.add(link)

            container = anchor.find_parent('div')
            company = None
            location = None
            if container:
                company_el = container.select_one('.company, .company-name, .comp-name')
                location_el = container.select_one('.location, .loc')
                company = company_el.get_text(strip=True) if company_el else None
                location = location_el.get_text(strip=True) if location_el else None

            company_name = company or self._extract_company_from_title(title)
            location = location or 'India'
            role_title = self._infer_role_title(title)
            skills = self._guess_skills_from_title(title)

            job = {
                'company_name': company_name,
                'job_title': role_title,
                'job_link': link,
                'location': location,
                'description': f"Source: Hirist. {title}",
                'experience_required': '0-2 years',
                'skills': skills
            }

            jobs.append(job)
            if len(jobs) >= limit:
                break

        print(f"\n✓ Hirist jobs scraped: {len(jobs)}")
        self.jobs.extend(jobs)
        return jobs

    def scrape_freshersworld(self, url: str, limit: int = 50, pages: int = 1) -> List[Dict]:
        """
        Scrape FreshersWorld jobs (public listing page).
        """
        print("\n" + "="*50)
        print("JOB SCRAPER AGENT - FreshersWorld")
        print("="*50)

        jobs = []
        seen_links = set()

        for page in range(1, pages + 1):
            if len(jobs) >= limit:
                break

            page_url = url if page == 1 else f"{url}?page={page}"
            try:
                response = requests.get(page_url, headers=self.headers, timeout=20, allow_redirects=True)
                response.raise_for_status()
            except requests.RequestException as exc:
                print(f"⚠ Failed to fetch {page_url}: {exc}")
                continue

            soup = BeautifulSoup(response.text, 'html.parser')

            for anchor in soup.select('a[href*="/jobs/"], a.job-title, a[href*="/job-details/"]'):
                title = anchor.get_text(strip=True)
                link = anchor.get('href', '').strip()

                if not title or not link:
                    continue

                if link.startswith('/'):
                    link = f"https://www.freshersworld.com{link}"

                if link in seen_links or not self._is_relevant_title(title):
                    continue

                if not self._is_url_working(link):
                    continue

                seen_links.add(link)

                container = anchor.find_parent('div', class_=['job-container', 'job-listing', 'job-card'])
                company = None
                location = None
                if container:
                    company_el = container.select_one('.company-name, .recruiter-name, .company')
                    location_el = container.select_one('.location, .job-location')
                    company = company_el.get_text(strip=True) if company_el else None
                    location = location_el.get_text(strip=True) if location_el else None

                company_name = company or self._extract_company_from_title(title)
                location = location or 'India'
                role_title = self._infer_role_title(title)
                skills = self._guess_skills_from_title(title)

                job = {
                    'company_name': company_name,
                    'job_title': role_title,
                    'job_link': link,
                    'location': location,
                    'description': f"Source: FreshersWorld. {title}",
                    'experience_required': '0-2 years',
                    'skills': skills
                }

                jobs.append(job)
                if len(jobs) >= limit:
                    break

            time.sleep(1)

        print(f"\n✓ FreshersWorld jobs scraped: {len(jobs)}")
        self.jobs.extend(jobs)
        return jobs

    def scrape_timesjobs(self, url: str, limit: int = 50, pages: int = 1) -> List[Dict]:
        """
        Scrape TimesJobs (public listing page).
        """
        print("\n" + "="*50)
        print("JOB SCRAPER AGENT - TimesJobs")
        print("="*50)

        jobs = []
        seen_links = set()

        for page in range(1, pages + 1):
            if len(jobs) >= limit:
                break

            page_url = url if page == 1 else f"{url}&page={page}"
            try:
                response = requests.get(page_url, headers=self.headers, timeout=20)
                response.raise_for_status()
            except requests.RequestException as exc:
                print(f"⚠ Failed to fetch {page_url}: {exc}")
                continue

            soup = BeautifulSoup(response.text, 'html.parser')

            for anchor in soup.select('a.title, a[href*="job-detail"], a.job-title'):
                title = anchor.get_text(strip=True)
                link = anchor.get('href', '').strip()

                if not title or not link:
                    continue

                if link.startswith('/'):
                    link = f"https://www.timesjobs.com{link}"

                if link in seen_links or not self._is_relevant_title(title):
                    continue

                if not self._is_url_working(link):
                    continue

                seen_links.add(link)

                container = anchor.find_parent('li', class_='clearfix job-bx')
                if not container:
                    container = anchor.find_parent('div')

                company = None
                location = None
                if container:
                    company_el = container.select_one('.comp-name, h3.joblist-comp-name')
                    location_el = container.select_one('.location, .loc')
                    company = company_el.get_text(strip=True) if company_el else None
                    location = location_el.get_text(strip=True) if location_el else None

                company_name = company or self._extract_company_from_title(title)
                location = location or 'India'
                role_title = self._infer_role_title(title)
                skills = self._guess_skills_from_title(title)

                job = {
                    'company_name': company_name,
                    'job_title': role_title,
                    'job_link': link,
                    'location': location,
                    'description': f"Source: TimesJobs. {title}",
                    'experience_required': '0-2 years',
                    'skills': skills
                }

                jobs.append(job)
                if len(jobs) >= limit:
                    break

            time.sleep(1)

        print(f"\n✓ TimesJobs jobs scraped: {len(jobs)}")
        self.jobs.extend(jobs)
        return jobs

    def _get_sample_jobs(self) -> List[Dict]:
        """Generate sample job data for testing"""
        sample_jobs = [
            {
                'company_name': 'TechStartup India',
                'job_title': 'Backend Engineer',
                'job_link': 'https://wellfound.com/company/techstartup/jobs/123456',
                'location': 'Bangalore, India (Remote)',
                'description': 'Looking for a Backend Engineer with 1-3 years experience in Node.js, Python, AWS. Work on scalable microservices.',
                'experience_required': '1-3 years',
                'skills': ['Node.js', 'Python', 'AWS', 'Microservices', 'REST API']
            },
            {
                'company_name': 'InnovateSoft',
                'job_title': 'Full Stack Engineer',
                'job_link': 'https://wellfound.com/company/innovatesoft/jobs/123457',
                'location': 'Mumbai, India',
                'description': 'Full Stack Engineer needed. React, Node.js, MongoDB. 2+ years experience. SaaS product company.',
                'experience_required': '2-4 years',
                'skills': ['React', 'Node.js', 'MongoDB', 'Express', 'JavaScript']
            },
            {
                'company_name': 'CloudNine Technologies',
                'job_title': 'Software Development Engineer - I',
                'job_link': 'https://wellfound.com/company/cloudnine/jobs/123458',
                'location': 'Pune, India (Hybrid)',
                'description': 'SDE-1 position. Building cloud-native applications. Java, Spring Boot, Kubernetes. Fresh graduates with internship experience welcome.',
                'experience_required': '0-2 years',
                'skills': ['Java', 'Spring Boot', 'Kubernetes', 'Docker', 'AWS']
            },
            {
                'company_name': 'DataFlow Systems',
                'job_title': 'Backend Developer',
                'job_link': 'https://wellfound.com/company/dataflow/jobs/123459',
                'location': 'Hyderabad, India',
                'description': 'Backend Developer for our analytics platform. Python, Django, PostgreSQL, Redis. 1-2 years experience required.',
                'experience_required': '1-2 years',
                'skills': ['Python', 'Django', 'PostgreSQL', 'Redis', 'REST API']
            },
            {
                'company_name': 'NextGen Solutions',
                'job_title': 'Software Engineer',
                'job_link': 'https://wellfound.com/company/nextgen/jobs/123460',
                'location': 'Remote, India',
                'description': 'Join our engineering team. Work on modern web applications. TypeScript, React, GraphQL. Product-based startup.',
                'experience_required': '1-3 years',
                'skills': ['TypeScript', 'React', 'GraphQL', 'Node.js', 'PostgreSQL']
            },
            {
                'company_name': 'ScaleUp Tech',
                'job_title': 'SDE - 1',
                'job_link': 'https://wellfound.com/company/scaleup/jobs/123461',
                'location': 'Bangalore, India',
                'description': 'SDE-1 role in fast-growing SaaS company. Go, Kubernetes, Microservices. 1+ years experience.',
                'experience_required': '1-2 years',
                'skills': ['Go', 'Golang', 'Kubernetes', 'Microservices', 'Docker']
            },
            {
                'company_name': 'Velocity Labs',
                'job_title': 'Full Stack Developer',
                'job_link': 'https://wellfound.com/company/velocity/jobs/123462',
                'location': 'Delhi NCR, India',
                'description': 'Fullstack Developer. Angular, Node.js, MySQL. Building enterprise applications. 2-3 years experience.',
                'experience_required': '2-3 years',
                'skills': ['Angular', 'Node.js', 'MySQL', 'Express', 'TypeScript']
            },
            {
                'company_name': 'ByteCode Solutions',
                'job_title': 'Backend Engineer',
                'job_link': 'https://wellfound.com/company/bytecode/jobs/123463',
                'location': 'Chennai, India',
                'description': 'Backend Engineer for e-commerce platform. Python, FastAPI, MongoDB, RabbitMQ. 1-2 YOE.',
                'experience_required': '1-2 years',
                'skills': ['Python', 'FastAPI', 'MongoDB', 'RabbitMQ', 'Redis']
            },
            {
                'company_name': 'CloudFirst Inc',
                'job_title': 'Software Engineer - Backend',
                'job_link': 'https://wellfound.com/company/cloudfirst/jobs/123464',
                'location': 'Remote, India',
                'description': 'Backend engineer for cloud infrastructure team. AWS, Python, Terraform. Startup environment.',
                'experience_required': '1-3 years',
                'skills': ['Python', 'AWS', 'Terraform', 'Docker', 'CI/CD']
            },
            {
                'company_name': 'TechVerse',
                'job_title': 'Full Stack Engineer',
                'job_link': 'https://wellfound.com/company/techverse/jobs/123465',
                'location': 'Bangalore, India',
                'description': 'Fullstack role. Next.js, React, Node.js, PostgreSQL. Building SaaS products. 1+ years experience.',
                'experience_required': '1-2 years',
                'skills': ['React', 'Next.js', 'Node.js', 'PostgreSQL', 'TypeScript']
            },
            {
                'company_name': 'AppWorks',
                'job_title': 'Software Development Engineer',
                'job_link': 'https://wellfound.com/company/appworks/jobs/123466',
                'location': 'Pune, India',
                'description': 'SDE role in mobile backend team. Java, Spring, MySQL, Kafka. 2+ years experience.',
                'experience_required': '2-4 years',
                'skills': ['Java', 'Spring', 'MySQL', 'Kafka', 'REST API']
            },
            {
                'company_name': 'CodeCraft',
                'job_title': 'Backend Developer',
                'job_link': 'https://wellfound.com/company/codecraft/jobs/123467',
                'location': 'Mumbai, India',
                'description': 'Backend Developer. Node.js, Express, MongoDB, Redis. API development focus. 1-2 years.',
                'experience_required': '1-2 years',
                'skills': ['Node.js', 'Express', 'MongoDB', 'Redis', 'REST API']
            },
            {
                'company_name': 'InnoTech Labs',
                'job_title': 'SDE-1',
                'job_link': 'https://wellfound.com/company/innotech/jobs/123468',
                'location': 'Hyderabad, India',
                'description': 'SDE-1 position. Python, Django, PostgreSQL, Elasticsearch. Analytics platform. Product company.',
                'experience_required': '1-3 years',
                'skills': ['Python', 'Django', 'PostgreSQL', 'Elasticsearch', 'AWS']
            },
            {
                'company_name': 'DevWorks',
                'job_title': 'Full Stack Engineer',
                'job_link': 'https://wellfound.com/company/devworks/jobs/123469',
                'location': 'Remote, India',
                'description': 'Fullstack Engineer. Vue.js, Node.js, PostgreSQL. Remote-first company. 1+ years experience.',
                'experience_required': '1-2 years',
                'skills': ['Vue', 'Node.js', 'PostgreSQL', 'Express', 'JavaScript']
            },
            {
                'company_name': 'StarTech Solutions',
                'job_title': 'Software Engineer',
                'job_link': 'https://wellfound.com/company/startech/jobs/123470',
                'location': 'Bangalore, India',
                'description': 'Software Engineer for fintech product. Java, Spring Boot, Microservices. 2+ years experience.',
                'experience_required': '2-3 years',
                'skills': ['Java', 'Spring Boot', 'Microservices', 'Kafka', 'PostgreSQL']
            },
            {
                'company_name': 'WebScale',
                'job_title': 'Backend Engineer',
                'job_link': 'https://wellfound.com/company/webscale/jobs/123471',
                'location': 'Delhi, India',
                'description': 'Backend Engineer. Go, gRPC, Kubernetes. High-scale systems. 1-3 years.',
                'experience_required': '1-3 years',
                'skills': ['Go', 'Golang', 'gRPC', 'Kubernetes', 'Microservices']
            },
            {
                'company_name': 'AppNest',
                'job_title': 'Full Stack Developer',
                'job_link': 'https://wellfound.com/company/appnest/jobs/123472',
                'location': 'Chennai, India',
                'description': 'Fullstack Developer. React, Node.js, AWS. SaaS product. Startup culture. 1-2 years.',
                'experience_required': '1-2 years',
                'skills': ['React', 'Node.js', 'AWS', 'MongoDB', 'Express']
            },
            {
                'company_name': 'CloudWorks',
                'job_title': 'SDE - Backend',
                'job_link': 'https://wellfound.com/company/cloudworks/jobs/123473',
                'location': 'Pune, India',
                'description': 'Backend SDE. Python, FastAPI, AWS, Docker. Cloud-native applications. 1+ years.',
                'experience_required': '1-2 years',
                'skills': ['Python', 'FastAPI', 'AWS', 'Docker', 'PostgreSQL']
            },
            {
                'company_name': 'DataStack',
                'job_title': 'Software Engineer',
                'job_link': 'https://wellfound.com/company/datastack/jobs/123474',
                'location': 'Bangalore, India (Remote)',
                'description': 'Software Engineer for data platform. Python, Spark, Kafka, AWS. 2+ years experience.',
                'experience_required': '2-4 years',
                'skills': ['Python', 'Spark', 'Kafka', 'AWS', 'Airflow']
            },
            {
                'company_name': 'TechFlow',
                'job_title': 'Backend Developer',
                'job_link': 'https://wellfound.com/company/techflow/jobs/123475',
                'location': 'Remote, India',
                'description': 'Backend Developer. Node.js, TypeScript, PostgreSQL, Redis. API-first company. 1-3 years.',
                'experience_required': '1-3 years',
                'skills': ['Node.js', 'TypeScript', 'PostgreSQL', 'Redis', 'GraphQL']
            }
        ]
        
        return sample_jobs

    def _scrape_placementdrive_job_page(self, url: str, title: str) -> Dict:
        """Visit individual job page and extract full description and skills."""
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            response.raise_for_status()
        except requests.RequestException:
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract full description from job page
        description = ''
        
        # Try multiple selectors for description content
        content_selectors = [
            'div.entry-content',
            'div.job-description', 
            'div.content',
            'article.post',
            'div.post-content'
        ]
        
        for selector in content_selectors:
            content_div = soup.select_one(selector)
            if content_div:
                description = content_div.get_text(separator=' ', strip=True)
                break
        
        if not description:
            # Fallback: get all paragraph text
            paragraphs = soup.find_all('p')
            description = ' '.join([p.get_text(strip=True) for p in paragraphs])
        
        # Extract skills from actual description
        skills = self._extract_skills_from_description(description)
        
        # Extract experience requirement from description
        experience_required = self._extract_experience_from_description(description)
        
        # Extract location from description or title
        location = self._extract_location_from_description(description)
        if not location or location == 'India':
            location = self._extract_location_from_title(title)
        
        role_title = self._infer_role_title(title)
        company_name = self._extract_company_from_title(title)
        
        return {
            'company_name': company_name,
            'job_title': role_title,
            'job_link': url,
            'location': location,
            'description': description[:500] if description else f"Source: PlacementDrive. {title}",  # Limit description length
            'experience_required': experience_required,
            'skills': skills
        }
    
    def _extract_skills_from_description(self, text: str) -> List[str]:
        """Extract actual technical skills mentioned in job description."""
        if not text:
            return []
        
        text_lower = text.lower()
        found_skills = []
        
        # Comprehensive skill patterns (based on common tech stack)
        skill_patterns = {
            # Programming Languages
            'JavaScript': ['javascript', 'js'],
            'Python': ['python'],
            'Java': [r'\bjava\b', 'java programming'],
            'TypeScript': ['typescript', 'ts'],
            'C++': [r'c\+\+', 'cpp'],
            'C#': ['c#', 'csharp'],
            'Go': [r'\bgolang\b', r'\bgo\b'],
            'Ruby': ['ruby'],
            'PHP': ['php'],
            
            # Frontend
            'React': ['react', 'reactjs', 'react.js'],
            'Angular': ['angular'],
            'Vue': ['vue', 'vuejs', 'vue.js'],
            'HTML': ['html', 'html5'],
            'CSS': ['css', 'css3'],
            'Tailwind': ['tailwind'],
            'Bootstrap': ['bootstrap'],
            
            # Backend/Frameworks
            'Node.js': ['node', 'nodejs', 'node.js'],
            'Express': ['express', 'expressjs', 'express.js'],
            'Django': ['django'],
            'Flask': ['flask'],
            'Spring': ['spring boot', 'spring framework'],
            'FastAPI': ['fastapi'],
            
            # Databases
            'MongoDB': ['mongodb', 'mongo'],
            'PostgreSQL': ['postgresql', 'postgres'],
            'MySQL': ['mysql'],
            'Redis': ['redis'],
            'Cassandra': ['cassandra'],
            'SQL': [r'\bsql\b'],
            'NoSQL': ['nosql'],
            
            # Cloud/DevOps
            'AWS': ['aws', 'amazon web services'],
            'Azure': ['azure', 'microsoft azure'],
            'GCP': ['gcp', 'google cloud'],
            'Docker': ['docker', 'containerization'],
            'Kubernetes': ['kubernetes', 'k8s'],
            'CI/CD': ['ci/cd', 'ci cd', 'jenkins', 'github actions'],
            'Git': [r'\bgit\b', 'github', 'gitlab'],
            'Terraform': ['terraform'],
            
            # Architecture/Concepts
            'Microservices': ['microservices', 'micro-services'],
            'REST API': ['rest api', 'restful', 'rest'],
            'GraphQL': ['graphql'],
            'Agile': ['agile', 'scrum'],
            'System Design': ['system design', 'distributed systems'],
            
            # Others
            'Machine Learning': ['machine learning', 'ml'],
            'AI': ['artificial intelligence', r'\bai\b'],
            'Data Structures': ['data structures', 'algorithms', 'dsa'],
        }
        
        for skill_name, patterns in skill_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    if skill_name not in found_skills:
                        found_skills.append(skill_name)
                    break
        
        return found_skills
    
    def _extract_experience_from_description(self, text: str) -> str:
        """Extract experience requirement from description."""
        if not text:
            return '0-2 years'
        
        # Look for experience patterns
        exp_patterns = [
            r'(\d+)\s*[-to]+\s*(\d+)\s*years?',
            r'(\d+)\+\s*years?',
            r'fresher',
            r'0\s*[-to]+\s*2\s*years?'
        ]
        
        text_lower = text.lower()
        for pattern in exp_patterns:
            match = re.search(pattern, text_lower)
            if match:
                return match.group(0)
        
        return '0-2 years'
    
    def _extract_location_from_description(self, text: str) -> str:
        """Extract location from job description."""
        if not text:
            return 'India'
        
        text_lower = text.lower()
        
        # Indian cities
        cities = [
            'bangalore', 'bengaluru', 'mumbai', 'delhi', 'hyderabad',
            'pune', 'chennai', 'kolkata', 'gurgaon', 'noida', 'gurugram'
        ]
        
        if 'remote' in text_lower or 'work from home' in text_lower:
            return 'Remote, India'
        
        for city in cities:
            if city in text_lower:
                return city.capitalize() + ', India'
        
        return 'India'
    
    def _is_url_working(self, url: str) -> bool:
        """Check if a URL is reachable (avoid broken links)."""
        try:
            response = requests.get(url, headers=self.headers, timeout=15, allow_redirects=True)
            return response.status_code < 400
        except requests.RequestException:
            return False

    def _extract_company_from_title(self, title: str) -> str:
        """Best-effort company extraction from a listing title."""
        separators = ['|', '–', '-', ':']
        for sep in separators:
            if sep in title:
                return title.split(sep)[0].strip()
        words = title.split()
        return words[0].strip() if words else 'Unknown'

    def _extract_location_from_title(self, title: str) -> str:
        """Extract location from title if present; fallback to India."""
        lowered = title.lower()
        if 'remote' in lowered:
            return 'Remote, India'

        if '|' in title:
            possible = title.split('|')[-1].strip()
            return possible if possible else 'India'

        return 'India'

    def _infer_role_title(self, title: str) -> str:
        """Infer a normalized role title to match target filters."""
        lowered = title.lower()

        if 'full stack' in lowered or 'fullstack' in lowered:
            return 'Full Stack Engineer'
        if 'backend' in lowered:
            return 'Backend Engineer'
        if 'software engineer' in lowered:
            return 'Software Engineer'
        if 'sde' in lowered:
            return 'Software Development Engineer'
        if 'developer' in lowered:
            return 'Software Engineer'

        return title.strip()

    def _guess_skills_from_title(self, title: str) -> List[str]:
        """Infer likely skills from title keywords."""
        lowered = title.lower()
        skill_map = {
            'python': 'Python',
            'java': 'Java',
            'full stack': 'Full Stack',
            'fullstack': 'Full Stack',
            'backend': 'Backend',
            'frontend': 'Frontend',
            'react': 'React',
            'node': 'Node.js',
            'aws': 'AWS',
            'cloud': 'Cloud',
            'data': 'Data',
            'ml': 'ML',
            'ai': 'AI',
            'devops': 'DevOps'
        }

        skills = []
        for key, value in skill_map.items():
            if key in lowered and value not in skills:
                skills.append(value)

        return skills

    def _is_relevant_title(self, title: str) -> bool:
        """Filter out non-software roles while keeping fresher tech roles."""
        lowered = title.lower()
        tech_keywords = [
            'software', 'developer', 'sde', 'backend', 'full stack', 'fullstack',
            'frontend', 'react', 'node', 'python', 'java', 'web', 'cloud',
            'devops', 'data', 'ml', 'ai', 'engineering'
        ]
        non_tech = [
            'sales', 'marketing', 'hr', 'accountant', 'faculty', 'teacher', 'welder',
            'mechanical', 'civil', 'electrical', 'security', 'driver', 'nurse',
            'dentist', 'physio', 'counselor', 'business development', 'bde'
        ]

        if any(word in lowered for word in non_tech) and not any(word in lowered for word in tech_keywords):
            return False

        return any(word in lowered for word in tech_keywords)
    
    def scrape_all(self, limit: int = 50) -> List[Dict]:
        """Scrape jobs from all sources"""
        print("\n🔍 Starting job scraping...")
        
        # Scrape public sources only
        for source in self.sources:
            if source.get('public_only'):
                source_name = source['name'].lower()
                
                if source_name == 'placementdrive':
                    self.scrape_placementdrive(limit, pages=5)  # Increased from 2 to 5 pages
                elif source_name == 'freshersworld':
                    self.scrape_freshersworld(source['url'], limit, pages=3)  # Increased from 1 to 3 pages
                elif source_name.startswith('hirist'):
                    self.scrape_hirist(source['url'], limit)
                elif source_name == 'timesjobs':
                    self.scrape_timesjobs(source['url'], limit, pages=3)  # Increased from 1 to 3 pages
                elif source_name == 'indeed':
                    self.scrape_indeed(source['url'], limit, pages=5)  # Increased from 2 to 5 pages
                elif source_name == 'wellfound':
                    if os.path.exists('jobs_data.json'):
                        self.scrape_wellfound(limit)
                    else:
                        print("⚠ Skipping Wellfound (no jobs_data.json provided)")
            else:
                print(f"⚠ Skipping {source['name']} (requires login or restricted access)")
        
        # Filter for India/Remote location
        india_jobs = [
            job for job in self.jobs
            if 'india' in job.get('location', '').lower() or
               'remote' in job.get('location', '').lower()
        ]

        # Filter for target job titles
        filtered_jobs = [
            job for job in india_jobs
            if self._is_target_role(job.get('job_title', ''))
        ]
        
        print(f"\n✓ Total jobs found: {len(self.jobs)}")
        print(f"✓ India/Remote jobs: {len(india_jobs)}")
        print(f"✓ Target role jobs: {len(filtered_jobs)}")
        print("="*50)
        
        return filtered_jobs

    def _is_target_role(self, job_title: str) -> bool:
        """Check if job title matches target roles"""
        title_lower = job_title.lower()
        if any(target.lower() in title_lower for target in config.TARGET_JOB_TITLES):
            return True
        return self._is_relevant_title(job_title)
    
    def save_jobs(self, filename: str) -> None:
        """Save scraped jobs to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.jobs, f, indent=2, ensure_ascii=False)
        print(f"✓ Jobs saved to {filename}")


if __name__ == '__main__':
    scraper = JobScraper()
    jobs = scraper.scrape_all()
    print(f"\n Total jobs scraped: {len(jobs)}")
    
    # Print first job as sample
    if jobs:
        print("\nSample job:")
        print(json.dumps(jobs[0], indent=2))
