# Critical Issue: SSE Streaming Not Working - MCP Server Unable to Send Events

**Status**: 🚨 CRITICAL - BLOCKING ALL MCP FUNCTIONALITY
**Created**: 2025-12-07
**Priority**: P0 - Top Priority
**Impact**: Complete MCP server functionality failure

## Executive Summary

The MCP HTTP server starts successfully and accepts client connections (HTTP 200 OK), but **fails to send any SSE (Server-Sent Events) data to clients**. This completely blocks all MCP functionality as clients cannot receive the initial `endpoint` event required to establish a session.

**Test Results**:
- ✅ Server starts and runs in Docker container
- ✅ Server responds to HTTP requests (200 OK)
- ❌ Server sends NO SSE events to clients
- ❌ All three test clients hang or timeout
- ❌ Tool calls impossible (no session can be established)

## Root Cause Analysis

### The Problem

The SSE transport is not flushing its output buffer after sending events, causing clients to wait indefinitely for data that never arrives. In SSE protocol, **the server MUST flush after each event** or clients will buffer data and never receive it until the connection closes.

### Technical Details

**Location**: `src/agent_orchestration/mcp_server_http.py:309-330`

**Current Implementation**:
```python
async def handle_sse(scope, receive, send):
    """Handle SSE connections for MCP."""
    sse = SseServerTransport("/messages")

    async with sse.connect_sse(scope, receive, send) as streams:
        await mcp_server.run(
            streams[0],
            streams[1],
            mcp_server.create_initialization_options()
        )
```

**What Should Happen**:
1. Client connects to `/sse/` endpoint
2. Server immediately sends `endpoint` event: `event: endpoint\ndata: /messages?session_id=UUID\n\n`
3. Server **flushes response buffer** (CRITICAL STEP - MISSING!)
4. Server sends periodic `ping` events every 15 seconds
5. Client uses the session URL from step 2 for tool calls

**What Actually Happens**:
1. Client connects to `/sse/` endpoint → ✅ 200 OK
2. Server generates `endpoint` event internally
3. Server **DOES NOT FLUSH BUFFER** → ❌ Data stuck in buffer
4. Client waits indefinitely for data that never arrives
5. Tests timeout or hang waiting for the `endpoint` event

### Evidence

**Server Logs** (docker-compose.mcp.yml logs):
```
INFO: 127.0.0.1:39382 - "GET /sse/ HTTP/1.1" 200 OK
```
Server accepts connection but sends no SSE events afterward.

**Test Results**:

1. **test_mcp_native.py** (Official MCP SDK client):
```bash
$ pixi run uv run python test_mcp_native.py
[1/4] Connecting to MCP server at http://localhost:8000/sse/
[2/4] ✓ SSE connection established
[Hangs indefinitely - never receives endpoint event]
```

2. **test_mcp_client.py** (Manual SSE implementation):
```bash
$ pixi run uv run python test_mcp_client.py
[1/3] Connecting to http://localhost:8000/sse/...
  Event: (waiting for endpoint event...)
[Hangs indefinitely - sse_client.events() yields nothing]
```

3. **test_mcp_workflow.sh** (Bash/curl test):
```bash
$ bash test_mcp_workflow.sh
[1/3] Connecting to SSE endpoint...
ERROR: Failed to get session URL from SSE endpoint
SSE Output:
[Empty file - no data received]
```

### Why This Happens

The MCP SDK's `SseServerTransport` class is designed to work with ASGI servers, but there's likely an issue with how Starlette is handling the streaming response or how the SDK is using it. Possible causes:

1. **Buffering Issue**: Starlette might be buffering the SSE response
2. **Missing Flush**: The SDK might not be explicitly flushing after each event
3. **Incorrect SSE Setup**: The connection might not be configured for streaming
4. **Response Headers**: Missing `Content-Type: text/event-stream` or `Cache-Control: no-cache`

## Related Files and Documentation

### Code Files

1. **`src/agent_orchestration/mcp_server_http.py`** - MCP HTTP server implementation
   - Lines 309-318: `handle_sse()` - SSE connection handler (ISSUE HERE)
   - Lines 321-330: `handle_messages()` - Message handler
   - Lines 340-346: Starlette app routing

2. **`docker-compose.mcp.yml`** - Docker container configuration
   - Server running successfully on port 8000
   - Healthcheck passes (shows server is responsive)

3. **`test_mcp_native.py`** - Official MCP SDK test client (FAILS - hangs)
4. **`test_mcp_client.py`** - Manual SSE test client (FAILS - hangs)
5. **`test_mcp_workflow.sh`** - Bash/curl test script (FAILS - no data)

