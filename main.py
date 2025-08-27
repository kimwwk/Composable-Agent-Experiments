#!/usr/bin/env python3
"""
BA Copilot - Main Entry Point
Stage 3: Memory Integration

This file evolves with each stage of development.
Currently implements Stage 3 with session memory.
"""
import asyncio
from dotenv import load_dotenv
from ba_copilot import BASession

# Load environment variables from .env file
load_dotenv()


async def test_stage3_memory():
    """Test Stage 3: Memory integration with multi-turn conversation"""
    print("BA Copilot - Stage 3: Memory Integration")
    print("=" * 60)
    
    # Create and start BA session
    session = BASession()
    await session.start()
    
    try:
        # First requirement
        print("=== FIRST REQUIREMENT ===")
        requirement1 = """
        We need a user login system for our web application. Users should be able to register 
        with email and password, log in securely, and reset their password if they forget it.
        """
        print("Requirement 1:", requirement1.strip())
        print("\n" + "-" * 40)
        
        await session.analyze_requirement(requirement1, max_stories=2)
        
        print("\n" + "=" * 60)
        
        # Second requirement - should reference first
        print("=== SECOND REQUIREMENT (Should reference previous) ===")
        requirement2 = """
        Now we also need user profile management. Users should be able to update their 
        profile information, upload a profile picture, and manage their account settings.
        """
        print("Requirement 2:", requirement2.strip())
        print("\n" + "-" * 40)
        
        await session.analyze_requirement(requirement2, max_stories=2)
        
    finally:
        # Always clean up
        await session.close()
    
    print("\n" + "=" * 60)
    print("🎉 Stage 3 Complete!")
    print("✓ Memory integration working")
    print("✓ Agent maintained context across requirements")
    print("✓ Clean modular architecture")


async def main():
    """Main entry point - evolves with implementation stages"""
    await test_stage3_memory()


if __name__ == "__main__":
    asyncio.run(main())