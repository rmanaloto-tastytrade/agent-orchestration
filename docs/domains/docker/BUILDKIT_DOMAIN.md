# BuildKit & Build Caching Domain Expertise

## Overview

**Domain Focus**: Modern Docker build engine, cache optimization, and build performance
**Primary Repository**: `moby/buildkit` (9.5K stars, ~150K LOC)
**Expertise Level**: Advanced
**Key Technologies**: Go, LLB (Low-Level Build), BuildKit API, containerd

---

## 🎯 Core Competencies

### 1. BuildKit Architecture Understanding
- **LLB (Low-Level Build)** format and execution
- **Frontend/Backend** separation architecture
- **Build session** management and lifecycle
- **Solver** algorithms for dependency resolution
- **Worker** types and execution environments

### 2. Cache Optimization Mastery
- **Cache mount** types (`--mount=type=cache`)
- **Bind mounts** and source contexts
- **Cache import/export** strategies
- **Inline cache** vs external cache backends
- **Cache key** computation and invalidation logic

### 3. Multi-Platform Builds
- **Cross-compilation** patterns
- **Platform-specific** stages
- **QEMU emulation** vs native builders
- **Build farm** coordination
- **Image manifest** generation

### 4. Security & Secrets
- **Build secrets** (`--mount=type=secret`)
- **SSH agent forwarding** for git operations
- **Secret management** best practices
- **Security sandboxing** and isolation
- **Provenance** and attestation generation

### 5. Performance Optimization
- **Parallel stage execution**
- **Build concurrency** tuning
- **Layer caching** strategies
- **Network optimization** for pulls/pushes
- **Garbage collection** and cleanup

---

## 📂 Repository Structure

```
moby/buildkit/
├── api/                          # BuildKit API definitions (protobuf)
├── cache/                        # Cache management and storage
├── client/                       # Client library for BuildKit API
├── cmd/
│   ├── buildctl/                # BuildKit CLI client
│   └── buildkitd/               # BuildKit daemon
├── frontend/
│   ├── dockerfile/              # Dockerfile frontend (primary)
│   └── gateway/                 # Frontend gateway interface
├── solver/                       # Dependency solver and execution
├── executor/                     # Build step execution
├── snapshot/                     # Filesystem snapshot management
├── worker/                       # Worker implementations (OCI, containerd)
├── util/                         # Utility packages
├── examples/                     # Example build configurations
└── docs/                         # Documentation
```

---

## 🔍 Key Files for AI Learning

### Architecture & Core Logic

**File**: `solver/llbsolver/solver.go`
- **Purpose**: Core solver implementation for LLB execution
- **Lines**: ~1,200
- **Concepts**: Dependency resolution, parallel execution, cache coordination
- **Why Learn**: Understanding how BuildKit schedules and executes build operations

**File**: `frontend/dockerfile/dockerfile2llb/convert.go`
- **Purpose**: Converts Dockerfile to LLB representation
- **Lines**: ~2,500
- **Concepts**: Dockerfile parsing, instruction conversion, optimization
- **Why Learn**: How Dockerfile syntax maps to executable build operations

**File**: `cache/manager.go`
- **Purpose**: Cache manager implementation
- **Lines**: ~800
- **Concepts**: Cache storage, retrieval, invalidation, GC
- **Why Learn**: Master cache optimization strategies

**File**: `executor/oci/executor.go`
- **Purpose**: OCI executor for running build steps
- **Lines**: ~600
- **Concepts**: Container execution, isolation, resource management
- **Why Learn**: How build steps actually execute

### Cache Optimization

**File**: `solver/llbsolver/mounts/mount.go`
- **Purpose**: Mount point handling for cache/bind/tmpfs
- **Lines**: ~400
- **Concepts**: Mount types, cache persistence, bind mount security
- **Why Learn**: Master `--mount` directive usage

**File**: `cache/remotecache/v1/chains.go`
- **Purpose**: Remote cache chain management
- **Lines**: ~350
- **Concepts**: Cache import/export, cache layers, cache keys
- **Why Learn**: Implement distributed cache strategies

### Security & Secrets

**File**: `session/secrets/secrets.go`
- **Purpose**: Secret management during builds
- **Lines**: ~200
- **Concepts**: Secret storage, access control, secure deletion
- **Why Learn**: Implement secure build workflows

