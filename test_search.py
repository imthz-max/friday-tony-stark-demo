import httpx
import asyncio
import re

async def test_search():
    query = "Tony Stark"
    async with httpx.AsyncClient(follow_redirects=True, timeout=10) as client:
        try:
            # Use DuckDuckGo HTML Lite for a fast, JS-free search
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            response = await client.post(
                "https://html.duckduckgo.com/html/",
                data={"q": query},
                headers=headers
            )
            response.raise_for_status()
            
            import html as html_lib
            html_content = response.text
            results = []
            
            # DuckDuckGo HTML results are contained in <div class="result__body">
            blocks = re.findall(r'<div class="result__body">(.*?)</div>', html_content, re.IGNORECASE | re.DOTALL)
            
            for block in blocks[:5]:
                title_match = re.search(r'<h2 class="result__title">.*?<a[^>]*>(.*?)</a>', block, re.IGNORECASE | re.DOTALL)
                snippet_match = re.search(r'<a class="result__snippet[^>]*>(.*?)</a>', block, re.IGNORECASE | re.DOTALL)
                url_match = re.search(r'<a class="result__url" href="([^"]+)"', block, re.IGNORECASE)
                
                if title_match and snippet_match:
                    # Strip HTML tags
                    title = re.sub(r'<[^>]+>', '', title_match.group(1)).strip()
                    snippet = re.sub(r'<[^>]+>', '', snippet_match.group(1)).strip()
                    url = url_match.group(1) if url_match else ""
                    
                    # Unescape HTML entities
                    title = html_lib.unescape(title)
                    snippet = html_lib.unescape(snippet)
                    url = html_lib.unescape(url)
                    
                    results.append(f"**{title}**\n{snippet}\nLink: {url}\n")
            
            if not results:
                print(f"No results found for: '{query}'.")
                return
            
            print(f"### Search Results for '{query}'\n\n" + "\n".join(results))
            
        except Exception as e:
            print(f"Search failed: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_search())
