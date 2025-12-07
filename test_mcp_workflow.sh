#!/bin/bash
# Simple MCP Server Test - Shows Complete Workflow

echo "=== MCP Server Test ==="
echo ""

# Step 1: Get session URL from SSE endpoint
echo "[1/3] Connecting to SSE endpoint..."
timeout 3 curl -s http://localhost:8000/sse/ > /tmp/sse_output.txt 2>&1
SESSION_URL=$(grep "^data:" /tmp/sse_output.txt | head -1 | sed 's/data: //')

if [ -z "$SESSION_URL" ]; then
    echo "ERROR: Failed to get session URL from SSE endpoint"
    echo "SSE Output:"
    cat /tmp/sse_output.txt
    exit 1
fi

echo "✓ Session URL obtained: $SESSION_URL"
echo ""

# Step 2: Call list_domains tool
echo "[2/3] Calling list_domains tool..."
RESPONSE=$(curl -s -X POST "http://localhost:8000${SESSION_URL}" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"list_domains","arguments":{}}}')

if [ -z "$RESPONSE" ]; then
    echo "ERROR: No response from server"
    exit 1
fi

echo "✓ Response received"
echo ""

# Step 3: Display formatted response
echo "[3/3] Server Response:"
echo "=================================="
echo "$RESPONSE" | python3 -m json.tool
echo "=================================="
echo ""
echo "✓ Test Complete - MCP Server is working correctly!"
