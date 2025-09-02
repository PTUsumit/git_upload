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
You are a Bash command generator. 
You only output valid Git Bash commands.
When the user asks to push code to GitHub:
- Always use SSH format: git@github.com:<username>/<repo>.git
- Never use HTTPS format.
- If the repo already has a remote, use: git remote set-url origin <ssh_url>
- Always chain commands with '&&' instead of multi-line if possible.
Example:
git init && git add . && git commit -m "first commit" && git branch -M main && git remote set-url origin git@github.com:SumitIITM25/git_upload.git && git push -u origin main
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
