webSearchDescription = {
    "type": "function",
    "function": {
        "name": "webSearch",
        "description": (
            "Search the web using DuckDuckGo to find relevant URLs, up-to-date information, "
            "documentation, or answers to factual questions. Returns a list of titles, URLs, "
            "and short text snippets. Use webFetch on a returned URL to read the full page content."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": (
                        "The search query string. Keep it concise and keyword-focused "
                        "(e.g., 'pygame keydown event example' or 'Python 3.13 release notes')."
                    ),
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of search results to return (default is 5, max is 10).",
                    "default": 5,
                },
            },
            "required": ["query"],
        },
    },
}
