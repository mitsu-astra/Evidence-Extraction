#!/usr/bin/env python3
import os

from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("CHECKING AVAILABLE API KEYS & MODELS")
print("=" * 60)

# Check OpenAI
openai_key = os.getenv("OPENAI_API_KEY")
print(
    f"\nOpenAI API Key: {'✓ Configured' if openai_key and not openai_key.startswith('gsk_') else '✗ Not available (or is Groq key)'}"
)
if openai_key:
    print(f"  Key prefix: {openai_key[:10]}...")

# Check Groq
groq_key = os.getenv("GROQ_API_KEY")
print(f"\nGroq API Key: {'✓ Configured' if groq_key else '✗ Not configured'}")
if groq_key:
    print(f"  Key prefix: {groq_key[:10]}...")

# Check Gemini
gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_AI_KEY")
print(
    f"\nGoogle Gemini API Key: {'✓ Configured' if gemini_key else '✗ Not configured'}"
)
if gemini_key:
    print(f"  Key prefix: {gemini_key[:10]}...")

# Check Anthropic
anthropic_key = os.getenv("ANTHROPIC_API_KEY")
print(
    f"\nAnthropic Claude API Key: {'✓ Configured' if anthropic_key else '✗ Not configured'}"
)

print("\n" + "=" * 60)
print("ANALYSIS:")
print("=" * 60)

print("\nAnswer Generator (from config):")
print("  Model: openai/gpt-oss-120b (Llama 3.1 70B equivalent)")
print("  Provider: Groq")
print("  API Family: OpenAI-compatible (via Groq)")

print("\nAvailable Judge Options:")
if openai_key and not openai_key.startswith("gsk_"):
    print("  1. ✓ OpenAI gpt-4o-mini (BEST - Different family)")
    print("     - Different provider, different model family")
    print("     - Addresses correlated-evaluation-bias concern")
else:
    print("  1. ✗ OpenAI not available")

if gemini_key:
    print("  2. ✓ Google Gemini 2.0 Flash (GOOD - Different family)")
    print("     - Different provider, different model family")
    print("     - Addresses correlated-evaluation-bias concern")
else:
    print("  2. ✗ Google Gemini not available")

if anthropic_key:
    print("  3. ✓ Anthropic Claude (GOOD - Different family)")
    print("     - Different provider, different model family")
    print("     - Addresses correlated-evaluation-bias concern")
else:
    print("  3. ✗ Anthropic Claude not available")

print("  4. Groq (Mixtral/Llama) - LAST RESORT")
print("     - Same provider as generator")
print("     - Does NOT address correlated-evaluation-bias")
print("     - Will use only if no other option available")

print("\n" + "=" * 60)
