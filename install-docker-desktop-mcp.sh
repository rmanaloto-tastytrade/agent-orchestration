#!/bin/bash

# Script to install Agent Orchestration MCP server into Docker Desktop
set -e

echo "🚀 Agent Orchestration - Docker Desktop MCP Installation"
echo "=========================================================="
echo

# Determine Docker Desktop config directory
if [[ "$OSTYPE" == "darwin"* ]]; then
    CONFIG_DIR="$HOME/Library/Application Support/Docker"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    CONFIG_DIR="$HOME/.config/docker"
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    CONFIG_DIR="$APPDATA/Docker"
else
    echo "❌ Unsupported operating system: $OSTYPE"
    exit 1
fi

CONFIG_FILE="$CONFIG_DIR/ai-config.json"

# Create directory if it doesn't exist
mkdir -p "$CONFIG_DIR"

# Check if MCP server is running
echo "🔍 Checking if MCP server is running..."
if curl -s -f http://localhost:8000/sse > /dev/null 2>&1; then
    echo "✅ MCP server is running on port 8000"
else
    echo "⚠️  MCP server not detected on port 8000"
    echo "   Starting server with Docker Compose..."
    docker compose -f docker-compose.mcp.yml up -d
    echo "   Waiting for server to start..."
    sleep 3
    
    if curl -s -f http://localhost:8000/sse > /dev/null 2>&1; then
        echo "✅ MCP server started successfully"
    else
        echo "❌ Failed to start MCP server"
        exit 1
    fi
fi

# Backup existing config
if [ -f "$CONFIG_FILE" ]; then
    echo "📦 Backing up existing configuration..."
    cp "$CONFIG_FILE" "$CONFIG_FILE.backup.$(date +%Y%m%d-%H%M%S)"
    echo "   Backup created at: $CONFIG_FILE.backup.$(date +%Y%m%d-%H%M%S)"
fi

# Copy configuration
echo "📝 Installing MCP server configuration..."
cp docker-desktop-ai-config.json "$CONFIG_FILE"
echo "   Configuration installed at: $CONFIG_FILE"

echo
echo "✅ Installation complete!"
echo
echo "Next steps:"
echo "1. Restart Docker Desktop:"
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "   osascript -e 'quit app \"Docker\"'"
    echo "   open -a Docker"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "   systemctl --user restart docker-desktop"
else
    echo "   Restart Docker Desktop manually"
fi
echo
echo "2. Open Docker Desktop AI Assistant"
echo "3. Look for 'Docker Expertise Agent' in available tools"
echo "4. Test with: 'How do I optimize BuildKit caching?'"
echo
echo "📚 Documentation: DOCKER_DESKTOP_MCP_SETUP.md"
