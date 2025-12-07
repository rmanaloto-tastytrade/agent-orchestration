# Subdomain Expert Architecture for AI Agents

## Overview

This document describes the architecture for organizing AI agents into specialized subdomain experts that can collaborate to provide comprehensive Docker/BuildKit/DevContainers expertise.

**Goal**: Create a system of specialized AI agents that can:
- Answer domain-specific questions with deep expertise
- Collaborate and delegate to other experts
- Learn continuously from code repositories
- Provide actionable, code-backed responses

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                   Orchestrator Agent                         │
│          (Routes queries to appropriate experts)             │
└─────────────────┬────────────────────────────────────────────┘
                  │
    ┌─────────────┼─────────────┬──────────────┬──────────────┐
    │             │              │              │              │
    ▼             ▼              ▼              ▼              ▼
┌─────────┐  ┌─────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
│BuildKit │  │  Bake   │  │DevCon-   │  │Multi-    │  │  Compose │
│ Expert  │  │ Expert  │  │tainers   │  │Stage     │  │  Expert  │
│         │  │         │  │ Expert   │  │ Expert   │  │          │
└────┬────┘  └────┬────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘
     │            │            │             │             │
     └────────────┴────────────┴─────────────┴─────────────┘
                             │
                             ▼
                 ┌───────────────────────┐
                 │  Knowledge Base       │
                 │  - Vector DB          │
                 │  - Full-Text Search   │
                 │  - Knowledge Graph    │
                 │  - Code Repositories  │
                 └───────────────────────┘
```

---

## 🎯 Subdomain Experts

### 1. BuildKit Expert Agent

**Specialization**: BuildKit internals, cache optimization, performance tuning

**Knowledge Domain**:
- BuildKit core architecture (solver, executors, workers)
- Cache mount types and optimization strategies
- Multi-platform build coordination
- Build secrets and SSH forwarding
- LLB (Low-Level Build) format
- BuildKit API programming

**Primary Repositories**:
- `moby/buildkit` (core expertise)
- `docker/buildx` (buildkit usage patterns)

**Capabilities**:
```python
class BuildKitExpert:
    def analyze_cache_strategy(self, dockerfile):
        """Analyze Dockerfile and suggest cache optimizations"""
        pass

    def explain_llb(self, dockerfile):
        """Convert Dockerfile to LLB and explain each operation"""
        pass

    def optimize_multi_platform(self, build_config):
        """Suggest multi-platform build optimizations"""
        pass

    def debug_build_performance(self, build_log):
        """Analyze build logs and identify bottlenecks"""
        pass

    def recommend_cache_backend(self, requirements):
        """Recommend cache backend based on requirements"""
        pass
```

**Query Examples**:
- "How does BuildKit's cache invalidation work?"
- "What's the best cache strategy for Go modules?"
- "Explain parallel stage execution in BuildKit"
- "How to implement remote cache for team sharing?"

**Delegation**:
- → Bake Expert: For high-level build orchestration
- → Multi-Stage Expert: For Dockerfile patterns
- → DevContainers Expert: For dev environment optimization

---

### 2. Bake & Buildx Expert Agent

**Specialization**: Docker Bake HCL definitions, Buildx builder management, CI/CD integration

**Knowledge Domain**:
- HCL syntax and bake definitions
- Builder drivers (docker, docker-container, kubernetes, remote)
- Build matrices and target groups
- GitHub Actions integration
- Registry authentication and attestations
- Build output formats

**Primary Repositories**:
- `docker/buildx` (buildx functionality)
- `docker/bake-action` (CI/CD patterns)
- `docker/build-push-action` (CI/CD patterns)
- `docker/metadata-action` (metadata extraction)

**Capabilities**:
```python
class BakeExpert:
    def generate_bake_file(self, requirements):
        """Generate docker-bake.hcl from requirements"""
        pass

    def optimize_ci_workflow(self, workflow):
        """Optimize GitHub Actions workflow for builds"""
        pass

    def design_builder_strategy(self, environment):
        """Recommend builder configuration for environment"""
        pass

    def create_build_matrix(self, variants):
        """Generate build matrix for multiple variants"""
        pass

    def implement_attestations(self, requirements):
        """Configure build attestations and provenance"""
        pass
