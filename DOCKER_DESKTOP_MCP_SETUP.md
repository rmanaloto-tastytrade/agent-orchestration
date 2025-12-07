# Docker Desktop MCP Integration Guide

Complete guide to add the Agent Orchestration MCP server to Docker Desktop's MCP toolkit.

## Overview

Docker Desktop's AI assistant can connect to MCP servers to extend its capabilities. This guide shows how to register our Agent Orchestration MCP server with Docker Desktop.

## Prerequisites

1. **Docker Desktop 4.27+** with AI features enabled
2. **MCP Server Running**: Our HTTP server on port 8000
3. **Network Access**: Docker Desktop can reach localhost:8000

## Quick Setup

### Step 1: Start the MCP Server

```bash
cd /Users/ray.manaloto@tastytrade.com/dev/github/rmanaloto-tastytrade/agent_orchestration

# Start the server
docker compose -f docker-compose.mcp.yml up -d

# Verify it's running
docker compose -f docker-compose.mcp.yml ps
curl http://localhost:8000/sse
```

### Step 2: Configure Docker Desktop

Docker Desktop's MCP configuration is typically located at:

**macOS:**
```
~/Library/Application Support/Docker/ai-config.json
```

**Windows:**
```
%APPDATA%\Docker\ai-config.json
```

**Linux:**
```
~/.config/docker/ai-config.json
```

### Step 3: Add MCP Server Configuration

Create or edit the `ai-config.json` file:

```json
{
  "version": "1.0",
  "mcpServers": {
    "agent-orchestration": {
      "type": "http",
      "url": "http://localhost:8000",
      "endpoints": {
        "sse": "/sse",
        "messages": "/messages"
      },
      "name": "Docker Expertise Agent",
      "description": "Expert knowledge about Docker, BuildKit, DevContainers, and container optimization",
      "capabilities": {
        "tools": true,
        "resources": true
      },
      "health": {
        "endpoint": "/sse",
        "interval": 60
      }
    }
  }
}
```

### Step 4: Restart Docker Desktop

1. Open Docker Desktop
2. Go to **Settings** → **Resources** → **Advanced**
3. Click **Apply & Restart**

Or restart from command line:

```bash
# macOS
osascript -e 'quit app "Docker"'
open -a Docker

# Linux
systemctl --user restart docker-desktop
```

### Step 5: Verify Integration

1. Open Docker Desktop
2. Click on the **AI Assistant** icon
3. Check if "Docker Expertise Agent" appears in available tools
4. Test with a query: "How do I optimize BuildKit caching?"

## Alternative: Docker Desktop UI Configuration

If Docker Desktop supports UI-based MCP server management:

1. **Open Docker Desktop**
2. **Settings** → **AI** or **Extensions** → **MCP Servers**
3. Click **Add Server**
4. Fill in:
   - **Name**: `Docker Expertise Agent`
   - **Type**: `HTTP/SSE`
   - **URL**: `http://localhost:8000`
   - **SSE Endpoint**: `/sse`
   - **Messages Endpoint**: `/messages`
5. Click **Save** and **Test Connection**

## Configuration Options

### Full Configuration Example

```json
{
  "version": "1.0",
  "mcpServers": {
    "agent-orchestration": {
      "type": "http",
      "url": "http://localhost:8000",
      "endpoints": {
        "sse": "/sse",
        "messages": "/messages"
      },
      "name": "Docker Expertise Agent",
      "description": "Expert knowledge about Docker, BuildKit, DevContainers, and container optimization",
      "version": "1.0.0",
      "capabilities": {
        "tools": true,
        "resources": true,
        "prompts": false
      },
      "health": {
        "endpoint": "/sse",
        "interval": 60,
        "timeout": 10,
        "retries": 3
      },
      "authentication": {
        "type": "none"
      },
      "metadata": {
        "domains": ["docker", "buildkit", "devcontainer"],
        "agent_types": ["default", "buildkit", "bake", "devcontainer"],
        "documentation": "https://github.com/rmanaloto-tastytrade/agent-orchestration"
      }
    }
  },
  "ui": {
    "showInAssistant": true,
    "priority": 10
  }
}
```

### Configuration Properties

| Property | Description | Required |
|----------|-------------|----------|
| `type` | Connection type: `http`, `stdio`, or `sse` | Yes |
| `url` | Base URL of the MCP server | Yes |
| `endpoints.sse` | SSE endpoint path | Yes (for HTTP) |
| `endpoints.messages` | POST messages endpoint | Yes (for HTTP) |
| `name` | Display name in Docker Desktop | Yes |
| `description` | Server description for users | No |
| `capabilities.tools` | Server provides tools | No (default: false) |
| `capabilities.resources` | Server provides resources | No (default: false) |
| `health.endpoint` | Health check endpoint | No |
| `health.interval` | Health check interval (seconds) | No (default: 60) |

## Testing the Integration

### 1. Check Server Availability

