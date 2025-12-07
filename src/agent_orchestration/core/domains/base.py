"""Base domain interface for multi-domain agent system.

This module defines the abstract base class that all domain implementations must follow.
Each domain (Docker, Kubernetes, etc.) will implement this interface to provide
domain-specific functionality while maintaining a consistent API.
"""

from abc import ABC
from abc import abstractmethod
from typing import Any
from typing import ClassVar


class BaseDomain(ABC):
    """Abstract base class for all domain implementations.

    Each domain must implement this interface to provide domain-specific functionality
    including agents, retrieval strategies, and system prompts.

    Attributes
    ----------
    name : str
        Unique identifier for the domain (e.g., "docker", "kubernetes")
    display_name : str
        Human-readable name for UI display
    description : str
        Brief description of the domain's expertise areas
    version : str
        Domain implementation version
    keywords : list[str]
        Keywords for domain detection and routing
    embeddings_model : str
        Name of the embeddings model to use for this domain
    chroma_collection : str
        ChromaDB collection name for this domain
    neo4j_namespace : str
        Neo4j namespace for this domain's knowledge graph

    """

    # Required metadata (class variables that subclasses must override)
    name: ClassVar[str]
    display_name: ClassVar[str]
    description: ClassVar[str]
    version: ClassVar[str]

    # Domain configuration
    keywords: ClassVar[list[str]]
    embeddings_model: ClassVar[str]
    chroma_collection: ClassVar[str]
    neo4j_namespace: ClassVar[str]

    @abstractmethod
    def initialize(self) -> None:
        """Initialize domain resources.

        This method is called once when the domain is registered. Use it to:
        - Initialize vector database connections
        - Load domain-specific configuration
        - Set up graph database schemas
        - Initialize any other domain resources

        Raises
        ------
        RuntimeError
            If initialization fails

        """

    @abstractmethod
    def create_agent(self, agent_type: str = "default") -> Any:
        """Create a domain-specific agent.

        Parameters
        ----------
        agent_type : str, optional
            Type of agent to create (e.g., "chat", "code_analysis"), by default "default"

        Returns
        -------
        Any
            Domain-specific agent instance

        Raises
        ------
        ValueError
            If agent_type is not supported by this domain

        """

    @abstractmethod
    def get_retrieval_strategy(self) -> Any:
        """Get the domain-specific retrieval strategy.

        Returns
        -------
        Any
            Retrieval strategy configured for this domain

        Notes
        -----
        The retrieval strategy determines how documents are retrieved from various
        sources (vector DB, graph DB, full-text search, etc.) for RAG.

        """

    @abstractmethod
    def get_system_prompt(self, agent_type: str = "default") -> str:
        """Get the domain-specific system prompt.

        Parameters
        ----------
        agent_type : str, optional
            Type of agent (affects prompt content), by default "default"

        Returns
        -------
        str
            System prompt text for the specified agent type

        Notes
        -----
        The system prompt defines the agent's personality, expertise areas,
        and behavior guidelines specific to this domain.

        """

    @abstractmethod
    def cleanup(self) -> None:
        """Clean up domain resources.

        Called when the domain is being unloaded or the system is shutting down.
        Use this to close connections, release resources, etc.

        """

    def __repr__(self) -> str:
        """Return string representation of the domain."""
        return f"{self.__class__.__name__}(name={self.name!r}, version={self.version!r})"
