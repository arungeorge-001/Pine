"""
Setup Checker - Verifies your project configuration
Run this before starting the server to ensure everything is configured correctly
"""
import sys
from pathlib import Path


def check_setup():
    """Check if the project is properly configured"""
    print("\n" + "="*60)
    print("  Study Material Generator - Setup Checker")
    print("="*60 + "\n")

    issues = []
    warnings = []

    # Check 1: Current directory
    print("1. Checking current directory...")
    current_dir = Path.cwd()
    print(f"   Current: {current_dir}")

    if (current_dir / "app" / "main.py").exists():
        print("   ✅ Running from project root")
    elif (current_dir / "main.py").exists():
        print("   ❌ ERROR: Running from app folder")
        print("      Please run: cd ..")
        issues.append("Wrong directory")
    else:
        print("   ❌ ERROR: Unknown location")
        print(f"      Expected to find app/main.py from {current_dir}")
        issues.append("Unknown directory")

    # Check 2: Virtual environment
    print("\n2. Checking virtual environment...")
    venv_locations = [
        current_dir / ".venv",
        current_dir / "venv",
        current_dir / "app" / ".venv",
        current_dir / "app" / "venv",
    ]

    venv_found = False
    for venv_path in venv_locations:
        if venv_path.exists():
            print(f"   ✅ Found at: {venv_path}")
            venv_found = True

            # Check if activated
            if sys.prefix != sys.base_prefix:
                print("   ✅ Virtual environment is ACTIVATED")
            else:
                print("   ⚠️  Virtual environment exists but NOT activated")
                print(f"      Run: {venv_path}\\Scripts\\activate")
                warnings.append("Virtual environment not activated")
            break

    if not venv_found:
        print("   ❌ No virtual environment found")
        print("      Create one: python -m venv .venv")
        issues.append("No virtual environment")

    # Check 3: Dependencies
    print("\n3. Checking dependencies...")
    try:
        import fastapi
        import uvicorn
        import pydantic
        print("   ✅ FastAPI and core dependencies installed")
    except ImportError as e:
        print(f"   ❌ Missing dependencies: {e}")
        print("      Run: pip install -r requirements.txt")
        issues.append("Missing dependencies")

    try:
        from pinecone import Pinecone
        print("   ✅ Pinecone client installed")
    except ImportError:
        print("   ❌ Pinecone client not installed")
        issues.append("Missing Pinecone")

    try:
        from anthropic import Anthropic
        print("   ✅ Anthropic client installed")
    except ImportError:
        print("   ⚠️  Anthropic client not installed (only needed if using Claude)")
        warnings.append("Anthropic not installed")

    try:
        from openai import OpenAI
        print("   ✅ OpenAI client installed")
    except ImportError:
        print("   ⚠️  OpenAI client not installed (only needed if using GPT)")
        warnings.append("OpenAI not installed")

    # Check 4: .env file
    print("\n4. Checking .env file...")
    env_locations = [
        current_dir / ".env",
        current_dir / "app" / ".env",
    ]

    env_found = False
    env_path = None
    for env_location in env_locations:
        if env_location.exists():
            print(f"   ✅ Found at: {env_location}")
            env_found = True
            env_path = env_location
            break

    if not env_found:
        print("   ❌ .env file not found")
        print("      Create one: copy .env.example .env")
        issues.append("Missing .env file")
    else:
        # Check .env contents
        print("\n5. Checking .env configuration...")
        try:
            from app.config import settings

            # Check AI provider
            print(f"   AI Provider: {settings.ai_provider}")

            # Check Pinecone
            if settings.pinecone_api_key:
                masked_key = settings.pinecone_api_key[:8] + "..." + settings.pinecone_api_key[-4:]
                print(f"   ✅ Pinecone API Key: {masked_key}")
            else:
                print("   ❌ Pinecone API Key: NOT SET")
                issues.append("Missing Pinecone API key")

            if settings.pinecone_environment:
                print(f"   📌 Pinecone Environment: {settings.pinecone_environment}")
            else:
                print("   📌 Pinecone Environment: Empty (serverless mode)")

            # Check AI provider key
            if settings.ai_provider == "anthropic":
                if settings.anthropic_api_key:
                    masked_key = settings.anthropic_api_key[:8] + "..." + settings.anthropic_api_key[-4:]
                    print(f"   ✅ Anthropic API Key: {masked_key}")
                else:
                    print("   ❌ Anthropic API Key: NOT SET")
                    issues.append("Missing Anthropic API key")
            elif settings.ai_provider == "openai":
                if settings.openai_api_key:
                    masked_key = settings.openai_api_key[:8] + "..." + settings.openai_api_key[-4:]
                    print(f"   ✅ OpenAI API Key: {masked_key}")
                else:
                    print("   ❌ OpenAI API Key: NOT SET")
                    issues.append("Missing OpenAI API key")

        except Exception as e:
            print(f"   ❌ Error loading config: {e}")
            issues.append("Config load error")

    # Check 6: Logs directory
    print("\n6. Checking logs directory...")
    logs_dir = current_dir / "logs"
    if logs_dir.exists():
        print(f"   ✅ Logs directory exists: {logs_dir}")
    else:
        print(f"   ⚠️  Logs directory missing (will be created automatically)")
        print(f"      Or create manually: mkdir logs")
        warnings.append("Logs directory missing")

    # Check 7: Project structure
    print("\n7. Checking project structure...")
    required_files = [
        "app/main.py",
        "app/config.py",
        "app/services/document_processor.py",
        "app/services/vector_store.py",
        "app/services/ai_generator.py",
        "requirements.txt",
    ]

    structure_ok = True
    for file_path in required_files:
        full_path = current_dir / file_path
        if full_path.exists():
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path} - MISSING")
            structure_ok = False

    if not structure_ok:
        issues.append("Incomplete project structure")

    # Summary
    print("\n" + "="*60)
    print("  SUMMARY")
    print("="*60 + "\n")

    if issues:
        print("❌ ISSUES FOUND:")
        for i, issue in enumerate(issues, 1):
            print(f"   {i}. {issue}")
        print("\n   Please fix these issues before running the server.")
        return False
    elif warnings:
        print("⚠️  WARNINGS:")
        for i, warning in enumerate(warnings, 1):
            print(f"   {i}. {warning}")
        print("\n   ✅ You can proceed, but review warnings above.")
        print("\n   To start the server, run:")
        print("   python -m app.main")
        return True
    else:
        print("✅ ALL CHECKS PASSED!")
        print("\n   Your setup is ready. To start the server, run:")
        print("   python -m app.main")
        print("\n   API docs will be at: http://localhost:8000/docs")
        return True


if __name__ == "__main__":
    try:
        success = check_setup()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nSetup check cancelled.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
