#!/usr/bin/env python3
"""
Simple validation script for ATL
"""

import sys
import os

# Add current directory to path so we can import atl
sys.path.insert(0, os.path.dirname(__file__))

try:
    from atl import ATL
    print("✓ ATL import successful")

    # Test basic instantiation
    atl = ATL()
    print("✓ ATL instantiation successful")

    # Test basic execution
    async def test_tool():
        return {"result": "success"}

    import asyncio
    result = asyncio.run(atl.execute(test_tool, {}))
    print(f"✓ Basic execution successful: {result}")

    print("\n🎉 ATL implementation appears to be working!")

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()