# Tooling Guide: Indexing & Parsing for AI Agent Learning

## Overview

This guide provides open-source tools and frameworks for parsing, indexing, and enabling AI agents to learn from the Docker expertise repositories.

**Goal**: Build a comprehensive knowledge system that allows AI agents to:
- Search code semantically
- Understand code relationships
- Extract patterns and best practices
- Query documentation efficiently
- Learn from examples contextually

---

## 🎯 Tool Categories

### 1. Code Intelligence & Indexing
Tools for parsing and understanding code structure

### 2. Semantic Search & Retrieval
Systems for context-aware code search

### 3. Knowledge Graph Construction
Tools for building code relationship graphs

### 4. Vector Databases & RAG
Retrieval-Augmented Generation systems

### 5. Static Analysis & Patterns
Tools for extracting code patterns

---

## 🔧 Recommended Tool Stack

### Primary Stack (Complete Solution)

```yaml
code_parsing: tree-sitter + Language Server Protocol
indexing: Elasticsearch 8.x with code-specific mappings
semantic_search: Chroma (vector database) + sentence-transformers
knowledge_graph: Neo4j Community Edition
documentation: MkDocs + custom indexer
rag_framework: LlamaIndex for code understanding
```

### Alternative Stack (Lightweight)

```yaml
code_parsing: ctags + ripgrep
indexing: Meilisearch (lightweight, fast)
semantic_search: Qdrant (lightweight vector DB)
knowledge_graph: SQLite with graph extensions
documentation: Markdown + full-text search
rag_framework: LangChain with local embeddings
```

---

## 📦 Detailed Tool Analysis

### 1. Code Parsing & Analysis

#### tree-sitter (RECOMMENDED)
**Purpose**: Parse source code into Abstract Syntax Trees (AST)
**Why**: Fast, incremental parsing with language-agnostic interface
**Languages**: 50+ including Go, TypeScript, Shell, Python, HCL
**Setup**:
```bash
# Install tree-sitter CLI
cargo install tree-sitter-cli

# Clone language grammars
git clone https://github.com/tree-sitter/tree-sitter-go
git clone https://github.com/tree-sitter/tree-sitter-typescript
git clone https://github.com/tree-sitter/tree-sitter-bash
```

**Use Cases**:
- Parse Dockerfiles, Go code, TypeScript, Shell scripts
- Extract function definitions, imports, structs
- Build code structure indices
- Identify code patterns

**Integration Example**:
```python
from tree_sitter import Language, Parser

# Build language libraries
# FIXED: Gemini Iteration 5 Critical #2 - Use relative paths to cloned grammar repositories
Language.build_library('build/languages.so', [
    './tree-sitter-go',           # Path to cloned grammar repository
    './tree-sitter-typescript',
    './tree-sitter-bash'
])

# Parse code
GO_LANGUAGE = Language('build/languages.so', 'go')
parser = Parser()
parser.set_language(GO_LANGUAGE)

# Extract functions, types, imports
tree = parser.parse(source_code.encode('utf8'))
# Navigate AST and extract patterns
```

**Pros**:
- Extremely fast (~1ms per file)
- Incremental parsing
- Language-agnostic
- Active development

**Cons**:
- Requires grammar per language
- Learning curve for AST navigation

---

#### Universal Ctags
**Purpose**: Generate code indices (tags) for navigation
**Why**: Industry standard, works with all major editors
**Setup**:
```bash
brew install universal-ctags  # macOS
# or
apt-get install universal-ctags  # Ubuntu
```

**Use Cases**:
- Quick function/type lookups
- Cross-reference generation
- IDE integration
- Symbol search

**Usage**:
```bash
# Index all repositories
cd ~/dev/github
ctags -R --fields=+niazS --extras=+q \
    --exclude=.git --exclude=node_modules \
    moby/ docker/ devcontainers/

# Query tags
ctags -x --filter --filter-terminator='\n' \
    --output-format=xref 'BuildKit'
```

**Pros**:
- Fast, proven technology
- Works with any language
- Low resource usage
- Editor integration

**Cons**:
- Less semantic understanding than tree-sitter
- Tag-based, not AST-based

---

### 2. Semantic Search & Retrieval