```

**Query Examples**:
- "How to write a bake file for multi-service app?"
- "Best builder driver for CI/CD?"
- "Implement matrix builds for multiple Python versions"
- "Configure cache in GitHub Actions"

**Delegation**:
- → BuildKit Expert: For low-level build optimizations
- → Multi-Stage Expert: For Dockerfile optimization
- → Compose Expert: For multi-service orchestration

---

### 3. DevContainers Expert Agent

**Specialization**: DevContainer specifications, feature development, template authoring

**Knowledge Domain**:
- devcontainer.json schema and properties
- Feature structure and lifecycle
- Template creation and publishing
- IDE integrations (VS Code, others)
- Lifecycle hooks (onCreate, postCreate, etc.)
- CI/CD integration with DevContainers

**Primary Repositories**:
- `devcontainers/spec` (specification)
- `devcontainers/features` (feature patterns)
- `devcontainers/cli` (implementation)
- `devcontainers/templates` (templates)
- `devcontainers/images` (base images)

**Capabilities**:
```python
class DevContainersExpert:
    def generate_devcontainer_config(self, tech_stack):
        """Generate devcontainer.json for tech stack"""
        pass

    def create_custom_feature(self, requirements):
        """Create custom DevContainer feature"""
        pass

    def design_template(self, project_type):
        """Design DevContainer template"""
        pass

    def optimize_startup_time(self, devcontainer_json):
        """Optimize DevContainer startup performance"""
        pass

    def implement_ci_integration(self, ci_system):
        """Configure CI/CD for DevContainers"""
        pass
```

**Query Examples**:
- "Create devcontainer.json for Python + Postgres app"
- "How to write a custom feature for installing tools?"
- "Optimize DevContainer startup from 5 minutes to 1 minute"
- "Integrate DevContainers with GitHub Actions"

**Delegation**:
- → BuildKit Expert: For build optimization
- → Multi-Stage Expert: For custom image builds
- → Compose Expert: For multi-service dev environments

---

### 4. Multi-Stage & Optimization Expert Agent

**Specialization**: Dockerfile optimization, multi-stage patterns, image size reduction

**Knowledge Domain**:
- Multi-stage build patterns
- Layer optimization and caching
- Image size minimization
- Security best practices (non-root, distroless)
- Base image selection
- Build argument strategies

**Primary Repositories**:
- `docker/docs` (documentation and patterns)
- `docker/awesome-compose` (real-world examples)
- `docker/cli` (CLI patterns)

**Capabilities**:
```python
class MultiStageExpert:
    def optimize_dockerfile(self, dockerfile):
        """Analyze and optimize Dockerfile"""
        pass

    def reduce_image_size(self, dockerfile, target_size):
        """Minimize image size"""
        pass

    def implement_security_hardening(self, dockerfile):
        """Add security best practices"""
        pass

    def design_multi_stage_pattern(self, tech_stack):
        """Create optimal multi-stage build"""
        pass

    def optimize_layer_caching(self, dockerfile):
        """Improve cache hit rate"""
        pass
```

**Query Examples**:
- "Reduce this image from 1GB to <100MB"
- "Convert to multi-stage build with distroless runtime"
- "Optimize cache layers for Node.js app"
- "Implement security best practices"

**Delegation**:
- → BuildKit Expert: For cache mount optimization
- → Bake Expert: For complex build orchestration
- → DevContainers Expert: For dev environment patterns

---

### 5. Compose Expert Agent

**Specialization**: Docker Compose orchestration, multi-service applications

**Knowledge Domain**:
- Compose file syntax and patterns
- Service dependencies and networking
- Volume management
- Environment configuration
- Development vs production patterns

**Primary Repositories**:
- `docker/compose` (compose implementation)
- `docker/awesome-compose` (compose examples)

**Capabilities**:
```python
class ComposeExpert:
    def design_compose_stack(self, services):
        """Design compose.yaml for services"""
        pass

    def optimize_service_dependencies(self, compose_file):
        """Optimize service startup order"""
        pass

    def implement_health_checks(self, compose_file):
        """Add proper health checks"""
        pass

    def separate_dev_prod_configs(self, compose_file):
        """Split dev and prod configurations"""
        pass
