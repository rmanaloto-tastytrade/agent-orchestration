#!/usr/bin/env python3
"""Demo showing LLM integration with the agent orchestration framework.

This demonstrates how an external AI agent (like Claude API) interacts with
the orchestration system to answer domain-specific questions.
"""

import os
from typing import Any

from agent_orchestration.core.registry import DomainRegistry
from agent_orchestration.domains.docker.domain import DockerDomain


class LLMOrchestrator:
    """Orchestrator that integrates LLM calls with domain agents.

    This is the main interface between external AI requests and the
    domain-specific agent system.
    """

    def __init__(self, registry: DomainRegistry) -> None:
        """Initialize the orchestrator with a domain registry.

        Parameters
        ----------
        registry : DomainRegistry
            Initialized domain registry with registered domains
        """
        self.registry = registry

    def handle_request(self, user_question: str) -> dict[str, Any]:
        """Handle an incoming AI agent request.

        This is the main entry point for external AI agents to query
        the domain-specific knowledge base.

        Parameters
        ----------
        user_question : str
            User's question to answer

        Returns
        -------
        dict[str, Any]
            Response containing:
            - answer: str - The generated answer
            - domain: str | None - Which domain handled it
            - sources: list[str] - Documentation sources used
            - confidence: float - Confidence score
            - metadata: dict - Additional routing info
        """
        print(f"🤖 Incoming request: {user_question}")
        print()

        # Step 1: Route query to appropriate domain
        print("🔍 Step 1: Routing query to domain...")
        domain_name = self.registry.route_query(user_question)

        if not domain_name:
            print("⚠️  No matching domain found")
            return {
                "answer": "I don't have specific expertise in that area. Try asking about Docker, BuildKit, or container orchestration.",
                "domain": None,
                "sources": [],
                "confidence": 0.0,
                "metadata": {"routing": "failed", "reason": "no_matching_domain"},
            }

        print(f"✓ Routed to domain: {domain_name}")
        print()

        # Step 2: Get domain agent
        print("🎯 Step 2: Creating domain agent...")
        try:
            agent = self.registry.create_agent(domain_name)
            print(f"✓ Agent created: {agent}")
        except Exception as e:
            print(f"❌ Failed to create agent: {e}")
            return {
                "answer": f"Error creating agent: {e}",
                "domain": domain_name,
                "sources": [],
                "confidence": 0.0,
                "metadata": {"routing": "success", "agent_creation": "failed"},
            }
        print()

        # Step 3: Query the domain agent
        print("💬 Step 3: Querying domain agent...")
        result = agent.query(user_question)
        print(f"✓ Received response (confidence: {result['confidence']:.1%})")
        print()

        # Step 4: Return enriched response
        return {
            "answer": result["answer"],
            "domain": domain_name,
            "sources": result.get("sources", []),
            "confidence": result.get("confidence", 0.0),
            "metadata": {
                "routing": "success",
                "agent_type": result.get("agent_type", "default"),
                "domain_version": self.registry.get_domain(domain_name).version,
            },
        }


def simulate_ai_agent_requests() -> None:
    """Simulate how an AI agent (like Claude API) would interact."""
    print("=" * 70)
    print("AI Agent + Orchestration Framework Integration Demo")
    print("=" * 70)
    print()

    # Setup: Initialize the orchestration system
    print("🔧 Setting up orchestration framework...")
    print()

    registry = DomainRegistry()
    docker_domain = DockerDomain()
    registry.register(docker_domain)
    registry.initialize_all()

    orchestrator = LLMOrchestrator(registry)
    print("✓ Orchestration system ready")
    print()
    print("=" * 70)
    print()

    # Simulate different types of AI agent requests
    test_scenarios = [
        {
            "scenario": "Docker BuildKit Question",
            "question": "How do I optimize BuildKit caching for faster builds?",
        },
        {
            "scenario": "Multi-stage Build Question",
            "question": "What are best practices for multi-stage Docker builds?",
        },
        {
            "scenario": "DevContainer Question",
            "question": "How do I set up a Python DevContainer?",
        },
        {
            "scenario": "Out-of-Domain Question",
            "question": "How do I deploy a Kubernetes cluster?",
        },
    ]

    for i, scenario in enumerate(test_scenarios, 1):
        print(f"📋 Scenario {i}: {scenario['scenario']}")
        print("-" * 70)

        # This is where an external AI agent (Claude API, OpenAI, etc.)
        # would make a request to the orchestration framework
        response = orchestrator.handle_request(scenario["question"])

        # Display the response
        print("📤 Response to AI agent:")
        print(f"   Domain: {response['domain']}")
        print(f"   Confidence: {response['confidence']:.1%}")
        print(f"   Sources: {', '.join(response['sources'][:2]) if response['sources'] else 'None'}")
        print()
        print(f"   Answer preview (first 200 chars):")
        answer_preview = response["answer"][:200].replace("\n", " ")
        print(f"   {answer_preview}...")
        print()
        print("=" * 70)
        print()


