import os
import json
import subprocess
import requests
import trafilatura
from bs4 import BeautifulSoup
from ddgs import DDGS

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
            with open(file_path, "r") as file:
                return file.read()

        except FileNotFoundError:
            return "The file doesn't exist."
        except IsADirectoryError:
            return "That is a directory. Use Bash to list files inside it."

def writeFile(file_path: str, content: str) -> str:
    try:
        with open(file_path, "w", encoding = "utf-8") as file:
            file.write(content)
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
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")
        if not any(t in content_type for t in ("text", "json", "xml", "javascript")):
            return f"Cannot read binary/non-text content ({content_type}) at {url}"

        if "html" in content_type:
            # Extract clean article/docs content as Markdown
            extracted = trafilatura.extract(
                response.text,
                output_format="markdown",
                include_links=True,
                include_tables=True,
            )
            if extracted:
                text = extracted
            else:
                # Fallback for non-article pages (e.g., index pages, simple apps)
                soup = BeautifulSoup(response.text, "html.parser")
                for tag in soup(["script", "style", "noscript", "svg", "nav", "footer"]):
                    tag.decompose()
                text = soup.get_text(separator="\n", strip=True)
        else:
            text = response.text

        if len(text) > 8000:
            text = text[:8000] + "\n\n...[content truncated]"

        return text or "Page returned empty text content."

    except requests.exceptions.RequestException as e:
        return f"Error fetching {url}: {str(e)}"
    except Exception as e:
        return f"Error processing {url}: {str(e)}"


def webSearch(query: str, max_results: int = 5) -> str:
    try:
        results = DDGS().text(query, max_results=max_results)
        if not results:
            return f"No search results found for: {query}"

        formatted = []
        for i, r in enumerate(results, 1):
            title = r.get("title", "No title")
            href = r.get("href", "")
            body = r.get("body", "")
            formatted.append(f"{i}. {title}\n   URL: {href}\n   Snippet: {body}")

        return "\n\n".join(formatted)
    except Exception as e:
        return f"Search error: {str(e)}"
