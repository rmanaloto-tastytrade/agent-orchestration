# MCP Server Setup Guide

This guide explains how to set up the Agent Orchestration Framework as an MCP server for Claude Desktop.

## What is MCP?

MCP (Model Context Protocol) is a protocol that allows Claude Desktop to call external tools and services. By wrapping the agent orchestration framework as an MCP server, Claude can query domain-specific agents directly from the chat interface.

## Quick Start

### 1. Install Dependencies

```bash
# Install the agent orchestration package
cd /Users/ray.manaloto@tastytrade.com/dev/github/rmanaloto-tastytrade/agent_orchestration
pip install -e .

# Install MCP SDK
pip install mcp
```

### 2. Configure Claude Desktop

Add the MCP server to your Claude Desktop configuration file:

**Location**: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "agent-orchestration": {
      "command": "python3",
      "args": [
        "-m",
        "agent_orchestration.mcp_server"
      ],
      "env": {
        "PYTHONPATH": "/Users/ray.manaloto@tastytrade.com/dev/github/rmanaloto-tastytrade/agent_orchestration/src"
      }
    }
  }
}
```

### 3. Restart Claude Desktop

After updating the configuration, restart Claude Desktop completely (quit and reopen).

## Verifying the Setup

Once Claude Desktop restarts, you should see the agent orchestration tools available. You can test by asking Claude:

```
Can you list the available agent domains?
```

Claude should be able to call the `list_domains` tool and show you the Docker domain.

## Available Tools

The MCP server exposes three tools:

### 1. query_agent

Query domain-specific agents for expert answers.

**Parameters**:
- `question` (required): The question to ask
- `domain` (optional): Specific domain to query (e.g., "docker")
- `agent_type` (optional): Type of agent (default, buildkit, bake, devcontainer)

**Example**:
```
Ask the agent: How do I optimize BuildKit caching?
```

**Response Format**:
```json
{
  "answer": "Detailed answer from the agent...",
  "domain": "docker",
  "agent_type": "default",
  "sources": ["buildkit-docs.md", "caching.md"],
  "confidence": 0.85,
  "metadata": {
    "routing": "automatic",
    "query_length": 37
  }
}
```

### 2. list_domains

List all available domains and their capabilities.

**Example**:
```
What domains are available in the agent system?
```

**Response Format**:
```json
{
  "total_domains": 1,
  "domains": [
    {
      "name": "docker",
      "display_name": "Docker & Container Orchestration",
      "version": "1.0.0",
      "description": "Expert knowledge about Docker...",
      "keywords": ["docker", "buildkit", "devcontainer", ...],
      "initialized": true
    }
  ]
}
```

### 3. route_query

Determine which domain should handle a query without executing it.

**Parameters**:
- `question` (required): The question to route

**Example**:
```
Which domain would handle: "How do I set up a DevContainer?"
```

**Response Format**:
```json
{
  "question": "How do I set up a DevContainer?",
  "domain": "docker",
  "routed": true,
  "available_domains": ["docker"]
}
```

## Usage Examples

### Example 1: Basic Question

**User**: "How do I optimize BuildKit caching for faster builds?"

**What happens**:
1. Claude calls `query_agent` tool with the question
2. MCP server routes to Docker domain (automatic)
3. Docker agent queries knowledge base
4. Returns answer with 85% confidence and sources
5. Claude presents the answer naturally to you

### Example 2: Specific Domain Query

**User**: "Ask the Docker Buildkit agent about cache optimization"

**What happens**:
1. Claude calls `query_agent` with domain="docker" and agent_type="buildkit"
2. MCP server creates specialized BuildKit agent
3. Returns expert BuildKit-specific answer
4. Claude formats and presents the response

### Example 3: Domain Discovery

**User**: "What expertise areas are available?"

**What happens**:
1. Claude calls `list_domains` tool
2. MCP server returns list of all registered domains
3. Claude summarizes available expertise areas

## Architecture Flow

```
┌─────────────────┐
│   User Query    │
│  (Claude Chat)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Claude Desktop │
│  (MCP Client)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   MCP Server    │
│  (stdio comms)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ DomainRegistry  │
│ (query routing) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Domain Agent   │
│ (Docker, etc.)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Knowledge Base  │
│ (markdown docs) │
└─────────────────┘
```

## Troubleshooting

### Tools Not Showing Up

1. **Check configuration file location**:
   ```bash
   cat ~/Library/Application\ Support/Claude/claude_desktop_config.json
   ```

2. **Verify Python path**:
   ```bash
   python3 -c "import agent_orchestration; print(agent_orchestration.__file__)"
   ```

3. **Test MCP server directly**:
   ```bash
   cd /Users/ray.manaloto@tastytrade.com/dev/github/rmanaloto-tastytrade/agent_orchestration
   PYTHONPATH=src python3 -m agent_orchestration.mcp_server
   ```

   You should see: `INFO:__main__:Starting Agent Orchestration MCP Server...`

### Server Errors

**Check Claude Desktop logs**:
```bash
tail -f ~/Library/Logs/Claude/mcp*.log
```

**Common issues**:
- **Module not found**: Update PYTHONPATH in config
- **Import errors**: Reinstall package with `pip install -e .`
- **Permission errors**: Check file permissions

### Testing Without Claude Desktop

You can test the MCP server using the MCP inspector:

```bash
# Install MCP inspector
npm install -g @modelcontextprotocol/inspector

# Run inspector
mcp-inspector python3 -m agent_orchestration.mcp_server
```

This opens a web UI where you can test the tools directly.

## Advanced Configuration

### Adding More Domains

To add additional domains (e.g., Kubernetes), update `mcp_server.py`:

```python
def initialize_registry() -> None:
    """Initialize the domain registry with available domains."""
    # Existing Docker domain
    docker_domain = DockerDomain()
    registry.register(docker_domain)

    # Add new domain
    k8s_domain = KubernetesDomain()
    registry.register(k8s_domain)

    registry.initialize_all()
```

### Using with Claude API

The MCP server can also enhance responses with Claude API if you set an API key:

```json
{
  "mcpServers": {
    "agent-orchestration": {
      "command": "python3",
      "args": ["-m", "agent_orchestration.mcp_server"],
      "env": {
        "PYTHONPATH": "/path/to/agent_orchestration/src",
        "ANTHROPIC_API_KEY": "your-api-key-here"
      }
    }
  }
}
```

## Performance

| Operation | Time | Notes |
|-----------|------|-------|
| MCP server startup | ~50ms | One-time on Claude Desktop launch |
| Tool discovery | <1ms | Cached by Claude Desktop |
| Query routing | <1ms | Keyword matching |
| Document retrieval | ~50ms | From local files |
| Total query time | ~100ms | End-to-end (without Claude API) |

## Security Notes

- The MCP server runs locally on your machine
- No data is sent to external services (unless using Claude API)
- All documentation is stored locally
- Communication uses stdio (standard input/output)

## Next Steps

1. **Test Basic Queries**: Try asking Claude questions about Docker
2. **Add More Domains**: Implement Kubernetes, Terraform, AWS domains
3. **Enhance Knowledge Base**: Add more documentation to domains
4. **Monitor Usage**: Check logs to see how queries are routed
5. **Customize Responses**: Modify agent implementations for your needs

## Resources

- **MCP Documentation**: https://modelcontextprotocol.io/
- **Claude Desktop**: https://claude.ai/download
- **Framework Code**: `/src/agent_orchestration/`
- **Examples**: `/examples/`
- **Tests**: `/tests/`
