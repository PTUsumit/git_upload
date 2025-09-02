import subprocess
import os

def push_project_to_github():
    """
    Push only the 'project' folder to GitHub repository
    """
    repo_url = "https://github.com/SumitIITM25/git_upload.git"
    
    # Check if we're in the right directory
    if not os.path.exists("project"):
        print("Error: 'project' folder not found in current directory")
        return
    
    # Commands to execute
    commands = [
        "git init",
        "git add project/",
        "git commit -m 'first commit'",
        "git branch -M main",
        f"git remote add origin {repo_url}",
        "git push -u origin main"
    ]
    
    print("Pushing project folder to GitHub...")
    
    for cmd in commands:
        print(f"Executing: {cmd}")
        try:
            # Use Git Bash if available, otherwise use regular shell
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, 
                                  executable="bash" if os.name != 'nt' else None)
            
            if result.stdout:
                print(f"Output: {result.stdout}")
            if result.stderr:
                print(f"Error: {result.stderr}")
                
        except Exception as e:
            print(f"Error executing '{cmd}': {e}")
            return
    
    print("Successfully pushed project folder to GitHub!")

if __name__ == "__main__":
    push_project_to_github()
