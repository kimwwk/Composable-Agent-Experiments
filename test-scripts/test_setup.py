#!/usr/bin/env python3
"""
Test basic imports and setup without requiring API keys
"""

def test_autogen_imports():
    """Test that all AutoGen imports work correctly"""
    try:
        from autogen_agentchat.agents import AssistantAgent
        from autogen_agentchat.ui import Console
        from autogen_ext.models.openai import OpenAIChatCompletionClient
        print("✓ AutoGen imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False

def test_supporting_imports():
    """Test that supporting libraries are available"""
    try:
        import jsonschema
        import pydantic
        import chromadb
        import yaml
        print("✓ Supporting library imports successful")
        return True
    except ImportError as e:
        print(f"✗ Supporting import failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing AutoGen Framework Setup...")
    print("=" * 40)
    
    all_good = True
    all_good &= test_autogen_imports()
    all_good &= test_supporting_imports()
    
    print("=" * 40)
    if all_good:
        print("🎉 Setup verification successful! Ready for Stage 1.")
    else:
        print("❌ Setup issues detected.")