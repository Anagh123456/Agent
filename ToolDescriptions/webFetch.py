webFetchDescription = {
    "type": "function",
    "function": {
        "name": "webFetch",
        "description": "Fetches data from the web.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "str",
                        "description": "The url to search for."}
                },
                "required": ["url"]
            }
    }
}