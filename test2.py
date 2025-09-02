import google.generativeai as genai
import subprocess
import re

# 1. Configure API key (replace with your actual key)
genai.configure(api_key="AIzaSyCHXgSvYdME8E7ECMWNHlOX98tZWm3nTPc")

# 2. Create model instance
model = genai.GenerativeModel('gemini-2.0-flash-exp')

# 🔧 Utility: Convert Windows paths (D:\cli\project) → Git Bash paths (/mnt/d/cli/project)
def windows_to_bash_path(path: str) -> str:
    return re.sub(r"([A-Za-z]):\\", lambda m: f"/mnt/{m.group(1).lower()}/", path).replace("\\", "/")

# 3. Define system + user rules
system_rule = """
You are a Git command generator for Git Bash on Windows.

Rules:
- Always output a single chained Bash command using '&&'.
- Always convert Windows paths like D:\\cli\\project to Git Bash style (/mnt/d/cli/project).
- Always use SSH format for remotes: git@github.com:<username>/<repo>.git
- If the repo already has a remote, use: git remote set-url origin <ssh_url>
- Never output explanations, only commands.

Example:
cd /mnt/d/cli/project && git init && git add . && git commit -m "first commit" && git branch -M main && git remote set-url origin git@github.com:SumitIITM25/git_upload.git && git push -u origin main
"""

print("Auto Git Pusher (type 'exit' to quit)")
while True:
    user_prompt = input("You: ")
    if user_prompt.lower() == "exit":
        break

    response = model.generate_content(f"System: {system_rule}\nUser: {user_prompt}")
    commands = response.text.strip()

    # 🔧 Auto-convert Windows paths inside AI output
    commands = windows_to_bash_path(commands)

    print("\nAI Commands:\n", commands, "\n")

    # Run the full command chain in Git Bash
    print(f"→ Running: {commands}")
    subprocess.run(["C:/Program Files/Git/bin/bash.exe", "-c", commands])