#### Elasticsearch 8.x with Code Mappings (RECOMMENDED)
**Purpose**: Full-text and semantic code search
**Why**: Industry-standard, scalable, powerful query DSL
**Setup**:
```bash
# Docker deployment
docker run -d \
  --name elasticsearch \
  -p 9200:9200 \
  -e "discovery.type=single-node" \
  -e "xpack.security.enabled=false" \
  docker.elastic.co/elasticsearch/elasticsearch:8.11.0
```

**Use Cases**:
- Full-text code search
- Documentation search
- Pattern matching
- Fuzzy search for similar code

**Index Schema Example**:
```json
{
  "mappings": {
    "properties": {
      "file_path": { "type": "keyword" },
      "repository": { "type": "keyword" },
      "language": { "type": "keyword" },
      "content": {
        "type": "text",
        "analyzer": "code_analyzer"
      },
      "functions": {
        "type": "nested",
        "properties": {
          "name": { "type": "keyword" },
          "signature": { "type": "text" },
          "docstring": { "type": "text" },
          "line_start": { "type": "integer" }
        }
      },
      "imports": { "type": "keyword" },
      "tags": { "type": "keyword" },
      "complexity": { "type": "integer" }
    }
  }
}
```

**Query Example**:
```json
{
  "query": {
    "bool": {
      "must": [
        { "match": { "content": "cache mount" }},
        { "term": { "language": "go" }}
      ],
      "should": [
        { "match": { "functions.docstring": "cache optimization" }}
      ]
    }
  },
  "highlight": {
    "fields": { "content": {} }
  }
}
```

**Pros**:
- Highly scalable
- Rich query DSL
- Good performance
- Mature ecosystem

**Cons**:
- Resource-intensive
- Complex setup
- Requires management

---

#### Meilisearch (ALTERNATIVE - Lightweight)
**Purpose**: Fast, typo-tolerant search engine
**Why**: Simpler than Elasticsearch, excellent developer experience
**Setup**:
```bash
# Docker deployment
docker run -d \
  --name meilisearch \
  -p 7700:7700 \
  -v $(pwd)/meili_data:/meili_data \
  getmeili/meilisearch:latest
```

**Use Cases**:
- Code snippet search
- Documentation search
- Fast prototyping
- Resource-constrained environments

**Pros**:
- Super fast search (<50ms)
- Typo tolerance
- Easy setup
- Low resource usage (~100MB RAM)

**Cons**:
- Less flexible than Elasticsearch
- Smaller community
- Fewer advanced features

---

### 3. Vector Databases & Semantic Search

#### Chroma (RECOMMENDED)
**Purpose**: Open-source vector database for embeddings
**Why**: Simple, AI-native, excellent for code embeddings
**Setup**:
```bash
pip install chromadb
```

**Use Cases**:
- Semantic code search
- Similar code finding
- Pattern recognition
- Context-aware retrieval

**Implementation**:
```python
import chromadb
from chromadb.utils import embedding_functions

# Initialize Chroma
client = chromadb.Client()

# Use sentence transformers for code
embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="microsoft/codebert-base"
)

# Create collection
collection = client.create_collection(
    name="docker_code",
    embedding_function=embedding_fn,
    metadata={"description": "Docker expertise code snippets"}
)

# Add code snippets
collection.add(
    documents=[code_snippet],
    metadatas=[{
        "file": "buildkit/cache/manager.go",
        "function": "GetCacheKey",
        "language": "go"
    }],
    ids=["snippet_001"]
)

# Semantic search
results = collection.query(
    query_texts=["how to optimize cache in buildkit"],
    n_results=10,
    where={"language": "go"}
)
```

**Pros**:
- Simple API
- Built for AI workflows
- Good performance
- Active development

**Cons**:
- Young project
- Limited advanced features
- Single-node only

---

#### Qdrant (ALTERNATIVE - Production-Ready)
**Purpose**: Vector database with advanced filtering
**Why**: Production-ready, scalable, rich query capabilities
**Setup**:
```bash
docker run -d \
  --name qdrant \
  -p 6333:6333 \
  -v $(pwd)/qdrant_storage:/qdrant/storage \
  qdrant/qdrant:latest
```

**Use Cases**:
- Large-scale semantic search
- Multi-vector search
- Production deployments
- Advanced filtering

