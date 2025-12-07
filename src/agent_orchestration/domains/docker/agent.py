"""Docker agent implementation.

This module provides the DockerAgent class that can answer questions about Docker,
BuildKit, Docker Bake/Buildx, DevContainers, and multi-stage optimization.
"""

import pathlib
from typing import Any


class DockerAgent:
    """Docker expertise agent.

    Provides intelligent responses to Docker-related queries by leveraging
    domain-specific documentation and knowledge.

    Parameters
    ----------
    agent_type : str, optional
        Type of agent specialization, by default "default"
    docs_path : pathlib.Path | None, optional
        Path to Docker documentation, by default None (uses relative path)

    """

    def __init__(
        self,
        agent_type: str = "default",
        docs_path: pathlib.Path | None = None,
    ) -> None:
        """Initialize Docker agent.

        Parameters
        ----------
        agent_type : str, optional
            Agent specialization type, by default "default"
        docs_path : pathlib.Path | None, optional
            Path to documentation directory, by default None

        """
        self.agent_type = agent_type
        self._docs_path = docs_path or self._get_default_docs_path()
        self._knowledge_base: dict[str, str] = {}
        self._load_documentation()

    def _get_default_docs_path(self) -> pathlib.Path:
        """Get default documentation path.

        Returns
        -------
        pathlib.Path
            Path to Docker domain documentation

        """
        # Get path relative to this file
        # agent.py is in src/agent_orchestration/domains/docker/
        # docs are in docs/domains/docker/
        current_file = pathlib.Path(__file__)
        repo_root = current_file.parent.parent.parent.parent.parent
        return repo_root / "docs" / "domains" / "docker"

    def _load_documentation(self) -> None:
        """Load documentation files into knowledge base.

        Loads all markdown files from the documentation directory
        and stores them for retrieval.

        """
        if not self._docs_path.exists():
            return

        # Load all markdown files
        for md_file in self._docs_path.glob("*.md"):
            try:
                content = md_file.read_text(encoding="utf-8")
                self._knowledge_base[md_file.stem] = content
            except Exception:  # noqa: S110
                # Skip files that can't be read
                pass

    def query(self, question: str) -> dict[str, Any]:
        """Answer a Docker-related question.

        Parameters
        ----------
        question : str
            User's question about Docker, BuildKit, etc.

        Returns
        -------
        dict[str, Any]
            Response containing:
            - answer: str - The generated answer
            - sources: list[str] - Relevant documentation sources
            - confidence: float - Confidence score (0.0-1.0)

        """
        # Simple keyword matching for now
        question_lower = question.lower()
        relevant_docs = []

        # Keyword-based document selection
        keywords_map = {
            "buildkit": ["BUILDKIT_DOMAIN"],
            "bake": ["BAKE_BUILDX_DOMAIN"],
            "buildx": ["BAKE_BUILDX_DOMAIN"],
            "devcontainer": ["DEVCONTAINERS_DOMAIN"],
            "multi-stage": ["MULTI_STAGE_DOMAIN"],
            "optimization": ["MULTI_STAGE_DOMAIN"],
            "cache": ["BUILDKIT_DOMAIN", "MULTI_STAGE_DOMAIN"],
        }

        # Find relevant documents
        for keyword, doc_names in keywords_map.items():
            if keyword in question_lower:
                for doc_name in doc_names:
                    if doc_name in self._knowledge_base and doc_name not in relevant_docs:
                        relevant_docs.append(doc_name)

        # If no specific matches, include all docs
        if not relevant_docs:
            relevant_docs = list(self._knowledge_base.keys())

        # Build context from relevant documents
        context_parts = []
        for doc_name in relevant_docs[:3]:  # Limit to top 3 docs
            content = self._knowledge_base[doc_name]
            # Get first 500 characters as excerpt
            excerpt = content[:500] + "..." if len(content) > 500 else content
            context_parts.append(f"From {doc_name}:\n{excerpt}")

        context = "\n\n".join(context_parts)

        # Generate answer (placeholder implementation)
        answer = self._generate_answer(question, context)

        return {
            "answer": answer,
            "sources": relevant_docs[:3],
            "confidence": 0.7 if relevant_docs else 0.3,
            "agent_type": self.agent_type,
        }

    def _generate_answer(self, question: str, context: str) -> str:
        """Generate an answer based on context.

        Parameters
        ----------
        question : str
            User's question
        context : str
            Relevant context from documentation

        Returns
        -------
        str
            Generated answer

        Notes
        -----
        This is a placeholder implementation. In production, this would use
        LlamaIndex and an LLM to generate the actual answer.

        """
        # TODO: Implement actual LLM-based generation using LlamaIndex
        return f"Based on the Docker documentation, regarding '{question}':\n\n{context}\n\n(Note: This is a basic implementation. Full LLM integration pending.)"

    def get_expertise_areas(self) -> list[str]:
        """Get list of expertise areas covered by this agent.

        Returns
        -------
        list[str]
            List of expertise areas

        """
        return [
            "Docker and Dockerfile best practices",
            "BuildKit optimization and caching",
            "Docker Bake and Buildx",
            "DevContainers configuration",
            "Multi-stage build optimization",
        ]

    def __repr__(self) -> str:
        """Return string representation of the agent."""
        return f"DockerAgent(type={self.agent_type!r}, docs={len(self._knowledge_base)} files)"
