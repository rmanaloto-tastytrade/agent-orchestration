#!/usr/bin/env python3
"""Demo script showing how to use the domain registry.

This script demonstrates the core registry functionality including:
- Registering multiple domains
- Initializing domains
- Creating agents from different domains
- Query routing based on keywords
- Domain inspection and management
"""

from agent_orchestration.core.registry import DomainRegistry
from agent_orchestration.domains.docker.domain import DockerDomain


def main() -> None:
    """Run domain registry demo."""
    print("=" * 60)
    print("Domain Registry Demo")
    print("=" * 60)
    print()

    # Create registry
    print("Creating domain registry...")
    registry = DomainRegistry()
    print(f"✓ Registry created: {registry}")
    print()

    # Register Docker domain
    print("Registering Docker domain...")
    docker_domain = DockerDomain()
    registry.register(docker_domain)
    print(f"✓ Docker domain registered")
    print()

    # Initialize all domains
    print("Initializing all registered domains...")
    registry.initialize_all()
    print(f"✓ All domains initialized: {registry}")
    print()

    # List registered domains
    print("=" * 60)
    print("Registered Domains")
    print("=" * 60)
    print()

    for domain_info in registry.list_domains():
        print(f"Domain: {domain_info['display_name']}")
        print(f"  Name: {domain_info['name']}")
        print(f"  Version: {domain_info['version']}")
        print(f"  Description: {domain_info['description']}")
        print(f"  Keywords: {', '.join(domain_info['keywords'][:5])}...")
        print(f"  Initialized: {domain_info['initialized']}")
        print()

    # Test query routing
    print("=" * 60)
    print("Query Routing Examples")
    print("=" * 60)
    print()

    test_queries = [
        "How do I optimize BuildKit caching?",
        "What are Docker Bake best practices?",
        "Setting up a DevContainer for Python",
        "Multi-stage build optimization techniques",
        "How do I use Kubernetes?",  # Should not match any domain
    ]

    for query in test_queries:
        domain_name = registry.route_query(query)
        print(f"Query: {query}")
        print(f"Routed to: {domain_name or '(no matching domain)'}")
        print()

    # Create agents
    print("=" * 60)
    print("Creating Agents")
    print("=" * 60)
    print()

    # Default Docker agent
    print("Creating default Docker agent...")
    docker_agent = registry.create_agent("docker")
    print(f"✓ Agent created: {docker_agent}")
    print()

    # Specialized BuildKit agent
    print("Creating specialized BuildKit agent...")
    buildkit_agent = registry.create_agent("docker", "buildkit")
    print(f"✓ Specialist created: {buildkit_agent}")
    print()

    # Query an agent
    print("=" * 60)
    print("Agent Query Example")
    print("=" * 60)
    print()

    question = "How do I optimize BuildKit caching?"
    print(f"Question: {question}")
    print("-" * 60)

    result = docker_agent.query(question)
    print(f"Confidence: {result['confidence']:.1%}")
    print(f"Sources: {', '.join(result['sources']) if result['sources'] else 'None'}")
    print()
    print("Answer (first 300 chars):")
    answer = result["answer"]
    print(answer[:300] + ("..." if len(answer) > 300 else ""))
    print()

    # Domain inspection
    print("=" * 60)
    print("Domain Inspection")
    print("=" * 60)
    print()

    print("Registry statistics:")
    print(f"  Total domains: {len(registry)}")
    print(f"  Contains 'docker': {'docker' in registry}")
    print(f"  Contains 'k8s': {'k8s' in registry}")
    print()

    # Get specific domain
    retrieved_domain = registry.get_domain("docker")
    print(f"Retrieved domain: {retrieved_domain}")
    print(f"Domain version: {retrieved_domain.version}")
    print()

    # Cleanup
    print("=" * 60)
    print("Cleanup")
    print("=" * 60)
    print()

    print("Cleaning up registry...")
    registry.cleanup()
    print(f"✓ Registry cleaned: {registry}")
    print()

    print("=" * 60)
    print("Demo Complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
