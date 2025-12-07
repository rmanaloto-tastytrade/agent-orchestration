# MCP Toolkit Integration Guide

Complete guide for using the Agent Orchestration MCP server with Docker's MCP toolkit and any MCP-compatible tool.

## Overview

This MCP server can be accessed in two modes:

1. **Stdio Mode**: Direct process communication (for Claude Desktop, etc.)
2. **HTTP Mode**: Network-accessible HTTP/SSE server (for any tool)

## Quick Start - HTTP Mode (Universal Access)

### 1. Start the HTTP Server

```bash
cd /Users/ray.manaloto@tastytrade.com/dev/github/rmanaloto-tastytrade/agent_orchestration

# Start with Docker Compose
docker compose -f docker-compose.mcp.yml up -d

# Server will be available at http://localhost:8000
```

### 2. Connect From Any Tool

The server exposes standard MCP endpoints:

- **SSE Endpoint**: `http://localhost:8000/sse`
- **Messages Endpoint**: `http://localhost:8000/messages` (POST)

Any MCP-compatible tool can connect to these endpoints.

## HTTP Mode Details

### Using Docker Compose (Recommended)

**Start the server:**
```bash
docker compose -f docker-compose.mcp.yml up -d
```

**Check status:**
```bash
docker compose -f docker-compose.mcp.yml ps
docker compose -f docker-compose.mcp.yml logs
```

**Stop the server:**
```bash
docker compose -f docker-compose.mcp.yml down
```

### Manual Docker Run

```bash
# Build image
docker build -f Dockerfile.mcp-http -t agent-orchestration-mcp-http:latest .

# Run server
docker run -d \
  --name agent-orchestration-mcp \
  -p 8000:8000 \
  agent-orchestration-mcp-http:latest

# Check logs
docker logs -f agent-orchestration-mcp
```

### Environment Variables

Configure the server using environment variables:

```bash
docker run -d \
  -p 8000:8000 \
  -e HOST=0.0.0.0 \
  -e PORT=8000 \
  -e ANTHROPIC_API_KEY=your-api-key-here \
  agent-orchestration-mcp-http:latest
```

## Tool Integration Examples

### Python Client

```python
import requests
import json

# Connect to MCP server
mcp_url = "http://localhost:8000"

# List available domains
response = requests.post(
    f"{mcp_url}/messages",
    json={
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "list_domains",
            "arguments": {}
        }
    }
)

domains = response.json()
print(json.dumps(domains, indent=2))

# Query agent
response = requests.post(
    f"{mcp_url}/messages",
    json={
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {
            "name": "query_agent",
            "arguments": {
                "question": "How do I optimize BuildKit caching?"
            }
        }
    }
)

answer = response.json()
print(json.dumps(answer, indent=2))
```

### JavaScript/TypeScript Client

```typescript
// Using MCP SDK
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { SSEClientTransport } from "@modelcontextprotocol/sdk/client/sse.js";

// Connect to server
const transport = new SSEClientTransport(
  new URL("http://localhost:8000/sse")
);

const client = new Client({
  name: "my-mcp-client",
  version: "1.0.0",
}, {
  capabilities: {}
});

await client.connect(transport);

// List tools
const tools = await client.listTools();
console.log("Available tools:", tools);

// Call tool
const result = await client.callTool({
  name: "query_agent",
  arguments: {
    question: "How do I use Docker Bake for multi-platform builds?"
  }
});

console.log("Answer:", result);
```

### Curl Examples

**List domains:**
```bash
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

**Query agent:**
```bash
curl -X POST http://localhost:8000/messages \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {
      "name": "query_agent",
      "arguments": {
        "question": "What are DevContainer best practices?"
      }
    }
  }'
```

**Route query:**
```bash
curl -X POST http://localhost:8000/messages \
  -H "Content-Type": application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "route_query",
      "arguments": {
        "question": "How do I optimize multi-stage builds?"
      }
    }
  }'
```

## Stdio Mode (Direct Integration)

For tools that support stdio communication:

```bash
# Run with Docker
docker run --rm -i agent-orchestration-mcp:latest

