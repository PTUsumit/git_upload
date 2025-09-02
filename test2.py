import google.generativeai as genai
import subprocess
# 1. Configure API key (replace with your actual key)
genai.configure(api_key="AIzaSyCHXgSvYdME8E7ECMWNHlOX98tZWm3nTPc")

# 2. Create model instance
model = genai.GenerativeModel('gemini-2.0-flash-exp')

# 3. Define system + user rules
system_rule = """
You are a helpful AI that acts like a Bash terminal assistant.

Rules:
- Always respond ONLY with raw bash commands (no explanations, no ```bash formatting).
- Use Linux/Bash syntax (compatible with Git Bash).
- When the user asks to push code to GitHub:
    - First check if a .git folder exists with: if [ -d ".git" ];
    - If .git exists, skip `git init` and just add/commit/set remote.
    - If .git does NOT exist, run `git init` before add/commit/remote.
- Always include: git add, git commit, git branch -M main, git remote add/set-url, and git push.
- Only output commands that can run directly inside Git Bash.
"""
while True:
    user_ip=input("You: ")
    if user_ip.lower() in ["exit","quit"]:
        break
    response=model.generate_content(f"System: {system_rule}\nUser: {user_ip}")
    bash_command=response.text.strip()

    print("AI: ",bash_command)

    try:
        result=subprocess.run(bash_command,shell=True,capture_output=True,text=True)
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(result.stderr)
    except Exception as e:
        print(f"Error: {e}")