**File**: `session/sshforward/sshforward.go`
- **Purpose**: SSH agent forwarding for git operations
- **Lines**: ~250
- **Concepts**: SSH socket forwarding, authentication delegation
- **Why Learn**: Enable secure git access in builds

---

## 📚 Essential Documentation

### Primary Documentation Files

1. **`docs/buildkitd.toml.md`**
   - BuildKit daemon configuration reference
   - Worker configuration, registry mirrors, cache backends
   - **AI Learning Value**: Configuration patterns for production deployments

2. **`docs/attestations/attestation-storage.md`**
   - Build attestation and provenance generation
   - SLSA compliance, supply chain security
   - **AI Learning Value**: Security best practices for builds

3. **`docs/build-repro.md`**
   - Reproducible build guidelines
   - Deterministic output strategies
   - **AI Learning Value**: Ensure consistent build results

4. **`docs/cache.md`**
   - Comprehensive cache documentation
   - Cache backends, optimization strategies
   - **AI Learning Value**: CRITICAL for cache optimization expertise

5. **`docs/multi-platform.md`**
   - Multi-platform build patterns
   - Cross-compilation strategies
   - **AI Learning Value**: Essential for modern Docker workflows

---

## 🧪 Code Patterns to Learn

### Pattern 1: Cache Mount Usage
```dockerfile
# Example from BuildKit tests
RUN --mount=type=cache,target=/var/cache/apt \
    --mount=type=cache,target=/var/lib/apt \
    apt-get update && apt-get install -y python3
```
**Learn From**: `frontend/dockerfile/dockerfile_test.go`
**Expertise Gained**: Optimal cache mount configuration

### Pattern 2: Multi-Stage with Cache Sharing
```dockerfile
FROM golang:1.21 AS builder
WORKDIR /app
RUN --mount=type=cache,target=/go/pkg/mod \
    --mount=type=bind,source=go.mod,target=go.mod \
    --mount=type=bind,source=go.sum,target=go.sum \
    go mod download
```
**Learn From**: `examples/buildkit*/Dockerfile`
**Expertise Gained**: Efficient dependency caching

### Pattern 3: Build Secrets
```dockerfile
RUN --mount=type=secret,id=github_token \
    git clone https://$(cat /run/secrets/github_token)@github.com/private/repo.git
```
**Learn From**: `frontend/dockerfile/docs/reference.md`
**Expertise Gained**: Secure credential handling

### Pattern 4: SSH Agent Forwarding
```dockerfile
RUN --mount=type=ssh \
    git clone git@github.com:private/repo.git
```
**Learn From**: `session/sshforward/sshforward_test.go`
**Expertise Gained**: Git authentication without credentials in image

---

## 🎓 Learning Roadmap

### Phase 1: Foundation (Week 1-2)
- [ ] Read `docs/` directory comprehensively
- [ ] Study `frontend/dockerfile/docs/reference.md` for Dockerfile syntax
- [ ] Understand LLB format from `docs/dev/llb.md`
- [ ] Trace simple build execution through code

**Deliverable**: Explain BuildKit architecture and LLB format

### Phase 2: Cache Mastery (Week 3-4)
- [ ] Deep dive into `cache/` directory
- [ ] Study cache mount implementations
- [ ] Analyze cache key computation logic
- [ ] Experiment with remote cache backends

**Deliverable**: Design optimal cache strategies for different scenarios

### Phase 3: Advanced Features (Week 5-6)
- [ ] Study multi-platform build coordination
- [ ] Master secret and SSH forwarding
- [ ] Learn build attestation generation
- [ ] Understand garbage collection

**Deliverable**: Implement advanced BuildKit features

### Phase 4: Performance Optimization (Week 7-8)
- [ ] Profile build performance
- [ ] Optimize concurrent execution
- [ ] Tune garbage collection
- [ ] Implement distributed builds

**Deliverable**: Optimize real-world build performance by 50%+

---

## 🔗 Integration Points

### With Docker Buildx
- **Connection**: Buildx uses BuildKit as backend
- **Key Files**: Buildx calls BuildKit gRPC API
- **Learn**: How high-level commands map to BuildKit operations

### With DevContainers
- **Connection**: DevContainers can use BuildKit features
- **Key Files**: DevContainer images benefit from cache mounts
- **Learn**: Apply BuildKit optimizations to dev environments

### With CI/CD (GitHub Actions)
- **Connection**: GitHub Actions use BuildKit via Buildx
- **Key Files**: `docker/build-push-action` implements BuildKit workflows
- **Learn**: Production CI/CD patterns with cache optimization

