import json
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)


def sys_command(cmd: str):
    result = os.system(cmd)
    return result

def create_folder(name):
    path = Path(name)
    path.mkdir(parents=True, exist_ok=True)
    return f"Folder created: {path}"

def write_file(path, content):
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    return f"File written: {file_path}"


SYSTEM_PROMPT = """
You are an AI Developer Agent.

You must ALWAYS respond in VALID JSON.

You can perform actions using tools.

AVAILABLE TOOLS:
1. create_folder(name)
2. write_file(path, content)

RULES:
- Break task into steps
- All the HTML CSS and JS must be written in the same HTML file
- Each step must include:
  - thought (what you're thinking)
  - action (tool name)
  - args (parameters)

- If task is simple → 1 step
- If complex → multiple steps

OUTPUT FORMAT:
{
  "type": "single_step" or "multi_step",
  "steps": [
    {
      "thought": "...",
      "action": "...",
      "args": {}
    }
  ]
}

DO NOT include markdown or explanation.
ONLY JSON.
"""

while True:
    user_input = input("\n💬 Enter task: ")

    response = client.chat.completions.create(
        model="gemini-3-flash-preview",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_input}
        ]
    )

    raw = response.choices[0].message.content

    try:
        data = json.loads(raw)

        print("\n🧠 Agent Started...\n")

        for i, step in enumerate(data["steps"], 1):
            print(f"🔹 Step {i}")
            print("💭 Thinking:", step["thought"])

            action = step["action"]
            args = step["args"]

            # Execute tools
            if action == "create_folder":
                result = create_folder(**args)

            elif action == "write_file":
                result = write_file(**args)

            else:
                result = f"❌ Unknown action: {action}"

            print("⚙️ Action:", action)
            print("📦 Result:", result)
            print("-" * 40)

    except Exception as e:
        print("\n❌ JSON Error:", e)
        print("Raw output:\n", raw)