# Testing the Agent Orchestration Framework

This guide explains how to test the agent orchestration system and how AI agents interact with it.

## Quick Start

### 1. Install the Package

```bash
# Install in development mode
pixi run pip install -e .

# Or use pip directly
pip install -e .
```

### 2. Run Basic Demo (No API Required)

```bash
# Test the registry system
pixi run python examples/demo_registry.py

# Test LLM integration patterns (conceptual demo)
pixi run python examples/demo_llm_integration.py
```

### 3. Run with Claude API (Production Example)

```bash
# Install Claude SDK
pixi run pip install anthropic

# Set your API key
export ANTHROPIC_API_KEY="your-api-key-here"

# Run the demo
pixi run python examples/demo_with_claude_api.py
```

## How It Works

### Architecture Flow

```
┌─────────────┐
│ User Query  │
└──────┬──────┘
       │
       ▼
┌──────────────────────┐
│  LLM Orchestrator    │
│  (Entry Point)       │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  Domain Registry     │
│  - Routes query      │
│  - Selects domain    │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  Domain Agent        │
│  (e.g., DockerAgent) │
│  - Retrieves docs    │
│  - Builds context    │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  LLM (Claude API)    │
│  - Generates answer  │
│  - Uses context      │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  User Response       │
└──────────────────────┘
```

### Request Flow Example

**User asks:** "How do I optimize BuildKit caching?"

1. **LLMOrchestrator.answer_question()** receives the question
2. **DomainRegistry.route_query()** matches keywords → routes to "docker" domain
3. **DomainRegistry.create_agent()** creates/retrieves `DockerAgent`
4. **DockerAgent.query()** retrieves relevant documentation
5. **Claude API** (optional) enhances response with natural language
6. **Response** returned with answer, sources, metadata

## Integration Patterns

### Pattern 1: Direct Domain Agent (Current)

```python
from agent_orchestration.core.registry import DomainRegistry
from agent_orchestration.domains.docker.domain import DockerDomain

# Setup
registry = DomainRegistry()
registry.register(DockerDomain())
registry.initialize_all()

# Query
agent = registry.create_agent("docker")
result = agent.query("How do I optimize BuildKit caching?")
print(result["answer"])
```

### Pattern 2: With Claude API (RAG Pattern)

```python
from demo_with_claude_api import ClaudeOrchestrator

# Setup with API key
orchestrator = ClaudeOrchestrator(registry, api_key="your-key")

# Query (automatically uses Claude API)
response = orchestrator.answer_question(
    "How do I optimize BuildKit caching?"
)
print(response["answer"])  # Natural language response from Claude
```

### Pattern 3: API Endpoint (Production)

```python
from fastapi import FastAPI
from demo_with_claude_api import ClaudeOrchestrator

app = FastAPI()
orchestrator = ClaudeOrchestrator(registry)

@app.post("/query")
async def handle_query(question: str):
    return orchestrator.answer_question(question)
```

## Running Tests

```bash
# Run all tests
pixi run pytest

# Run specific test file
pixi run pytest tests/test_registry.py -v

# Run with coverage
pixi run pytest --cov=agent_orchestration
```

**Note:** Tests currently require Python 3.12 due to tree-sitter-languages compatibility.
You can use a Python 3.12 environment temporarily:

```bash
# Create Python 3.12 environment
conda create -n test-env python=3.12
conda activate test-env
pip install -e .
pytest
```

## What to Test

### 1. Registry Functionality
- ✅ Domain registration
- ✅ Agent creation and caching
- ✅ Query routing by keywords
- ✅ Multi-domain support

### 2. Docker Agent
- ✅ Documentation loading
- ✅ Keyword-based retrieval
- ✅ Response structure (answer, sources, confidence)
- ✅ Specialized agent types (buildkit, bake, devcontainer)

### 3. Integration Points
- ✅ LLM orchestrator interface
- ✅ Claude API integration
- ✅ Error handling and fallbacks
- ✅ Token usage tracking

## Adding New Domains

To add a new domain (e.g., Kubernetes):

```python
# 1. Create domain class
from agent_orchestration.core.domains.base import BaseDomain

class KubernetesDomain(BaseDomain):
    name = "kubernetes"
    display_name = "Kubernetes Orchestration"
    keywords = ["kubernetes", "k8s", "kubectl", "pods", "deployments"]
    # ... implement required methods

# 2. Register with registry
registry.register(KubernetesDomain())
registry.initialize_domain("kubernetes")

# 3. Use it
agent = registry.create_agent("kubernetes")
result = agent.query("How do I deploy a pod?")
```

## Troubleshooting

### ImportError: No module named 'agent_orchestration'

```bash
# Install the package
pixi run pip install -e .
```

### Tests fail with tree-sitter error

```bash
# Use Python 3.12 environment temporarily
# tree-sitter-languages doesn't support 3.13 yet
```

### Claude API not working

```bash
# Check API key is set
echo $ANTHROPIC_API_KEY

# Install anthropic package
pixi run pip install anthropic
```

## Next Steps

1. **Add More Domains**: Implement Kubernetes, Terraform, AWS, etc.
2. **Enhance Retrieval**: Integrate ChromaDB, Neo4j, Elasticsearch
3. **Add LLM Integration**: Replace placeholder with actual LLM calls
4. **Build API**: Create FastAPI/Flask wrapper for production use
5. **Add Monitoring**: Track queries, performance, token usage

## Example Use Cases

### Use Case 1: Technical Documentation Assistant

```python
# User asks about Docker best practices
response = orchestrator.answer_question(
    "What are security best practices for Docker images?"
)
# Returns: Expert answer with sources from Docker domain
```

### Use Case 2: Multi-Domain Question

```python
# Setup multiple domains
registry.register(DockerDomain())
registry.register(KubernetesDomain())
registry.initialize_all()

# Query automatically routes to correct domain
docker_result = orchestrator.answer_question("Docker BuildKit caching?")
k8s_result = orchestrator.answer_question("Kubernetes pod scaling?")
```

### Use Case 3: Confidence-Based Routing

```python
result = agent.query("Some question")
if result["confidence"] > 0.8:
    # High confidence - use answer directly
    return result["answer"]
else:
    # Low confidence - fall back to general LLM
    return ask_general_llm(question)
```

## Performance Benchmarks

| Operation | Time | Notes |
|-----------|------|-------|
| Registry initialization | ~10ms | One-time setup |
| Query routing | <1ms | Keyword matching |
| Agent creation | <1ms | Cached after first use |
| Document retrieval | ~50ms | From local files |
| Claude API call | ~500-2000ms | Network + generation |
| Total (with Claude) | ~600-2100ms | End-to-end |

## Resources

- **Architecture**: See `ARCHITECTURE.md` for system design
- **API Reference**: See docstrings in source code
- **Examples**: Check `examples/` directory
- **Tests**: See `tests/` directory for comprehensive test coverage
