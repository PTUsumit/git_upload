
import google.generativeai as genai
import subprocess
import re
import os
import sys
import time
import json
from pathlib import Path

genai.configure(api_key="AIzaSyCHXgSvYdME8E7ECMWNHlOX98tZWm3nTPc")
model = genai.GenerativeModel('gemini-2.0-flash-exp')

class GitAutomation:
    def __init__(self):
        self.ssh_dir = Path.home() / ".ssh"
        self.config_file = Path.home() / ".git_automation_config.json"
        self.load_config()
        self.ssh_env_vars = {}

    def load_config(self):
        """Load or create automation config."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    self.config = json.load(f)
            except:
                self.config = self.default_config()
        else:
            self.config = self.default_config()
            self.save_config()

    def default_config(self):
        return {
            "ssh_setup_complete": False,
            "github_username": "",
            "default_email": "",
            "ssh_agent_running": False
        }

    def save_config(self):
        """Save automation config."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except:
            pass

    def print_status(self, message, status="info"):
        """Print colored status messages."""
        symbols = {
            "info": "ℹ️",
            "success": "✅", 
            "warning": "⚠️",
            "error": "❌",
            "debug": "🔍"
        }
        print(f"{symbols.get(status, 'ℹ️')} {message}")

    def run_bash_command(self, command, timeout=60, show_output=False):
        """Run bash command with detailed error reporting."""
        try:
            env = os.environ.copy()
            env.update(self.ssh_env_vars)

            self.print_status(f"Running: {command}", "debug")

            result = subprocess.run(
                ["C:/Program Files/Git/bin/bash.exe", "-c", command],
                capture_output=True,
                text=True,
                timeout=timeout,
                env=env
            )

            if show_output:
                if result.stdout:
                    print(f"Output: {result.stdout}")
                if result.stderr:
                    print(f"Error: {result.stderr}")

            return result
        except subprocess.TimeoutExpired:
            self.print_status(f"Command timed out: {command}", "error")
            return None
        except Exception as e:
            self.print_status(f"Command error: {e}", "error")
            return None

    def check_ssh_key_exists(self):
        """Check if SSH key exists."""
        key_files = [
            self.ssh_dir / "id_ed25519",
            self.ssh_dir / "id_rsa"
        ]

        for key_file in key_files:
            if key_file.exists():
                self.print_status(f"Found SSH key: {key_file}", "success")
                return key_file

        self.print_status("No SSH keys found", "warning")
        return None

    def generate_ssh_key(self):
        """Generate SSH key pair with better error handling."""
        self.print_status("Creating SSH key...")

        # Ensure SSH directory exists
        self.ssh_dir.mkdir(mode=0o700, exist_ok=True)

        # Get email
        email = self.config.get("default_email")
        if not email:
            email = input("Enter your email for SSH key: ").strip()
            if email:
                self.config["default_email"] = email
                self.save_config()
            else:
                email = "user@example.com"

        key_path = self.ssh_dir / "id_ed25519"

        # Generate key with verbose output
        command = f'ssh-keygen -t ed25519 -C "{email}" -f "{key_path}" -N ""'
        result = self.run_bash_command(command, show_output=True)

        if result and result.returncode == 0:
            self.print_status("SSH key generated successfully", "success")
            return key_path
        else:
            self.print_status("Failed to generate SSH key", "error")
            if result:
                print(f"Error details: {result.stderr}")
            return None

    def start_ssh_agent(self):
        """Start SSH agent with detailed logging."""
        self.print_status("Starting SSH agent...")

        # Kill any existing agents first
        self.run_bash_command("pkill ssh-agent", show_output=False)

        # Start new agent
        result = self.run_bash_command('ssh-agent -s', show_output=True)

        if result and result.returncode == 0:
            # Parse SSH agent output
            for line in result.stdout.split('\n'):
                if 'SSH_AUTH_SOCK=' in line:
                    sock = line.split('=')[1].split(';')[0]
                    self.ssh_env_vars['SSH_AUTH_SOCK'] = sock
                    self.print_status(f"SSH_AUTH_SOCK set to: {sock}", "debug")
                elif 'SSH_AGENT_PID=' in line:
                    pid = line.split('=')[1].split(';')[0]
                    self.ssh_env_vars['SSH_AGENT_PID'] = pid
                    self.print_status(f"SSH_AGENT_PID set to: {pid}", "debug")

            self.print_status("SSH agent started successfully", "success")
            return True
        else:
            self.print_status("Failed to start SSH agent", "error")
            return False

    def load_ssh_key(self, key_path):
        """Load SSH key into agent with detailed error handling."""
        self.print_status(f"Loading SSH key: {key_path}")

        # Make sure key file has correct permissions
        os.chmod(key_path, 0o600)

        # Load key
        command = f'ssh-add "{key_path}"'
        result = self.run_bash_command(command, show_output=True)

        if result and result.returncode == 0:
            self.print_status("SSH key loaded successfully", "success")
            return True
        else:
            self.print_status("Failed to load SSH key", "error")
            if result:
                print(f"ssh-add error: {result.stderr}")
            return False

    def test_ssh_agent_status(self):
        """Test if SSH agent is working."""
        self.print_status("Testing SSH agent status...")

        result = self.run_bash_command("ssh-add -l", show_output=True)

        if result:
            if result.returncode == 0:
                self.print_status("SSH agent is working with loaded keys", "success")
                return True
            elif result.returncode == 1:
                self.print_status("SSH agent is running but no keys loaded", "warning")
                return False
            else:
                self.print_status("SSH agent not accessible", "error")
                return False
        return False

    def ensure_ssh_setup(self):
        """Complete SSH setup process."""
        self.print_status("Checking SSH setup...")

        # Step 1: Check if SSH key exists
        key_path = self.check_ssh_key_exists()
        if not key_path:
            key_path = self.generate_ssh_key()
            if not key_path:
                return False

        # Step 2: Start SSH agent
        if not self.start_ssh_agent():
            return False

        # Step 3: Load SSH key
        if not self.load_ssh_key(key_path):
            return False

        # Step 4: Test agent status
        if not self.test_ssh_agent_status():
            return False

        # Step 5: Test GitHub connection if first time
        if not self.config.get("ssh_setup_complete"):
            return self.test_github_connection()

        self.print_status("SSH setup complete and ready", "success")
        return True

    def test_github_connection(self):
        """Test connection to GitHub."""
        self.print_status("Testing GitHub SSH connection...")

        # Show public key for GitHub setup
        key_files = [self.ssh_dir / "id_ed25519.pub", self.ssh_dir / "id_rsa.pub"]

        for pub_key_file in key_files:
            if pub_key_file.exists():
                try:
                    with open(pub_key_file, 'r') as f:
                        public_key = f.read().strip()

                    print("\n" + "=" * 70)
                    self.print_status("COPY THIS SSH PUBLIC KEY TO GITHUB:")
                    print("=" * 70)
                    print(public_key)
                    print("=" * 70)
                    print("\n📋 Steps:")
                    print("1. Copy the key above (Ctrl+A, Ctrl+C)")
                    print("2. Go to: https://github.com/settings/keys")
                    print("3. Click 'New SSH key'")
                    print("4. Paste the key and give it a title")
                    print("5. Click 'Add SSH key'")

                    input("\nPress Enter after adding the key to GitHub...")
                    break
                except Exception as e:
                    self.print_status(f"Could not read public key: {e}", "error")

        # Test the connection
        result = self.run_bash_command("ssh -o StrictHostKeyChecking=no -T git@github.com", timeout=20, show_output=True)

        if result:
            output = (result.stderr + result.stdout).lower()
            if "successfully authenticated" in output:
                self.print_status("GitHub SSH connection successful!", "success")
                self.config["ssh_setup_complete"] = True
                self.save_config()
                return True
            elif "permission denied" in output:
                self.print_status("Permission denied - SSH key not added to GitHub", "error")
                print("\nPlease make sure you:")
                print("1. Copied the ENTIRE public key (including ssh-ed25519 and email)")
                print("2. Added it to your GitHub account")
                print("3. Saved the key in GitHub")

        return False

    def windows_to_bash_path(self, path):
        """Convert Windows path to bash path."""
        path = path.replace("\\", "/")
        if ":" in path:
            drive, rest = path.split(":", 1)
            return f"/{drive.lower()}{rest}"
        return path

    def convert_cd_paths(self, commands):
        """Convert Windows paths in cd commands."""
        parts = []
        for part in commands.split("&&"):
            part = part.strip()
            if part.startswith("cd "):
                raw_path = part[3:].strip()
                part = f"cd {self.windows_to_bash_path(raw_path)}"
            parts.append(part)
        return " && ".join(parts)

    def fix_remote_origin(self, commands):
        """Fix remote origin if it already exists."""
        try:
            result = self.run_bash_command("git remote", timeout=10)
            if result and result.returncode == 0 and "origin" in result.stdout:
                commands = commands.replace("git remote add origin", "git remote set-url origin")
        except:
            pass
        return commands

    def generate_git_commands(self, user_prompt):
        """Generate Git commands using AI."""
        system_rule = """You are a Git command generator for Git Bash on Windows.

Rules:
- Always output a single chained Bash command using '&&'.
- Always write 'cd' with the Windows path exactly as given (e.g., cd D:\\cli\\project).  
- Always use SSH format for remotes: git@github.com:<username>/<repo>.git
- Never output explanations, only commands.
- If user mentions a specific file, include it in git add command.

Example:
cd D:\\cli\\project && git add test.ipynb && git commit -m "second commit" && git branch -M main && git remote add origin git@github.com:PTUsumit/git_upload.git && git push -u origin main"""

        try:
            response = model.generate_content(f"System: {system_rule}\nUser: {user_prompt}")
            return response.text.strip()
        except Exception as e:
            self.print_status(f"AI generation failed: {e}", "error")
            return None

    def execute_git_commands(self, commands):
        """Execute Git commands."""
        self.print_status("Executing Git operations...")

        # Process commands
        commands = self.convert_cd_paths(commands)
        commands = self.fix_remote_origin(commands)

        print(f"\n{'='*60}")
        self.print_status(f"Running: {commands}")
        print(f"{'='*60}")

        # Execute with SSH environment
        result = self.run_bash_command(commands, timeout=120, show_output=True)

        if result and result.returncode == 0:
            self.print_status("Git operations completed successfully!", "success")
            return True
        else:
            self.print_status("Git operations failed", "error")
            if result:
                print(f"Git error: {result.stderr}")
            return False

    def process_request(self, user_prompt):
        """Process user request."""
        self.print_status(f"Processing: {user_prompt}")

        # Ensure SSH is set up
        if not self.ensure_ssh_setup():
            self.print_status("SSH setup failed - cannot proceed", "error")
            return False

        # Generate Git commands
        commands = self.generate_git_commands(user_prompt)
        if not commands:
            return False

        # Execute commands
        return self.execute_git_commands(commands)

def main():
    """Main function."""
    print("🚀 ROBUST GIT AUTOMATION")
    print("🔧 With detailed SSH debugging")
    print("=" * 50)

    automation = GitAutomation()

    # Handle piped input
    if not sys.stdin.isatty():
        user_input = sys.stdin.read().strip()
        if user_input:
            automation.process_request(user_input)
        return

    # Interactive mode
    automation.print_status("Ready for Git operations!", "success")
    print("\n💡 Usage:")
    print("• Type your Git requests naturally")
    print("• SSH setup handled automatically with detailed logging")
    print("• Type 'exit' to quit")

    while True:
        try:
            user_prompt = input("\n📝 You: ")
            if user_prompt.lower() in ['exit', 'quit', 'q']:
                automation.print_status("Goodbye!")
                break

            if user_prompt.strip():
                automation.process_request(user_prompt)

        except KeyboardInterrupt:
            automation.print_status("\nGoodbye!")
            break

if __name__ == "__main__":
    main()
