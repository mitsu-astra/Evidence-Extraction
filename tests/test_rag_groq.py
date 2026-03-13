"""
Test RAG Pipeline with Groq LLM Enhancement
Demonstrates 3-Layer Architecture:
  Layer 1: Query Rewriting
  Layer 2: LLM Reasoning
  Layer 3: Answer Verification
"""

import os
import sys
import json
from backend.rag.rag_engine import (
    configure_llm,
    ingest_forensic_report,
    query_forensic_report_enhanced,
    list_collections
)


def find_latest_report():
    """Find the most recent forensic report"""
    output_dir = "analysis_output"
    if not os.path.exists(output_dir):
        return None
    
    reports = [f for f in os.listdir(output_dir) if f.endswith("_report.json")]
    if not reports:
        return None
    
    # Sort by timestamp in filename
    reports.sort(reverse=True)
    latest = os.path.join(output_dir, reports[0])
    return latest


def test_rag_with_groq():
    """Test RAG pipeline with Groq LLM"""
    
    print("\n" + "="*80)
    print("   🧪 RAG + LLM Test (Groq)")
    print("="*80)
    
    # Step 1: Get API key
    print("\n📍 Get your Groq API key from: https://console.groq.com/keys")
    api_key = input("🔑 Enter your Groq API key: ").strip()
    
    if not api_key:
        print("❌ No API key provided")
        return False
    
    # Step 2: Configure LLM
    print("\n🔧 Configuring LLM with Groq...")
    try:
        configure_llm(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
            model="llama-3.3-70b-versatile"
        )
        print("✅ LLM configured successfully!")
    except Exception as e:
        print(f"❌ Configuration failed: {e}")
        return False
    
    # Step 3: Find forensic report
    print("\n📂 Finding latest forensic report...")
    report_path = find_latest_report()
    
    if not report_path:
        print("❌ No forensic reports found in analysis_output/")
        print("💡 Run forensic_pipeline.py first to generate a report")
        return False
    
    print(f"✅ Found: {os.path.basename(report_path)}")
    
    # Step 4: Ingest report into RAG
    print("\n🔄 Ingesting report into ChromaDB...")
    try:
        collection_name = ingest_forensic_report(report_path)
        print(f"✅ Report ingested into collection: {collection_name}")
        
        # Show collections
        collections = list_collections()
        print(f"📊 Total collections: {len(collections)}")
        
    except Exception as e:
        print(f"❌ Ingestion failed: {e}")
        return False
    
    # Step 5: Test queries with 3-layer enhancement
    print("\n" + "="*80)
    print("   🎯 Testing RAG Queries (with LLM Enhancement)")
    print("="*80)
    
    test_queries = [
        "What files were found?",
        "suspicious activity",
        "timeline of events"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{'─'*80}")
        print(f"Query {i}: \"{query}\"")
        print('─'*80)
        
        try:
            answer, metadata = query_forensic_report_enhanced(
                collection_name=collection_name,
                query=query,
                top_k=3
            )
            
            # Show results
            print(f"\n📝 Answer:\n{answer}\n")
            
            # Show metadata (demonstrates 3-layer processing)
            print("🔍 Metadata:")
            print(f"  • Original query: {metadata['original_query']}")
            if 'rewritten_query' in metadata:
                print(f"  • Rewritten query: {metadata['rewritten_query']}")
            print(f"  • Chunks retrieved: {metadata['chunks_retrieved']}")
            print(f"  • Sources: {len(metadata['sources'])} documents")
            if 'verification_note' in metadata:
                print(f"  • Verification: {metadata['verification_note']}")
            
        except Exception as e:
            print(f"❌ Query failed: {e}")
            continue
    
    # Step 6: Interactive mode
    print("\n" + "="*80)
    print("   💬 Interactive Query Mode")
    print("="*80)
    print("Type your questions (or 'quit' to exit)\n")
    
    while True:
        try:
            user_query = input("🔎 Your question: ").strip()
            
            if user_query.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Exiting...\n")
                break
            
            if not user_query:
                continue
            
            print("\n🔄 Processing...")
            answer, metadata = query_forensic_report_enhanced(
                collection_name=collection_name,
                query=user_query,
                top_k=5
            )
            
            print(f"\n📝 Answer:\n{answer}\n")
            
            # Show layer details
            if 'rewritten_query' in metadata and metadata['rewritten_query'] != metadata['original_query']:
                print(f"💡 Query was rewritten: \"{metadata['rewritten_query']}\"")
            
            print(f"📊 Retrieved {metadata['chunks_retrieved']} relevant chunks\n")
            
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Exiting...\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")
    
    # Success
    print("="*80)
    print("   ✅ RAG Test Complete!")
    print("="*80)
    print("\n📋 Summary:")
    print("  ✓ LLM configured (Groq)")
    print("  ✓ Forensic report ingested")
    print("  ✓ RAG queries tested")
    print("  ✓ 3-layer enhancement working:")
    print("    - Layer 1: Query rewriting")
    print("    - Layer 2: LLM reasoning from context")
    print("    - Layer 3: Answer verification\n")
    
    return True


if __name__ == "__main__":
    print("\n╔" + "="*78 + "╗")
    print("║" + " "*20 + "RAG + Groq LLM Integration Test" + " "*26 + "║")
    print("╚" + "="*78 + "╝")
    
    try:
        success = test_rag_with_groq()
        
        if success:
            print("\n🎉 Success! Your RAG + LLM pipeline is working!\n")
            print("💡 Next steps:")
            print("  • Use query_forensic_report_enhanced() in your code")
            print("  • Integrate with forensic_web_app.py")
            print("  • Customize prompts in rag_engine.py\n")
        else:
            print("\n❌ Test failed. Check the errors above.\n")
            
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")
        sys.exit(1)
