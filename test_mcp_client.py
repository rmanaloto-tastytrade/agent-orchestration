#!/usr/bin/env python3
"""
MCP HTTP/SSE Client - Proper Implementation
Fixes the 7+ minute timeout by implementing correct SSE session protocol.
"""
import json
import requests
import sseclient
import sys
from typing import Dict, Any, Optional


class MCPClient:
    """Client for MCP HTTP/SSE transport with proper session handling."""

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session_url: Optional[str] = None
        self.sse_client: Optional[sseclient.SSEClient] = None

    def connect(self) -> bool:
        """Establish SSE session with MCP server."""
        print(f"[1/3] Connecting to {self.base_url}/sse/...")

        try:
            # Open SSE connection (with trailing slash to avoid redirect)
            response = requests.get(f"{self.base_url}/sse/", stream=True, timeout=10, allow_redirects=True)
            response.raise_for_status()

            self.sse_client = sseclient.SSEClient(response)

            # Wait for endpoint event with session URL
            for event in self.sse_client.events():
                print(f"  Event: {event.event}")

                if event.event == "endpoint":
                    # The endpoint data is a plain string, not JSON
                    self.session_url = event.data
                    print(f"[2/3] Session established: {self.session_url}")
                    return True

                # Ignore ping events during connection
                if event.event == "ping":
                    continue

                # First few events should give us the endpoint
                if event.event not in ["message", "endpoint", "ping"]:
                    print(f"  Unexpected event: {event.event}")

        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Connection failed: {e}")
            return False
        except json.JSONDecodeError as e:
            print(f"[ERROR] Invalid JSON in endpoint event: {e}")
            return False

        print("[ERROR] No endpoint event received from server")
        return False

    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call an MCP tool using the established session."""
        if not self.session_url:
            raise RuntimeError("No session established. Call connect() first.")

        print(f"[3/3] Calling tool: {tool_name}")

        # Construct JSON-RPC request
        request_payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }

        # Send request to session URL
        url = f"{self.base_url}{self.session_url}"
        print(f"  POST {url}")

        try:
            response = requests.post(
                url,
                json=request_payload,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            response.raise_for_status()

            result = response.json()
            print(f"  ✓ Response received ({len(json.dumps(result))} bytes)")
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

    def list_tools(self) -> Dict[str, Any]:
        """List available MCP tools."""
        if not self.session_url:
            raise RuntimeError("No session established. Call connect() first.")

        print(f"[3/3] Listing available tools")

        request_payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/list",
            "params": {}
        }

        url = f"{self.base_url}{self.session_url}"

        try:
            response = requests.post(
                url,
                json=request_payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"  [ERROR] Failed to list tools: {e}")
            raise

    def close(self):
        """Close the SSE connection."""
        if self.sse_client:
            try:
                self.sse_client.resp.close()
            except:
                pass


def main():
    """Test the MCP client with proper SSE session handling."""
    print("=" * 60)
    print("MCP HTTP/SSE Client Test")
    print("=" * 60)
    print()

    client = MCPClient()

    try:
        # Step 1: Establish session
        if not client.connect():
            print("\n[FAILED] Could not establish MCP session")
            return 1

        print()

        # Step 2: Test list_domains tool
        try:
            result = client.call_tool("list_domains", {})
            print("\n" + "=" * 60)
            print("Tool Result:")
            print("=" * 60)
            print(json.dumps(result, indent=2))

        except Exception as e:
            print(f"\n[ERROR] Tool call failed: {e}")
            return 1

        print("\n" + "=" * 60)
        print("[SUCCESS] MCP client working correctly!")
        print("=" * 60)
        return 0

    except KeyboardInterrupt:
        print("\n\n[INFO] Interrupted by user")
        return 130
    finally:
        client.close()


if __name__ == "__main__":
    sys.exit(main())
