bashDescription = {
        "type": "function",
        "function": {
            "name": "bash",
            "description": "Runs bash commands and returns the outputs and errors",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "array",
                                "items": {"type": "string"} , #This is unnecessary for most APIs, only for strict models that require the type of the items in the list parameters.
                                "description": "The bash command(s) to run"}
                },
                "required": ["command"]
            }
        }
    }