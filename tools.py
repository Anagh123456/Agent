import os
import json
import subprocess
import requests

#History init
history = []

def loadHist():
    if os.path.exists("history.json"):
        with open("history.json", "r", encoding = "utf-8") as file:
            history[:] = json.load(file)
    else:
        with open("history.json", "w", encoding = "utf-8") as file:
            json.dump([], file, indent=4)

def dumpHist(contents: dict) -> None:
    history.append(contents)
    with open("history.json", "w", encoding = "utf-8") as file:
       json.dump(history, file, indent = 4)

def loadSkills(path: str = "skills.json") -> dict:
    if os.path.exists(path):
        with open(path, "r", encoding = "utf-8") as file:
            return json.load(file)
    return {}

#Skill loading
skills = loadSkills()

def readFile(file_path: str) -> str:
        try:
            with open(file_path, "r") as f:
                return f.read()

        except FileNotFoundError:
            return "The file doesn't exist."
        except IsADirectoryError:
            return "That is a directory. Use Bash to list files inside it."

def writeFile(file_path: str, content: str) -> str:
    try:
        with open(file_path, "w", encoding = "utf-8") as f:
            f.write(content)
            return f"Successfully written to {file_path}"
    except FileNotFoundError:
        return "The file doesn't exist."
    except IsADirectoryError:
        return "That is a directory. Use Bash to list files inside it."

def bash(command: list[str]) -> str:
    try:
        result = subprocess.run(
            command,
            shell = True,
            capture_output = True,
            text = True,
            encoding = "utf-8",
            errors = "replace",
            timeout = 30,
        )
        output = (result.stdout + result.stderr).strip()

        if result.returncode != 0:
            return f"Command failed (exit {result.returncode}):\n{output}".strip()

        return output or f"Success (exit {result.returncode}, no output)"

    except FileNotFoundError:
        return f"Command not found: {command[0] if command else ''}"
    except subprocess.TimeoutExpired:
        return "Process timed out after 30 seconds."

def searchSkill(skill_name: str) -> str:
    if skill_name not in skills:
        return f"Error: '{skill_name}' not found in skills."
    return (f"Loaded skill '{skill_name}' \n "
            f"Follow these instructions: \n {skills[skill_name]['instructions']}")

