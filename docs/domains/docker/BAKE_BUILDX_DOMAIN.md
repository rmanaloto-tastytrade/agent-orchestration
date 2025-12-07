# Docker Bake & Buildx Domain Expertise

## Overview

**Domain Focus**: High-level build orchestration, builder management, and CI/CD integration
**Primary Repositories**:
- `docker/buildx` (4.2K stars, ~80K LOC)
- `docker/bake-action` (276 stars)
- `docker/build-push-action` (5.1K stars)

**Expertise Level**: Intermediate to Advanced
**Key Technologies**: Go, HCL (HashiCorp Configuration Language), GitHub Actions

---

## 🎯 Core Competencies

### 1. Buildx Architecture
- **Builder instances** and driver types (docker, docker-container, kubernetes, remote)
- **Build contexts** and multi-context builds
- **Output destinations** (image, registry, local, tar, oci-layout)
- **Metadata** extraction and attestation
- **Progress modes** and output formatting

### 2. Docker Bake Mastery
- **HCL syntax** for build definitions
- **Target groups** and dependencies
- **Variable interpolation** and matrix builds
- **Inheritance** and composition patterns
- **Dynamic configuration** generation

### 3. Builder Management
- **Driver selection** for different use cases
- **Builder instance** lifecycle management
- **Remote builder** coordination
- **Build caching** across builders
- **Multi-node** build farms

### 4. CI/CD Integration
- **GitHub Actions** workflow patterns
- **GitLab CI** integration
- **Jenkins** pipeline integration
- **Cache persistence** strategies
- **Registry authentication** handling

### 5. Advanced Build Patterns
- **Multi-platform** builds with Bake
- **Build matrices** for multiple variants
- **Conditional builds** based on context
- **Build provenance** and SBOM generation
- **Attestation** signing and verification

---

## 📂 Repository Structure

### docker/buildx
```
docker/buildx/
├── bake/                         # Bake command implementation
│   ├── hcl.go                   # HCL parsing and evaluation
│   ├── compose.go               # Compose file support
│   └── bake.go                  # Core bake logic
├── build/                        # Build command implementation
├── commands/                     # CLI command handlers
├── driver/                       # Builder driver implementations
│   ├── docker/                  # Docker driver
│   ├── docker-container/        # Container driver
│   ├── kubernetes/              # K8s driver
│   └── remote/                  # Remote driver
├── store/                        # Builder instance storage
├── util/                         # Utilities
└── docs/                         # Documentation
```

### docker/bake-action
```
docker/bake-action/
├── src/                          # TypeScript source
│   ├── main.ts                  # Action entry point
│   ├── context.ts               # GitHub context handling
│   └── buildx.ts                # Buildx integration
├── .github/workflows/            # CI workflows
└── dist/                         # Compiled JavaScript
```

### docker/build-push-action
```
docker/build-push-action/
├── src/
│   ├── main.ts                  # Build & push logic
│   ├── context.ts               # Input parsing
│   ├── buildx.ts                # Buildx API calls
│   └── docker.ts                # Docker operations
├── .github/workflows/            # Example workflows
└── docs/                         # Usage documentation
```

---

## 🔍 Key Files for AI Learning

### Buildx Core

**File**: `docker/buildx/bake/hcl.go`
- **Purpose**: HCL configuration parsing and evaluation
- **Lines**: ~600
- **Concepts**: HCL syntax, variable interpolation, target resolution
- **Why Learn**: Master Bake definition syntax

**File**: `docker/buildx/commands/bake.go`
- **Purpose**: Bake command implementation
- **Lines**: ~400
- **Concepts**: Target resolution, build orchestration, progress output
- **Why Learn**: Understand Bake workflow execution

**File**: `docker/buildx/driver/manager.go`
- **Purpose**: Builder driver management
- **Lines**: ~350
- **Concepts**: Driver selection, instance lifecycle, capability detection
- **Why Learn**: Master builder management strategies

**File**: `docker/buildx/build/build.go`
- **Purpose**: Build execution logic
- **Lines**: ~800
- **Concepts**: Build options, output handling, attestation
- **Why Learn**: Core build orchestration patterns

### GitHub Actions Integration

**File**: `docker/bake-action/src/main.ts`
- **Purpose**: GitHub Action entry point for Bake
- **Lines**: ~150
- **Concepts**: Action inputs, Buildx setup, Bake execution
- **Why Learn**: CI/CD integration patterns

**File**: `docker/build-push-action/src/main.ts`
- **Purpose**: Build and push action logic
- **Lines**: ~200
- **Concepts**: Build options, registry auth, cache configuration
- **Why Learn**: Production CI/CD workflows

**File**: `docker/metadata-action/src/main.ts`
- **Purpose**: Docker metadata extraction
- **Lines**: ~250
- **Concepts**: Tag generation, label extraction, OCI annotations
- **Why Learn**: Metadata management patterns

