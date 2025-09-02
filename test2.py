import google.generativeai as genai
import subprocess
# 1. Configure API key (replace with your actual key)
genai.configure(api_key="AIzaSyCHXgSvYdME8E7ECMWNHlOX98tZWm3nTPc")

# 2. Create model instance
model = genai.GenerativeModel('gemini-2.0-flash-exp')

# 3. Define system + user rules
system_rule = """
You are a Git command generator for Windows CMD/PowerShell.

You are a Git command generator for Windows CMD/PowerShell.

Rules:
- Always respond ONLY with raw commands (no ``` or Markdown).
- Assume the user provides: folder path, drive, repo URL, and commit message.
- Change directory using `cd /d <drive>:\\<folder>`.
- If `.git` exists, skip `git init`; otherwise initialize.
- If remote `origin` exists, use `git remote set-url origin <url>`; otherwise use `git remote add origin <url>`.
- Always include: `git add .`, `git commit -m "<message>"`, `git branch -M main`, and `git push -u origin main`.
- Use HTTPS URL with `<TOKEN>` placeholder for authentication:
    https://<USERNAME>:<TOKEN>@github.com/<USERNAME>/<REPO>.git
- Never output explanations, only runnable commands.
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
