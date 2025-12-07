# Running MCP Server via Docker

This guide shows how to run the Agent Orchestration MCP server using Docker, which is simpler than installing Python dependencies locally.

## Quick Start

### 1. Build the Docker Image

```bash
cd /Users/ray.manaloto@tastytrade.com/dev/github/rmanaloto-tastytrade/agent_orchestration

# Build the MCP server image
docker build -f Dockerfile.mcp -t agent-orchestration-mcp:latest .
```

### 2. Test the Docker Image

```bash
# Test that the container runs
docker run --rm agent-orchestration-mcp:latest python -c "import agent_orchestration; print('✓ Package imported successfully')"
```

### 3. Configure Claude Desktop with Docker

Update your Claude Desktop configuration at `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "agent-orchestration": {
      "command": "docker",
      "args": [
        "run",
        "--rm",
        "-i",
        "agent-orchestration-mcp:latest"
      ]
    }
  }
}
```

### 4. Restart Claude Desktop

Quit and reopen Claude Desktop completely for the changes to take effect.

## Configuration Options

### Basic Configuration (Recommended)

```json
{
  "mcpServers": {
    "agent-orchestration": {
      "command": "docker",
      "args": [
        "run",
        "--rm",
        "-i",
        "agent-orchestration-mcp:latest"
      ]
    }
  }
}
```

### With Resource Limits

Limit CPU and memory usage:

```json
{
  "mcpServers": {
    "agent-orchestration": {
      "command": "docker",
      "args": [
        "run",
        "--rm",
        "-i",
        "--cpus=1.0",
        "--memory=512m",
        "agent-orchestration-mcp:latest"
      ]
    }
  }
}
```

### With Volume Mount (For Custom Documentation)

If you want to use custom documentation:

```json
{
  "mcpServers": {
    "agent-orchestration": {
      "command": "docker",
      "args": [
        "run",
        "--rm",
        "-i",
        "-v",
        "/path/to/your/docs:/app/docs:ro",
        "agent-orchestration-mcp:latest"
      ]
    }
  }
}
```

### With Environment Variables

Pass environment variables (e.g., for Claude API integration):

```json
{
  "mcpServers": {
    "agent-orchestration": {
      "command": "docker",
      "args": [
        "run",
        "--rm",
        "-i",
        "-e",
        "ANTHROPIC_API_KEY=your-api-key-here",
        "agent-orchestration-mcp:latest"
      ]
    }
  }
}
```

## Advantages of Docker Approach

1. **No Python Setup**: Don't need to install Python or manage dependencies
2. **Isolation**: MCP server runs in isolated container
3. **Consistency**: Same environment across different machines
4. **Easy Updates**: Just rebuild the image
5. **Resource Control**: Limit CPU and memory usage

## Troubleshooting

### Check if Docker is Running

```bash
docker ps
```

If Docker isn't running, start Docker Desktop.

### Test the MCP Server Directly

```bash
# Run interactively to see logs
docker run --rm -it agent-orchestration-mcp:latest
```

You should see:
```
INFO:__main__:Starting Agent Orchestration MCP Server...
INFO:__main__:Initializing domain registry...
INFO:__main__:Registered 1 domain(s)
INFO:__main__:MCP Server ready and listening on stdio
```

### Check Claude Desktop Logs

```bash
# View recent logs
tail -f ~/Library/Logs/Claude/mcp*.log
```

### Rebuild After Code Changes

```bash
# Rebuild the image after making changes
docker build -f Dockerfile.mcp -t agent-orchestration-mcp:latest .

# Restart Claude Desktop
```

### Container Not Starting

1. **Check Docker image exists**:
   ```bash
   docker images | grep agent-orchestration-mcp
   ```

2. **Test container manually**:
   ```bash
   docker run --rm -it agent-orchestration-mcp:latest /bin/bash
   # Inside container:
   python -m agent_orchestration.mcp_server
   ```

3. **Check resource limits**: Ensure Docker has enough resources allocated in Docker Desktop settings

### Permission Issues

If you see permission errors with volume mounts:

```bash
# Make docs directory readable
chmod -R a+r docs/
```

## Docker Compose Alternative

For more complex setups, you can use Docker Compose:

**docker-compose.mcp.yml**:
```yaml
version: '3.8'

services:
  mcp-server:
    build:
      context: .
      dockerfile: Dockerfile.mcp
    image: agent-orchestration-mcp:latest
    container_name: agent-orchestration-mcp
    stdin_open: true
    tty: false
    restart: unless-stopped
    environment:
      - PYTHONPATH=/app/src
      # - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
    # volumes:
    #   - ./docs:/app/docs:ro
    # resources:
    #   limits:
    #     cpus: '1.0'
    #     memory: 512M
```

Then reference in Claude Desktop config:

```json
{
  "mcpServers": {
    "agent-orchestration": {
      "command": "docker",
      "args": [
        "compose",
        "-f",
        "/path/to/agent_orchestration/docker-compose.mcp.yml",
        "run",
        "--rm",
        "mcp-server"
      ]
    }
  }
}
```

## Performance Considerations

| Configuration | Startup Time | Memory Usage | CPU Usage |
|---------------|--------------|--------------|-----------|
| Docker (basic) | ~2-3s | ~150MB | <5% idle |
| Docker (with limits) | ~2-3s | ~512MB max | 1.0 CPU max |
| Native Python | ~50ms | ~100MB | <5% idle |

**Note**: Docker adds ~2s startup overhead but provides better isolation and consistency.

## Multi-Platform Builds

To build for different architectures:

```bash
# Build for your current platform
docker build -f Dockerfile.mcp -t agent-orchestration-mcp:latest .

# Build for multiple platforms (requires buildx)
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -f Dockerfile.mcp \
  -t agent-orchestration-mcp:latest \
  .
```

## Updating the MCP Server

When you update the code:

```bash
# 1. Rebuild the Docker image
docker build -f Dockerfile.mcp -t agent-orchestration-mcp:latest .

# 2. Restart Claude Desktop
# (Quit and reopen)

# 3. Verify new version
docker run --rm agent-orchestration-mcp:latest \
  python -c "from agent_orchestration.core import registry; print(registry.__version__ if hasattr(registry, '__version__') else 'Version not set')"
```

## Cleanup

Remove old images:

```bash
# List images
docker images | grep agent-orchestration-mcp

# Remove old image
docker rmi agent-orchestration-mcp:latest

# Clean up unused images
docker image prune -f
```

## Comparison: Docker vs Native Python

| Aspect | Docker | Native Python |
|--------|--------|---------------|
| Setup | Build image | Install deps |
| Isolation | ✅ Container | ❌ System Python |
| Portability | ✅ Consistent | ⚠️ Env-dependent |
| Startup | ~2-3s | ~50ms |
| Debugging | Harder | Easier |
| Updates | Rebuild image | pip install |
| Resources | Higher | Lower |

**Recommendation**: Use Docker for production deployments and consistency. Use native Python for development and faster iteration.

## Next Steps

1. Test with sample questions in Claude Desktop
2. Monitor performance and resource usage
3. Add more domains to expand expertise
4. Consider adding logging and monitoring

## Related Documentation

- [MCP_SETUP.md](MCP_SETUP.md) - Native Python setup
- [TESTING.md](TESTING.md) - Testing the framework
- [README.md](README.md) - Project overview
