writeFileDescription = {
        "type": "function",
        "function": {
            "name": "writeFile",
            "description": "Write to a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string",
                                  "description": "Path of target file"},

                    "content": {"type": "string",
                                "description": "Contents to write to file"}
                },
                "required": ["file_path", "content"]
            }
        }
    }