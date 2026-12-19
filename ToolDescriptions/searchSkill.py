searchSkillDescription = {
        "type": "function",
        "function": {
            "name": "searchSkill",
            "description": "Returns the instructions for each skill",
            "parameters": {
                "type": "object",
                "properties": {
                    "skill_name": {"type": "string",
                                   "description": "The skill to search for"}
                },
                "required": ["skill_name"]
            }
        }
    }