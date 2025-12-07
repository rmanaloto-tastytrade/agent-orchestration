#!/usr/bin/env python3
"""Demo script showing how to use the Docker agent.

This script demonstrates basic usage of the Docker domain and agent
for answering questions about Docker, BuildKit, and related technologies.
"""

from agent_orchestration.domains.docker.domain import DockerDomain


def main() -> None:
    """Run Docker agent demo."""
    print("=" * 60)
    print("Docker Agent Orchestration Demo")
    print("=" * 60)
    print()

    # Initialize Docker domain
    print("Initializing Docker domain...")
    domain = DockerDomain()
    domain.initialize()
    print(f"✓ Domain initialized: {domain.display_name} v{domain.version}")
    print()

    # Create a Docker agent
    print("Creating Docker agent...")
    agent = domain.create_agent("default")
    print(f"✓ Agent created: {agent}")
    print()

    # Show expertise areas
    print("Agent Expertise Areas:")
    for area in agent.get_expertise_areas():
        print(f"  - {area}")
    print()

    # Example questions
    questions = [
        "How do I optimize BuildKit caching?",
        "What are the benefits of multi-stage builds?",
        "How do I set up DevContainers?",
    ]

    print("=" * 60)
    print("Example Queries")
    print("=" * 60)
    print()

    for i, question in enumerate(questions, 1):
        print(f"Question {i}: {question}")
        print("-" * 60)

        result = agent.query(question)

        print(f"Confidence: {result['confidence']:.1%}")
        print(f"Sources: {', '.join(result['sources']) if result['sources'] else 'None'}")
        print()
        print("Answer:")
        print(result["answer"][:300])  # Show first 300 chars
        if len(result["answer"]) > 300:
            print("... (truncated)")
        print()
        print()

    # Create specialized agent
    print("=" * 60)
    print("Specialized Agent Example")
    print("=" * 60)
    print()

    print("Creating BuildKit specialist agent...")
    buildkit_agent = domain.create_agent("buildkit")
    print(f"✓ Specialist created: {buildkit_agent}")
    print()

    result = buildkit_agent.query("What are the latest BuildKit features?")
    print(f"Confidence: {result['confidence']:.1%}")
    print(f"Agent Type: {result['agent_type']}")
    print()

    print("=" * 60)
    print("Demo Complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
