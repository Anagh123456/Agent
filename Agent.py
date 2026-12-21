import json
from openai import OpenAI
import tools
import tools_descriptions
import requests

API_KEY = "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" #Dummy key, not security risk
BASE_URL = "https://openrouter.ai/api/v1"
MODEL = "nvidia/nemotron-3.5-super-vl:free"

# Switch from OpenRouter to local Ollama
#API_KEY = "ollama"  # Required by the OpenAI SDK, though ignored by Ollama
#BASE_URL = "http://localhost:11434/v1"
#MODEL = "medgemma2:latest"  # Must support tool calling.


client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

# Execute tools
def execute_tool(name: str, args: dict) -> str | None:
    if name == "readFile":
        return tools.readFile(args["file_path"])
    if name == "writeFile":
        return tools.writeFile(args["file_path"], args["content"])
    if name == "bash":
        return tools.bash(args["command"])
    if name == "searchSkill":
        return tools.searchSkill(args["skill_name"])



# Core Agent Loop
def run_agent():
    messages = [
        {"role": "system", "content": "You are a helpful AI agent."},
        {"role": "system", "content": f"Available skills:\n{json.dumps(tools.loadSkills(), indent=2)}"}
    ]

    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in {"exit", "quit"}:
            break
        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})

        while True:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=tools_descriptions.tools_descriptions,
            )
            msg = response.choices[0].message
            messages.append(msg.model_dump(exclude_none=True))

            if not msg.tool_calls:
                print(f"\nAgent: {msg.content}")
                break

            for tc in msg.tool_calls:
                args = json.loads(tc.function.arguments)
                result = execute_tool(tc.function.name, args)
                print(f"[Tool: {tc.function.name}] -> {result}")

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": str(result),
                    }
                )
    tools.dumpHist(messages)


if __name__ == "__main__":
    run_agent()