def example_api_integration() -> None:
    """Example of how this would integrate with Claude API or similar.

    This shows the pattern for integrating with an actual LLM API.
    """
    print("=" * 70)
    print("Example: Integration with Claude API")
    print("=" * 70)
    print()

    # Setup orchestration
    registry = DomainRegistry()
    docker_domain = DockerDomain()
    registry.register(docker_domain)
    registry.initialize_all()
    orchestrator = LLMOrchestrator(registry)

    # Simulated user question coming from an app
    user_question = "How can I speed up my Docker builds?"
    print(f"👤 User asks: {user_question}")
    print()

    # Step 1: Query the orchestration framework
    print("Step 1: Orchestration framework retrieves domain knowledge")
    domain_response = orchestrator.handle_request(user_question)
    print()

    # Step 2: Pass context to LLM (this would be actual API call)
    print("Step 2: Send context + user question to Claude API")
    print()

    # This is what you'd send to Claude API or similar
    llm_context = f"""You are a Docker expert assistant. Use the following documentation
context to answer the user's question:

DOMAIN: {domain_response['domain']}
SOURCES: {', '.join(domain_response['sources'])}
CONFIDENCE: {domain_response['confidence']:.1%}

CONTEXT:
{domain_response['answer']}

USER QUESTION:
{user_question}

Provide a clear, practical answer based on the documentation context above."""

    print("📨 Context sent to LLM (would be via API):")
    print("-" * 70)
    print(llm_context[:400] + "...")
    print("-" * 70)
    print()

    print("Step 3: LLM generates final user-facing response")
    print()
    print("💬 Final response to user:")
    print("   [LLM would generate natural language response here]")
    print("   Based on domain knowledge + LLM reasoning")
    print()


def integration_patterns() -> None:
    """Show different integration patterns."""
    print("=" * 70)
    print("Common Integration Patterns")
    print("=" * 70)
    print()

    patterns = {
        "Pattern 1: RAG (Retrieval-Augmented Generation)": """
        1. User asks question
        2. Orchestrator routes to domain agent
        3. Agent retrieves relevant documentation
        4. Send docs + question to LLM (Claude/OpenAI)
        5. LLM generates answer using retrieved context
        """,

        "Pattern 2: Agent-First (Current Implementation)": """
        1. User asks question
        2. Orchestrator routes to domain agent
        3. Agent generates answer directly (keyword-based)
        4. Return answer to user
        [Future: Replace step 3 with LLM call]
        """,

        "Pattern 3: Hybrid (Best of Both)": """
        1. User asks question
        2. Orchestrator routes to domain agent
        3. Agent retrieves + pre-processes documentation
        4. Agent uses local LLM for initial answer
        5. Optional: Refine with cloud LLM if needed
        6. Return final answer
        """,
    }

    for pattern_name, steps in patterns.items():
        print(f"🔄 {pattern_name}")
        print(steps)
        print()


if __name__ == "__main__":
    # Run the simulations
    simulate_ai_agent_requests()
    print("\n\n")
    example_api_integration()
    print("\n\n")
    integration_patterns()

    print("=" * 70)
    print("Demo Complete!")
    print()
    print("Next steps to integrate with actual LLM:")
    print("1. Install anthropic or openai SDK")
    print("2. Set API key in environment")
    print("3. Replace agent._generate_answer() with LLM call")
    print("4. See examples/demo_with_claude_api.py for full implementation")
    print("=" * 70)