# Or with Python directly
python -m agent_orchestration.mcp_server
```

## MCP Manifest

The server provides a manifest at `mcp-manifest.json` with:

- Server capabilities
- Available tools and resources
- Domain information
- Docker configuration

## Available Tools

### 1. query_agent

Query domain-specific agents for expert answers.

**Parameters:**
- `question` (required): The question to ask
- `domain` (optional): Specific domain (`docker`)
- `agent_type` (optional): Agent type (`default`, `buildkit`, `bake`, `devcontainer`)

**Returns:**
```json
{
  "answer": "Detailed answer...",
  "domain": "docker",
  "agent_type": "default",
  "sources": ["file1.md", "file2.md"],
  "confidence": 0.85,
  "metadata": {
    "routing": "automatic",
    "query_length": 42
  }
}
```

### 2. list_domains

List all available domains and their capabilities.

**Parameters:** None

**Returns:**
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

Determine which domain should handle a query.

**Parameters:**
- `question` (required): The question to route

**Returns:**
```json
{
  "question": "How do I use DevContainers?",
  "domain": "docker",
  "routed": true,
  "available_domains": ["docker"]
}
```

## Network Configuration

### Port Mapping

Default configuration:
- **Host**: `0.0.0.0` (all interfaces)
- **Port**: `8000`

Change with environment variables:
```bash
docker run -p 9000:9000 -e PORT=9000 agent-orchestration-mcp-http:latest
```

### Firewall Rules

If accessing from remote machines:

```bash
# Allow port 8000
sudo ufw allow 8000/tcp

# Or specific IP
sudo ufw allow from 192.168.1.0/24 to any port 8000
```

### Reverse Proxy

**Nginx example:**
```nginx
server {
    listen 80;
    server_name mcp.example.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

### Docker Networks

Connect to existing Docker networks:

```yaml
# docker-compose.override.yml
version: '3.8'

services:
  mcp-server:
    networks:
      - my-existing-network

networks:
  my-existing-network:
    external: true
```

## Production Deployment

### Resource Limits

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  mcp-server:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 2G
        reservations:
          cpus: '1.0'
          memory: 512M
      restart_policy:
        condition: on-failure
        max_attempts: 3
```

### Monitoring

**Health Check:**
```bash
curl -f http://localhost:8000/sse || exit 1
```

**Docker health:**
```bash
docker inspect --format='{{.State.Health.Status}}' agent-orchestration-mcp
```

### Logging

```bash
# View logs
docker compose -f docker-compose.mcp.yml logs -f

# Log rotation
docker compose -f docker-compose.mcp.yml logs --tail=100
```

## Troubleshooting

### Server Not Starting

1. **Check port availability:**
   ```bash
   lsof -i :8000
   ```

2. **Check Docker logs:**
   ```bash
   docker logs agent-orchestration-mcp
   ```

3. **Verify image:**
   ```bash
   docker images | grep agent-orchestration-mcp-http
   ```

### Connection Refused

1. **Check server is running:**
   ```bash
   docker ps | grep agent-orchestration-mcp
   ```

2. **Test locally:**
   ```bash
   curl http://localhost:8000/sse
   ```

3. **Check firewall:**
   ```bash
   sudo ufw status
   ```

### Slow Responses

1. **Check resource usage:**
   ```bash
   docker stats agent-orchestration-mcp
   ```

2. **Increase resources:**
   ```yaml
   # docker-compose.mcp.yml
   deploy:
     resources:
       limits:
         cpus: '4.0'
         memory: 4G
   ```

## Comparison: HTTP vs Stdio Mode

| Feature | HTTP Mode | Stdio Mode |
|---------|-----------|------------|
| **Accessibility** | Any tool, any network | Direct connection only |
| **Setup** | Docker Compose | Single command |
| **Performance** | Network latency | Near-zero latency |
| **Scalability** | Multiple clients | Single client |
| **Use Case** | Production, shared access | Local development |
| **Startup Time** | ~2-3s | ~1-2s |

## Security Considerations

### Authentication

For production, add authentication:

```python
# Add to mcp_server_http.py
from starlette.middleware import Middleware
from starlette.middleware.authentication import AuthenticationMiddleware

# Implement auth backend
```

### HTTPS

Use a reverse proxy (Nginx/Caddy) for HTTPS:

```bash
# With Caddy
caddy reverse-proxy --from mcp.example.com --to localhost:8000
```

### Network Isolation

Run in isolated Docker network:

```yaml
networks:
  mcp-network:
    driver: bridge
    internal: true  # No external access
```

## Next Steps

1. **Test with your tool**: Connect using the HTTP endpoints
2. **Monitor performance**: Check response times and resource usage
3. **Scale if needed**: Add more instances behind a load balancer
4. **Add domains**: Implement additional knowledge domains
5. **Customize**: Modify server for your specific requirements

## Related Documentation

- [MCP_SETUP.md](MCP_SETUP.md) - Stdio mode setup
- [MCP_DOCKER_SETUP.md](MCP_DOCKER_SETUP.md) - Docker basics
- [README.md](README.md) - Project overview
- [mcp-manifest.json](mcp-manifest.json) - Server manifest

## Support

- **GitHub**: https://github.com/rmanaloto-tastytrade/agent-orchestration
- **Issues**: Report bugs and feature requests
- **Email**: ray.manaloto@tastytrade.com
