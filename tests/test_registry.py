"""Tests for domain registry functionality."""

import pytest

from agent_orchestration.core.registry import DomainRegistry
from agent_orchestration.domains.docker.domain import DockerDomain


class TestDomainRegistry:
    """Test suite for DomainRegistry."""

    def test_registry_initialization(self) -> None:
        """Test that registry initializes correctly."""
        registry = DomainRegistry()
        assert len(registry) == 0
        assert repr(registry) == "DomainRegistry(domains=0, initialized=0)"

    def test_register_domain(self) -> None:
        """Test registering a domain."""
        registry = DomainRegistry()
        domain = DockerDomain()

        registry.register(domain)
        assert len(registry) == 1
        assert "docker" in registry
        assert registry.get_domain("docker") is domain

    def test_register_duplicate_domain(self) -> None:
        """Test that registering duplicate domain raises error."""
        registry = DomainRegistry()
        domain1 = DockerDomain()
        domain2 = DockerDomain()

        registry.register(domain1)
        with pytest.raises(ValueError, match="already registered"):
            registry.register(domain2)

    def test_register_invalid_domain(self) -> None:
        """Test that registering non-domain raises error."""
        registry = DomainRegistry()
        with pytest.raises(TypeError, match="must be instance of BaseDomain"):
            registry.register("not a domain")  # type: ignore[arg-type]

    def test_initialize_domain(self) -> None:
        """Test initializing a registered domain."""
        registry = DomainRegistry()
        domain = DockerDomain()
        registry.register(domain)

        registry.initialize_domain("docker")
        domains = registry.list_domains()
        assert domains[0]["initialized"] is True

    def test_initialize_unregistered_domain(self) -> None:
        """Test that initializing unregistered domain raises error."""
        registry = DomainRegistry()
        with pytest.raises(KeyError, match="not registered"):
            registry.initialize_domain("nonexistent")

    def test_initialize_all_domains(self) -> None:
        """Test initializing all registered domains."""
        registry = DomainRegistry()
        domain = DockerDomain()
        registry.register(domain)

        registry.initialize_all()
        domains = registry.list_domains()
        assert all(d["initialized"] for d in domains)

    def test_initialize_domain_idempotent(self) -> None:
        """Test that initializing domain multiple times is safe."""
        registry = DomainRegistry()
        domain = DockerDomain()
        registry.register(domain)

        registry.initialize_domain("docker")
        registry.initialize_domain("docker")  # Should not raise

        domains = registry.list_domains()
        assert domains[0]["initialized"] is True

    def test_create_agent(self) -> None:
        """Test creating an agent from registered domain."""
        registry = DomainRegistry()
        domain = DockerDomain()
        registry.register(domain)
        registry.initialize_domain("docker")

        agent = registry.create_agent("docker")
        assert agent is not None
        assert agent.agent_type == "default"

    def test_create_agent_with_type(self) -> None:
        """Test creating a specialized agent."""
        registry = DomainRegistry()
        domain = DockerDomain()
        registry.register(domain)
        registry.initialize_domain("docker")

        agent = registry.create_agent("docker", "buildkit")
        assert agent.agent_type == "buildkit"

    def test_create_agent_unregistered_domain(self) -> None:
        """Test that creating agent for unregistered domain raises error."""
        registry = DomainRegistry()
        with pytest.raises(KeyError, match="not registered"):
            registry.create_agent("nonexistent")

    def test_create_agent_uninitialized_domain(self) -> None:
        """Test that creating agent for uninitialized domain raises error."""
        registry = DomainRegistry()
        domain = DockerDomain()
        registry.register(domain)

        with pytest.raises(RuntimeError, match="not initialized"):
            registry.create_agent("docker")

    def test_create_agent_invalid_type(self) -> None:
        """Test that creating agent with invalid type raises error."""
        registry = DomainRegistry()
        domain = DockerDomain()
        registry.register(domain)
        registry.initialize_domain("docker")

        with pytest.raises(ValueError, match="Unsupported agent type"):
            registry.create_agent("docker", "invalid_type")

    def test_route_query_docker(self) -> None:
        """Test query routing to Docker domain."""
        registry = DomainRegistry()
        domain = DockerDomain()
        registry.register(domain)

        # Query with Docker keywords
        assert registry.route_query("How do I optimize BuildKit caching?") == "docker"
        assert registry.route_query("Docker multi-stage builds") == "docker"
        assert registry.route_query("devcontainer configuration") == "docker"

    def test_route_query_no_match(self) -> None:
        """Test query routing when no domain matches."""
        registry = DomainRegistry()
        domain = DockerDomain()
        registry.register(domain)

        # Query with no matching keywords
        assert registry.route_query("How do I use JavaScript?") is None
        assert registry.route_query("Random unrelated query") is None

    def test_route_query_case_insensitive(self) -> None:
        """Test that query routing is case-insensitive."""
        registry = DomainRegistry()
        domain = DockerDomain()
        registry.register(domain)

        assert registry.route_query("DOCKER IMAGE OPTIMIZATION") == "docker"
        assert registry.route_query("BuildKit Cache") == "docker"

    def test_get_domain(self) -> None:
        """Test getting a registered domain."""
        registry = DomainRegistry()
        domain = DockerDomain()
        registry.register(domain)

        retrieved = registry.get_domain("docker")
        assert retrieved is domain

    def test_get_unregistered_domain(self) -> None:
        """Test that getting unregistered domain raises error."""
        registry = DomainRegistry()
        with pytest.raises(KeyError, match="not registered"):
            registry.get_domain("nonexistent")

    def test_list_domains(self) -> None:
        """Test listing all registered domains."""
        registry = DomainRegistry()
        domain = DockerDomain()
        registry.register(domain)

        domains = registry.list_domains()
        assert len(domains) == 1
        assert domains[0]["name"] == "docker"
        assert domains[0]["display_name"] == "Docker & Container Orchestration"
        assert domains[0]["version"] == "1.0.0"
        assert domains[0]["initialized"] is False
        assert "buildkit" in domains[0]["keywords"]

    def test_list_domains_empty(self) -> None:
        """Test listing domains when none registered."""
        registry = DomainRegistry()
        domains = registry.list_domains()
        assert domains == []

    def test_cleanup(self) -> None:
        """Test cleaning up all domains."""
        registry = DomainRegistry()
        domain = DockerDomain()
        registry.register(domain)
        registry.initialize_domain("docker")

        assert len(registry) == 1

        registry.cleanup()
        assert len(registry) == 0

    def test_contains_operator(self) -> None:
        """Test 'in' operator for checking domain registration."""
        registry = DomainRegistry()
        domain = DockerDomain()

        assert "docker" not in registry
        registry.register(domain)
        assert "docker" in registry

    def test_len_operator(self) -> None:
        """Test len() operator for counting registered domains."""
        registry = DomainRegistry()
        assert len(registry) == 0

        domain = DockerDomain()
        registry.register(domain)
        assert len(registry) == 1

    def test_repr(self) -> None:
        """Test string representation of registry."""
        registry = DomainRegistry()
        assert repr(registry) == "DomainRegistry(domains=0, initialized=0)"

        domain = DockerDomain()
        registry.register(domain)
        assert repr(registry) == "DomainRegistry(domains=1, initialized=0)"

        registry.initialize_domain("docker")
        assert repr(registry) == "DomainRegistry(domains=1, initialized=1)"
