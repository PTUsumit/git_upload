
import google.generativeai as genai
import subprocess
import re
import os
import sys
import datetime
from pathlib import Path

genai.configure(api_key="AIzaSyCHXgSvYdME8E7ECMWNHlOX98tZWm3nTPc")
model = genai.GenerativeModel('gemini-2.0-flash-exp')

class SimpleGitAutomation:
    def print_status(self, message, symbol="🚀"):
        print(f"{symbol} {message}")

    def extract_commit_message(self, user_prompt):
        if "second commit" in user_prompt.lower():
            return "second commit"
        return "auto commit"

    def handle_user_request(self, user_prompt):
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
                content = f"# {user_path.name}\nprint('Hello from {user_path.name}!')\n"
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
                sample_file.write_text("print('Hello from main.py!')\n")
                self.print_status("Created main.py in empty directory", "✅")

        # Always create a timestamp file so we have something to commit
        timestamp = datetime.datetime.now().strftime("%H%M%S")
        timestamp_file = directory / f"updated_{timestamp}.txt"
        timestamp_file.write_text(f"Updated at {datetime.datetime.now()}\n")
        self.print_status("Created timestamp file for commit", "📝")

        return directory

    def generate_and_execute(self, user_prompt, directory):
        commit_message = self.extract_commit_message(user_prompt)

        # Extract repo URL
        repo_pattern = r'https://github\.com/[^\s]+\.git'
        repo_match = re.search(repo_pattern, user_prompt)

        if not repo_match:
            self.print_status("Could not find GitHub repo URL", "❌")
            return False

        repo_url = repo_match.group(0)

        # Create Git command
        command = f'cd "{directory}" && git add . && git commit -m "{commit_message}" && (git remote add origin {repo_url} || git remote set-url origin {repo_url}) && git push -u origin main'

        print(f"\n{'='*60}")
        print("🤖 Generated Command:")
        print(command)
        print('='*60)

        # Execute
        self.print_status("Executing Git command...", "🚀")

        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=300)

            if result.stdout:
                print("\n📤 Output:", result.stdout)
            if result.stderr:
                print("📨 Messages:", result.stderr)

            if result.returncode == 0:
                self.print_status("🎉 SUCCESS! Files pushed to GitHub!", "✅")
                return True
            else:
                self.print_status(f"Command completed with code {result.returncode}", "⚠️")
                return False

        except Exception as e:
            self.print_status(f"Error: {e}", "❌")
            return False

    def process(self, user_prompt):
        self.print_status(f"Processing: {user_prompt}")

        directory = self.handle_user_request(user_prompt)
        if directory:
            self.generate_and_execute(user_prompt, directory)

def main():
    print("🚀 SIMPLE GIT AUTOMATION")
    print("📄 Fixed file vs directory handling!")
    print("=" * 45)

    automation = SimpleGitAutomation()
    automation.print_status("Ready! No more path confusion", "✅")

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