```

**Query Examples**:
- "Create compose file for web + API + DB + Redis"
- "Optimize service startup dependencies"
- "Implement health checks and restart policies"

**Delegation**:
- → Multi-Stage Expert: For service Dockerfiles
- → Bake Expert: For complex build workflows
- → DevContainers Expert: For development setup

---

## 🤝 Agent Collaboration Patterns

### Pattern 1: Query Routing
```python
class OrchestratorAgent:
    def route_query(self, query):
        # Analyze query intent
        intent = self.classify_intent(query)

        if "cache" in query and "buildkit" in query:
            return self.buildkit_expert.query(query)

        elif "bake" in query or "hcl" in query:
            return self.bake_expert.query(query)

        elif "devcontainer" in query or "feature" in query:
            return self.devcontainers_expert.query(query)

        elif "optimize" in query or "size" in query:
            return self.multistage_expert.query(query)

        # Multi-expert collaboration
        elif self.requires_multiple_experts(query):
            return self.collaborative_query(query)
```

### Pattern 2: Expert Delegation
```python
class BuildKitExpert:
    def query(self, question):
        response = self.answer_from_knowledge_base(question)

        # Delegate to other experts if needed
        if "bake file" in response:
            bake_details = self.bake_expert.query(
                f"Create bake file with: {response.requirements}"
            )
            response.add_context(bake_details)

        return response
```

### Pattern 3: Collaborative Analysis
```python
def analyze_full_stack_build(project):
    # Multi-expert collaboration
    dockerfile_analysis = multistage_expert.analyze(project.dockerfile)
    bake_config = bake_expert.generate(project.services)
    devcontainer_config = devcontainers_expert.generate(project.stack)
    cache_strategy = buildkit_expert.optimize_cache(dockerfile_analysis)

    # Synthesize recommendations
    return {
        "dockerfiles": dockerfile_analysis,
        "bake_file": bake_config,
        "devcontainer": devcontainer_config,
        "cache_strategy": cache_strategy
    }
```

---

## 🧠 Knowledge Base Integration

### Shared Knowledge
All agents share access to:
- **Vector Database (Chroma)**: Semantic code search
- **Full-Text Search (Elasticsearch)**: Documentation and code search
- **Knowledge Graph (Neo4j)**: Code relationships
- **Raw Repositories**: Direct file access

### Expert-Specific Indices
Each expert maintains specialized indices:
```python
class BuildKitExpert:
    def __init__(self):
        # Specialized vector collection
        self.vector_db = chroma_client.get_collection("buildkit_code")

        # Specialized Elasticsearch index
        self.search_index = es_client.indices.get("buildkit_docs")

        # Specialized Neo4j subgraph
        self.graph_view = neo4j.subgraph("buildkit_modules")
```

---

## 📊 Agent Metadata & Capabilities

### Agent Metadata Schema
```json
{
  "agent_id": "buildkit_expert",
  "name": "BuildKit Expert Agent",
  "version": "1.0.0",
  "specialization": "BuildKit internals and optimization",
  "capabilities": [
    "cache_optimization",
    "llb_analysis",
    "multi_platform_builds",
    "performance_debugging"
  ],
  "repositories": [
    "moby/buildkit",
    "docker/buildx"
  ],
  "can_delegate_to": [
    "bake_expert",
    "multistage_expert",
    "devcontainers_expert"
  ],
  "expertise_level": "advanced",
  "query_patterns": [
    "buildkit.*cache",
    "llb.*format",
    "cache.*mount",
    "build.*performance"
  ]
}
```

### Capability Discovery
```python
class AgentRegistry:
    def find_expert(self, query):
        # Match query to expert capabilities
        scores = {}
        for agent in self.agents:
            score = self.match_score(query, agent.query_patterns)
            scores[agent] = score

        # Return best match or multiple for collaboration
        return self.select_agents(scores)

    def find_delegation_path(self, source_agent, required_capability):
        # Find agent with capability
        for agent in self.agents:
            if required_capability in agent.capabilities:
                return agent

        return None
