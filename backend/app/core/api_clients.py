import asyncio
import json
import httpx
from bs4 import BeautifulSoup
from groq import Groq
from app.core.config import settings


class APIManager:
    def __init__(self):
        self.groq_client = None
        if settings.GROQ_API_KEY:
            self.groq_client = Groq(api_key=settings.GROQ_API_KEY)

    async def gather_context_data(self, company_name: str, category: str = None) -> dict:
        """
        Gather real-time context data for a company from web, news, and Wikipedia.
        Returns a dict with 'news', 'wikipedia', 'search' keys.
        """
        async def fetch_wikipedia():
            url = f"https://en.wikipedia.org/wiki/{company_name.replace(' ', '_')}"
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    resp = await client.get(url)
                    if resp.status_code == 200:
                        soup = BeautifulSoup(resp.text, 'html.parser')
                        paragraphs = soup.select('p')
                        text = ' '.join([p.get_text() for p in paragraphs[:3]])
                        return text[:2000]
            except Exception:
                return f"Wikipedia summary for {company_name} not available."
            return ""

        async def fetch_news():
            news_items = []
            if settings.NEWSAPI_KEY:
                url = f"https://newsapi.org/v2/everything?q={company_name}&apiKey={settings.NEWSAPI_KEY}&pageSize=5"
                try:
                    async with httpx.AsyncClient(timeout=10.0) as client:
                        resp = await client.get(url)
                        if resp.status_code == 200:
                            data = resp.json()
                            for article in data.get('articles', []):
                                news_items.append({
                                    'title': article.get('title', ''),
                                    'snippet': article.get('description', '')[:300]
                                })
                except Exception:
                    pass
            return news_items

        async def fetch_search():
            search_items = []
            if settings.SERPER_KEY:
                url = "https://google.serper.dev/search"
                headers = {'X-API-KEY': settings.SERPER_KEY, 'Content-Type': 'application/json'}
                payload = {'q': f"{company_name} company overview competitors"}
                try:
                    async with httpx.AsyncClient(timeout=10.0) as client:
                        resp = await client.post(url, json=payload, headers=headers)
                        if resp.status_code == 200:
                            data = resp.json()
                            for organic in data.get('organic', [])[:3]:
                                search_items.append({
                                    'title': organic.get('title', ''),
                                    'snippet': organic.get('snippet', '')[:300]
                                })
                except Exception:
                    pass
            return search_items

        wiki_task = fetch_wikipedia()
        news_task = fetch_news()
        search_task = fetch_search()

        wiki_summary, news_articles, search_results = await asyncio.gather(
            wiki_task, news_task, search_task
        )

        return {
            'wikipedia': wiki_summary,
            'news': news_articles,
            'search': search_results
        }

    async def get_llm_analysis(self, company_name: str, context_data: dict) -> dict:
        """
        Use Groq to generate structured analysis.
        """
        if settings.USE_MOCK_DATA:
            return self._get_mock_analysis(company_name)

        if not self.groq_client:
            raise Exception("Groq client not initialized. Check GROQ_API_KEY in .env")

        prompt = self._build_llm_prompt(company_name, context_data)

        try:
            response = await asyncio.to_thread(
                self.groq_client.chat.completions.create,
                model=settings.GROQ_MODEL,
                messages=[
                    {"role": "system", "content": "You are a market intelligence analyst. Return ONLY valid JSON without markdown formatting."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1500,
                response_format={"type": "json_object"}
            )
            result_text = response.choices[0].message.content
            analysis = json.loads(result_text)
            # Ensure required fields
            required = ["overview", "competitors", "watchouts", "outreach"]
            for field in required:
                if field not in analysis:
                    analysis[field] = f"Data not available for {field}"
            return analysis
        except Exception as e:
            raise Exception(f"Groq LLM call failed: {str(e)}")

    def _build_llm_prompt(self, company_name: str, context_data: dict) -> str:
        articles = context_data.get("news", [])
        wiki_summary = context_data.get("wikipedia", "")
        search_results = context_data.get("search", [])

        news_text = "\n".join([f"- {a.get('title', '')}: {a.get('snippet', '')}" for a in articles[:5]])
        search_text = "\n".join([f"- {s.get('title', '')}: {s.get('snippet', '')}" for s in search_results[:3]])

        return f"""
You are a market intelligence expert. Analyze {company_name} based on the data below.

### Wikipedia Summary:
{wiki_summary[:1000]}

### Recent News:
{news_text[:1500]}

### Web Search Results:
{search_text[:1000]}

Return a JSON object with exactly these keys:
- "overview": A concise 2-3 paragraph company overview
- "competitors": An array of objects {{"name": "Competitor A", "reason": "Why they compete"}} (max 5)
- "watchouts": An array of 3-5 strategic risks or market shifts
- "outreach": A professional outreach email (2-3 sentences) to pitch services to {company_name}

Do not include any extra text, markdown, or commentary.
        """.strip()

    def _get_mock_analysis(self, company_name: str) -> dict:
        return {
            "overview": f"{company_name} is a leading global company. (Mock data - set USE_MOCK_DATA=false for real analysis)",
            "competitors": [
                {"name": "Competitor Alpha", "reason": "Direct market rivalry"},
                {"name": "Competitor Beta", "reason": "Similar product offerings"}
            ],
            "watchouts": ["Regulatory changes", "Market saturation", "New entrants"],
            "outreach": f"Dear {company_name} team,\n\nWe can help you stay ahead.\n\nBest regards"
        }


# Singleton instance
api_manager = APIManager()


def get_api_manager():
    return api_manager
