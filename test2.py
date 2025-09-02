import google.generativeai as genai
import subprocess
import re

# Configure AI
genai.configure(api_key="AIzaSyCHXgSvYdME7ECMWNHlOX98tZWm3nTPc")
model = genai.GenerativeModel('gemini-2.0-flash-exp')

def convert_path(path: str) -> str:
    """Convert Windows path to Git Bash path"""
    return re.sub(r"([A-Za-z]):\\", lambda m: f"/{m.group(1).lower()}/", path).replace("\\", "/")

def run_command(cmd: str):
    """Execute git command and show output"""
    print(f"→ {cmd}")
    result = subprocess.run(["C:/Program Files/Git/bin/bash.exe", "-c", cmd], 
                          capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr)

# Simple system prompt
prompt = """Generate git commands for Git Bash on Windows.
- Convert Windows paths (D:\\folder) to Git Bash style (/d/folder)
- Use HTTPS URLs: https://github.com/username/repo.git
- Output single command with &&"""

print("Git Pusher (type 'exit' to quit)")
while True:
    user_input = input("You: ")
    if user_input.lower() == "exit":
        break

    # Get AI response
    response = model.generate_content(f"{prompt}\nUser: {user_input}")
    command = response.text.strip()
    
    # Convert Windows paths
    command = convert_path(command)
    
    print(f"\nAI: {command}\n")
    run_command(command)