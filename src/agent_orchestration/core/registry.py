"""Domain registry for multi-domain agent system.

This module provides a centralized registry for managing domain instances,
routing queries to appropriate domains, and creating domain-specific agents.
"""

from typing import Any

from agent_orchestration.core.domains.base import BaseDomain


class DomainRegistry:
    """Registry for managing multiple domain instances.

    The registry provides:
    - Domain registration and lifecycle management
    - Query routing based on keyword matching
    - Agent creation via domain factory methods
    - Domain discovery and inspection

    Examples
    --------
    >>> from agent_orchestration.domains.docker.domain import DockerDomain
    >>> registry = DomainRegistry()
    >>> registry.register(DockerDomain())
    >>> agent = registry.create_agent("docker")
    >>> domains = registry.list_domains()

    """

    def __init__(self) -> None:
        """Initialize empty domain registry."""
        self._domains: dict[str, BaseDomain] = {}
        self._initialized: set[str] = set()

    def register(self, domain: BaseDomain) -> None:
        """Register a domain with the registry.

        Parameters
        ----------
        domain : BaseDomain
            Domain instance to register

        Raises
        ------
        ValueError
            If domain with this name is already registered
        TypeError
            If domain is not an instance of BaseDomain

        """
        if not isinstance(domain, BaseDomain):
            msg = f"Domain must be instance of BaseDomain, got {type(domain)}"
            raise TypeError(msg)

        if domain.name in self._domains:
            msg = f"Domain '{domain.name}' is already registered"
            raise ValueError(msg)

        self._domains[domain.name] = domain

    def initialize_domain(self, domain_name: str) -> None:
        """Initialize a registered domain.

        Parameters
        ----------
        domain_name : str
            Name of the domain to initialize

        Raises
        ------
        KeyError
            If domain is not registered
        RuntimeError
            If domain initialization fails

        """
        if domain_name not in self._domains:
            msg = f"Domain '{domain_name}' is not registered"
            raise KeyError(msg)

        if domain_name in self._initialized:
            return  # Already initialized

        domain = self._domains[domain_name]
        try:
            domain.initialize()
            self._initialized.add(domain_name)
        except Exception as e:
            msg = f"Failed to initialize domain '{domain_name}': {e}"
            raise RuntimeError(msg) from e

    def initialize_all(self) -> None:
        """Initialize all registered domains.

        Raises
        ------
        RuntimeError
            If any domain initialization fails

        """
        for domain_name in self._domains:
            self.initialize_domain(domain_name)

    def create_agent(
        self,
        domain_name: str,
        agent_type: str = "default",
    ) -> Any:
        """Create an agent for a specific domain.

        Parameters
        ----------
        domain_name : str
            Name of the domain
        agent_type : str, optional
            Type of agent to create, by default "default"

        Returns
        -------
        Any
            Domain-specific agent instance

        Raises
        ------
        KeyError
            If domain is not registered
        RuntimeError
            If domain is not initialized
        ValueError
            If agent_type is not supported by the domain

        """
        if domain_name not in self._domains:
            msg = f"Domain '{domain_name}' is not registered"
            raise KeyError(msg)

        if domain_name not in self._initialized:
            msg = f"Domain '{domain_name}' is not initialized. Call initialize_domain() first."
            raise RuntimeError(msg)

        domain = self._domains[domain_name]
        return domain.create_agent(agent_type)

    def route_query(self, query: str) -> str | None:
        """Route a query to the most appropriate domain.

        Uses keyword matching to determine which domain is most likely
        to answer the query effectively.

        Parameters
        ----------
        query : str
            User query to route

        Returns
        -------
        str | None
            Name of the best matching domain, or None if no match

        Notes
        -----
        The routing algorithm:
        1. Converts query to lowercase
        2. Checks each domain's keywords for matches
        3. Returns domain with most keyword matches
        4. Returns None if no keywords match

        """
        query_lower = query.lower()
        scores: dict[str, int] = {}

        for domain_name, domain in self._domains.items():
            score = sum(1 for keyword in domain.keywords if keyword in query_lower)
            if score > 0:
                scores[domain_name] = score

        if not scores:
            return None

        # Return domain with highest score
        return max(scores.items(), key=lambda x: x[1])[0]

    def get_domain(self, domain_name: str) -> BaseDomain:
        """Get a registered domain instance.

        Parameters
        ----------
        domain_name : str
            Name of the domain

        Returns
        -------
        BaseDomain
            Domain instance

        Raises
        ------
        KeyError
            If domain is not registered

        """
        if domain_name not in self._domains:
            msg = f"Domain '{domain_name}' is not registered"
            raise KeyError(msg)
        return self._domains[domain_name]

    def list_domains(self) -> list[dict[str, Any]]:
        """List all registered domains with their metadata.

        Returns
        -------
        list[dict[str, Any]]
            List of domain metadata dictionaries

        Examples
        --------
        >>> registry.list_domains()
        [
            {
                'name': 'docker',
                'display_name': 'Docker & Container Orchestration',
                'version': '1.0.0',
                'initialized': True
            }
        ]

        """
        return [
            {
                "name": domain.name,
                "display_name": domain.display_name,
                "description": domain.description,
                "version": domain.version,
                "keywords": domain.keywords,
                "initialized": domain.name in self._initialized,
            }
            for domain in self._domains.values()
        ]

    def cleanup(self) -> None:
        """Clean up all registered domains.

        Calls cleanup() on all initialized domains and clears the registry.
        """
        for domain_name in list(self._initialized):
            try:
                self._domains[domain_name].cleanup()
            except Exception:  # noqa: S110
                # Continue cleanup even if one domain fails
                pass

        self._initialized.clear()
        self._domains.clear()

    def __len__(self) -> int:
        """Return number of registered domains."""
        return len(self._domains)

    def __contains__(self, domain_name: str) -> bool:
        """Check if domain is registered."""
        return domain_name in self._domains

    def __repr__(self) -> str:
        """Return string representation of the registry."""
        return f"DomainRegistry(domains={len(self._domains)}, initialized={len(self._initialized)})"
