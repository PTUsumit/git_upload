import requests
import subprocess
import os

# LLaMA 3 local server API endpoint (Ollama default port 11434)
LLM_API = "http://192.168.0.135:11434/api/generate"

def query_llm(prompt):
    payload = {
        "model": "llama3",
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.2,
            "num_predict": 200,
        },
    }
    response = requests.post(LLM_API, json=payload, timeout=120)
    response.raise_for_status()
    return response.json().get("response", "").strip()

def run_git(args, cwd):
    print(f"\n>>> git {' '.join(args)} (cwd={cwd})")
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    output = result.stdout if result.stdout else result.stderr
    print(output)
    return result.returncode, output

def git_status(folder):
    return run_git(["status"], cwd=folder)

def git_pull(folder):
    return run_git(["pull"], cwd=folder)


def ensure_repo(folder, repo_url=None):
    is_repo = os.path.isdir(os.path.join(folder, ".git"))
    if not is_repo:
        run_git(["init"], cwd=folder)
        # default branch main
        run_git(["branch", "-M", "main"], cwd=folder)
    if repo_url:
        code, remotes = run_git(["remote"], cwd=folder)
        remote_names = [r.strip() for r in remotes.splitlines() if r.strip()]
        if "origin" in remote_names:
            run_git(["remote", "set-url", "origin", repo_url], cwd=folder)
        else:
            run_git(["remote", "add", "origin", repo_url], cwd=folder)

def git_push(folder, repo_url, commit_msg):
    # Ensure repo and remote
    ensure_repo(folder, repo_url)
    # Stage all
    run_git(["add", "-A"], cwd=folder)
    # Commit (skip if nothing to commit)
    code, out = run_git(["commit", "-m", commit_msg], cwd=folder)
    if code != 0 and "nothing to commit" in out.lower():
        print("Nothing to commit; proceeding to push.")
    # Determine current branch
    _, branch = run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=folder)
    branch = branch.strip() or "main"
    # First push with upstream
    run_git(["push", "-u", "origin", branch], cwd=folder)

def main():
    print("AI Git CLI (powered by LLaMA 3)")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == "exit":
            break

        if "status" in user_input:
            folder = input("Enter folder name: ")
            git_status(folder)

        elif "pull" in user_input:
            folder = input("Enter folder name: ")
            git_pull(folder)

        elif "push" in user_input:
            folder = input("Enter folder name: ")
            repo_url = input("Enter repository URL: ")
            commit_msg = input("Enter commit message: ")
            git_push(folder, repo_url, commit_msg)

        else:
            # Send to LLaMA for smart response
            answer = query_llm(f"You are a Git CLI assistant. User asked: {user_input}")
            print("AI:", answer)

if __name__ == "__main__":
    main()
