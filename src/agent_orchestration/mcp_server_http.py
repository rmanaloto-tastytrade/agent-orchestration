#!/usr/bin/env python3
"""HTTP MCP Server for Agent Orchestration Framework.

This module provides an HTTP-based MCP server that can be accessed by any
MCP-compatible tool over the network. Unlike the stdio-based server, this
server exposes the agent orchestration framework over HTTP with SSE support.

Usage:
    python -m agent_orchestration.mcp_server_http

Environment Variables:
    HOST: Server host (default: 0.0.0.0)
    PORT: Server port (default: 8000)
    ANTHROPIC_API_KEY: Optional API key for Claude API integration
"""

import json
import logging
import os
from typing import Any

from mcp.server import Server
from mcp.server.sse import SseServerTransport
from mcp.types import Resource, Tool
from starlette.applications import Starlette
from starlette.routing import Route

from agent_orchestration.core.registry import DomainRegistry
from agent_orchestration.domains.docker.domain import DockerDomain

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize global registry
registry = DomainRegistry()


def initialize_registry() -> None:
    """Initialize the domain registry with available domains."""
    logger.info("Initializing domain registry...")

    # Register Docker domain
    docker_domain = DockerDomain()
    registry.register(docker_domain)
    registry.initialize_all()

    logger.info(f"Registered {len(registry)} domain(s)")


async def handle_query_agent(arguments: dict[str, Any]) -> list[Any]:
    """Handle query_agent tool calls.

    Parameters
    ----------
    arguments : dict[str, Any]
        Tool arguments containing:
        - question: str - User's question
        - domain: str | None - Optional specific domain to query
        - agent_type: str - Optional agent type (default, buildkit, etc.)

    Returns
    -------
    list[Any]
        MCP response with agent answer, sources, and metadata
    """
    question = arguments.get("question", "")
    domain_name = arguments.get("domain")
    agent_type = arguments.get("agent_type", "default")

    if not question:
        return [{
            "type": "text",
            "text": json.dumps({
                "error": "Question is required",
                "answer": None,
                "sources": [],
                "confidence": 0.0
            }, indent=2)
        }]

    logger.info(f"Received query: {question}")

    # Route to domain if not specified
    if not domain_name:
        domain_name = registry.route_query(question)
        if not domain_name:
            return [{
                "type": "text",
                "text": json.dumps({
                    "error": "Could not route query to any domain",
                    "answer": "I don't have expertise in that area. Currently I support: Docker, BuildKit, Docker Bake, and DevContainers.",
                    "sources": [],
                    "confidence": 0.0,
                    "available_domains": [d["name"] for d in registry.list_domains()]
                }, indent=2)
            }]

    logger.info(f"Routed to domain: {domain_name}")

    # Create agent and query
    try:
        agent = registry.create_agent(domain_name, agent_type)
        result = agent.query(question)

        response = {
            "answer": result["answer"],
            "domain": domain_name,
            "agent_type": agent_type,
            "sources": result.get("sources", []),
            "confidence": result.get("confidence", 0.0),
            "metadata": {
                "routing": "automatic" if not arguments.get("domain") else "manual",
                "query_length": len(question),
            }
        }

        logger.info(f"Query completed with confidence: {result.get('confidence', 0.0):.1%}")

        return [{
            "type": "text",
            "text": json.dumps(response, indent=2)
        }]

    except Exception as e:
        logger.error(f"Error querying agent: {e}")
        return [{
            "type": "text",
            "text": json.dumps({
                "error": str(e),
                "answer": None,
                "sources": [],
                "confidence": 0.0
            }, indent=2)
        }]


async def handle_list_domains(arguments: dict[str, Any]) -> list[Any]:
    """Handle list_domains tool calls.

    Parameters
    ----------
    arguments : dict[str, Any]
        Tool arguments (currently unused)

    Returns
    -------
    list[Any]
        MCP response with list of available domains
    """
    domains = registry.list_domains()

    response = {
        "total_domains": len(domains),
        "domains": domains
    }

    return [{
        "type": "text",
        "text": json.dumps(response, indent=2)
    }]