**Pros**:
- Production-ready
- Advanced filtering
- Fast performance
- Good documentation

**Cons**:
- More complex than Chroma
- Requires more resources

---

### 4. Knowledge Graph Construction

#### Neo4j Community Edition (RECOMMENDED)
**Purpose**: Graph database for code relationships
**Why**: Industry-standard, powerful query language (Cypher)
**Setup**:
```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/dockerexpert \
  # FIXED: Standardized authentication across all documentation
  neo4j:5.13-community
```

**Use Cases**:
- Map code dependencies
- Visualize module relationships
- Track import graphs
- Identify patterns

**Graph Schema**:
```cypher
// Node types
CREATE CONSTRAINT repo_name IF NOT EXISTS
FOR (r:Repository) REQUIRE r.name IS UNIQUE;

CREATE CONSTRAINT file_path IF NOT EXISTS
FOR (f:File) REQUIRE f.path IS UNIQUE;

// Create relationships
CREATE (repo:Repository {name: 'moby/buildkit'})
CREATE (file:File {path: 'cache/manager.go', language: 'go'})
CREATE (func:Function {name: 'GetCacheKey', lines: 50})
CREATE (file)-[:CONTAINS]->(func)
CREATE (repo)-[:HAS_FILE]->(file)

// Query: Find all cache-related functions
MATCH (f:Function)
WHERE f.name CONTAINS 'cache' OR f.name CONTAINS 'Cache'
RETURN f.name, f.file, f.lines
```

**Query Examples**:
```cypher
// Find most imported packages
MATCH (f:File)-[:IMPORTS]->(p:Package)
RETURN p.name, count(*) as imports
ORDER BY imports DESC
LIMIT 20

// Find dependency chains
MATCH path = (start:File {path: 'cmd/buildkitd/main.go'})
            -[:IMPORTS*1..5]->(end:File)
RETURN path

// Find similar files by imports
MATCH (f1:File {path: 'cache/manager.go'})-[:IMPORTS]->(p:Package)<-[:IMPORTS]-(f2:File)
WHERE f1 <> f2
RETURN f2.path, count(p) as common_imports
ORDER BY common_imports DESC
```

**Pros**:
- Powerful graph queries
- Visualization tools
- Mature ecosystem
- Good performance

**Cons**:
- Resource-intensive
- Requires graph thinking
- Complex for simple use cases

---

#### SQLite with Graph Extensions (ALTERNATIVE)
**Purpose**: Lightweight graph storage
**Why**: Simple, embedded, zero-config
**Setup**:
```bash
pip install sqlite-utils
```

**Use Cases**:
- Small-scale relationships
- Embedded applications
- Quick prototyping
- Edge deployments

**Pros**:
- Zero configuration
- Embedded
- Simple SQL queries
- Low overhead

**Cons**:
- Limited graph capabilities
- No visualization
- Manual query construction

---

### 5. RAG (Retrieval-Augmented Generation) Frameworks

#### LlamaIndex (RECOMMENDED)
**Purpose**: Framework for building LLM applications over data
**Why**: Excellent for code understanding, context management
**Setup**:
```bash
pip install llama-index llama-index-embeddings-huggingface
```

**Use Cases**:
- AI agent code querying
- Context-aware code generation
- Documentation QA
- Pattern learning

**Implementation**:
```python
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, ServiceContext
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

# Load documents
documents = SimpleDirectoryReader(
    input_dir="~/dev/github/moby/buildkit",
    required_exts=[".go", ".md"],
    recursive=True
).load_data()

# Configure embeddings
embed_model = HuggingFaceEmbedding(
    model_name="microsoft/codebert-base"
)

# Build index
index = VectorStoreIndex.from_documents(
    documents,
    embed_model=embed_model
)

# Query interface
query_engine = index.as_query_engine()
response = query_engine.query(
    "How does BuildKit implement cache mount optimization?"
)
print(response)
```