```bash
# Test SSE endpoint
curl http://localhost:8000/sse

# Test list_domains tool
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

### 2. Test from Docker Desktop

Open Docker Desktop AI Assistant and try:

**Query 1: List Available Domains**
```
What domains are available in the Docker Expertise Agent?
```

**Query 2: Ask About BuildKit**
```
How do I optimize BuildKit caching for multi-stage builds?
```

**Query 3: DevContainers Question**
```
What are best practices for DevContainer configuration?
```

## Troubleshooting

### Server Not Appearing in Docker Desktop

**Check 1: Verify server is running**
```bash
docker ps | grep agent-orchestration-mcp
curl http://localhost:8000/sse
```

**Check 2: Validate JSON configuration**
```bash
# macOS
python3 -m json.tool ~/Library/Application\ Support/Docker/ai-config.json

# Check for syntax errors
```

**Check 3: Check Docker Desktop logs**
```bash
# macOS
~/Library/Containers/com.docker.docker/Data/log/host/
```

### Connection Refused Errors

**Check 1: Port accessibility**
```bash
lsof -i :8000
netstat -an | grep 8000
```

**Check 2: Firewall settings**
```bash
# macOS - Allow Docker Desktop
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --add /Applications/Docker.app
```

**Check 3: Use host.docker.internal**

For Docker Desktop, use `host.docker.internal` instead of `localhost`:

```json
{
  "url": "http://host.docker.internal:8000"
}
```

### Tools Not Working

**Check 1: Verify tool availability**
```bash
curl -X POST http://localhost:8000/messages \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/list",
    "params": {}
  }'
```

**Check 2: Check server logs**
```bash
docker compose -f docker-compose.mcp.yml logs -f
```

### Slow Responses

**Check 1: Server resource usage**
```bash
docker stats agent-orchestration-mcp
```

**Check 2: Increase resource limits**

Edit `docker-compose.mcp.yml`:
```yaml
deploy:
  resources:
    limits:
      cpus: '4.0'
      memory: 2G
```

Then restart:
```bash
docker compose -f docker-compose.mcp.yml down
docker compose -f docker-compose.mcp.yml up -d
```

## Advanced Configuration

### Multiple MCP Servers

```json
{
  "version": "1.0",
  "mcpServers": {
    "agent-orchestration": {
      "type": "http",
      "url": "http://localhost:8000",
      "name": "Docker Expertise Agent"
    },
    "another-server": {
      "type": "http",
      "url": "http://localhost:8001",
      "name": "Another MCP Server"
    }
  }
}
```

### Custom Authentication

If you add authentication to the server:

```json
{
  "agent-orchestration": {
    "type": "http",
    "url": "http://localhost:8000",
    "authentication": {
      "type": "bearer",
      "token": "${DOCKER_MCP_TOKEN}"
    }
  }
}
```

### Network-Accessible Server

For remote access:

```json
{
  "agent-orchestration": {
    "type": "http",
    "url": "https://mcp.example.com:8000",
    "tls": {
      "verify": true,
      "ca": "/path/to/ca.pem"
    }
  }
}
```

## Production Deployment

### 1. Enable HTTPS

Use a reverse proxy (Nginx/Caddy):

```bash
# With Caddy
caddy reverse-proxy --from mcp.example.com --to localhost:8000
```

Update configuration:
```json
{
  "url": "https://mcp.example.com"
}
```

### 2. Add Health Monitoring

```json
{
  "health": {
    "endpoint": "/sse",
    "interval": 30,
    "timeout": 5,
    "retries": 3,
    "alerting": {
      "enabled": true,
      "webhook": "https://hooks.slack.com/..."
    }
  }
}
```

### 3. Enable Logging

```yaml
# docker-compose.mcp.yml
services:
  mcp-server:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

## Security Considerations

### 1. Network Isolation

Run server in isolated network:
```yaml
networks:
  mcp-network:
    driver: bridge
    internal: true  # No external access
```

### 2. Authentication

Add middleware authentication in `mcp_server_http.py`:
```python
from starlette.middleware.authentication import AuthenticationMiddleware
```

### 3. Rate Limiting

Add rate limiting:
```python
from slowapi import Limiter
limiter = Limiter(key_func=lambda: "global")
```

## Next Steps

1. **Test Integration**: Verify all 3 tools work from Docker Desktop
2. **Monitor Performance**: Check response times and resource usage
3. **Add More Domains**: Extend knowledge base with new domains
4. **Configure Alerts**: Set up monitoring and alerting
5. **Share Configuration**: Document setup for team members

## Related Documentation

- [MCP_TOOLKIT_GUIDE.md](MCP_TOOLKIT_GUIDE.md) - HTTP server setup
- [MCP_SETUP.md](MCP_SETUP.md) - Stdio mode setup
- [mcp-manifest.json](mcp-manifest.json) - Server capabilities
- [README.md](README.md) - Project overview

## Support

- **GitHub**: https://github.com/rmanaloto-tastytrade/agent-orchestration
- **Issues**: Report Docker Desktop integration issues
- **Email**: ray.manaloto@tastytrade.com
