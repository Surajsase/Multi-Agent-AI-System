from bs4 import BeautifulSoup
import httpx
from typing import Dict, Any, List
from urllib.parse import urlparse

# Optional import for playwright, gracefully degrades if not installed
try:
    from playwright.async_api import async_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False

async def extract_markdown_from_html(html_content: str) -> str:
    """Converts raw HTML into readable markdown for the LLM."""
    soup = BeautifulSoup(html_content, "html.parser")
    
    # Remove script, style, meta, and noscript tags
    for tag in soup(["script", "style", "meta", "noscript", "header", "footer", "nav"]):
        tag.decompose()
        
    text = soup.get_text(separator="\n")
    # Clean up excess newlines and spaces
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = "\n".join(chunk for chunk in chunks if chunk)
    return text

async def read_url(url: str) -> List[Dict[str, str]]:
    """
    Reads the content of a specific URL. Uses Playwright if available to render dynamic JS,
    otherwise falls back to httpx.
    """
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        return [{"source": url, "content": "Error: Invalid URL provided."}]

    if HAS_PLAYWRIGHT:
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
                )
                page = await context.new_page()
                # Wait until network is mostly idle to ensure JS renders
                await page.goto(url, wait_until="networkidle", timeout=15000)
                html_content = await page.content()
                await browser.close()
                
                markdown_text = await extract_markdown_from_html(html_content)
                # Truncate if too long (e.g. 15,000 chars)
                if len(markdown_text) > 15000:
                    markdown_text = markdown_text[:15000] + "\n\n...[CONTENT TRUNCATED]..."
                    
                return [{"source": url, "content": markdown_text}]
        except Exception as e:
            return [{"source": url, "content": f"Playwright Error: {str(e)}"}]
    else:
        # Fallback to simple HTTP GET
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                headers = {"User-Agent": "Mozilla/5.0 (compatible; NexusBot/1.0)"}
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                html_content = response.text
                markdown_text = await extract_markdown_from_html(html_content)
                if len(markdown_text) > 15000:
                    markdown_text = markdown_text[:15000] + "\n\n...[CONTENT TRUNCATED]..."
                return [{"source": url, "content": markdown_text}]
        except Exception as e:
            return [{"source": url, "content": f"HTTP Error: {str(e)}"}]