**Advanced Features**:
```python
# Custom prompt for code understanding
from llama_index.core.prompts import PromptTemplate

code_qa_template = PromptTemplate(
    "Context: You are analyzing Docker/BuildKit code.\n"
    "Code Context:\n{context_str}\n\n"
    "Question: {query_str}\n\n"
    "Provide a detailed technical answer with code references and line numbers."
)

# Multi-index querying (across different repos)
from llama_index.core.query_engine import RouterQueryEngine
from llama_index.core.selectors import LLMSingleSelector

buildkit_engine = buildkit_index.as_query_engine()
buildx_engine = buildx_index.as_query_engine()
devcontainers_engine = devcontainers_index.as_query_engine()

router = RouterQueryEngine(
    selector=LLMSingleSelector.from_defaults(),
    query_engine_tools=[
        ("buildkit", "For BuildKit internals and cache optimization"),
        ("buildx", "For Buildx and Bake functionality"),
        ("devcontainers", "For DevContainer features and templates")
    ]
)
```

**Pros**:
- Built for LLM applications
- Excellent documentation
- Active community
- Code-aware

**Cons**:
- Requires LLM access
- Can be slow
- Resource-intensive

---

#### LangChain (ALTERNATIVE)
**Purpose**: General-purpose LLM application framework
**Why**: Mature, extensive integrations, large community
**Setup**:
```bash
pip install langchain langchain-community langchain-chroma
```

**Use Cases**:
- Multi-step reasoning
- Agent workflows
- Tool integration
- Complex pipelines

**Pros**:
- Mature framework
- Many integrations
- Large community
- Flexible

**Cons**:
- Complex API
- Frequent breaking changes
- Verbose code

---

## 🏗️ Complete System Architecture

### Recommended Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     AI Agent Interface                       │
│                    (Query & Learning)                        │
└─────────────────┬───────────────────────────┬───────────────┘
                  │                           │
                  ▼                           ▼
         ┌────────────────┐          ┌────────────────┐
         │  LlamaIndex    │          │   Direct       │
         │  Query Engine  │          │   Queries      │
         └────────┬───────┘          └────────┬───────┘
                  │                           │
    ┌─────────────┼───────────────┬───────────┼──────────────┐
    │             │               │           │              │
    ▼             ▼               ▼           ▼              ▼
┌────────┐  ┌──────────┐   ┌──────────┐ ┌──────────┐  ┌──────────┐
│ Chroma │  │Elastic-  │   │  Neo4j   │ │tree-     │  │  Raw     │
│Vector  │  │ search   │   │  Graph   │ │sitter    │  │  Files   │
│  DB    │  │Full-Text │   │   DB     │ │  AST     │  │          │
└────────┘  └──────────┘   └──────────┘ └──────────┘  └──────────┘
     │            │               │           │              │
     └────────────┴───────────────┴───────────┴──────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │  Docker Repos    │
                    │  (19 Repos)      │
                    └──────────────────┘
```

### Data Flow

1. **Ingestion Pipeline**:
   ```
   Code Files → tree-sitter (Parse) → Extract Metadata
             → Elasticsearch (Index Full-Text)
             → Chroma (Vector Embeddings)
             → Neo4j (Relationships)
   ```

2. **Query Pipeline**:
   ```
   User Query → LlamaIndex Router
             → Vector Search (Chroma)
             → Full-Text Search (Elasticsearch)
             → Graph Traversal (Neo4j)
             → Context Assembly
             → LLM Response
   ```

---

## 📝 Implementation Scripts

### Script 1: Index All Repositories

```python
#!/usr/bin/env python3
"""
index_repositories.py - Index Docker expertise repositories
"""
import os
from pathlib import Path
from tree_sitter import Language, Parser
import chromadb
from elasticsearch import Elasticsearch

BASE_DIR = Path("~/dev/github").expanduser()
REPOS = [
    "moby/buildkit",
    "docker/buildx",
    "docker/docs",
    # ... add all 19 repos
]

def main():
    # Initialize systems
    es = Elasticsearch(["http://localhost:9200"])
    chroma_client = chromadb.Client()

    for repo in REPOS:
        repo_path = BASE_DIR / repo
        print(f"Indexing {repo}...")

        # Parse files
        for file_path in repo_path.rglob("*"):
            if file_path.is_file():
                process_file(file_path, es, chroma_client)

def process_file(file_path, es, chroma):
    # Parse with tree-sitter
    # Extract metadata
    # Index in Elasticsearch
    # Store embeddings in Chroma
    pass

if __name__ == "__main__":
    main()
```

### Script 2: Build Knowledge Graph

```python
#!/usr/bin/env python3
"""
build_graph.py - Build code relationship graph
"""
from neo4j import GraphDatabase
from pathlib import Path
import tree_sitter