### Documentation Files

1. **`MCP_TESTING_GUIDE.md`** - Comprehensive testing guide
   - Lines 44-54: Documents EXPECTED SSE event format
   - Lines 64-113: Manual testing with curl
   - Lines 119-172: Python client testing
   - ⚠️ **OUT OF SYNC**: Documents expected behavior but doesn't mention current failure

2. **`README.md`** - Project overview
   - Lines 15-45: MCP server setup section
   - ⚠️ **INCOMPLETE**: Focuses on stdio server, doesn't document HTTP server setup fully
   - ⚠️ **WRONG**: Says "pip install -e . && pip install mcp" but project uses pixi+uv

3. **`DOCKER_DESKTOP_MCP_INTEGRATION_PLAN.md`** - Integration plan
   - Assumes MCP server is working correctly
   - ⚠️ **BLOCKED**: Cannot proceed with Docker Desktop integration until SSE works

4. **`pyproject.toml`** - Python dependencies
   - Lines 73-78: MCP dependencies (mcp>=1.3.0, starlette, uvicorn, sseclient-py)

## Impact Assessment

### Severity: CRITICAL (P0)

**Blocks**:
- ❌ All MCP tool calls (no session can be established)
- ❌ Claude Desktop integration (cannot query agents)
- ❌ Docker Desktop MCP Toolkit integration
- ❌ Native MCP SDK usage
- ❌ Any HTTP-based MCP client

**Affects**:
- ✅ Stdio-based MCP server still works (mcp_server.py)
- ✅ Agent orchestration framework (works directly, no MCP required)
- ✅ Python API (can use DomainRegistry directly)

### User Experience Impact

**Expected Workflow**:
```
User → Connect to /sse/ → Receive endpoint → Make tool calls → Get results
```

**Current Broken Workflow**:
```
User → Connect to /sse/ → [Hang indefinitely] → Timeout → Failure
```

## Reproduction Steps

### Prerequisites
```bash
# Ensure dependencies installed
pixi run uv sync

# Ensure MCP server running
docker compose -f docker-compose.mcp.yml up -d
docker compose -f docker-compose.mcp.yml ps
# Should show: agent-orchestration-mcp Up 3 hours (healthy)
```

### Test 1: Official MCP SDK Client (Recommended)
```bash
pixi run uv run python test_mcp_native.py
```
**Expected**: Server sends endpoint event, tool calls work
**Actual**: Hangs at "SSE connection established" - never receives endpoint

### Test 2: Manual SSE Client
```bash
pixi run uv run python test_mcp_client.py
```
**Expected**: Receives endpoint event within 1 second
**Actual**: Hangs in event loop - `sse_client.events()` yields nothing

### Test 3: Bash/curl (Simplest Test)
```bash
bash test_mcp_workflow.sh
```
**Expected**: `curl` receives SSE data with endpoint
**Actual**: `ERROR: Failed to get session URL from SSE endpoint` - empty output

### Test 4: Direct curl (Raw HTTP)
```bash
curl -v http://localhost:8000/sse/
```
**Expected**: See SSE events streaming
**Actual**: Connection hangs open, no data received (must Ctrl+C to exit)

## Solution Approaches

### Option 1: Fix Buffer Flushing in SseServerTransport (Recommended)

**Problem**: MCP SDK's `SseServerTransport` not flushing after sending events

**Solution**: Investigate and fix buffer flushing in the SDK integration

**Files to Modify**: `src/agent_orchestration/mcp_server_http.py`

**Investigation Steps**:
1. Check if Starlette is configured for streaming responses
2. Verify SSE headers are set correctly (`Content-Type: text/event-stream`, `Cache-Control: no-cache`)
3. Check if SDK's `connect_sse()` method properly flushes the buffer
4. Look for any middleware that might be buffering responses

**Code Changes Needed**:
```python
# Option A: Manually implement SSE with proper flushing
async def handle_sse(scope, receive, send):
    """Handle SSE connections with explicit flushing."""
    # Send SSE headers
    await send({
        'type': 'http.response.start',
        'status': 200,
        'headers': [
            [b'content-type', b'text/event-stream'],
            [b'cache-control', b'no-cache'],
            [b'connection', b'keep-alive'],
        ],
    })

    # Generate session ID and send endpoint event
    session_id = str(uuid.uuid4())
    endpoint_event = f"event: endpoint\ndata: /messages?session_id={session_id}\n\n"

    await send({
        'type': 'http.response.body',
        'body': endpoint_event.encode(),
        'more_body': True,
    })

    # Continue with MCP protocol...
```

