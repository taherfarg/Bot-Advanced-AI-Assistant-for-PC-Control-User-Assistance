from langchain.tools import tool
from duckduckgo_search import DDGS
import requests
from bs4 import BeautifulSoup

@tool("web_search", return_direct=True)
def web_search_tool(query: str, num_results: int = 3) -> str:
    """
    Perform a comprehensive web search using DuckDuckGo and return multiple results with summaries.
    Use this tool when the user asks a question that requires up-to-date information from the internet.
    
    Examples of queries:
    - "Search for latest AI news"
    - "Look up Python tutorials for beginners"  
    - "Find information about climate change"
    - "Search for best restaurants in Paris"

    Input:
    - query: A natural language query string
    - num_results: Number of results to return (default: 3, max: 5)
    """
    try:
        num_results = min(max(num_results, 1), 5)  # Limit between 1-5
        
        with DDGS() as ddgs:
            results = ddgs.text(query, region='wt-wt', safesearch='Moderate', max_results=num_results)
            results_list = list(results)

        if not results_list:
            return f"I couldn't find any results for: \"{query}\". Please try a different search term."

        response = f"Here are the top {len(results_list)} results for: \"{query}\"\n\n"
        
        for i, result in enumerate(results_list, 1):
            title = result['title']
            url = result['href']
            snippet = result.get('body', 'No description available')[:200] + "..."
            
            response += f"🔹 **Result {i}**: {title}\n"
            response += f"📄 {snippet}\n"
            response += f"🔗 {url}\n\n"
        
        return response
        
    except Exception as e:
        return f"Search error: {str(e)}"

@tool("news_search", return_direct=True)
def news_search_tool(topic: str = "latest news") -> str:
    """
    Search for latest news on a specific topic.
    Examples: "Get latest tech news", "Search for AI news", "Find news about climate change"
    """
    try:
        with DDGS() as ddgs:
            results = ddgs.news(topic, region='wt-wt', safesearch='Moderate', max_results=5)
            results_list = list(results)

        if not results_list:
            return f"No recent news found for: {topic}"

        response = f"📰 Latest news about: **{topic}**\n\n"
        
        for i, article in enumerate(results_list, 1):
            title = article['title']
            url = article['url']
            source = article.get('source', 'Unknown')
            date = article.get('date', 'Date unknown')
            
            response += f"🔹 **{i}.** {title}\n"
            response += f"📅 {date} | 📰 {source}\n"
            response += f"🔗 {url}\n\n"
        
        return response
        
    except Exception as e:
        return f"News search error: {str(e)}"

@tool("quick_answer", return_direct=True)
def quick_answer_tool(question: str) -> str:
    """
    Get a quick answer to factual questions using DuckDuckGo's instant answer feature.
    Best for: definitions, calculations, conversions, facts
    Examples: "What is Python?", "Convert 100 USD to EUR", "Who is Elon Musk?"
    """
    try:
        with DDGS() as ddgs:
            # Try to get instant answer first
            answers = ddgs.answers(question)
            if answers:
                answer = list(answers)[0]
                return f"Quick Answer: {answer.get('text', 'No answer available')}"
            
            # Fallback to regular search with first result
            results = ddgs.text(question, region='wt-wt', safesearch='Moderate', max_results=1)
            results_list = list(results)
            
            if results_list:
                result = results_list[0]
                snippet = result.get('body', 'No description available')[:300]
                return f"Answer: {snippet}\n\nSource: {result['href']}"
            else:
                return f"I couldn't find a quick answer for: {question}"
                
    except Exception as e:
        return f"Quick answer error: {str(e)}"
