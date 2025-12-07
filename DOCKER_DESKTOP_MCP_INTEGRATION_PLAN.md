# Docker Desktop MCP Integration - Modern Best Practices

## 🚨 CRITICAL BLOCKER - READ FIRST

**Status**: ❌ **BLOCKED - SSE STREAMING NOT WORKING**

**Issue**: The MCP HTTP server cannot send SSE events to clients, making ALL MCP functionality impossible.

**Impact**:
- ❌ No tool calls can be made (no session can be established)
- ❌ All test clients hang or timeout
- ❌ Cannot proceed with Docker Desktop integration
- ❌ Claude Desktop integration blocked

**Priority**: P0 - Must fix before ANY other work

**Full Details**: See [SSE_STREAMING_CRITICAL_ISSUE.md](SSE_STREAMING_CRITICAL_ISSUE.md)

**Action Required**: Fix SSE buffer flushing issue in `src/agent_orchestration/mcp_server_http.py:309-330`

**Estimated Time**: 8-12 hours (investigation + fix + testing)

---

## Executive Summary

**Goal**: Dynamically add Agent Orchestration MCP server to Docker Desktop's MCP Toolkit WITHOUT restarting Docker Desktop

**Current Status**:
- 🚨 **CRITICAL BLOCKER**: SSE streaming not working - [See Issue](SSE_STREAMING_CRITICAL_ISSUE.md)
- ❌ Dynamic MCP tools: **DISABLED**
- ✅ MCP Gateway: Running (26 servers enabled)
- ✅ Docker MCP CLI: Available
- ❌ Our server: Not in official catalog
- ⏸️ **ALL WORK PAUSED** until SSE issue resolved

## Modern Best Practice: Dynamic MCP (Recommended)

### What is Dynamic MCP?

**Dynamic MCP** allows AI agents to discover and activate MCP servers **during conversations WITHOUT restarting Docker Desktop**. This is Docker's **official modern approach** for adding MCP servers dynamically.

**Key Benefits**:
- ✅ No Docker Desktop restart required
- ✅ Runtime server activation
- ✅ AI-agent driven discovery via `mcp-find`
- ✅ Automatic installation via `mcp-add`
- ✅ Session-based server management

### Prerequisites

- **Docker Desktop 4.50+** ✅
- **MCP Toolkit enabled** ✅
- **Compatible LLM client** (Claude Desktop, VS Code, Claude Code) ✅
- **Dynamic tools feature enabled** ❌ (Currently disabled)

## Implementation Path

### Option A: Add to Official Docker MCP Catalog (Recommended for Production)

**Process**:
1. Submit PR to https://github.com/docker/mcp-registry
2. Include server metadata, image, tools list
3. Docker reviews and approves (24 hour turnaround)
4. Server becomes available in Docker Hub `mcp/` namespace
5. **Users can add dynamically**: "Add the agent-orchestration server"

**Pros**:
- Official Docker support
- Discoverable by all Docker Desktop users
- Cryptographically signed images
- Automatic updates via catalog

**Cons**:
- Requires PR approval
- Public visibility required
- Must meet Docker's quality standards

### Option B: Custom Catalog for Development (Recommended for Testing)

**Process**:
1. Create custom MCP catalog file
2. Add server entry with local image reference
3. Import catalog: `docker mcp catalog import <file>`
4. Enable dynamic tools: `docker mcp feature enable dynamic-tools`
5. Server discoverable via `mcp-find`

**Pros**:
- No PR required
- Private/internal use
- Fast iteration
- Full control

**Cons**:
- Manual catalog management
- Not discoverable by other users
- No automatic updates

### Option C: Pre-configured Server (Traditional, Not Dynamic)

**Process**:
1. Enable server: `docker mcp server enable agent-orchestration`
2. Configure: `docker mcp config set agent-orchestration <config>`
3. Connect client: `docker mcp client connect claude`
4. **Requires Docker Desktop restart after config changes**

**Pros**:
- Simpler setup
- No dynamic tools needed

**Cons**:
- ❌ Requires restart for changes
- ❌ Not AI-agent discoverable
- ❌ Not modern approach

## Recommended Implementation: Option B (Custom Catalog)

### Step 1: Enable Dynamic MCP Tools

```bash
# Enable dynamic MCP features
docker mcp feature enable dynamic-tools

# Verify
docker mcp feature list
```

### Step 2: Create Custom Catalog Entry