def build_graph(repo_path, neo4j_driver):
    with neo4j_driver.session() as session:
        # Parse files
        # Extract imports, functions, types
        # Create nodes and relationships
        session.run("""
            CREATE (repo:Repository {name: $name, path: $path})
        """, name=repo_path.name, path=str(repo_path))

        # Process each file
        for file_path in repo_path.rglob("*.go"):
            # Extract and create relationships
            pass

if __name__ == "__main__":
    # FIXED: Added authentication (was missing)
    driver = GraphDatabase.driver(
        "bolt://localhost:7687",
        auth=("neo4j", "dockerexpert")
    )
    build_graph(Path("~/dev/github/moby/buildkit"), driver)
```

---

## 🎯 Subdomain Expert Integration

### BuildKit Expert Agent
```python
class BuildKitExpert:
    def __init__(self, llama_index, chroma_db, neo4j):
        self.index = llama_index.buildkit_index
        self.vector_db = chroma_db.collections["buildkit"]
        self.graph = neo4j

    def query(self, question):
        # Vector search for semantic similarity
        relevant_code = self.vector_db.query(question, n_results=10)

        # Graph traversal for relationships
        related_modules = self.graph.find_related_modules(relevant_code)

        # RAG query with context
        response = self.index.query(
            question,
            context={"code": relevant_code, "modules": related_modules}
        )

        return response
```

### Bake/Buildx Expert Agent
```python
class BakeExpert:
    # Similar structure, specialized for Bake/Buildx domain
    pass
```

---

## 🚀 Quick Start Guide

### 1. Setup Infrastructure (30 minutes)

```bash
# Clone this setup script
cat > ~/dev/github/setup_tools.sh <<'EOF'
#!/bin/bash
set -e

# Start Elasticsearch
# FIXED: Added 4GB heap configuration for 500K+ LOC indexing (Critical #3B)
docker run -d --name elasticsearch \
  -p 9200:9200 -e "discovery.type=single-node" \
  -e "ES_JAVA_OPTS=-Xms4g -Xmx4g" \
  docker.elastic.co/elasticsearch/elasticsearch:8.11.0

# Start Neo4j
docker run -d --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/dockerexpert \
  # FIXED: Standardized authentication across all documentation
  neo4j:5.13-community

# Install Python dependencies
pip install chromadb llama-index tree-sitter \
  elasticsearch neo4j sentence-transformers

echo "Infrastructure ready!"
EOF

chmod +x ~/dev/github/setup_tools.sh
~/dev/github/setup_tools.sh
```

### 2. Index Repositories (2-4 hours)

```bash
# Run indexing script
python ~/dev/github/scripts/index_repositories.py

# Build knowledge graph
python ~/dev/github/scripts/build_graph.py

# Generate embeddings
python ~/dev/github/scripts/generate_embeddings.py
```

### 3. Query System

```python
from ai_docker_expert import DockerExpertSystem

# Initialize
expert = DockerExpertSystem()

# Query
response = expert.query(
    "How does BuildKit optimize cache mounts for Go modules?"
)

print(response.answer)
print(response.relevant_code)
print(response.references)
```

---

## 📊 Performance Expectations

### Indexing Performance
- **19 repositories**: ~2-4 hours initial indexing
- **Update time**: ~5-10 minutes for incremental updates
- **Storage**: ~5-10GB total (indexes + vectors + graph)

### Query Performance
- **Vector search**: <100ms
- **Full-text search**: <50ms
- **Graph traversal**: <200ms
- **RAG response**: 2-5 seconds (LLM-dependent)

---

## 🎯 Next Steps

1. **Setup Infrastructure**: Deploy Elasticsearch, Chroma, Neo4j
2. **Run Indexing**: Process all 19 repositories
3. **Build Graph**: Create code relationship graph
4. **Test Queries**: Validate search quality
5. **Implement Agents**: Create subdomain expert agents
6. **Iterate**: Refine based on query quality

---

**Related Documentation**:
- [SUBDOMAIN_ARCHITECTURE.md](./SUBDOMAIN_ARCHITECTURE.md) - Expert agent architecture
- [INDEX.md](./INDEX.md) - Repository overview