---

## 📚 Essential Documentation

### Buildx Documentation

1. **`docker/buildx/docs/reference/buildx_bake.md`**
   - Bake command reference
   - HCL syntax and options
   - **AI Learning Value**: Complete Bake functionality reference

2. **`docker/buildx/docs/guides/bake/introduction.md`**
   - Bake concepts and patterns
   - Use cases and examples
   - **AI Learning Value**: Practical Bake usage patterns

3. **`docker/buildx/docs/reference/buildx_build.md`**
   - Build command reference
   - All build options explained
   - **AI Learning Value**: Comprehensive build option reference

4. **`docker/buildx/docs/guides/drivers.md`**
   - Driver comparison and selection
   - Configuration patterns
   - **AI Learning Value**: Choose optimal driver for use case

### GitHub Actions Documentation

1. **`docker/bake-action/README.md`**
   - Action inputs and usage
   - Example workflows
   - **AI Learning Value**: CI/CD integration patterns

2. **`docker/build-push-action/docs/advanced/cache.md`**
   - Cache strategies for CI/CD
   - Cache backend configuration
   - **AI Learning Value**: CRITICAL for CI performance

3. **`docker/build-push-action/docs/advanced/attestations.md`**
   - Build attestation generation
   - Provenance and SBOM
   - **AI Learning Value**: Security and compliance

---

## 🧪 Code Patterns to Learn

### Pattern 1: Basic Bake Definition
```hcl
# docker-bake.hcl
variable "TAG" {
  default = "latest"
}

group "default" {
  targets = ["api", "web"]
}

target "api" {
  context = "./api"
  tags = ["myapp/api:${TAG}"]
  cache-from = ["type=registry,ref=myapp/api:cache"]
  cache-to = ["type=registry,ref=myapp/api:cache,mode=max"]
}

target "web" {
  context = "./web"
  tags = ["myapp/web:${TAG}"]
  platforms = ["linux/amd64", "linux/arm64"]
}
```
**Learn From**: `docker/buildx/bake/hclparser/` tests
**Expertise Gained**: Bake definition structure

### Pattern 2: Matrix Builds
```hcl
variable "VERSIONS" {
  default = ["3.9", "3.10", "3.11"]
}

target "python" {
  matrix = {
    version = VERSIONS
  }
  name = "python-${version}"
  tags = ["myapp:python-${version}"]
  args = {
    PYTHON_VERSION = version
  }
}
```
**Learn From**: `docker/buildx/docs/guides/bake/` examples
**Expertise Gained**: Dynamic build matrices

### Pattern 3: GitHub Actions Bake Workflow
```yaml
name: Docker Bake
on: push

jobs:
  bake:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          username: ${{ secrets.DOCKERHUB_USERNAME }}
          password: ${{ secrets.DOCKERHUB_TOKEN }}
      - uses: docker/bake-action@v4
        with:
          files: docker-bake.hcl
          targets: default
          push: true
```
**Learn From**: `docker/bake-action/.github/workflows/`
**Expertise Gained**: CI/CD integration

### Pattern 4: Multi-Context Builds
```hcl
target "app" {
  contexts = {
    base = "docker-image://alpine:3.18"
    src = "../src"
  }
  dockerfile = "./Dockerfile"
}
```
**Learn From**: `docker/buildx/bake/` tests
**Expertise Gained**: Complex build contexts

---

## 🎓 Learning Roadmap

### Phase 1: Buildx Fundamentals (Week 1)
- [ ] Install and configure Buildx
- [ ] Create and manage builder instances
- [ ] Understand driver types and selection
- [ ] Build multi-platform images

**Deliverable**: Multi-platform build from CLI

### Phase 2: Bake Mastery (Week 2)
- [ ] Write HCL bake definitions
- [ ] Implement target groups and inheritance
- [ ] Use variables and functions
- [ ] Create build matrices

**Deliverable**: Complex Bake file for multi-service app

### Phase 3: CI/CD Integration (Week 3)
- [ ] Setup GitHub Actions workflows
- [ ] Configure cache strategies
- [ ] Implement attestation generation
- [ ] Optimize build times

**Deliverable**: Production-ready CI/CD pipeline

### Phase 4: Advanced Patterns (Week 4)
- [ ] Remote builder coordination
- [ ] Dynamic configuration generation
- [ ] Advanced caching strategies
- [ ] Security and compliance

**Deliverable**: Enterprise-grade build system

---

## 🔗 Integration Points

### With BuildKit
- **Connection**: Buildx uses BuildKit as backend
- **Key Concept**: Buildx translates commands to BuildKit API calls
- **Learn**: How high-level Buildx commands map to BuildKit operations

### With Docker Compose
- **Connection**: Bake can read Compose files
- **Key Files**: `docker/buildx/bake/compose.go`
- **Learn**: Leverage existing Compose configurations for builds