Create `/Users/ray.manaloto@tastytrade.com/dev/github/rmanaloto-tastytrade/agent_orchestration/mcp-catalog-entry.yaml`:

```yaml
version: 3
name: tastytrade-internal
displayName: TastyTrade Internal MCP Catalog
registry:
  agent-orchestration:
    description: "Expert knowledge about Docker, BuildKit, DevContainers, and container optimization. Provides domain-specific answers with confidence scores and source attribution."
    title: "Docker Expertise Agent"
    type: server
    dateAdded: "2025-12-07T00:00:00Z"
    image: agent-orchestration-mcp-http:latest
    ref: "v1.0.0"
    tools:
      - name: query_agent
        description: "Query domain-specific agents for expert answers with automatic routing"
      - name: list_domains
        description: "List all available domains and their capabilities"
      - name: route_query
        description: "Determine which domain should handle a query"
    prompts: 0
    resources:
      - uri: "agent-orchestration://domains"
        name: "Available Domains"
        description: "List of registered domains"
    metadata:
      category: devops
      tags:
        - docker
        - buildkit
        - devcontainer
        - optimization
      domains:
        - docker
        - buildkit
        - devcontainer
      agent_types:
        - default
        - buildkit
        - bake
        - devcontainer
```

### Step 3: Import Custom Catalog

```bash
# Import catalog
cd /Users/ray.manaloto@tastytrade.com/dev/github/rmanaloto-tastytrade/agent_orchestration
docker mcp catalog import mcp-catalog-entry.yaml

# Verify catalog
docker mcp catalog ls
docker mcp catalog show tastytrade-internal
```

### Step 4: Verify Server is Discoverable

```bash
# Search for server
docker mcp server list | grep agent-orchestration

# Check gateway is running
docker mcp gateway run --help
```

### Step 5: Start MCP Server Container

```bash
# Ensure container is running and healthy
docker compose -f docker-compose.mcp.yml up -d
docker compose -f docker-compose.mcp.yml ps

# Verify health
curl -s http://localhost:8000/sse 2>&1 | head -5
```

### Step 6: Connect to AI Client

```bash
# Connect Claude Code to MCP Gateway
docker mcp client connect claude-code

# Or for Claude Desktop
docker mcp client connect claude

# Verify connection
claude mcp list
```

### Step 7: Test Dynamic Discovery (AI-driven)

In your AI client, try:
- **"What MCP servers are available for Docker?"**
- **"Add the Docker Expertise Agent server"**
- **"Use agent-orchestration to explain BuildKit caching"**

The AI will use `mcp-find` → `mcp-add` → `mcp-exec` automatically!

## Validation Commands

### Verify Dynamic Tools Enabled

```bash
docker mcp feature list | grep dynamic-tools
# Should show: dynamic-tools enabled
```

### Verify Server in Catalog

```bash
docker mcp catalog show tastytrade-internal | grep agent-orchestration
```

### Verify Server Enabled

```bash
docker mcp server list | grep agent-orchestration
```

### Verify Gateway Connection

```bash
# Check gateway is accessible
curl -s http://localhost:8000/sse 2>&1 | head -5

# List available tools via gateway
curl -X POST http://localhost:8000/messages \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/list"
  }'
```

### Verify AI Client Connection

```bash
# For Claude Code
claude mcp list

# Should show:
# MCP_DOCKER: docker mcp gateway run - ✓ Connected
```

### Test Server Functionality

```bash
# Direct tool test
curl -X POST http://localhost:8000/messages \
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

## Using Docker AI for Validation

```bash
# Validate Dockerfile for MCP server
docker ai rate Dockerfile.mcp-http

# Get feedback on configuration
docker ai "How can I improve my MCP server Docker setup?"

# General inquiry
docker ai "What can you do?"
```

## Troubleshooting

### Dynamic Tools Not Working

```bash
# Ensure feature is enabled
docker mcp feature enable dynamic-tools

# Restart connected clients (not Docker Desktop!)
# For Claude Code: restart Claude Code
# For Claude Desktop: restart application
```

### Server Not Discoverable

```bash
# Verify catalog imported
docker mcp catalog ls

# Verify server in catalog
docker mcp catalog show tastytrade-internal

# Re-import if needed
docker mcp catalog import mcp-catalog-entry.yaml
```

### Container Not Healthy

```bash
# Check container status
docker compose -f docker-compose.mcp.yml ps

