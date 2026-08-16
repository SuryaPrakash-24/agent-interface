from langchain.tools import tool
from ddgs import DDGS


@tool
def web_search(user_query: str) -> str:
    """
    Perform a real-time search using the duckduckgo-search API.

    This tool takes a plain-text user query, sends it to Duckduckgo (a web search API),
    and returns a string with the top relevant results. It can be used by agents
    to gather up-to-date information from the internet as part of a reasoning or
    research task.

    Args:
        user_query (str): A natural language search prompt.

    Returns:
        str: A formatted string of search results from Serper.
    """

    results = DDGS().text(
        query=user_query, region="wt-wt", safesearch="on", timelimit="7d", max_results=8
    )

    text = " ".join(result.get("body", "") for result in results if result.get("body"))

    return text


tools = [web_search]
tools_by_name = {tool.name: tool for tool in tools}
