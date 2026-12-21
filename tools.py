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

def webFetch(url: str) -> str:
    """Fetch the text content of a webpage."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        # Try to detect encoding
        if response.encoding == 'ISO-8859-1':
            response.encoding = response.apparent_encoding
        
        text = response.text
        
        # Basic HTML tag stripping for readability
        import re
        # Remove script and style elements
        text = re.sub(r'<(script|style)[\s\S]*?</\1>', '', text, flags=re.IGNORECASE)
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', ' ', text)
        # Collapse whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Limit length to avoid overwhelming context
        if len(text) > 8000:
            text = text[:8000] + "\n\n...[content truncated]"
        
        return text
    except requests.exceptions.RequestException as e:
        return f"Error fetching {url}: {str(e)}"
    except Exception as e:
        return f"Error processing {url}: {str(e)}"