# Check logs
docker compose -f docker-compose.mcp.yml logs --tail 50 mcp-server

# Restart container
docker compose -f docker-compose.mcp.yml restart mcp-server
```

### Gateway Connection Issues

```bash
# Verify MCP Gateway is running
ps aux | grep "docker mcp gateway"

# Check port 8000 is not in use
lsof -i :8000

# Test SSE endpoint
curl -v http://localhost:8000/sse
```

## Session-Based vs Persistent Servers

### Session-Based (Dynamic MCP)
- Added with `mcp-add` tool
- Active only in current session
- Must be re-added for new sessions
- Ideal for ad-hoc exploration

### Persistent (Pre-configured)
- Enabled with `docker mcp server enable`
- Available across all sessions
- Requires restart after config changes
- Ideal for commonly-used servers

## Security Considerations

**Dynamic MCP Security**:
- ✅ Catalog servers are cryptographically signed
- ✅ Servers run in isolated containers
- ✅ Resource-constrained execution
- ✅ Credential injection managed by gateway
- ✅ Code-mode runs in sandboxed environments

**Custom Catalog Security**:
- ⚠️ Local images not signed by Docker
- ✅ Still run in isolated containers
- ⚠️ Verify image integrity manually
- ✅ Gateway manages credentials securely

## Architecture Overview

```
┌─────────────────────┐
│   AI Client         │
│ (Claude Code/       │
│  Claude Desktop)    │
└──────────┬──────────┘
           │
           │ stdio
           ▼
┌─────────────────────┐
│  Docker MCP Gateway │◄──── Manages all MCP servers
│  (Port: varies)     │
└──────────┬──────────┘
           │
           │ Dynamic Discovery
           ▼
┌─────────────────────┐
│  MCP Catalog        │
│  - Official         │
│  - Custom           │
└──────────┬──────────┘
           │
           │ Tool Calls
           ▼
┌─────────────────────┐
│  Agent              │
│  Orchestration      │
│  MCP Server         │
│  (localhost:8000)   │
│  HTTP/SSE           │
└─────────────────────┘
```

## References

- [Docker MCP Toolkit Documentation](https://docs.docker.com/ai/mcp-catalog-and-toolkit/)
- [Dynamic MCP Guide](https://docs.docker.com/ai/mcp-catalog-and-toolkit/dynamic-mcp/)
- [MCP Gateway Documentation](https://docs.docker.com/ai/mcp-catalog-and-toolkit/mcp-gateway/)
- [Docker MCP Registry](https://github.com/docker/mcp-registry)
- [Docker MCP Gateway GitHub](https://github.com/docker/mcp-gateway)
- [Gordon AI Assistant](https://docs.docker.com/ai/gordon/)

## Next Steps

### Sprint 0 - Critical Blocker (CURRENT PRIORITY)

**Must Complete Before Proceeding**:

1. 🚨 **FIX SSE STREAMING ISSUE** - [See Critical Issue Document](SSE_STREAMING_CRITICAL_ISSUE.md)
   - **Priority**: P0 - CRITICAL BLOCKER
   - **Estimated Time**: 8-12 hours
   - **Tasks**:
     - Investigate root cause (SSE buffer not flushing)
     - Implement fix in `mcp_server_http.py:309-330`
     - Validate with all three test clients
     - Verify endpoint events received within 500ms
   - **Validation Criteria**:
     - ✅ `bash test_mcp_workflow.sh` passes
     - ✅ `pixi run uv run python test_mcp_native.py` passes
     - ✅ `pixi run uv run python test_mcp_client.py` passes
     - ✅ Tool calls work end-to-end

### Sprint 1 - Docker Desktop Integration (BLOCKED UNTIL SPRINT 0 COMPLETE)

**Once SSE issue is resolved**:

2. ⏸️ Enable dynamic-tools feature
3. ⏸️ Create custom catalog entry
4. ⏸️ Import catalog
5. ⏸️ Test dynamic discovery
6. ⏸️ Validate with AI client
7. ⏸️ (Optional) Submit to official catalog for public use

---

**Document Version**: 1.1
**Last Updated**: 2025-12-07
**Status**: ❌ BLOCKED - SSE streaming issue must be fixed first
**Blocker**: [SSE_STREAMING_CRITICAL_ISSUE.md](SSE_STREAMING_CRITICAL_ISSUE.md)