async def handle_route_query(arguments: dict[str, Any]) -> list[Any]:
    """Handle route_query tool calls.

    Parameters
    ----------
    arguments : dict[str, Any]
        Tool arguments containing:
        - question: str - User's question to route

    Returns
    -------
    list[Any]
        MCP response with routing decision
    """
    question = arguments.get("question", "")

    if not question:
        return [{
            "type": "text",
            "text": json.dumps({
                "error": "Question is required",
                "domain": None
            }, indent=2)
        }]

    domain_name = registry.route_query(question)

    response = {
        "question": question,
        "domain": domain_name,
        "routed": domain_name is not None,
        "available_domains": [d["name"] for d in registry.list_domains()]
    }

    return [{
        "type": "text",
        "text": json.dumps(response, indent=2)
    }]


def create_mcp_server() -> Server:
    """Create and configure the MCP server."""
    server = Server("agent-orchestration")

    # Register list_tools handler
    @server.list_tools()
    async def list_tools() -> list[Tool]:
        """List available tools."""
        return [
            Tool(
                name="query_agent",
                description=(
                    "Query domain-specific agents for expert answers. "
                    "Automatically routes questions to the appropriate domain "
                    "(Docker, BuildKit, DevContainers, etc.) or you can specify a domain. "
                    "Returns detailed answers with sources and confidence scores."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "question": {
                            "type": "string",
                            "description": "The question to ask the agent"
                        },
                        "domain": {
                            "type": "string",
                            "description": "Optional: Specific domain to query (e.g., 'docker'). If not provided, will auto-route based on question keywords.",
                            "enum": [d["name"] for d in registry.list_domains()]
                        },
                        "agent_type": {
                            "type": "string",
                            "description": "Optional: Type of agent to use (default, buildkit, bake, devcontainer)",
                            "default": "default"
                        }
                    },
                    "required": ["question"]
                }
            ),
            Tool(
                name="list_domains",
                description=(
                    "List all available domains and their capabilities. "
                    "Shows domain names, descriptions, keywords, and initialization status."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {}
                }
            ),
            Tool(
                name="route_query",
                description=(
                    "Determine which domain should handle a query without executing it. "
                    "Useful for understanding routing decisions or checking domain coverage."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "question": {
                            "type": "string",
                            "description": "The question to route"
                        }
                    },
                    "required": ["question"]
                }
            )
        ]

    # Register call_tool handler
    @server.call_tool()
    async def call_tool(name: str, arguments: dict[str, Any]) -> list[Any]:
        """Handle tool calls."""
        logger.info(f"Tool called: {name}")

        if name == "query_agent":
            return await handle_query_agent(arguments)
        elif name == "list_domains":
            return await handle_list_domains(arguments)
        elif name == "route_query":
            return await handle_route_query(arguments)
        else:
            logger.error(f"Unknown tool: {name}")
            return [{
                "type": "text",
                "text": json.dumps({
                    "error": f"Unknown tool: {name}"
                })
            }]

    # Register list_resources handler
    @server.list_resources()
    async def list_resources() -> list[Resource]:
        """List available resources."""
        return [
            Resource(
                uri="agent-orchestration://domains",
                name="Available Domains",
                description="List of all registered domains and their capabilities",
                mimeType="application/json"
            )
        ]

    return server


async def handle_sse(scope, receive, send):
    """Handle SSE connections for MCP."""
    sse = SseServerTransport("/messages")

    async with sse.connect_sse(scope, receive, send) as streams:
        await mcp_server.run(
            streams[0],
            streams[1],
            mcp_server.create_initialization_options()
        )


async def handle_messages(scope, receive, send):
    """Handle POST messages for MCP."""
    sse = SseServerTransport("/messages")

    async with sse.connect_sse(scope, receive, send) as streams:
        await mcp_server.run(
            streams[0],
            streams[1],
            mcp_server.create_initialization_options()
        )


# Initialize registry and create server
initialize_registry()
mcp_server = create_mcp_server()

# Create Starlette app
from starlette.routing import Mount

app = Starlette(
    debug=True,
    routes=[
        Mount("/sse", app=handle_sse),
        Mount("/messages", app=handle_messages),
    ],
)

if __name__ == "__main__":
    import uvicorn

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))

    logger.info(f"Starting HTTP MCP Server on {host}:{port}")
    logger.info(f"MCP Server ready - Connect at http://{host}:{port}")

    uvicorn.run(app, host=host, port=port)
