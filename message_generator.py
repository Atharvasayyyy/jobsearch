"""
Message Generator Agent
Generates personalized referral/outreach messages using AI
"""
import os
from typing import Dict, List
import requests
import config


class MessageGenerator:
    """Generates personalized outreach messages for job applications"""
    
    def __init__(self, resume_data: Dict):
        self.resume_data = resume_data
        self.client = None
        self.use_openrouter = bool(config.OPENROUTER_API_KEY)
        self.openrouter_failed = False
        
        if config.OPENAI_API_KEY and not self.use_openrouter:
            try:
                import openai
                # Initialize OpenAI client
                if config.OPENAI_API_BASE and config.OPENAI_API_BASE != 'https://api.openai.com/v1':
                    self.client = openai.OpenAI(
                        api_key=config.OPENAI_API_KEY,
                        base_url=config.OPENAI_API_BASE
                    )
                else:
                    self.client = openai.OpenAI(
                        api_key=config.OPENAI_API_KEY
                    )
            except Exception as e:
                print(f"Warning: Could not initialize OpenAI client: {e}")
    
    def generate_message(self, job: Dict) -> str:
        """Generate a personalized message for a job"""
        if self.use_openrouter and not self.openrouter_failed:
            return self._generate_openrouter_message(job)
        if self.client:
            return self._generate_ai_message(job)
        else:
            return self._generate_template_message(job)
    
    def _generate_ai_message(self, job: Dict) -> str:
        """Generate message using AI"""
        try:
            # Build context
            skills = ', '.join(self.resume_data.get('skills', [])[:5])
            experience = self.resume_data.get('experience_years', 1)
            matched_skills = ', '.join(job.get('matched_skills', [])[:3])
            
            prompt = f"""Generate a short, professional LinkedIn referral message for a job application.

Job Details:
- Company: {job.get('company_name', 'the company')}
- Role: {job.get('job_title', 'Software Engineer')}
- Match Score: {job.get('match_score', 0.5):.0%}

Candidate Profile:
- Experience: {experience} years
- Key Skills: {skills}
- Matched Skills: {matched_skills}

Requirements:
- Keep it under 100 words
- Professional but not formal
- No "fresher" or desperation language
- Show genuine interest
- Mention 1-2 relevant skills
- No generic templates
- Don't use placeholder like <Name>

Write only the message body, no subject line."""

            response = self.client.chat.completions.create(
                model=config.MODEL_NAME,
                messages=[
                    {"role": "system", "content": "You are a professional career advisor helping software engineers write effective outreach messages."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=200
            )
            
            message = response.choices[0].message.content.strip()
            return message
            
        except Exception as e:
            print(f"⚠ AI generation failed: {e}")
            return self._generate_template_message(job)

    def _generate_openrouter_message(self, job: Dict) -> str:
        """Generate message using OpenRouter (OpenAI-compatible)"""
        try:
            skills = ', '.join(self.resume_data.get('skills', [])[:5])
            experience = self.resume_data.get('experience_years', 1)
            matched_skills = ', '.join(job.get('matched_skills', [])[:3])

            prompt = f"""Generate a short, professional LinkedIn referral message for a job application.

Job Details:
- Company: {job.get('company_name', 'the company')}
- Role: {job.get('job_title', 'Software Engineer')}
- Match Score: {job.get('match_score', 0.5):.0%}

Candidate Profile:
- Experience: {experience} years
- Key Skills: {skills}
- Matched Skills: {matched_skills}

Requirements:
- Keep it under 100 words
- Professional but not formal
- No "fresher" or desperation language
- Show genuine interest
- Mention 1-2 relevant skills
- No generic templates
- Don't use placeholder like <Name>

Write only the message body, no subject line."""

            headers = {
                "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            }

            if config.OPENROUTER_SITE_URL:
                headers["HTTP-Referer"] = config.OPENROUTER_SITE_URL
            if config.OPENROUTER_SITE_TITLE:
                headers["X-Title"] = config.OPENROUTER_SITE_TITLE

            payload = {
                "model": config.OPENROUTER_MODEL,
                "messages": [
                    {"role": "system", "content": "You are a professional career advisor helping software engineers write effective outreach messages."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 200
            }

            base = (config.OPENROUTER_API_BASE or "https://openrouter.ai/api/v1").rstrip("/")
            if base.endswith("/api/v1") or base.endswith("/v1"):
                primary_url = f"{base}/chat/completions"
                fallback_url = "https://openrouter.ai/api/v1/chat/completions"
            else:
                primary_url = f"{base}/api/v1/chat/completions"
                fallback_url = "https://openrouter.ai/api/v1/chat/completions"

            response = requests.post(
                url=primary_url,
                headers=headers,
                json=payload,
                timeout=30
            )

            if response.status_code == 404 and primary_url != fallback_url:
                response = requests.post(
                    url=fallback_url,
                    headers=headers,
                    json=payload,
                    timeout=30
                )

            response.raise_for_status()
            data = response.json()
            message = data["choices"][0]["message"]["content"].strip()
            return message

        except Exception as e:
            print(f"⚠ OpenRouter generation failed: {e}")
            self.openrouter_failed = True
            return self._generate_template_message(job)
    
    def _generate_template_message(self, job: Dict) -> str:
        """Generate message using template (fallback)"""
        company = job.get('company_name', 'your company')
        role = job.get('job_title', 'Software Engineer')
        skills = job.get('matched_skills', self.resume_data.get('skills', []))[:3]
        experience = self.resume_data.get('experience_years', 1)
        
        # Format experience
        exp_text = f"{int(experience)}-{int(experience)+1} years" if experience >= 1 else "1+ year"
        
        # Format skills
        if len(skills) >= 3:
            skills_text = f"{skills[0]}, {skills[1]}, and {skills[2]}"
        elif len(skills) == 2:
            skills_text = f"{skills[0]} and {skills[1]}"
        elif len(skills) == 1:
            skills_text = skills[0]
        else:
            skills_text = "modern tech stack"
        
        # Select template variant
        templates = [
            f"""Hi,

I'm a Software Engineer with {exp_text} of experience in {skills_text}. I came across the {role} position at {company} and I'm very interested in contributing to your team.

I'd love to learn more about the role and explore how my experience aligns with your needs. Happy to share my resume or have a quick conversation.

Looking forward to connecting!""",
            
            f"""Hello,

I noticed {company} is hiring for a {role}. With {exp_text} of hands-on experience in {skills_text}, I'm excited about the opportunity to contribute to your engineering team.

I'd appreciate the chance to discuss how my background could add value. Please let me know if you'd like to see my resume or schedule a brief chat.

Thank you!""",
            
            f"""Hi there,

I'm reaching out regarding the {role} opening at {company}. I have {exp_text} of experience working with {skills_text} and am keen to explore this opportunity.

Would you be open to a brief conversation about the role? I'd be happy to share more about my experience and learn about your team's work.

Best regards!"""
        ]
        
        # Use match score to select template
        match_score = job.get('match_score', 0.5)
        if match_score > 0.7:
            template_idx = 0
        elif match_score > 0.5:
            template_idx = 1
        else:
            template_idx = 2
        
        return templates[template_idx]
    
    def generate_all_messages(self, jobs: List[Dict]) -> List[Dict]:
        """Generate messages for all jobs"""
        print("\n" + "="*50)
        print("MESSAGE GENERATOR AGENT")
        print("="*50)
        
        if self.use_openrouter:
            print("✓ Using OpenRouter message generation")
        elif self.client:
            print("✓ Using OpenAI message generation")
        else:
            print("⚠ Using template-based message generation")
            print("  (Set OPENAI_API_KEY for AI generation)")
        
        for i, job in enumerate(jobs, 1):
            print(f"\rGenerating messages... {i}/{len(jobs)}", end='')
            message = self.generate_message(job)
            job['outreach_message'] = message
            if self.openrouter_failed and self.use_openrouter:
                print("\n⚠ OpenRouter unavailable; falling back to templates for remaining messages")
                self.use_openrouter = False
                self.client = None
                # Continue with templates for the rest
        
        print(f"\n\n✓ Generated {len(jobs)} personalized messages")
        print("="*50)
        
        return jobs


if __name__ == '__main__':
    # Test the generator
    sample_resume = {
        'skills': ['Python', 'Node.js', 'AWS', 'PostgreSQL', 'React'],
        'experience_years': 1.5
    }
    
    sample_job = {
        'company_name': 'TechCorp',
        'job_title': 'Backend Engineer',
        'matched_skills': ['Python', 'AWS', 'PostgreSQL'],
        'match_score': 0.85
    }
    
    generator = MessageGenerator(sample_resume)
    message = generator.generate_message(sample_job)
    
    print("\nGenerated Message:")
    print("-" * 50)
    print(message)
    print("-" * 50)