---

## 🛠️ Practical Exercises for AI Agents

### Exercise 1: Cache Analysis
**Task**: Analyze a Dockerfile and identify cache optimization opportunities
**Files**: Study `examples/` directory for patterns
**Expected Output**: Optimized Dockerfile with cache mounts

### Exercise 2: LLB Generation
**Task**: Convert Dockerfile to LLB and explain each operation
**Files**: Use `frontend/dockerfile/dockerfile2llb/`
**Expected Output**: LLB JSON representation with annotations

### Exercise 3: Multi-Platform Build
**Task**: Design build strategy for linux/amd64, linux/arm64, linux/arm/v7
**Files**: Study `docs/multi-platform.md` and `solver/scheduler/`
**Expected Output**: Optimal build plan with platform-specific optimizations

### Exercise 4: Cache Backend Implementation
**Task**: Design remote cache backend for team sharing
**Files**: Analyze `cache/remotecache/` implementations
**Expected Output**: Cache backend specification and design doc

---

## 📊 Performance Metrics to Master

### Build Time Optimization
- **Baseline**: Measure clean build time
- **Target**: Achieve >80% cache hit rate
- **Metrics**: Layer cache hits, mount cache hits, remote cache hits

### Cache Efficiency
- **Baseline**: Track cache storage usage
- **Target**: Minimize cache size while maximizing hit rate
- **Metrics**: Cache size, hit rate, eviction rate

### Parallel Execution
- **Baseline**: Single-threaded build time
- **Target**: Near-linear speedup with parallelization
- **Metrics**: Parallel stage count, critical path length

---

## 🚨 Common Pitfalls & Solutions

### Pitfall 1: Cache Invalidation Issues
**Problem**: Unexpected cache misses due to checksum changes
**Solution**: Use bind mounts for sources, cache mounts for dependencies
**Learn From**: `cache/contenthash/checksum.go`

### Pitfall 2: Poor Mount Performance
**Problem**: Slow builds due to improper mount configuration
**Solution**: Use appropriate mount types and sharing modes
**Learn From**: `executor/oci/mounts.go`

### Pitfall 3: Secret Leakage
**Problem**: Secrets accidentally committed to image layers
**Solution**: Always use `--mount=type=secret`, never ENV or COPY
**Learn From**: `session/secrets/` and security documentation

### Pitfall 4: Multi-Platform Complexity
**Problem**: Inefficient cross-platform builds
**Solution**: Use native builders per platform, avoid QEMU when possible
**Learn From**: `docs/multi-platform.md`

---

## 🔬 Advanced Topics

### Custom Frontend Development
- **Purpose**: Extend BuildKit with new build languages
- **Files**: `frontend/gateway/`, `frontend/dockerfile/`
- **Use Cases**: Custom DSLs, specialized build workflows

### BuildKit API Programming
- **Purpose**: Build custom tools using BuildKit
- **Files**: `client/`, `api/`
- **Use Cases**: Custom build orchestration, monitoring tools

### Cache Backend Development
- **Purpose**: Implement custom cache storage
- **Files**: `cache/remotecache/`
- **Use Cases**: Corporate cache infrastructure, specialized storage

---

## 📖 Recommended Reading Order

1. **Start**: `README.md` → Overview and quick start
2. **Core**: `docs/cache.md` → Cache fundamentals
3. **Deep**: `frontend/dockerfile/docs/reference.md` → Dockerfile features
4. **Advanced**: `docs/multi-platform.md` → Cross-platform builds
5. **Security**: `docs/attestations/` → Build attestations
6. **Reference**: `docs/buildkitd.toml.md` → Configuration reference

---

## 🎯 Success Criteria for Domain Mastery

- [ ] Explain BuildKit architecture without referencing documentation
- [ ] Design optimal cache strategies for any Dockerfile
- [ ] Debug build performance issues systematically
- [ ] Implement secure builds with secrets and SSH
- [ ] Coordinate multi-platform builds efficiently
- [ ] Optimize build times by 50%+ through caching
- [ ] Write custom BuildKit frontends
- [ ] Contribute meaningful improvements to BuildKit project

---

**Next Domain**: [BAKE_BUILDX_DOMAIN.md](./BAKE_BUILDX_DOMAIN.md) - Docker Bake & Buildx Expertise
