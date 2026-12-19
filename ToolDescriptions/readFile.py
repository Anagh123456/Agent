readFileDescription = {
        "type": "function",
        "function": {
            "name": "readFile",
            "description": "Read and return the contents of a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string",
                                  "description": "Path of target file"}
                },
                "required": ["file_path"],
            },
        },
    }