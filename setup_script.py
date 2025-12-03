#!/usr/bin/env python3
"""
Snowflake Data Export Utility - Setup Script
Automated setup and configuration helper
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
from typing import List, Tuple, Optional


class SetupHelper:
    """Helper class for setting up the Snowflake export utility"""
    
    def __init__(self):
        self.project_dir = Path.cwd()
        self.keys_dir = self.project_dir / "keys"
        self.env_file = self.project_dir / ".env"
        self.requirements_file = self.project_dir / "requirements.txt"
        
    def print_header(self, title: str):
        """Print formatted header"""
        print("\n" + "=" * 60)
        print(f" {title}")
        print("=" * 60)
    
    def print_step(self, step: str, status: str = ""):
        """Print formatted step"""
        if status:
            print(f"[{status}] {step}")
        else:
            print(f"• {step}")
    
    def run_command(self, command: List[str], description: str) -> Tuple[bool, str]:
        """Run a system command and return success status and output"""
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=True
            )
            return True, result.stdout.strip()
        except subprocess.CalledProcessError as e:
            return False, e.stderr.strip()
        except FileNotFoundError:
            return False, f"Command not found: {command[0]}"
    
    def check_python_version(self) -> bool:
        """Check if Python version is compatible"""
        self.print_step("Checking Python version...")
        
        if sys.version_info < (3, 8):
            self.print_step(f"Python {sys.version_info.major}.{sys.version_info.minor} detected", "ERROR")
            self.print_step("Python 3.8 or higher is required", "ERROR")
            return False
        
        self.print_step(f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} detected", "OK")
        return True
    
    def check_openssl(self) -> bool:
        """Check if OpenSSL is available"""
        self.print_step("Checking OpenSSL availability...")
        
        success, output = self.run_command(["openssl", "version"], "Check OpenSSL")
        if success:
            self.print_step(f"OpenSSL found: {output}", "OK")
            return True
        else:
            self.print_step("OpenSSL not found - required for key generation", "ERROR")
            return False
    
    def install_dependencies(self) -> bool:
        """Install Python dependencies"""
        self.print_step("Installing Python dependencies...")
        
        if not self.requirements_file.exists():
            self.print_step("requirements.txt not found", "ERROR")
            return False
        
        success, output = self.run_command([
            sys.executable, "-m", "pip", "install", "-r", str(self.requirements_file)
        ], "Install dependencies")
        
        if success:
            self.print_step("Dependencies installed successfully", "OK")
            return True
        else:
            self.print_step(f"Failed to install dependencies: {output}", "ERROR")
            return False
    
    def create_keys_directory(self) -> bool:
        """Create keys directory with proper permissions"""
        self.print_step("Creating keys directory...")
        
        try:
            self.keys_dir.mkdir(exist_ok=True)
            
            # Set secure permissions on Unix-like systems
            if os.name != 'nt':
                os.chmod(self.keys_dir, 0o700)
            
            self.print_step(f"Keys directory created: {self.keys_dir}", "OK")
            return True
        except Exception as e:
            self.print_step(f"Failed to create keys directory: {e}", "ERROR")
            return False
    
    def generate_rsa_keys(self) -> bool:
        """Generate RSA key pair for Snowflake authentication"""
        self.print_step("Generating RSA key pair...")
        
        private_key_path = self.keys_dir / "snowflake_private_key.p8"
        public_key_path = self.keys_dir / "snowflake_public_key.pub"
        
        # Check if keys already exist
        if private_key_path.exists():
            response = input(f"Private key already exists at {private_key_path}. Overwrite? (y/N): ")
            if response.lower() != 'y':
                self.print_step("Skipping key generation", "SKIP")
                return True
        
        # Generate private key
        success, output = self.run_command([
            "openssl", "genrsa", "2048"
        ], "Generate RSA private key")
        
        if not success:
            self.print_step(f"Failed to generate private key: {output}", "ERROR")
            return False
        
        # Convert to PKCS#8 format
        process = subprocess.Popen([
            "openssl", "pkcs8", "-topk8", "-inform", "PEM", 
            "-outform", "PEM", "-nocrypt"
        ], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        private_key_pem, error = process.communicate(input=output)
        
        if process.returncode != 0:
            self.print_step(f"Failed to convert private key: {error}", "ERROR")
            return False
        
        # Save private key
        try:
            with open(private_key_path, 'w') as f:
                f.write(private_key_pem)
            
            # Set secure permissions
            if os.name != 'nt':
                os.chmod(private_key_path, 0o600)
            
            self.print_step(f"Private key saved: {private_key_path}", "OK")
        except Exception as e:
            self.print_step(f"Failed to save private key: {e}", "ERROR")
            return False
        
        # Generate public key
        success, public_key_pem = self.run_command([
            "openssl", "rsa", "-in", str(private_key_path), "-pubout"
        ], "Generate public key")
        
        if not success:
            self.print_step(f"Failed to generate public key: {public_key_pem}", "ERROR")
            return False
        
        # Save public key
        try:
            with open(public_key_path, 'w') as f:
                f.write(public_key_pem)
            
            self.print_step(f"Public key saved: {public_key_path}", "OK")
        except Exception as e:
            self.print_step(f"Failed to save public key: {e}", "ERROR")
            return False
        
        return True
    
    def create_env_file(self) -> bool:
        """Create .env file from template"""
        self.print_step("Creating environment configuration file...")
        
        env_template = self.project_dir / ".env.template"
        
        if not env_template.exists():
            self.print_step(".env.template not found", "ERROR")
            return False
        
        if self.env_file.exists():
            response = input(f".env file already exists. Overwrite? (y/N): ")
            if response.lower() != 'y':
                self.print_step("Skipping .env file creation", "SKIP")
                return True
        
        try:
            shutil.copy2(env_template, self.env_file)
            self.print_step(f"Environment file created: {self.env_file}", "OK")
            return True
        except Exception as e:
            self.print_step(f"Failed to create .env file: {e}", "ERROR")
            return False
    
    def display_public_key(self) -> bool:
        """Display public key content for Snowflake configuration"""
        public_key_path = self.keys_dir / "snowflake_public_key.pub"
        
        if not public_key_path.exists():
            self.print_step("Public key not found", "ERROR")
            return False
        
        try:
            with open(public_key_path, 'r') as f:
                content = f.read()
            
            # Extract key content (remove headers)
            lines = content.strip().split('\n')
            key_content = ''.join(line for line in lines if not line.startswith('-----'))
            
            self.print_header("SNOWFLAKE PUBLIC KEY CONFIGURATION")
            print("Copy the following public key content and add it to your Snowflake user:")
            print()
            print("SQL Command:")
            print(f"ALTER USER your_username SET RSA_PUBLIC_KEY='{key_content}';")
            print()
            print("Public Key Content:")
            print(key_content)
            print()
            
            return True
        except Exception as e:
            self.print_step(f"Failed to read public key: {e}", "ERROR")
            return False
    
    def display_next_steps(self):
        """Display next steps for user"""
        self.print_header("NEXT STEPS")
        print("1. Configure your Snowflake connection:")
        print(f"   • Edit {self.env_file}")
        print("   • Set your Snowflake account, user, database, and warehouse")
        print()
        print("2. Add the public key to your Snowflake user (see above)")
        print()
        print("3. Test the configuration:")
        print("   python example_usage.py")
        print("   (Choose option 5 for environment validation)")
        print()
        print("4. Run your first export:")
        print("   python snowflake_exporter.py")
        print()
        print("For detailed instructions, see:")
        print("• DEPLOYMENT_GUIDE.md - Complete deployment instructions")
        print("• USER_GUIDE.md - Usage guide and examples")
        print("• CONFIGURATION_GUIDE.md - Advanced configuration options")
    
    def run_setup(self) -> bool:
        """Run the complete setup process"""
        self.print_header("SNOWFLAKE DATA EXPORT UTILITY SETUP")
        
        # Check prerequisites
        if not self.check_python_version():
            return False
        
        if not self.check_openssl():
            return False
        
        # Install dependencies
        if not self.install_dependencies():
            return False
        
        # Create keys directory
        if not self.create_keys_directory():
            return False
        
        # Generate RSA keys
        if not self.generate_rsa_keys():
            return False
        
        # Create environment file
        if not self.create_env_file():
            return False
        
        # Display public key
        if not self.display_public_key():
            return False
        
        # Display next steps
        self.display_next_steps()
        
        self.print_header("SETUP COMPLETED SUCCESSFULLY")
        return True


def main():
    """Main setup function"""
    setup = SetupHelper()
    
    try:
        success = setup.run_setup()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nSetup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error during setup: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
