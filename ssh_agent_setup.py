
import subprocess
import os
import sys
import time

def print_step(step_num, description):
    '''Print formatted step information.'''
    print(f"\n{'='*60}")
    print(f"STEP {step_num}: {description}")
    print('='*60)

def run_command(command, shell="powershell", admin=False):
    '''Execute a command and return result.'''
    try:
        if shell == "powershell":
            if admin:
                print(f"⚠️  Run this command as Administrator in PowerShell:")
                print(f"   {command}")
                return None
            else:
                result = subprocess.run(
                    ["powershell", "-Command", command],
                    capture_output=True, text=True, timeout=30
                )
        else:  # Git Bash
            result = subprocess.run(
                ["C:/Program Files/Git/bin/bash.exe", "-c", command],
                capture_output=True, text=True, timeout=30
            )

        print(f"Command: {command}")
        if result.stdout:
            print(f"Output: {result.stdout.strip()}")
        if result.stderr:
            print(f"Error: {result.stderr.strip()}")

        return result.returncode == 0
    except Exception as e:
        print(f"❌ Error running command: {e}")
        return False

def check_openssh_installed():
    '''Check if OpenSSH is installed on Windows.'''
    print("🔍 Checking OpenSSH installation...")

    result = subprocess.run(
        ["powershell", "-Command", "Get-WindowsCapability -Online | Where-Object Name -like 'OpenSSH*'"],
        capture_output=True, text=True
    )

    if "OpenSSH.Client" in result.stdout:
        print("✅ OpenSSH Client found")
        return True
    else:
        print("❌ OpenSSH Client not found")
        return False

def setup_ssh_agent_service():
    '''Setup SSH agent as a Windows service.'''
    print_step(1, "Setting up SSH Agent Service")

    print("This requires Administrator privileges...")
    print("\n📋 Manual Steps (Run as Administrator in PowerShell):")
    print("1. Get-Service ssh-agent | Set-Service -StartupType Automatic")
    print("2. Start-Service ssh-agent")
    print("3. Get-Service ssh-agent  # Verify it's running")

    # Try to check current status
    try:
        result = subprocess.run(
            ["powershell", "-Command", "Get-Service ssh-agent | Select-Object Status, StartType"],
            capture_output=True, text=True
        )
        print(f"\nCurrent SSH Agent Status:\n{result.stdout}")
    except:
        print("⚠️  Could not check SSH agent status")

def generate_ssh_key():
    '''Generate SSH key pair.'''
    print_step(2, "Generate SSH Key Pair")

    ssh_dir = os.path.expanduser("~/.ssh")
    if not os.path.exists(ssh_dir):
        os.makedirs(ssh_dir)
        print(f"✅ Created .ssh directory: {ssh_dir}")

    key_path = os.path.join(ssh_dir, "id_ed25519")

    if os.path.exists(key_path):
        print(f"⚠️  SSH key already exists at: {key_path}")
        choice = input("Do you want to generate a new key? (y/N): ").lower()
        if choice != 'y':
            return key_path

    email = input("Enter your GitHub email: ").strip()
    if not email:
        email = "your_email@example.com"

    print(f"\n🔑 Generating SSH key pair...")
    print(f"Command to run in Git Bash:")
    print(f'ssh-keygen -t ed25519 -C "{email}" -f ~/.ssh/id_ed25519')

    # Try to generate automatically
    try:
        result = subprocess.run([
            "C:/Program Files/Git/bin/bash.exe", "-c", 
            f'ssh-keygen -t ed25519 -C "{email}" -f ~/.ssh/id_ed25519 -N ""'
        ], capture_output=True, text=True, timeout=30)

        if result.returncode == 0:
            print("✅ SSH key generated successfully!")
        else:
            print("❌ Automatic generation failed. Please run manually.")
    except:
        print("❌ Could not generate key automatically. Please run the command manually in Git Bash.")

    return key_path

def setup_ssh_config():
    '''Create SSH config file.'''
    print_step(3, "Setup SSH Configuration")

    ssh_config_path = os.path.expanduser("~/.ssh/config")

    config_content = '''Host github.com
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519
    AddKeysToAgent yes
'''

    try:
        with open(ssh_config_path, 'w') as f:
            f.write(config_content)
        print(f"✅ SSH config created at: {ssh_config_path}")
        print("Config contents:")
        print(config_content)
    except Exception as e:
        print(f"❌ Could not create SSH config: {e}")

def setup_git_bash_auto_ssh():
    '''Setup Git Bash to auto-start SSH agent.'''
    print_step(4, "Setup Git Bash Auto SSH Agent")

    bashrc_path = os.path.expanduser("~/.bashrc")
    bash_profile_path = os.path.expanduser("~/.bash_profile")

    # Create .bash_profile
    bash_profile_content = '''# Source bashrc if it exists
if [ -f ~/.bashrc ]; then
    . ~/.bashrc
fi
'''

    # Create .bashrc with SSH agent startup
    bashrc_content = '''
# SSH Agent Auto-Start
#----------------------------

SSH_ENV="$HOME/.ssh/environment"

function run_ssh_env {
    . "${SSH_ENV}" > /dev/null
}

function start_ssh_agent {
    echo "🚀 Initializing SSH agent..."
    ssh-agent | sed 's/^echo/#echo/' > "${SSH_ENV}"
    echo "✅ SSH agent started"
    chmod 600 "${SSH_ENV}"

    run_ssh_env;

    # Add your SSH key
    if [ -f ~/.ssh/id_ed25519 ]; then
        ssh-add ~/.ssh/id_ed25519
        echo "🔑 SSH key added to agent"
    fi
}

# Check if SSH agent is running
if [ -f "${SSH_ENV}" ]; then
    run_ssh_env;
    ps -ef | grep ${SSH_AGENT_PID} | grep ssh-agent$ > /dev/null || {
        start_ssh_agent;
    }
else
    start_ssh_agent;
fi
'''

    try:
        # Write bash profile
        with open(bash_profile_path, 'w') as f:
            f.write(bash_profile_content)
        print(f"✅ Created {bash_profile_path}")

        # Write bashrc
        with open(bashrc_path, 'w') as f:
            f.write(bashrc_content)
        print(f"✅ Created {bashrc_path}")

        print("\n🎉 Git Bash will now auto-start SSH agent!")

    except Exception as e:
        print(f"❌ Could not create bash files: {e}")

def main():
    '''Main setup workflow.'''
    print("🚀 SSH AGENT SETUP FOR AUTOMATED GIT OPERATIONS")
    print("="*60)
    print("This script will guide you through setting up SSH agent")
    print("for seamless GitHub authentication in your Git pusher.")

    # Check prerequisites
    if not check_openssh_installed():
        print("\n❌ OpenSSH not found. Please install it first:")
        print("Settings > Apps > Optional Features > Add Feature > OpenSSH Client")
        return

    # Setup steps
    setup_ssh_agent_service()

    key_path = generate_ssh_key()
    setup_ssh_config()
    setup_git_bash_auto_ssh()

    print("\n🎉 BASIC SSH SETUP COMPLETE!")
    print("\nNext steps:")
    print("1. Run the admin PowerShell commands shown above")
    print("2. Add your SSH public key to GitHub")
    print("3. Test with: ssh -T git@github.com")

if __name__ == "__main__":
    main()
