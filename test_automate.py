
import google.generativeai as genai
import subprocess
import re
import os
import sys
import datetime
from pathlib import Path

genai.configure(api_key="AIzaSyCHXgSvYdME8E7ECMWNHlOX98tZWm3nTPc")
model = genai.GenerativeModel('gemini-2.0-flash-exp')

class SmartGitHandler:
    def __init__(self):
        self.current_dir = os.getcwd()

    def print_status(self, message, symbol="🚀"):
        print(f"{symbol} {message}")

    def is_simple_git_command(self, user_prompt):
        '''Check if user is giving a simple Git command.'''
        git_commands = [
            'git pull', 'git push', 'git status', 'git log', 
            'git add', 'git commit', 'git remote', 'git branch'
        ]

        prompt_lower = user_prompt.lower().strip()
        for cmd in git_commands:
            if prompt_lower.startswith(cmd):
                return True
        return False

    def find_git_directory(self):
        '''Find the Git directory.'''
        common_dirs = [
            Path("D:/cli"),
            Path("D:/cli/project"), 
            Path(self.current_dir)
        ]

        for directory in common_dirs:
            if directory.exists():
                return directory

        return Path.cwd()

    def handle_unrelated_histories(self, git_dir, repo_url=None):
        '''Handle the unrelated histories error.'''
        self.print_status("🔧 Fixing unrelated histories issue...", "🔧")

        print("\nOptions to resolve:")
        print("1. Force pull with --allow-unrelated-histories (merges both)")
        print("2. Force push (overwrites remote with local)")
        print("3. Show current status")

        choice = input("\nChoose option (1-3): ").strip()

        if choice == "1":
            # Allow unrelated histories
            if repo_url:
                command = f'cd "{git_dir}" && git pull {repo_url} --allow-unrelated-histories --no-edit'
            else:
                command = f'cd "{git_dir}" && git pull origin main --allow-unrelated-histories --no-edit'

            self.print_status("Attempting to merge unrelated histories...", "🔄")
            return self.execute_git_command(command)

        elif choice == "2":
            # Force push (overwrites remote)
            self.print_status("⚠️ This will overwrite the remote repository!", "⚠️")
            confirm = input("Are you sure? (y/N): ").lower()
            if confirm == 'y':
                if repo_url:
                    # Extract repo URL without .git
                    clean_url = repo_url.replace('.git', '')
                    command = f'cd "{git_dir}" && git push {repo_url} main --force'
                else:
                    command = f'cd "{git_dir}" && git push origin main --force'

                self.print_status("Force pushing to remote...", "🚀")
                return self.execute_git_command(command)
            else:
                self.print_status("Force push cancelled", "ℹ️")
                return False

        elif choice == "3":
            # Show status
            command = f'cd "{git_dir}" && git status && echo "\n--- Remote Info ---" && git remote -v && echo "\n--- Log ---" && git log --oneline -5'
            return self.execute_git_command(command)

        return False

    def execute_git_command(self, command):
        '''Execute Git command with smart error handling.'''
        self.print_status(f"Executing: {command}", "🔧")

        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=300)

            if result.stdout:
                print("\n📤 Git Output:")
                print(result.stdout)
            if result.stderr:
                print("📨 Git Messages:")
                print(result.stderr)

            # Check for specific errors and provide solutions
            error_text = (result.stdout + result.stderr).lower()

            if result.returncode == 0:
                self.print_status("✅ Git command executed successfully!", "✅")
                return True

            elif "refusing to merge unrelated histories" in error_text:
                self.print_status("🔍 Detected: Unrelated histories error", "🔍")
                # Extract repo URL if present
                repo_url = None
                if "https://github.com" in command:
                    repo_match = re.search(r'https://github\.com/[^\s]+\.git', command)
                    if repo_match:
                        repo_url = repo_match.group(0)

                git_dir = self.find_git_directory()
                return self.handle_unrelated_histories(git_dir, repo_url)

            elif "authentication" in error_text or "permission denied" in error_text:
                self.print_status("🔐 Authentication issue detected", "🔐")
                self.print_status("💡 Make sure you're logged into GitHub or have SSH keys set up", "💡")

            elif "non-fast-forward" in error_text or "rejected" in error_text:
                self.print_status("🔄 Push rejected - need to pull first", "🔄")
                self.print_status("💡 Try: git pull --allow-unrelated-histories", "💡")

            elif "nothing to commit" in error_text:
                self.print_status("ℹ️ Working directory is clean", "ℹ️")

            else:
                self.print_status(f"⚠️ Command completed with code {result.returncode}", "⚠️")

            return False

        except Exception as e:
            self.print_status(f"❌ Error: {e}", "❌")
            return False

    def execute_simple_git_command(self, user_prompt):
        '''Execute simple Git commands with smart handling.'''
        git_dir = self.find_git_directory()
        self.print_status(f"Using Git directory: {git_dir}", "📁")

        # Clean up the Git command
        command = user_prompt.strip()

        # Handle variations and extract repo URL if provided
        repo_url = None
        if "https://github.com" in command:
            repo_match = re.search(r'https://github\.com/[^\s]+\.git', command)
            if repo_match:
                repo_url = repo_match.group(0)
                # Remove the URL from command for cleaner processing
                command = re.sub(r'https://github\.com/[^\s]+\.git', '', command).strip()

        # Normalize common commands
        if command.lower() == "pull" or command.lower() == "git pull":
            if repo_url:
                command = f"git pull {repo_url}"
            else:
                command = "git pull origin main"
        elif command.lower() == "push" or command.lower() == "git push":
            if repo_url:
                command = f"git push {repo_url} main"
            else:
                command = "git push origin main"
        elif command.lower() == "status" or command.lower() == "git status":
            command = "git status"

        # Execute in the Git directory
        full_command = f'cd "{git_dir}" && {command}'

        print(f"\n{'='*60}")
        print(f"🤖 Executing Git Command:")
        print(full_command)
        print('='*60)

        return self.execute_git_command(full_command)

    def extract_commit_message(self, user_prompt):
        if "second commit" in user_prompt.lower():
            return "second commit"
        elif "third commit" in user_prompt.lower():
            return "third commit"
        return "auto commit"

    def handle_file_request(self, user_prompt):
        '''Handle file/directory requests with smart Git workflow.'''
        # Extract file or directory path
        path_pattern = r'([A-Za-z]:[^\s]+)'
        path_match = re.search(path_pattern, user_prompt)

        if not path_match:
            self.print_status("Could not find path in request", "❌")
            return None

        user_path = Path(path_match.group(1))

        # Determine if it's a file or directory
        if user_path.suffix:  # Has extension = file
            self.print_status(f"Detected FILE: {user_path.name}", "📄")
            directory = user_path.parent

            # Create directory if needed
            directory.mkdir(parents=True, exist_ok=True)

            # Create the file if it doesn't exist
            if not user_path.exists():
                content = f"# {user_path.name}\nprint('Hello from {user_path.name}!')\n# Created at {datetime.datetime.now()}\n"
                user_path.write_text(content)
                self.print_status(f"Created {user_path.name}", "✅")

        else:  # No extension = directory
            self.print_status(f"Detected DIRECTORY: {user_path}", "📁")
            directory = user_path

            # Create directory if needed
            directory.mkdir(parents=True, exist_ok=True)

            # Create a sample file if directory is empty
            if not list(directory.glob('*')):
                sample_file = directory / "main.py"
                sample_file.write_text(f"print('Hello from main.py!')\n# Created at {datetime.datetime.now()}\n")
                self.print_status("Created main.py in empty directory", "✅")

        # Always create a timestamp file
        timestamp = datetime.datetime.now().strftime("%H%M%S")
        timestamp_file = directory / f"updated_{timestamp}.txt"
        timestamp_file.write_text(f"Updated at {datetime.datetime.now()}\n")
        self.print_status("Created timestamp file for commit", "📝")

        return directory

    def smart_git_workflow(self, user_prompt, directory):
        '''Smart Git workflow that handles common issues.'''
        commit_message = self.extract_commit_message(user_prompt)

        # Extract repo URL
        repo_pattern = r'https://github\.com/[^\s]+\.git'
        repo_match = re.search(repo_pattern, user_prompt)

        if not repo_match:
            self.print_status("Could not find GitHub repo URL", "❌")
            return False

        repo_url = repo_match.group(0)

        # Smart workflow with error handling
        commands = [
            f'cd "{directory}"',
            'git add .',
            f'git commit -m "{commit_message}"',
            f'(git remote add origin {repo_url} || git remote set-url origin {repo_url})',
            f'git push {repo_url} main || (git pull {repo_url} --allow-unrelated-histories --no-edit && git push {repo_url} main)'
        ]

        full_command = ' && '.join(commands)

        print(f"\n{'='*70}")
        print("🤖 Smart Git Workflow (handles conflicts automatically):")
        print(full_command)
        print('='*70)

        return self.execute_git_command(full_command)

    def process(self, user_prompt):
        '''Main processing function.'''
        self.print_status(f"Processing: {user_prompt}")

        # Check if it's a simple Git command
        if self.is_simple_git_command(user_prompt):
            self.print_status("Detected simple Git command", "🔧")
            return self.execute_simple_git_command(user_prompt)

        # Otherwise, handle as file/directory request
        directory = self.handle_file_request(user_prompt)
        if directory:
            return self.smart_git_workflow(user_prompt, directory)

def main():
    print("🚀 SMART GIT ERROR HANDLER")
    print("🧠 Handles unrelated histories, conflicts, and more!")
    print("=" * 60)

    automation = SmartGitHandler()
    automation.print_status("Ready! Includes smart error handling", "✅")

    print("\n💡 Features:")
    print("• Fixes 'unrelated histories' automatically")
    print("• Handles authentication and push conflicts")
    print("• Smart Git commands with error recovery")
    print("• Interactive solutions for complex issues")

    if not sys.stdin.isatty():
        user_input = sys.stdin.read().strip()
        if user_input:
            automation.process(user_input)
        return

    while True:
        try:
            user_prompt = input("\n📝 You: ")
            if user_prompt.lower() in ['exit', 'quit', 'q']:
                automation.print_status("Goodbye!", "👋")
                break

            if user_prompt.strip():
                automation.process(user_prompt)

        except KeyboardInterrupt:
            automation.print_status("\nGoodbye!", "👋")
            break

if __name__ == "__main__":
    main()
