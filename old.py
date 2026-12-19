import argparse
import json
import os
import sys
import subprocess
import time
import pyautogui

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.25  # Small delay after each action for UI stability


from openai import OpenAI

API_KEY = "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"
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")
MODEL = "nvidia/nemotron-3.5-super-vl:free"


def load_skills(path: str = "skills.json") -> dict:
    if not os.path.exists(path):
        return {}
    with open(path, "r") as f:
        return json.load(f)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=False, help="Initial prompt (optional)")
    p.add_argument("--skills", default="skills.json", help="Path to skills JSON file")
    args = p.parse_args()

    skills = load_skills(args.skills)
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    system_prompt = "You are a helpful coding assistant."
    if skills:
        skill_menu = "\n".join(
            f"- {name}: {data['description']}" for name, data in skills.items()
        )
        system_prompt += (
            "\n\nAvailable skills (call `LoadSkill` when a task matches):\n"
            f"{skill_menu}"
        )


    history=[]
    #Loads past chat history
    if os.path.exists("history.json"):
        with open("history.json", "r", encoding = "utf-8") as f:
            history = json.load(f)

    #Removes past system prompts and inserts current one at index 0
    history = [msg for msg in history if msg.get("role") != "system"]
    history.insert(0, {"role": "system", "content": system_prompt})

    tools = [
        {
            "type": "function",
            "function": {
                "name": "Read",
                "description": "Read and return the contents of a file",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {
                            "type": "string",
                            "description": "The path to the file to read",
                        }
                    },
                    "required": ["file_path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "Write",
                "description": "Write content to a file",
                "parameters": {
                    "type": "object",
                    "required": ["file_path", "content"],
                    "properties": {
                        "file_path": {
                            "type": "string",
                            "description": "The path of the file to write to",
                        },
                        "content": {
                            "type": "string",
                            "description": "The content to write to the file",
                        },
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "Bash",
                "description": "Execute a shell command",
                "parameters": {
                    "type": "object",
                    "required": ["command"],
                    "properties": {
                        "command": {
                            "type": "string",
                            "description": "The command to execute",
                        }
                    },
                },
            },
        },
    ]

    if skills:
        tools.append(
            {
                "type": "function",
                "function": {
                    "name": "LoadSkill",
                    "description": "Load full instructions for a specific skill",
                    "parameters": {
                        "type": "object",
                        "required": ["skill_name"],
                        "properties": {
                            "skill_name": {
                                "type": "string",
                                "enum": list(skills.keys()),
                                "description": "The name of the skill to load",
                            }
                        },
                    },
                },
            }
        )

    user_prompt = args.p or input("You (or 'exit'): ")
    if user_prompt.strip().lower() in {"exit", "quit"}:
        return

    while True:
        history.append({"role": "user", "content": user_prompt})

        while True:
            chat = client.chat.completions.create(
                model=MODEL,
                messages=history,
                tools=tools,
            )

            if not chat.choices:
                raise RuntimeError("no choices in response")

            msg = chat.choices[0].message

            if msg.content and msg.tool_calls:
                print(msg.content)

            # Convert to dict without None fields for OpenRouter compatibility
            history.append(msg.model_dump(exclude_none=True))

            if not msg.tool_calls:
                if msg.content:
                    print(msg.content)
                break

            for tc in msg.tool_calls:
                try:
                    tool_args = json.loads(tc.function.arguments)
                except json.JSONDecodeError as e:
                    result = f"Invalid JSON arguments: {e}"
                    history.append(
                        {"role": "tool", "tool_call_id": tc.id, "content": result}
                    )
                    continue

                if tc.function.name == "Read":
                    try:
                        with open(tool_args["file_path"], "r") as f:
                            result = f.read()
                    except FileNotFoundError:
                        result = "The file doesn't exist."
                    except IsADirectoryError:
                        result = "That is a directory. Use Bash to list files inside it."

                elif tc.function.name == "Write":
                    try:
                        parent = os.path.dirname(tool_args["file_path"])
                        if parent:
                            os.makedirs(parent, exist_ok=True)
                        with open(tool_args["file_path"], "w") as f:
                            f.write(tool_args["content"])
                        result = f"Successfully wrote to {tool_args['file_path']}"
                    except Exception as e:
                        result = f"Failed to write file: {e}"

                elif tc.function.name == "Bash":
                    try:
                        completed = subprocess.run(
                            tool_args["command"],
                            shell=True,
                            capture_output=True,
                            text=True,
                            timeout=30,
                        )
                        result = completed.stdout + completed.stderr
                        if not result:
                            result = f"Command exited with code {completed.returncode}"
                    except subprocess.TimeoutExpired:
                        result = "Command timed out after 30 seconds."

                elif tc.function.name == "LoadSkill":
                    skill_name = tool_args["skill_name"]
                    if skill_name in skills:
                        instructions = skills[skill_name]["instructions"]
                        skill_block = f"\n\n### Active Skill: {skill_name}\n{instructions}"
                        if skill_block not in history[0]["content"]:
                            history[0]["content"] += skill_block
                        result = (
                            f"Loaded skill '{skill_name}'. "
                            f"Follow these instructions:\n{instructions}"
                        )
                    else:
                        result = f"Unknown skill: {skill_name}"

                else:
                    result = f"Unknown tool: {tc.function.name}"

                print(f"[{tc.function.name}] -> {result[:80]}...", file=sys.stderr)
                history.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": result,
                    }
                )

        user_prompt = input("\nYou (or 'exit'): ")
        if user_prompt.strip().lower() in {"exit", "quit"}:
            with open("history.json", "w", encoding="utf-8") as f:
                json.dump(history, f)
            break


if __name__ == "__main__":
    main()
