"""
Cached LLM Client for Intelligence Modules
Wraps Groq SDK with Redis caching to reduce API costs
"""
import os
from typing import Optional, List, Dict, Any
from groq import Groq
import logging

from app.core.llm_cache import llm_cache

logger = logging.getLogger(__name__)


class CachedGroqClient:
    """
    Groq client with automatic Redis caching
    
    All LLM calls are automatically cached based on:
    - Prompt content
    - Model name
    - Temperature
    - Other parameters
    
    Cache TTLs are configured per use case in llm_cache.py
    """
    
    def __init__(self):
        self.groq_key = os.getenv("GROQ_API_KEY")
        self.groq_client = Groq(api_key=self.groq_key) if self.groq_key else None
        self.cache = llm_cache
        self.model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    
    def chat_completion(
        self,
        prompt: str,
        cache_type: str = 'default',
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 500,
        system_message: Optional[str] = None
    ) -> Optional[str]:
        """
        Make a cached chat completion call
        
        Args:
            prompt: User prompt
            cache_type: Type of cache (determines TTL) - e.g., 'company_profile', 'brand_perception'
            model: Model name (defaults to configured model)
            temperature: Temperature parameter
            max_tokens: Max tokens to generate
            system_message: Optional system message
            
        Returns:
            Generated text or None if error
        """
        if not self.groq_client:
            logger.warning("Groq client not initialized - API key missing")
            return None
        
        model = model or self.model
        
        # Check cache first
        cached_response = self.cache.get_cached_response(
            cache_type=cache_type,
            prompt=prompt,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        if cached_response:
            logger.info(f"✅ Cache HIT for {cache_type}")
            return cached_response
        
        # Cache miss - make API call
        logger.info(f"❌ Cache MISS for {cache_type} - calling Groq API")
        
        try:
            messages = []
            if system_message:
                messages.append({"role": "system", "content": system_message})
            messages.append({"role": "user", "content": prompt})
            
            response = self.groq_client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            result = response.choices[0].message.content.strip()
            
            # Cache the result
            self.cache.cache_response(
                cache_type=cache_type,
                prompt=prompt,
                response=result,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens
            )
            logger.info(f"💾 Cached response for {cache_type}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error in Groq API call: {e}")
            return None
    
    def analyze_business_model(
        self,
        company_name: str,
        category: str,
        context: str
    ) -> str:
        """Cached business model analysis"""
        prompt = f"""Analyze the business model of {company_name} in the {category} industry.

Context: {context[:1000]}

Provide a concise 2-3 sentence analysis covering:
1. Revenue model (B2B, B2C, subscription, marketplace, etc.)
2. Value proposition
3. Key business activities

Keep it factual and professional."""
        
        result = self.chat_completion(
            prompt=prompt,
            cache_type='business_model',
            temperature=0.5,
            max_tokens=200
        )
        
        return result or f"{company_name} operates in the {category} industry."
    
    def analyze_positioning(
        self,
        company_name: str,
        category: str,
        context: str
    ) -> str:
        """Cached positioning analysis"""
        prompt = f"""Analyze the market positioning of {company_name} in the {category} industry.

Context: {context[:1000]}

Provide a concise 2-3 sentence analysis covering:
1. Target market segment
2. Unique selling proposition
3. Competitive differentiation

Keep it factual and professional."""
        
        result = self.chat_completion(
            prompt=prompt,
            cache_type='positioning',
            temperature=0.5,
            max_tokens=200
        )
        
        return result or f"{company_name} is positioned in the {category} market."
    
    def analyze_brand_perception(
        self,
        company_name: str,
        articles: List[Dict]
    ) -> str:
        """Cached brand perception analysis"""
        article_text = "\n".join([
            f"- {article.get('title', '')}: {article.get('description', '')[:100]}"
            for article in articles[:5]
        ])
        
        prompt = f"""Analyze the brand perception of {company_name} based on recent news coverage.

Recent headlines and descriptions:
{article_text}

Provide a 2-3 sentence analysis of:
1. Overall sentiment (positive, neutral, negative)
2. Key themes in coverage
3. Public perception trends

Be objective and factual."""
        
        result = self.chat_completion(
            prompt=prompt,
            cache_type='brand_perception',
            temperature=0.5,
            max_tokens=200
        )
        
        return result or f"Public perception of {company_name} appears neutral based on available information."
    
    def detect_market_shifts(
        self,
        company_name: str,
        articles: List[Dict]
    ) -> List[str]:
        """Cached market shift detection"""
        article_text = "\n".join([
            f"- {article.get('title', '')}"
            for article in articles[:10]
        ])
        
        prompt = f"""Identify any significant market shifts, pivots, or changes for {company_name} based on recent headlines.

Headlines:
{article_text}

List 2-3 key shifts or changes (if any). Examples:
- New product launches
- Strategic pivots
- Leadership changes
- Market expansion
- Rebranding efforts

If no significant shifts, return: "No major shifts detected."

Format as bullet points."""
        
        result = self.chat_completion(
            prompt=prompt,
            cache_type='market_shifts',
            temperature=0.5,
            max_tokens=250
        )
        
        if not result:
            return ["Market shift analysis unavailable."]
        
        # Parse bullet points
        shifts = [line.strip("- ").strip() for line in result.split("\n") if line.strip().startswith("-")]
        return shifts if shifts else [result]
    
    def identify_watchouts(
        self,
        company_name: str,
        category: str,
        news_context: str
    ) -> List[Dict[str, str]]:
        """Cached watchout identification"""
        prompt = f"""Analyze potential risks and watchouts before engaging {company_name} in the {category} industry.

Recent news context:
{news_context[:500] if news_context else "Limited recent news available"}

Identify 2-3 key watchouts in these categories:
1. Market sentiment risks (negative PR, controversies)
2. Reputational risks (scandals, legal issues)
3. Operational risks (layoffs, restructuring, financial troubles)

For each watchout, provide:
- Risk type
- Brief description (1 sentence)
- Severity (low, medium, high)

Format as:
RISK_TYPE | DESCRIPTION | SEVERITY

If no significant risks, return:
market_sentiment | No significant risks detected | low"""
        
        result = self.chat_completion(
            prompt=prompt,
            cache_type='watchouts',
            temperature=0.5,
            max_tokens=300
        )
        
        if not result:
            return [{
                "risk_type": "analysis_error",
                "description": "Unable to complete risk analysis.",
                "severity": "low"
            }]
        
        # Parse watchouts
        watchouts = []
        for line in result.split("\n"):
            if "|" in line:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) == 3:
                    risk_type, description, severity = parts
                    watchouts.append({
                        "risk_type": risk_type.lower().replace(" ", "_"),
                        "description": description,
                        "severity": severity.lower()
                    })
        
        return watchouts if watchouts else [{
            "risk_type": "market_sentiment",
            "description": "No significant risks detected in recent coverage.",
            "severity": "low"
        }]
    
    def generate_linkedin_message(
        self,
        decision_maker_name: str,
        decision_maker_title: str,
        company_name: str,
        category: str,
        recent_activity: str,
        positioning: str,
        opportunity_angle: str
    ) -> str:
        """Cached LinkedIn message generation"""
        prompt = f"""Write a personalized LinkedIn connection request message.

RECIPIENT:
Name: {decision_maker_name}
Title: {decision_maker_title}
Company: {company_name}

COMPANY CONTEXT:
Industry: {category}
Recent Activity: {recent_activity}
Positioning: {positioning[:150]}

OPPORTUNITY: {opportunity_angle}

REQUIREMENTS:
- Maximum 300 characters (LinkedIn limit)
- Mention their company or recent activity
- Be professional but warm
- Clear value proposition
- No hard sell

Write only the message, no subject line."""
        
        result = self.chat_completion(
            prompt=prompt,
            cache_type='outreach_linkedin',
            temperature=0.7,
            max_tokens=150
        )
        
        if not result:
            first_name = decision_maker_name.split()[0]
            return f"Hi {first_name}, impressed by {company_name}'s work in {category}. Would love to connect!"
        
        # Ensure it's not too long
        if len(result) > 300:
            result = result[:297] + "..."
        
        return result
    
    def generate_email(
        self,
        decision_maker_name: str,
        decision_maker_title: str,
        company_name: str,
        category: str,
        positioning: str,
        recent_activities: str,
        competitors: str,
        opportunity_angle: str
    ) -> Dict[str, str]:
        """Cached email generation"""
        prompt = f"""Write a personalized cold outreach email.

RECIPIENT:
Name: {decision_maker_name}
Title: {decision_maker_title}
Company: {company_name}

COMPANY INTELLIGENCE:
Industry: {category}
Positioning: {positioning[:200]}
Recent Activities:
{recent_activities}
Competitors: {competitors}

OPPORTUNITY: {opportunity_angle}

EMAIL REQUIREMENTS:
1. Compelling subject line (under 60 characters)
2. Personalized opening referencing their company or recent activity
3. Clear value proposition
4. Demonstrate research and understanding
5. Soft call-to-action
6. Professional but conversational tone
7. Keep email under 150 words

FORMAT:
SUBJECT: [subject line]

[email body]

Return both subject and body."""
        
        result = self.chat_completion(
            prompt=prompt,
            cache_type='outreach_email',
            temperature=0.7,
            max_tokens=400
        )
        
        if not result:
            first_name = decision_maker_name.split()[0]
            return {
                "subject": f"Opportunity for {company_name}",
                "body": f"Hi {first_name},\n\nI've been following {company_name}'s work in {category} and wanted to reach out about potential collaboration opportunities.\n\nWould you be open to a brief conversation?\n\nBest regards"
            }
        
        # Parse subject and body
        subject = ""
        body = result
        
        if "SUBJECT:" in result:
            parts = result.split("\n", 1)
            subject = parts[0].replace("SUBJECT:", "").strip()
            body = parts[1].strip() if len(parts) > 1 else result
        
        return {
            "subject": subject or f"Quick question about {company_name}",
            "body": body
        }


# Global cached client instance
_cached_groq_client = None


def get_llm() -> CachedGroqClient:
    """Get or create cached Groq client instance"""
    global _cached_groq_client
    if _cached_groq_client is None:
        _cached_groq_client = CachedGroqClient()
    return _cached_groq_client
