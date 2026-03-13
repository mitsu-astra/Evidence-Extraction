"""
Quick Test: Groq Setup for 3-Layer RAG
=======================================

Run this script to verify Groq is working with your forensic RAG system.
"""

import os

def test_groq_connection():
    """Test Groq API connection"""
    
    print("="*70)
    print("   Groq API Setup Test")
    print("="*70)
    
    # Get API key
    api_key = input("\n🔑 Paste your Groq API key (starts with gsk_): ").strip()
    
    if not api_key:
        print("❌ No API key provided")
        return False
    
    print("\n🔄 Testing Groq connection...")
    
    try:
        from openai import OpenAI
        
        # Test with Groq
        client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "user", "content": "Say 'Groq is working!' if you can read this"}
            ],
            max_tokens=20
        )
        
        result = response.choices[0].message.content
        
        print(f"✅ Success! Groq responded with: '{result}'")
        if response.usage:
            print(f"\n⚡ Response time: {response.usage.total_tokens} tokens processed")
        print(f"📊 Model used: llama-3.3-70b-versatile")
        
        # Save to environment
        print("\n" + "="*70)
        print("   Configuration")
        print("="*70)
        
        save = input("\n💾 Save API key to .env file? (y/n): ").strip().lower()
        
        if save == 'y':
            with open('.env', 'a') as f:
                f.write(f"\n# Groq Configuration (FREE + FAST)\n")
                f.write(f"GROQ_API_KEY={api_key}\n")
            print("✅ Saved to .env")
        
        # Show usage code
        print("\n" + "="*70)
        print("   Use This Code in Your Scripts")
        print("="*70)
        print("""
from backend.rag.rag_engine import configure_llm, query_forensic_report_enhanced

# Configure Groq (one-time setup)
configure_llm(
    api_key="{key}",
    base_url="https://api.groq.com/openai/v1",
    model="llama-3.3-70b-versatile"
)

# Query with full 3-layer pipeline
answer, metadata = query_forensic_report_enhanced(
    collection_name="forensic_20260307_144530",
    query="What suspicious files were found?",
    top_k=5
)

print(answer)
""".format(key=api_key[:20] + "..."))
        
        print("\n" + "="*70)
        print("   🎉 Groq is Ready!")
        print("="*70)
        print("\n📋 Next Steps:")
        print("   1. Run: python rag_demo_enhanced.py")
        print("   2. Or integrate into forensic_web_app.py")
        print("   3. Enjoy FREE unlimited queries (30/min)!")
        print("\n💡 Benefits:")
        print("   ✅ FREE tier (30 requests/minute)")
        print("   ✅ 18x faster than OpenAI")
        print("   ✅ No device needs to run 24/7")
        print("   ✅ Great quality (Llama 3.1 70B)")
        
        return True
        
    except ImportError:
        print("\n❌ OpenAI library not installed")
        print("   Run: pip install openai")
        return False
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n🔍 Troubleshooting:")
        print("   • Check your API key is correct")
        print("   • Verify internet connection")
        print("   • Visit https://console.groq.com to check status")
        return False


def test_with_rag():
    """Test with actual RAG engine"""
    print("\n" + "="*70)
    print("   Test with Forensic RAG")
    print("="*70)
    
    try:
        from backend.rag.rag_engine import configure_llm
        import os
        
        api_key = os.environ.get('GROQ_API_KEY')
        if not api_key:
            api_key = input("\n🔑 Enter Groq API key: ").strip()
        
        print("\n🔄 Configuring RAG engine with Groq...")
        configure_llm(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
            model="llama-3.3-70b-versatile"
        )
        
        print("✅ RAG engine configured successfully!")
        print("\n💡 You can now use query_forensic_report_enhanced()")
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    print("\n╔" + "="*68 + "╗")
    print("║" + " "*20 + "Groq Setup for RAG" + " "*28 + "║")
    print("╚" + "="*68 + "╝")
    
    print("\n🌐 No API key yet?")
    print("   Visit: https://console.groq.com")
    print("   Sign up (free) → Create API Key → Copy it")
    print()
    
    try:
        if test_groq_connection():
            print("\n" + "="*70)
            proceed = input("\n🧪 Test with RAG engine? (y/n): ").strip().lower()
            if proceed == 'y':
                test_with_rag()
    except KeyboardInterrupt:
        print("\n\n👋 Test cancelled")
