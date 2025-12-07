# MCP Server Testing & Integration Guide

## Overview

This guide explains how to test the Agent Orchestration MCP server and integrate it with Docker Desktop's MCP Toolkit.

## Table of Contents

1. [Understanding SSE Protocol](#understanding-sse-protocol)
2. [Manual Testing with curl](#manual-testing-with-curl)
3. [Python Client Testing](#python-client-testing)
4. [Docker MCP Gateway Integration](#docker-mcp-gateway-integration)
5. [Troubleshooting](#troubleshooting)

---

## Understanding SSE Protocol

### What is SSE (Server-Sent Events)?

SSE is a one-way HTTP-based protocol where the server continuously pushes data to the client over a long-lived connection.

### How Our MCP Server Uses SSE

The MCP server implements a **session-based SSE protocol**:

1. **Client connects** to `/sse/` endpoint (note trailing slash)
2. **Server sends** an `endpoint` event with a session URL
3. **Client uses** that session URL for all subsequent JSON-RPC requests
4. **Server sends** periodic `ping` events to keep the connection alive

### SSE Event Format

Each SSE event follows this format:

```
event: event_type
data: event_data

```

**IMPORTANT**: Each event ends with a blank line (`\n\n`).

### Actual SSE Stream Example

Here's what the server sends when a client connects:

```
event: endpoint
data: /messages?session_id=f85edb97765e474c8abf76526706f37e

: ping - 2025-12-07 15:54:18.822132+00:00

: ping - 2025-12-07 15:54:33.827786+00:00
```

**Key Points**:
- The `data` field contains the session URL as a **plain string** (NOT JSON)
- Ping events have no `event:` type (colon-prefixed lines are comments in SSE)
- Pings are sent every 15 seconds

---

## Manual Testing with curl

### 1. Start the MCP Server

```bash
# Using Docker Compose
docker compose -f docker-compose.mcp.yml up -d

# Check server health
curl -s http://localhost:8000/sse/ | head -5
```

Expected output:
```
event: endpoint
data: /messages?session_id=SOME_UUID

: ping - 2025-12-07 15:54:18.822132+00:00
```

### 2. View Incremental SSE Data

Use `curl -v` to see the full HTTP conversation:

```bash
curl -v http://localhost:8000/sse/
```

This shows:
- HTTP headers (connection type, content type)
- Real-time SSE events as they arrive
- Transfer progress and timing

### 3. Test Tool Calls

Once you have a session URL from the SSE stream, make JSON-RPC requests:

```bash
curl -X POST "http://localhost:8000/messages?session_id=YOUR_SESSION_ID" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "list_domains",
      "arguments": {}
    }
  }'
```

---

## Python Client Testing

### Prerequisites

```bash
# Create Python virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --quiet sseclient-py requests
```

### Using test_mcp_client.py

This script implements proper SSE session handling:

```bash
python test_mcp_client.py
```

**How it works**:

1. **Connect to `/sse/`**:
   ```python
   response = requests.get(f"{self.base_url}/sse/", stream=True, timeout=10)
   self.sse_client = sseclient.SSEClient(response)
   ```

2. **Wait for endpoint event**:
   ```python
   for event in self.sse_client.events():
       if event.event == "endpoint":
           self.session_url = event.data  # Plain string, not JSON
           break
   ```

3. **Make tool calls**:
   ```python
   url = f"{self.base_url}{self.session_url}"
   requests.post(url, json=request_payload)
   ```

### Common Pitfall

**❌ WRONG** - Trying to parse endpoint data as JSON:
```python
data = json.loads(event.data)  # Fails!
session_url = data.get("uri")
```

**✅ CORRECT** - Use the data directly as a string:
```python
session_url = event.data  # It's already a string path
```

---

## Docker MCP Gateway Integration

### Prerequisites

- Docker Desktop 4.50+
- MCP Toolkit enabled in Docker Desktop settings

### Step 1: Enable Dynamic MCP Features

```bash
# Enable dynamic MCP tools
docker mcp feature enable dynamic-tools

# Verify
docker mcp feature list
```

Expected output:
```
dynamic-tools: enabled
```

### Step 2: Import Custom MCP Catalog

We've already created `mcp-catalog-entry.yaml`. Import it:

```bash
# Import the catalog
docker mcp catalog import mcp-catalog-entry.yaml

# Verify catalog was imported
docker mcp catalog ls
```

Expected output:
```
tastytrade-internal
```

### Step 3: View Catalog Details

```bash
docker mcp catalog show tastytrade-internal
```

This shows:
- Server name: `agent-orchestration`
- Description
- Available tools
- Image name

### Step 4: Verify Server Discovery

```bash
# List all available MCP servers
docker mcp server list | grep agent-orchestration
```

### Step 5: Test via MCP Gateway

The Docker MCP Gateway acts as a proxy/router for MCP servers. To use our server:

```bash
# Connect Claude Code to MCP Gateway
docker mcp client connect claude-code

# Or for Claude Desktop
docker mcp client connect claude
```

Now in your AI client (Claude Code/Desktop), the server is discoverable:

- **"What MCP servers are available for Docker?"**
- **"Add the Docker Expertise Agent server"**
- **"Use agent-orchestration to list available domains"**

The AI will automatically use `mcp-find` → `mcp-add` → tool calls!

### Step 6: Direct Gateway Testing

You can also test the gateway directly:

```bash
# List tools via gateway
docker mcp tools ls | grep agent-orchestration

# Execute tool via gateway
docker mcp tools exec agent-orchestration list_domains
```

---

## Troubleshooting

### Issue: "transfer closed with outstanding read data remaining"

**Symptom**: curl exits with error code 18 after ~3 minutes

**Cause**: This is **normal behavior**. curl doesn't know when SSE streams end.

**Solution**: This is expected for long-lived SSE connections. The error occurs when you interrupt curl (Ctrl+C) or it times out.

### Issue: "Connection refused"

**Symptom**: Cannot connect to `http://localhost:8000`

**Solution**:
```bash
# Check if server is running
docker compose -f docker-compose.mcp.yml ps

# Check logs
docker compose -f docker-compose.mcp.yml logs --tail 50 mcp-server

# Restart if needed
docker compose -f docker-compose.mcp.yml restart mcp-server
```

### Issue: "No endpoint event received"

**Symptom**: Client hangs waiting for endpoint event

**Solutions**:

1. **Ensure trailing slash on `/sse/` endpoint**:
   ```bash
   # ✅ CORRECT
   curl http://localhost:8000/sse/

   # ❌ WRONG - Gets 307 redirect
   curl http://localhost:8000/sse
   ```

2. **Check server logs** for errors:
   ```bash
   docker compose -f docker-compose.mcp.yml logs --tail 100 mcp-server
   ```

3. **Verify SSE is working** with curl:
   ```bash
   curl -s http://localhost:8000/sse/ | head -5
   ```

### Issue: "JSON decode error"

**Symptom**: `JSONDecodeError: Expecting value: line 1 column 1 (char 0)`

**Cause**: Code is trying to parse endpoint data as JSON, but it's a plain string.

**Solution**: See [Python Client Testing](#python-client-testing) section above for the correct approach.

### Issue: Dynamic tools not working

**Solution**:
```bash
# Ensure feature is enabled
docker mcp feature enable dynamic-tools

# Restart connected clients (not Docker Desktop!)
# For Claude Code: restart Claude Code
# For Claude Desktop: restart application
```

### Issue: Server not discoverable

**Solution**:
```bash
# Verify catalog imported
docker mcp catalog ls

# Verify server in catalog
docker mcp catalog show tastytrade-internal

# Re-import if needed
docker mcp catalog import mcp-catalog-entry.yaml
```

---

## Testing Checklist

- [ ] MCP server container is running (`docker compose ps`)
- [ ] Server responds to SSE requests (`curl http://localhost:8000/sse/`)
- [ ] Endpoint event is received with session URL
- [ ] Tool calls work via session URL
- [ ] Python client test passes
- [ ] Custom catalog imported successfully
- [ ] Server appears in `docker mcp server list`
- [ ] Dynamic tools enabled in Docker Desktop
- [ ] AI client (Claude Code/Desktop) can discover server

---

## References

- [MCP Specification](https://spec.modelcontextprotocol.io/)
- [Docker MCP Toolkit Documentation](https://docs.docker.com/ai/mcp-catalog-and-toolkit/)
- [Dynamic MCP Guide](https://docs.docker.com/ai/mcp-catalog-and-toolkit/dynamic-mcp/)
- [SSE Protocol Specification](https://html.spec.whatwg.org/multipage/server-sent-events.html)

---

## Document Status

- **Version**: 1.0
- **Last Updated**: 2025-12-07
- **Status**: ✅ Complete
