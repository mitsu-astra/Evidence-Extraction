"""
Quick Setup Script — Get Started with FREE Cloud LLM in 2 Minutes
═══════════════════════════════════════════════════════════════════

This script helps you configure a FREE cloud LLM provider (no local hosting needed).

Recommended: Groq (FREE + SUPER FAST)
Alternative: OpenAI (Reliable + $7/month)
"""

import os
import sys


def test_api_key(provider_name, api_key, base_url, model):
    """Test if API key works"""
    try:
        from rag_engine import configure_llm
        from openai import OpenAI
        
        print(f"\n[*] Testing {provider_name} API key...")
        
        # Quick test
        client = OpenAI(api_key=api_key, base_url=base_url) if base_url else OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Say 'OK' if this works"}],
            max_tokens=5
        )
        
        print(f"[SUCCESS] {provider_name} API key is valid!")
        print(f"   Response: {response.choices[0].message.content}")
        return True
        
    except Exception as e:
        print(f"[FAILURE] {provider_name} API key test failed: {e}")
        return False


def setup_groq():
    """Setup Groq (FREE tier)"""
    print("\n" + "="*70)
    print("   Option 1: Groq (Recommended — FREE + FASTEST)")
    print("="*70)
    print("\n[STEPS]:")
    print("   1. Visit: https://console.groq.com")
    print("   2. Sign up (free, no credit card required)")
    print("   3. Go to 'API Keys' section")
    print("   4. Click 'Create API Key'")
    print("   5. Copy the key (starts with 'gsk_')")
    
    api_key = input("\n[INPUT] Paste your Groq API key here (or 'skip'): ").strip()
    
    if api_key.lower() == 'skip':
        return None
    
    if not api_key.startswith('gsk_'):
        print("[WARNING] Warning: Groq API keys usually start with 'gsk_'")
        proceed = input("   Continue anyway? (y/n): ").strip().lower()
        if proceed != 'y':
            return None
    
    # Test the key
    if test_api_key(
        "Groq",
        api_key,
        "https://api.groq.com/openai/v1",
        "llama-3.3-70b-versatile"
    ):
        # Save configuration
        config = {
            "provider": "Groq",
            "api_key": api_key,
            "base_url": "https://api.groq.com/openai/v1",
            "model": "llama-3.3-70b-versatile",
            "env_var": "GROQ_API_KEY"
        }
        return config
    
    return None


def setup_openai():
    """Setup OpenAI"""
    print("\n" + "="*70)
    print("   Option 2: OpenAI (Most Reliable — ~$7/month)")
    print("="*70)
    print("\n[STEPS]:")
    print("   1. Visit: https://platform.openai.com/signup")
    print("   2. Sign up and add payment method")
    print("   3. Go to 'API Keys' section")
    print("   4. Click 'Create new secret key'")
    print("   5. Copy the key (starts with 'sk-')")
    
    api_key = input("\n[INPUT] Paste your OpenAI API key here (or 'skip'): ").strip()
    
    if api_key.lower() == 'skip':
        return None
    
    if not api_key.startswith('sk-'):
        print("[WARNING] Warning: OpenAI API keys usually start with 'sk-'")
        proceed = input("   Continue anyway? (y/n): ").strip().lower()
        if proceed != 'y':
            return None
    
    # Test the key
    if test_api_key(
        "OpenAI",
        api_key,
        None,
        "gpt-4o-mini"
    ):
        config = {
            "provider": "OpenAI",
            "api_key": api_key,
            "base_url": None,
            "model": "gpt-4o-mini",
            "env_var": "OPENAI_API_KEY"
        }
        return config
    
    return None


