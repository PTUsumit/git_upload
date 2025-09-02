import google.generativeai as genai
import subprocess
# 1. Configure API key (replace with your actual key)
genai.configure(api_key="AIzaSyCHXgSvYdME8E7ECMWNHlOX98tZWm3nTPc")

# 2. Create model instance
model = genai.GenerativeModel('gemini-2.0-flash-exp')

# 3. Define system + user rules
system_rule = """
You are a Git command generator for Windows CMD/PowerShell.

Rules:
- Always respond ONLY with Windows-compatible git commands.
- Do NOT use Bash conditionals like [ -d ] or ; separators.
- Use PowerShell syntax for checks:
    if (Test-Path .git) { ... } else { ... }
- Commands must be directly runnable in CMD/PowerShell.
- Use the folder path, drive, and repo URL exactly as provided by the user.
"""

print("Auto Git Pusher (type 'exit' to quit)")
while True:
    user_prompt = input("You: ")
    if user_prompt.lower() == "exit":
        break

    response = model.generate_content(f"System: {system_rule}\nUser: {user_prompt}")
    commands = response.text.strip()

    print("\nAI Commands:\n", commands, "\n")

    # Run each command in PowerShell
    for line in commands.splitlines():
        if line.strip():
            print(f"→ Running: {line}")
            subprocess.run(line, shell=True)
