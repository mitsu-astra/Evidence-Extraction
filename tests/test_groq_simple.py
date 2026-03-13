"""
Simple Groq Connection Test (with better error messages)
"""

def test_groq_simple():
    """Simplified test with detailed error reporting"""
    
    print("\n" + "="*70)
    print("   Quick Groq Test")
    print("="*70)
    
    # Get API key
    api_key = input("\n🔑 Paste your Groq API key: ").strip()
    
    if not api_key:
        print("❌ No API key entered")
        return
    
    # Validate format
    if not api_key.startswith('gsk_'):
        print(f"⚠️  Warning: API key should start with 'gsk_' (yours starts with '{api_key[:4]}')")
        proceed = input("   Continue anyway? (y/n): ")
        if proceed.lower() != 'y':
            return
    
    print(f"\n📊 API key length: {len(api_key)} characters")
    print(f"   First 10 chars: {api_key[:10]}...")
    
    # Test connection
    print("\n🔄 Testing connection to Groq...")
    
    try:
        from openai import OpenAI
        
        client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )
        
        print("   ✓ OpenAI library loaded")
        print("   ✓ Client created")
        print("   ✓ Sending test request...")
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": "Reply with just 'OK'"}],
            max_tokens=5,
            temperature=0
        )
        
        result = response.choices[0].message.content
        
        print("\n" + "="*70)
        print("   ✅ SUCCESS!")
        print("="*70)
        print(f"\n✓ Groq responded: '{result}'")
        if response.usage:
            print(f"✓ Tokens used: {response.usage.total_tokens}")
        print(f"✓ Model: {response.model}")
        
        # Save to file
        print("\n💾 Would you like to save this configuration?")
        save = input("   Save to .env file? (y/n): ").strip().lower()
        
        if save == 'y':
            with open('.env', 'a') as f:
                f.write(f"\n# Groq API Configuration\n")
                f.write(f"GROQ_API_KEY={api_key}\n")
            print("   ✅ Saved to .env file")
        
        # Show next steps
        print("\n" + "="*70)
        print("   🎉 Groq is Working!")
        print("="*70)
        print("\n📋 Use this in your code:")
        print("""
from backend.rag.rag_engine import configure_llm

configure_llm(
    api_key="%s",
    base_url="https://api.groq.com/openai/v1",
    model="llama-3.3-70b-versatile"
)
""" % (api_key[:15] + "..."))
        
        return True
        
    except ImportError as e:
        print("\n❌ Import Error:")
        print(f"   {e}")
        print("\n💡 Fix: pip install openai")
        return False
        
    except Exception as e:
        error_msg = str(e).lower()
        
        print("\n❌ Connection Failed:")
        print(f"   {e}\n")
        
        print("🔍 Possible causes:\n")
        
        # Specific error handling
        if "authentication" in error_msg or "unauthorized" in error_msg or "401" in error_msg:
            print("   ❌ Invalid API Key")
            print("      • Double-check you copied the FULL key from console.groq.com")
            print("      • Make sure key starts with 'gsk_'")
            print("      • Try creating a new API key")
            
        elif "rate limit" in error_msg or "429" in error_msg:
            print("   ⏱️  Rate Limit Exceeded")
            print("      • Free tier: 30 requests/minute")
            print("      • Wait 60 seconds and try again")
            print("      • Check usage: https://console.groq.com/usage")
            
        elif "connection" in error_msg or "timeout" in error_msg:
            print("   🌐 Network Issue")
            print("      • Check your internet connection")
            print("      • Try disabling VPN/proxy")
            print("      • Check firewall settings")
            
        elif "model" in error_msg:
            print("   🤖 Model Issue")
            print("      • Try a different model:")
            print("        - llama-3.1-8b-instant (faster)")
            print("        - mixtral-8x7b-32768")
            
        else:
            print("   ❓ Unknown Error")
            print("      • Check Groq status: https://status.groq.com")
            print("      • Visit console: https://console.groq.com")
            print("      • Check docs: https://console.groq.com/docs")
        
        print("\n🆘 Still having issues?")
        print("   1. Visit: https://console.groq.com/keys")
        print("   2. Delete old API key")
        print("   3. Create new API key")
        print("   4. Try again")
        
        return False


if __name__ == "__main__":
    print("\n╔" + "="*68 + "╗")
    print("║" + " "*15 + "Groq Connection Test (Improved)" + " "*20 + "║")
    print("╚" + "="*68 + "╝")
    
    print("\n📍 Get your API key from: https://console.groq.com/keys")
    print("   (It should start with 'gsk_')\n")
    
    try:
        success = test_groq_simple()
        
        if success:
            print("\n✅ All set! You can now use Groq with your RAG system.\n")
        else:
            print("\n❌ Test failed. Follow the troubleshooting steps above.\n")
            
    except KeyboardInterrupt:
        print("\n\n👋 Test cancelled\n")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")