def setup_openrouter():
    """Setup OpenRouter (access to many FREE models)"""
    print("\n" + "="*70)
    print("   Option 3: OpenRouter (Many FREE Models)")
    print("="*70)
    print("\n[STEPS]:")
    print("   1. Visit: https://openrouter.ai")
    print("   2. Sign up (free)")
    print("   3. Go to 'Keys' section")
    print("   4. Create API key")
    print("   5. Copy the key (starts with 'sk-or-')")
    
    api_key = input("\n[INPUT] Paste your OpenRouter API key here (or 'skip'): ").strip()
    
    if api_key.lower() == 'skip':
        return None
    
    # Test the key
    if test_api_key(
        "OpenRouter",
        api_key,
        "https://openrouter.ai/api/v1",
        "meta-llama/llama-3.1-70b-instruct:free"
    ):
        config = {
            "provider": "OpenRouter",
            "api_key": api_key,
            "base_url": "https://openrouter.ai/api/v1",
            "model": "meta-llama/llama-3.1-70b-instruct:free",
            "env_var": "OPENROUTER_API_KEY"
        }
        return config
    
    return None


def save_config(config):
    """Save configuration and show next steps"""
    print("\n" + "="*70)
    print("   [SUCCESS] Configuration Successful!")
    print("="*70)
    
    print(f"\n[INFO] Your configuration:")
    print(f"   Provider: {config['provider']}")
    print(f"   Model: {config['model']}")
    print(f"   Base URL: {config['base_url'] or 'default'}")
    
    # Generate code
    print(f"\n[CODE] Use this code in your Python scripts:")
    print("\n" + "-"*70)
    print(f"""from rag_engine import configure_llm

configure_llm(
    api_key="{config['api_key'][:20]}...",  # Or use environment variable
    {"base_url='" + config['base_url'] + "'," if config['base_url'] else ""}
    model="{config['model']}"
)
""")
    print("-"*70)
    
    # Save to .env file
    env_path = ".env"
    save_env = input(f"\n💾 Save API key to {env_path}? (y/n): ").strip().lower()
    
    if save_env == 'y':
        try:
            with open(env_path, 'a') as f:
                f.write(f"\n# {config['provider']} Configuration\n")
                f.write(f"{config['env_var']}={config['api_key']}\n")
            print(f"[SUCCESS] Saved to {env_path}")
            print(f"   You can now use: os.environ['{config['env_var']}']")
        except Exception as e:
            print(f"[FAILURE] Failed to save: {e}")
    
    # Test with demo
    print("\n[NEXT STEPS]:")
    print("   1. Run: python rag_demo_enhanced.py")
    print("   2. Or integrate into your web app")
    print("   3. See CLOUD_LLM_OPTIONS.md for more providers")
    
    return True


def main():
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*15 + "CLOUD LLM SETUP (No Local Hosting)" + " "*18 + "║")
    print("╚" + "="*68 + "╝")
    
    print("\n[INFO] Choose a provider (recommended: Groq — FREE + SUPER FAST)")
    print()
    print("   [1] Groq         — FREE tier, 18x faster than OpenAI")
    print("   [2] OpenAI       — Most reliable, ~$7/month")
    print("   [3] OpenRouter   — Many FREE models, flexible")
    print("   [4] Compare all  — See CLOUD_LLM_OPTIONS.md")
    print("   [5] Exit")
    
    choice = input("\n[INPUT] Enter choice (1-5): ").strip()
    
    config = None
    
    if choice == '1':
        config = setup_groq()
    elif choice == '2':
        config = setup_openai()
    elif choice == '3':
        config = setup_openrouter()
    elif choice == '4':
        print("\n📖 Opening CLOUD_LLM_OPTIONS.md...")
        if os.path.exists("CLOUD_LLM_OPTIONS.md"):
            if sys.platform == 'win32':
                os.system("notepad CLOUD_LLM_OPTIONS.md")
            else:
                os.system("cat CLOUD_LLM_OPTIONS.md | less")
        else:
        print("[FAILURE] File not found. See documentation for details.")
        return
    elif choice == '5':
        print("\n[INFO] Goodbye!")
        return
    else:
        print("\n[FAILURE] Invalid choice")
        return
    
    if config:
        save_config(config)
    else:
        print("\n[WARNING] Setup incomplete. Run this script again when you have an API key.")
        print("\n📖 For detailed instructions, see: CLOUD_LLM_OPTIONS.md")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[INFO] Setup cancelled")
    except Exception as e:
        print(f"\n[FAILURE] Error: {e}")
        print("\nFor help, see: CLOUD_LLM_OPTIONS.md")