### With GitHub Actions
- **Connection**: Actions provide declarative build workflows
- **Key Repos**: All `*-action` repositories
- **Learn**: Production CI/CD patterns and best practices

---

## 🛠️ Practical Exercises for AI Agents

### Exercise 1: Builder Management
**Task**: Create builders for different scenarios (local, CI, production)
**Commands**: `buildx create`, `buildx use`, `buildx inspect`
**Expected Output**: Optimal builder configuration guide

### Exercise 2: Bake Definition Design
**Task**: Design Bake file for microservices app with 5 services
**Requirements**: Matrix builds, shared base, multi-platform
**Expected Output**: Complete docker-bake.hcl with documentation

### Exercise 3: CI/CD Optimization
**Task**: Optimize GitHub Actions workflow for 10-minute build
**Baseline**: 30-minute clean build
**Expected Output**: <10-minute cached builds, <15-minute clean builds

### Exercise 4: Remote Builder Setup
**Task**: Configure remote Buildx builder on Kubernetes
**Requirements**: Multi-node, load balancing, cache sharing
**Expected Output**: Production-ready remote builder architecture

---

## 📊 Performance Metrics to Master

### Build Time Optimization
- **Baseline**: Measure CI build times
- **Target**: <5 minutes for cached builds, <15 minutes clean
- **Metrics**: Average build time, cache hit rate, P95/P99 latencies

### Cache Efficiency
- **Baseline**: Track cache storage and transfer costs
- **Target**: >80% cache hit rate, minimize storage costs
- **Metrics**: Cache size, hit rate, bandwidth usage

### Multi-Platform Performance
- **Baseline**: Single-platform build time
- **Target**: <2x overhead for multi-platform builds
- **Metrics**: Per-platform build time, parallel efficiency

---

## 🚨 Common Pitfalls & Solutions

### Pitfall 1: Driver Selection
**Problem**: Wrong driver type for use case
**Solution**:
- Local dev: `docker` driver (fast, limited features)
- CI/CD: `docker-container` driver (full features, cached)
- Production: `kubernetes` driver (scalable, distributed)
**Learn From**: `docker/buildx/docs/guides/drivers.md`

### Pitfall 2: Cache Configuration
**Problem**: Poor cache performance in CI
**Solution**: Use registry cache with `mode=max`, enable inline cache
**Learn From**: `docker/build-push-action/docs/advanced/cache.md`

### Pitfall 3: Bake Complexity
**Problem**: Overly complex Bake definitions
**Solution**: Use composition, inheritance, and variables effectively
**Learn From**: `docker/buildx/bake/hclparser/` examples

### Pitfall 4: Attestation Overhead
**Problem**: Slow builds due to attestation generation
**Solution**: Enable attestation only for release builds, optimize provenance
**Learn From**: `docker/build-push-action/docs/advanced/attestations.md`

---

## 🔬 Advanced Topics

### Custom Driver Development
- **Purpose**: Implement custom builder backend
- **Files**: `docker/buildx/driver/` interface
- **Use Cases**: Custom build infrastructure, specialized builders

### Bake File Generation
- **Purpose**: Dynamically generate Bake configurations
- **Approach**: Use templates, scripts, or code generation
- **Use Cases**: Large-scale builds, automated workflows

### Remote Builder Orchestration
- **Purpose**: Coordinate builds across multiple remote builders
- **Tools**: Kubernetes, cloud build services
- **Use Cases**: Enterprise build infrastructure, CI/CD at scale

---

## 📖 Recommended Reading Order

1. **Start**: `docker/buildx/README.md` → Quick start
2. **Core**: `docker/buildx/docs/guides/` → Comprehensive guides
3. **Bake**: `docker/buildx/docs/guides/bake/` → Bake mastery
4. **CI/CD**: `docker/bake-action/README.md` → GitHub integration
5. **Advanced**: `docker/build-push-action/docs/advanced/` → Pro techniques
6. **Reference**: `docker/buildx/docs/reference/` → Complete command reference

---

## 🎯 Success Criteria for Domain Mastery

- [ ] Create and manage Buildx builders confidently
- [ ] Write complex Bake definitions with inheritance and matrices
- [ ] Optimize CI/CD builds to <10 minutes with caching
- [ ] Implement multi-platform builds efficiently
- [ ] Generate and verify build attestations
- [ ] Design enterprise build infrastructure
- [ ] Troubleshoot Buildx/Bake issues systematically
- [ ] Contribute to Buildx/Bake projects

---

**Related Domains**:
- **Previous**: [BUILDKIT_DOMAIN.md](./BUILDKIT_DOMAIN.md) - BuildKit internals
- **Next**: [DEVCONTAINERS_DOMAIN.md](./DEVCONTAINERS_DOMAIN.md) - DevContainers development