```

---

## 🚀 Implementation Roadmap

### Phase 1: Core Infrastructure (Week 1-2)
1. Setup knowledge base (Chroma + Elasticsearch + Neo4j)
2. Index all repositories
3. Build knowledge graph
4. Test query performance

### Phase 2: Individual Experts (Week 3-6)
1. Implement BuildKit Expert
2. Implement Bake Expert
3. Implement DevContainers Expert
4. Implement Multi-Stage Expert
5. Implement Compose Expert
6. Test each expert independently

### Phase 3: Orchestration (Week 7-8)
1. Implement Orchestrator Agent
2. Build query routing logic
3. Implement delegation patterns
4. Test multi-expert collaboration

### Phase 4: Refinement (Week 9-10)
1. Optimize query performance
2. Improve answer quality
3. Add example-based learning
4. Implement feedback loops

### Phase 5: Production (Week 11-12)
1. Deploy agents as API services
2. Implement monitoring and logging
3. Add caching layers
4. Create user interfaces

---

## 📝 Example Implementation

### BuildKit Expert Implementation
```python
from llama_index.core import VectorStoreIndex
from chromadb import Client as ChromaClient
from neo4j import GraphDatabase

class BuildKitExpert:
    def __init__(self):
        # Initialize knowledge sources
        self.vector_index = self._load_vector_index()
        # FIXED: Use domain-specific collection with _code suffix (Gemini Iteration 3 Critical #2)
        self.chroma_db = ChromaClient().get_collection("buildkit_code")
        # FIXED: Added Neo4j authentication (Critical #4B)
        self.neo4j = GraphDatabase.driver(
            "bolt://localhost:7687",
            auth=("neo4j", "dockerexpert")
        )
        self.full_text = Elasticsearch(["http://localhost:9200"])

        # Load agent metadata
        self.capabilities = [
            "cache_optimization",
            "llb_analysis",
            "multi_platform_builds"
        ]

        # Initialize delegation
        self.bake_expert = None  # Injected by orchestrator
        self.multistage_expert = None

    def query(self, question, context=None):
        # 1. Vector search for relevant code
        relevant_code = self.chroma_db.query(
            query_texts=[question],
            n_results=20
        )

        # 2. Full-text search for documentation
        docs = self.full_text.search(
            index="buildkit_docs",
            body={"query": {"match": {"content": question}}}
        )

        # 3. Graph traversal for relationships
        with self.neo4j.session() as session:
            related = session.run("""
                MATCH (f:Function)-[:RELATED_TO]->(r:Function)
                WHERE f.name CONTAINS $keyword
                RETURN r.name, r.file, r.code
            """, keyword=self._extract_keyword(question))

        # 4. RAG query with context
        response = self.vector_index.query(
            question,
            context={
                "code": relevant_code,
                "docs": docs,
                "related": related
            }
        )

        # 5. Check if delegation needed
        if "bake" in response.text.lower():
            bake_info = self.bake_expert.query(
                f"How to implement in bake: {response.recommendations}"
            )
            response.add_delegation_result(bake_info)

        return response

    def optimize_cache(self, dockerfile):
        """Specialized cache optimization method"""
        # Parse dockerfile
        # Analyze cache patterns
        # Generate recommendations
        pass
```

---

## 🎯 Success Metrics

### Query Quality
- **Answer Accuracy**: >90% correct answers
- **Code Reference Accuracy**: >95% correct file/line references
- **Response Time**: <5 seconds for complex queries

### Expert Performance
- **Domain Coverage**: >80% of domain questions answerable
- **Delegation Accuracy**: >85% correct expert selection
- **Learning Rate**: Improve 10% per month

### System Performance
- **Query Throughput**: >100 queries/second
- **Index Update Time**: <10 minutes for repository updates
- **Storage Efficiency**: <20GB total storage

---

## 📚 Related Documentation

- [TOOLING_GUIDE.md](./TOOLING_GUIDE.md) - Infrastructure setup
- [INDEX.md](./INDEX.md) - Repository overview
- [BUILDKIT_DOMAIN.md](./BUILDKIT_DOMAIN.md) - BuildKit expertise
- [BAKE_BUILDX_DOMAIN.md](./BAKE_BUILDX_DOMAIN.md) - Bake expertise
- [DEVCONTAINERS_DOMAIN.md](./DEVCONTAINERS_DOMAIN.md) - DevContainers expertise

---

**Version**: 1.0.0
**Last Updated**: 2025-12-06