### Option 2: Use Alternative SSE Library

**Problem**: MCP SDK's SSE implementation has issues

**Solution**: Use a proven SSE library like `sse-starlette`

**Dependencies**: Add `sse-starlette` to pyproject.toml

**Code Changes**:
```python
from sse_starlette import EventSourceResponse

async def handle_sse(request):
    async def event_generator():
        session_id = str(uuid.uuid4())
        yield {
            "event": "endpoint",
            "data": f"/messages?session_id={session_id}"
        }
        # Send periodic pings
        while True:
            await asyncio.sleep(15)
            yield {"event": "ping", "data": str(datetime.now())}

    return EventSourceResponse(event_generator())
```

### Option 3: Switch to WebSocket Transport

**Problem**: SSE is inherently unidirectional and has buffering issues

**Solution**: Use WebSocket for bidirectional communication

**Trade-offs**:
- ✅ More reliable (no buffering issues)
- ✅ Bidirectional (better for MCP protocol)
- ❌ Requires rewriting client code
- ❌ Different protocol (less standard than SSE)

## Testing Strategy

### Validation Criteria

After fix is implemented, ALL of these must pass:

1. ✅ `bash test_mcp_workflow.sh` - Completes successfully
2. ✅ `pixi run uv run python test_mcp_native.py` - Lists tools and calls list_domains
3. ✅ `pixi run uv run python test_mcp_client.py` - Receives endpoint, makes tool call
4. ✅ `curl -v http://localhost:8000/sse/` - Receives endpoint event within 1 second
5. ✅ Claude Desktop integration works (can query agents)
6. ✅ Docker Desktop MCP Toolkit integration works

### Performance Requirements

- ⏱️ Endpoint event must be sent within 500ms of connection
- ⏱️ Ping events must be sent every 15 seconds (±1 second)
- 📊 Server must handle 10+ concurrent SSE connections without degradation
- 💾 Memory usage must remain stable over 1 hour of operation

## Next Steps

### Immediate Actions (Sprint 0 - Day 1)

1. **Investigate root cause** (2-4 hours)
   - Add debug logging to mcp_server_http.py
   - Trace SSE event generation and sending
   - Check response headers and buffering
   - Review MCP SDK source code for SseServerTransport

2. **Implement fix** (4-6 hours)
   - Choose solution approach (Option 1 recommended)
   - Modify mcp_server_http.py
   - Test locally with all three test clients
   - Verify Docker container works

3. **Validate fix** (2 hours)
   - Run all test scripts
   - Verify endpoint events received
   - Test tool calls work end-to-end
   - Check performance under load

### Documentation Updates (Sprint 0 - Day 2)

After fix is complete:

1. **Update MCP_TESTING_GUIDE.md**
   - Add troubleshooting section for SSE issues
   - Document the fix and what was broken
   - Update test examples with current output

2. **Update README.md**
   - Document HTTP MCP server setup properly
   - Fix installation instructions (pixi+uv, not pip)
   - Add section on testing MCP server

3. **Update DOCKER_DESKTOP_MCP_INTEGRATION_PLAN.md**
   - Add prerequisite: "SSE streaming must be working"
   - Link to this issue document
   - Update status to "READY TO PROCEED" after fix

4. **Create SSE_FIX_VERIFICATION.md**
   - Document what was broken
   - Explain the fix
   - Provide verification steps
   - Archive this issue document

## References

### MCP Protocol Specifications
- [MCP Specification](https://spec.modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [SSE Protocol Specification](https://html.spec.whatwg.org/multipage/server-sent-events.html)

### Internal Documentation
- [MCP_TESTING_GUIDE.md](MCP_TESTING_GUIDE.md) - Testing guide (needs update)
- [DOCKER_DESKTOP_MCP_INTEGRATION_PLAN.md](DOCKER_DESKTOP_MCP_INTEGRATION_PLAN.md) - Integration plan (blocked by this issue)
- [README.md](README.md) - Project overview (needs update)

### Related Issues
- Python 3.13 compatibility resolved (tree-sitter-languages disabled)
- MCP dependencies installed successfully (197 packages)
- Docker container healthy and responsive

---

**Last Updated**: 2025-12-07
**Assigned To**: [Pending Assignment]
**Estimated Effort**: 8-12 hours (investigation + fix + testing)
**Target Resolution**: Sprint 0 - Days 1-2
