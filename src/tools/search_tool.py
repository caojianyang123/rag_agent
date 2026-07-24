import httpx
from bs4 import BeautifulSoup
from langchain.tools import tool


@tool
def web_search(query: str) -> str:
    """
    搜索网络获取最新信息。
    Args:
        query: 搜索关键词
    Returns:
        搜索结果列表（标题、链接、摘要）
    """
    try:
        url = f"https://cn.bing.com/search?q={query}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        response = httpx.get(url, headers=headers, timeout=10, follow_redirects=True)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        results = []

        for item in soup.find_all("li", class_="b_algo")[:5]:
            title = item.find("h2")
            link = item.find("a", href=True)
            summary = item.find("p")

            if title and link:
                results.append({
                    "title": title.get_text(strip=True),
                    "url": link["href"],
                    "summary": summary.get_text(strip=True) if summary else "",
                })

        if results:
            output = "搜索结果:\n\n"
            for i, r in enumerate(results, 1):
                output += f"{i}. {r['title']}\n   {r['url']}\n   {r['summary']}\n\n"
            return output
        else:
            return "未找到相关搜索结果。"

    except Exception as e:
        return f"搜索失败: {str(e)}"
