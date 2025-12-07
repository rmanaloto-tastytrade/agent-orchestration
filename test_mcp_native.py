#!/usr/bin/env python3
"""Native MCP Client - Proper SDK Usage

This client uses the official MCP SDK to communicate with the MCP server
via SSE transport, which is the correct way to test MCP servers.
"""
import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.sse import sse_client


async def test_mcp_server():
    """Test the MCP server using proper SDK client."""
    print("=" * 60)
    print("MCP Native Client Test (Proper SDK)")
    print("=" * 60)
    print()

    # Connect to MCP server via SSE
    # Note: Server requires trailing slash on /sse/ endpoint
    url = "http://localhost:8000/sse/"
    print(f"[1/4] Connecting to MCP server at {url}")

    try:
        async with sse_client(url) as (read, write):
            print("[2/4] ✓ SSE connection established")

            # Create client session
            async with ClientSession(read, write) as session:
                print("[3/4] ✓ MCP session initialized")

                # Initialize the session
                await session.initialize()
                print("      ✓ Session initialized")

                # List available tools
                print("\n[4/4] Listing available tools...")
                tools = await session.list_tools()

                print("\n" + "=" * 60)
                print("Available Tools:")
                print("=" * 60)
                for tool in tools.tools:
                    print(f"  • {tool.name}")
                    print(f"    {tool.description}")
                    print()

                # Call list_domains tool
                print("=" * 60)
                print("Testing list_domains tool:")
                print("=" * 60)

                result = await session.call_tool("list_domains", arguments={})

                print("Tool Result:")
                for content in result.content:
                    if hasattr(content, 'text'):
                        print(content.text)

                print("\n" + "=" * 60)
                print("[SUCCESS] MCP native client working correctly!")
                print("=" * 60)

    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


async def main():
    """Main entry point."""
    try:
        return await test_mcp_server()
    except KeyboardInterrupt:
        print("\n\n[INFO] Interrupted by user")
        return 130


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
