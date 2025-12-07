#!/usr/bin/env python3
"""Complete example of integrating with Claude API.

This shows how to connect the orchestration framework with the actual
Claude API for production-ready LLM-powered responses.

Requirements:
    pip install anthropic

Usage:
    export ANTHROPIC_API_KEY="your-api-key"
    python examples/demo_with_claude_api.py
"""

import os
from typing import Any

try:
    from anthropic import Anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False
    print("⚠️  anthropic package not installed. Install with: pip install anthropic")

from agent_orchestration.core.registry import DomainRegistry
from agent_orchestration.domains.docker.domain import DockerDomain


class ClaudeOrchestrator:
    """Production-ready orchestrator using Claude API."""

    def __init__(
        self,
        registry: DomainRegistry,
        anthropic_api_key: str | None = None,
    ) -> None:
        """Initialize orchestrator with Claude API.

        Parameters
        ----------
        registry : DomainRegistry
            Initialized domain registry
        anthropic_api_key : str | None, optional
            Anthropic API key (or set ANTHROPIC_API_KEY env var)
        """
        self.registry = registry

        if HAS_ANTHROPIC:
            self.client = Anthropic(api_key=anthropic_api_key)
        else:
            self.client = None

    def answer_question(
        self,
        user_question: str,
        use_llm: bool = True,
    ) -> dict[str, Any]:
        """Answer a question using domain knowledge + Claude API.

        Parameters
        ----------
        user_question : str
            User's question
        use_llm : bool, optional
            Whether to use Claude API for final answer generation

        Returns
        -------
        dict[str, Any]
            Complete response with answer, sources, metadata
        """
        # Step 1: Route to domain and retrieve knowledge
        domain_name = self.registry.route_query(user_question)

        if not domain_name:
            return {
                "answer": "I don't have expertise in that area. Try asking about Docker or containers.",
                "domain": None,
                "sources": [],
                "confidence": 0.0,
                "used_llm": False,
            }

        # Step 2: Get domain agent and query knowledge base
        agent = self.registry.create_agent(domain_name)
        domain_response = agent.query(user_question)

        # Step 3: If LLM available, enhance with Claude
        if use_llm and self.client:
            return self._enhance_with_claude(
                user_question,
                domain_response,
                domain_name,
            )
        else:
            # Return domain agent's answer directly
            return {
                "answer": domain_response["answer"],
                "domain": domain_name,
                "sources": domain_response.get("sources", []),
                "confidence": domain_response.get("confidence", 0.0),
                "used_llm": False,
            }

    def _enhance_with_claude(
        self,
        user_question: str,
        domain_response: dict[str, Any],
        domain_name: str,
    ) -> dict[str, Any]:
        """Use Claude API to generate enhanced answer.

        Parameters
        ----------
        user_question : str
            Original user question
        domain_response : dict
            Response from domain agent
        domain_name : str
            Name of domain that handled the query

        Returns
        -------
        dict[str, Any]
            Enhanced response with Claude-generated answer
        """
        # Build context-rich prompt for Claude
        system_prompt = f"""You are an expert {domain_name} assistant. You have access to specialized documentation and should provide accurate, practical answers based on the provided context.

When answering:
1. Use the documentation context provided
2. Be specific and actionable
3. Include code examples when helpful
4. Cite sources when relevant
5. If the context doesn't fully answer the question, acknowledge this"""

        # Extract relevant documentation snippets
        context = domain_response.get("answer", "No specific context available.")
        sources = domain_response.get("sources", [])

        user_prompt = f"""Using the following documentation context, please answer the user's question.

DOCUMENTATION CONTEXT:
{context}

SOURCES: {', '.join(sources) if sources else 'General knowledge base'}

USER QUESTION:
{user_question}

Please provide a clear, practical answer based on the documentation above."""

        try:
            # Call Claude API
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1024,
                system=system_prompt,
                messages=[
                    {
                        "role": "user",
                        "content": user_prompt,
                    }
                ],
            )

            # Extract response
            claude_answer = message.content[0].text

            return {
                "answer": claude_answer,
                "domain": domain_name,
                "sources": sources,
                "confidence": domain_response.get("confidence", 0.0),
                "used_llm": True,
                "model": "claude-3-5-sonnet-20241022",
                "tokens": {
                    "input": message.usage.input_tokens,
                    "output": message.usage.output_tokens,
                },
            }

        except Exception as e:
            # Fallback to domain response if API call fails
            return {
                "answer": domain_response["answer"],
                "domain": domain_name,
                "sources": sources,
                "confidence": domain_response.get("confidence", 0.0),
                "used_llm": False,
                "error": str(e),
            }


def main() -> None:
    """Run the demo with Claude API integration."""
    print("=" * 70)
    print("Claude API + Orchestration Framework Integration")
    print("=" * 70)
    print()

    # Check for API key
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("⚠️  ANTHROPIC_API_KEY not set in environment")
        print("   Set it with: export ANTHROPIC_API_KEY='your-key'")
        print()
        print("   Continuing with domain agent responses only (no LLM)")
        print()

    # Setup
    print("🔧 Initializing orchestration system...")
    registry = DomainRegistry()
    docker_domain = DockerDomain()
    registry.register(docker_domain)
    registry.initialize_all()

    orchestrator = ClaudeOrchestrator(registry, api_key)
    print("✓ System ready")
    print()

    # Test questions
    questions = [
        "How do I optimize BuildKit caching for faster builds?",
        "What are the security best practices for multi-stage Docker builds?",
        "How can I reduce my Docker image size?",
    ]

    for i, question in enumerate(questions, 1):
        print("=" * 70)
        print(f"Question {i}: {question}")
        print("=" * 70)
        print()

        # Get answer (will use Claude API if available)
        use_llm = HAS_ANTHROPIC and api_key is not None
        response = orchestrator.answer_question(question, use_llm=use_llm)

        # Display response
        print(f"📊 Metadata:")
        print(f"   Domain: {response['domain']}")
        print(f"   Confidence: {response['confidence']:.1%}")
        print(f"   Sources: {', '.join(response['sources'][:3]) if response['sources'] else 'None'}")
        print(f"   Used LLM: {response['used_llm']}")

        if response.get('tokens'):
            print(f"   Tokens: {response['tokens']['input']} in, {response['tokens']['output']} out")

        print()
        print(f"💬 Answer:")
        print("-" * 70)
        print(response['answer'])
        print("-" * 70)
        print()


if __name__ == "__main__":
    main()
