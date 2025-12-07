#!/usr/bin/env python3
"""Simple MCP HTTP Client - Direct JSON-RPC to /messages endpoint.

This client directly sends JSON-RPC requests to the /messages endpoint,
which is the correct way to use the MCP SDK's SseServerTransport.
"""
import json
import requests
import sys


def call_tool(tool_name: str, arguments: dict) -> dict:
    """Call an MCP tool via direct JSON-RPC."""
    url = "http://localhost:8000/messages"

    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": arguments
        }
    }

    print(f"[1/2] Calling tool: {tool_name}")
    print(f"  POST {url}")

    try:
        response = requests.post(
            url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        response.raise_for_status()

        result = response.json()
        print(f"[2/2] ✓ Response received ({len(json.dumps(result))} bytes)")
        return result

    except requests.exceptions.Timeout:
        print(f"  [ERROR] Request timed out after 30 seconds")
        raise
    except requests.exceptions.RequestException as e:
        print(f"  [ERROR] Request failed: {e}")
        raise
    except json.JSONDecodeError as e:
        print(f"  [ERROR] Invalid JSON response: {e}")
        print(f"  Raw response: {response.text[:500]}")
        raise


def main():
    """Test the MCP server with a simple tool call."""
    print("=" * 60)
    print("MCP HTTP Client Test (Simple)")
    print("=" * 60)
    print()

    try:
        # Test list_domains tool
        result = call_tool("list_domains", {})

        print("\n" + "=" * 60)
        print("Tool Result:")
        print("=" * 60)
        print(json.dumps(result, indent=2))

        print("\n" + "=" * 60)
        print("[SUCCESS] MCP client working correctly!")
        print("=" * 60)
        return 0

    except KeyboardInterrupt:
        print("\n\n[INFO] Interrupted by user")
        return 130
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
