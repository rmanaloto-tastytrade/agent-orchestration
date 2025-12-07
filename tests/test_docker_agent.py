"""Basic tests for Docker agent functionality."""

import pathlib

import pytest

from agent_orchestration.domains.docker.agent import DockerAgent
from agent_orchestration.domains.docker.domain import DockerDomain


class TestDockerAgent:
    """Test suite for DockerAgent."""

    def test_agent_initialization(self) -> None:
        """Test that agent initializes correctly."""
        agent = DockerAgent(agent_type="default")
        assert agent.agent_type == "default"
        assert isinstance(agent._knowledge_base, dict)

    def test_agent_expertise_areas(self) -> None:
        """Test that agent reports correct expertise areas."""
        agent = DockerAgent()
        areas = agent.get_expertise_areas()
        assert len(areas) > 0
        assert any("BuildKit" in area for area in areas)

    def test_agent_query_with_buildkit(self) -> None:
        """Test agent query about BuildKit."""
        agent = DockerAgent()
        result = agent.query("How do I optimize BuildKit caching?")

        assert "answer" in result
        assert "sources" in result
        assert "confidence" in result
        assert isinstance(result["answer"], str)
        assert isinstance(result["sources"], list)
        assert 0.0 <= result["confidence"] <= 1.0


class TestDockerDomain:
    """Test suite for DockerDomain."""

    def test_domain_initialization(self) -> None:
        """Test that domain initializes correctly."""
        domain = DockerDomain()
        assert domain.name == "docker"
        assert domain.display_name == "Docker & Container Orchestration"
        assert domain.version == "1.0.0"

    def test_domain_keywords(self) -> None:
        """Test that domain has expected keywords."""
        assert "docker" in DockerDomain.keywords
        assert "buildkit" in DockerDomain.keywords
        assert "bake" in DockerDomain.keywords

    def test_domain_create_agent(self) -> None:
        """Test that domain can create agents."""
        domain = DockerDomain()
        domain.initialize()

        agent = domain.create_agent("default")
        assert isinstance(agent, DockerAgent)
        assert agent.agent_type == "default"

    def test_domain_create_specialized_agent(self) -> None:
        """Test creating specialized agent types."""
        domain = DockerDomain()
        domain.initialize()

        buildkit_agent = domain.create_agent("buildkit")
        assert buildkit_agent.agent_type == "buildkit"

    def test_domain_invalid_agent_type(self) -> None:
        """Test that invalid agent type raises error."""
        domain = DockerDomain()
        domain.initialize()

        with pytest.raises(ValueError, match="Unsupported agent type"):
            domain.create_agent("invalid_type")

    def test_domain_agent_caching(self) -> None:
        """Test that domain caches agents."""
        domain = DockerDomain()
        domain.initialize()

        agent1 = domain.create_agent("default")
        agent2 = domain.create_agent("default")

        # Should return same instance
        assert agent1 is agent2

    def test_domain_get_system_prompt(self) -> None:
        """Test system prompt generation."""
        domain = DockerDomain()
        prompt = domain.get_system_prompt("default")
        assert isinstance(prompt, str)
        assert "Docker" in prompt
        assert len(prompt) > 100

    def test_domain_get_retrieval_strategy(self) -> None:
        """Test retrieval strategy configuration."""
        domain = DockerDomain()
        strategy = domain.get_retrieval_strategy()
        assert "vector_search" in strategy
        assert "graph_search" in strategy
        assert "fulltext_search" in strategy
