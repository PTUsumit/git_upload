import google.generativeai as genai
import subprocess
import re

genai.configure(api_key="AIzaSyCHXgSvYdME8E7ECMWNHlOX98tZWm3nTPc")
model = genai.GenerativeModel('gemini-2.0-flash-exp')

def windows_to_bash_path(path: str) -> str:
    r"""Convert Windows-style path (D:\folder\project) → Git Bash (/d/folder/project)."""
    path = path.replace("\\", "/")
    if ":" in path:
        drive, rest = path.split(":", 1)
        return f"/{drive.lower()}{rest}"
    return path

def convert_cd_paths(commands: str) -> str:
    """Find 'cd <path>' and convert Windows path to Git Bash style."""
    fixed = []
    for part in commands.split("&&"):
        part = part.strip()
        if part.startswith("cd "):
            raw_path = part[3:].strip()
            part = f"cd {windows_to_bash_path(raw_path)}"
        fixed.append(part)
    return " && ".join(fixed)

def run_bash(cmd: str):
    print(f"→ Running: {cmd}")
    subprocess.run(["C:/Program Files/Git/bin/bash.exe", "-c", cmd])

def fix_remote(commands: str) -> str:
    """Check if 'remote origin' exists and replace add→set-url if needed."""
    check_remote = subprocess.run(
        ["C:/Program Files/Git/bin/bash.exe", "-c", "git remote"],
        capture_output=True, text=True
    )
    if "origin" in check_remote.stdout:
        commands = commands.replace("git remote add origin", "git remote set-url origin")
    return commands

system_rule = """
You are a Git command generator for Git Bash on Windows.

Rules:
- Always output a single chained Bash command using '&&'.
- Always write 'cd' with the Windows path exactly as the user gives it (e.g., cd D:\\cli\\project).
- Do NOT try to convert paths yourself; the program will handle conversion.
- Always use SSH format for remotes: git@github.com:<username>/<repo>.git
- Never output explanations, only commands.

Example:
cd D:\\cli\\project && git init && git add . && git commit -m "first commit" && git branch -M main && git remote add origin git@github.com:SumitIITM25/git_upload.git && git push -u origin main
"""

print("Auto Git Pusher (type 'exit' to quit)")
while True:
    user_prompt = input("You: ")
    if user_prompt.lower() == "exit":
        break

    response = model.generate_content(f"System: {system_rule}\nUser: {user_prompt}")
    commands = response.text.strip()

    # Convert only paths inside cd
    commands = convert_cd_paths(commands)

    # Fix remote origin if already exists
    commands = fix_remote(commands)

    print("\nAI Commands:\n", commands, "\n")
    run_bash(commands)
