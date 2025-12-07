# Multi-Stage Builds & Optimization Domain Expertise

## Overview

**Domain Focus**: Advanced Dockerfile patterns, image optimization, and build efficiency
**Primary Repositories**:
- `docker/docs` (4.4K stars, official documentation)
- `docker/awesome-compose` (42.8K stars, examples)
- `docker/cli` (5.6K stars, CLI implementation)
- `docker/compose` (36.6K stars, orchestration)

**Expertise Level**: Intermediate
**Key Technologies**: Dockerfile, BuildKit, Docker CLI, Compose

---

## 🎯 Core Competencies

### 1. Multi-Stage Build Mastery
- **Stage separation** (build vs runtime)
- **Dependency management** across stages
- **Artifact copying** between stages
- **Build arguments** and stage configuration
- **Selective stage execution**

### 2. Image Size Optimization
- **Base image selection** (Alpine, Distroless, Scratch)
- **Layer minimization** strategies
- **Dependency cleanup** patterns
- **Multi-architecture** considerations
- **Compression** and storage efficiency

### 3. Build Cache Optimization
- **Layer ordering** for optimal caching
- **Cache mount** usage patterns
- **BuildKit cache** strategies
- **.dockerignore** effectiveness
- **Dependency** caching techniques

### 4. Security Best Practices
- **Non-root users** in containers
- **Minimal attack surface** design
- **Secret management** in builds
- **Vulnerability scanning** integration
- **Image signing** and verification

### 5. Performance Patterns
- **Parallel stage execution**
- **Build argument** optimization
- **Network efficiency** for pulls
- **Filesystem optimization**
- **Runtime performance** tuning

---

## 📂 Repository Structure

### docker/docs
```
docker/docs/
├── content/
│   ├── build/
│   │   ├── building/              # Build guides
│   │   ├── cache/                 # Cache optimization
│   │   ├── multi-stage/           # Multi-stage patterns
│   │   └── dockerfile/            # Dockerfile reference
│   ├── develop/                   # Development best practices
│   └── security/                  # Security guidelines
└── data/                          # Structured documentation data
```

### docker/awesome-compose
```
docker/awesome-compose/
├── angular/                       # Frontend example
├── django/                        # Python web framework
├── react-java-mysql/             # Full-stack example
├── wordpress-mysql/              # CMS example
├── nginx-nodejs-redis/           # Multi-tier app
└── [80+ examples]/               # Real-world patterns
```

---

## 🔍 Key Files for AI Learning

### Documentation

**File**: `docker/docs/content/build/building/multi-stage.md`
- **Purpose**: Multi-stage build patterns and best practices
- **Lines**: ~500
- **Concepts**: Stage separation, artifact copying, optimization
- **Why Learn**: CRITICAL - Foundation for efficient builds

**File**: `docker/docs/content/build/building/best-practices.md`
- **Purpose**: Dockerfile best practices guide
- **Lines**: ~800
- **Concepts**: Layer optimization, caching, security
- **Why Learn**: Essential optimization patterns

**File**: `docker/docs/content/build/cache/optimize.md`
- **Purpose**: Cache optimization strategies
- **Lines**: ~600
- **Concepts**: Cache invalidation, mount types, external cache
- **Why Learn**: Master build performance

**File**: `docker/docs/content/security/for-developers/index.md`
- **Purpose**: Security best practices for container development
- **Lines**: ~400
- **Concepts**: User management, secrets, scanning
- **Why Learn**: Secure image development

### Examples

**Directory**: `docker/awesome-compose/nginx-nodejs-redis/`
- **Purpose**: Multi-tier application example
- **Files**: compose.yaml, Dockerfile, nginx.conf
- **Why Learn**: Real-world multi-service pattern

**Directory**: `docker/awesome-compose/react-java-mysql/`
- **Purpose**: Full-stack application with build optimization
- **Files**: Frontend + backend Dockerfiles
- **Why Learn**: Multi-stage builds for different tech stacks

---

## 📚 Essential Documentation

### Core Build Documentation

1. **`docker/docs/content/build/building/multi-stage.md`**
   - **CRITICAL**: Complete multi-stage build guide
   - Patterns for different use cases
   - **AI Learning Value**: Master foundation technique

2. **`docker/docs/content/build/building/best-practices.md`**
   - Comprehensive best practices
   - Optimization techniques
   - **AI Learning Value**: Production-ready patterns

3. **`docker/docs/content/build/cache/`**
   - Cache management and optimization
   - BuildKit cache features
   - **AI Learning Value**: Performance mastery

4. **`docker/docs/content/build/dockerfile/reference.md`**
   - Complete Dockerfile instruction reference
   - All directives explained
   - **AI Learning Value**: Complete syntax knowledge

### Security Documentation

1. **`docker/docs/content/security/for-developers/`**
   - Security best practices for developers
   - Common vulnerabilities and solutions
   - **AI Learning Value**: Secure image development

2. **`docker/docs/content/security/rootless.md`**
   - Rootless Docker patterns
   - Non-root user best practices
   - **AI Learning Value**: Security hardening

---

## 🧪 Code Patterns to Learn

### Pattern 1: Basic Multi-Stage Build
```dockerfile
# Build stage
FROM golang:1.21 AS builder
WORKDIR /app
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 GOOS=linux go build -o app

# Runtime stage
FROM alpine:3.18
RUN apk --no-cache add ca-certificates
WORKDIR /root/
COPY --from=builder /app/app .
USER nobody:nobody
CMD ["./app"]
```
**Learn From**: `docker/docs/content/build/building/multi-stage.md`
**Expertise Gained**: Foundation pattern

### Pattern 2: Advanced Multi-Stage with Cache Mounts
```dockerfile
# syntax=docker/dockerfile:1

FROM golang:1.21 AS deps
WORKDIR /app
RUN --mount=type=cache,target=/go/pkg/mod \
    --mount=type=bind,source=go.mod,target=go.mod \
    --mount=type=bind,source=go.sum,target=go.sum \
    go mod download

FROM golang:1.21 AS builder
WORKDIR /app
COPY --from=deps /go/pkg /go/pkg
COPY . .
RUN --mount=type=cache,target=/go/pkg/mod \
    --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 go build -o app

FROM gcr.io/distroless/static-debian12
COPY --from=builder /app/app /app
USER nonroot:nonroot
ENTRYPOINT ["/app"]
```
**Learn From**: `docker/docs/content/build/cache/` examples
**Expertise Gained**: Cache optimization mastery

### Pattern 3: Frontend Build Optimization
```dockerfile
FROM node:20-alpine AS deps
WORKDIR /app
COPY package*.json ./
RUN --mount=type=cache,target=/root/.npm \
    npm ci --only=production

FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN --mount=type=cache,target=/root/.npm \
    npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```
**Learn From**: `docker/awesome-compose/react*/`
**Expertise Gained**: Frontend optimization patterns

### Pattern 4: Parallel Stage Execution
```dockerfile
# Base dependencies stage
FROM python:3.11-slim AS base
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential && rm -rf /var/lib/apt/lists/*

# Python dependencies (can run in parallel with test stage)
FROM base AS python-deps
COPY requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /wheels -r requirements.txt

# Test stage (can run in parallel with python-deps)
FROM base AS test
COPY requirements-test.txt .
RUN pip install --no-cache-dir -r requirements-test.txt
COPY . .
RUN pytest

# Final runtime stage
FROM python:3.11-slim
COPY --from=python-deps /wheels /wheels
RUN pip install --no-cache-dir --no-index --find-links=/wheels /wheels/* \
    && rm -rf /wheels
COPY . .
USER nobody:nobody
CMD ["python", "app.py"]
```
**Learn From**: BuildKit parallel execution patterns
**Expertise Gained**: Parallel build optimization

---

## 🎓 Learning Roadmap

### Phase 1: Multi-Stage Fundamentals (Week 1)
- [ ] Understand build vs runtime separation
- [ ] Learn artifact copying between stages
- [ ] Master stage naming and targeting
- [ ] Practice with different tech stacks

**Deliverable**: Multi-stage Dockerfiles for 5 different languages

### Phase 2: Optimization Techniques (Week 2)
- [ ] Master layer ordering and caching
- [ ] Implement cache mounts effectively
- [ ] Minimize image sizes (<50MB for compiled languages)
- [ ] Use .dockerignore effectively

**Deliverable**: Optimized images with 80%+ size reduction

### Phase 3: Security Hardening (Week 3)
- [ ] Implement non-root users
- [ ] Use distroless/minimal base images
- [ ] Handle secrets securely
- [ ] Scan for vulnerabilities

**Deliverable**: Security-hardened images with zero critical vulnerabilities

### Phase 4: Advanced Patterns (Week 4)
- [ ] Parallel stage execution
- [ ] Build argument strategies
- [ ] Multi-architecture builds
- [ ] Custom base image creation

**Deliverable**: Production-grade multi-stage Dockerfiles

---

## 🔗 Integration Points

### With BuildKit
- **Connection**: Multi-stage builds leverage BuildKit features
- **Optimization**: Cache mounts, parallel execution
- **Learn**: Advanced BuildKit features in multi-stage context

### With Docker Compose
- **Connection**: Compose builds multi-stage images
- **Configuration**: Build arguments, target stages
- **Learn**: Orchestration with optimized images

### With CI/CD
- **Connection**: Multi-stage builds in pipelines
- **Strategy**: Cache persistence, build matrices
- **Learn**: Production CI/CD patterns

---

## 🛠️ Practical Exercises for AI Agents

### Exercise 1: Size Optimization Challenge
**Task**: Reduce image size from 1GB to <100MB
**Baseline**: Standard Python/Node/Java application
**Expected Output**: Optimized Dockerfile with size breakdown

### Exercise 2: Build Time Optimization
**Task**: Reduce build time by 70% using cache mounts
**Baseline**: 10-minute clean build
**Expected Output**: <3-minute cached builds

### Exercise 3: Security Hardening
**Task**: Convert root-based image to non-root distroless
**Requirements**: Zero critical vulnerabilities, functional application
**Expected Output**: Secure, minimal runtime image

### Exercise 4: Multi-Architecture Build
**Task**: Create multi-stage build for amd64, arm64, arm/v7
**Requirements**: Optimal builds per platform, shared cache
**Expected Output**: Multi-arch manifest with platform-specific optimizations

---

## 📊 Performance Metrics to Master

### Image Size Optimization
- **Baseline**: Track original image sizes
- **Target**:
  - Compiled languages (Go, Rust): <20MB
  - Scripting languages (Python, Node): <100MB
  - JVM languages (Java, Kotlin): <200MB
- **Metrics**: Layer sizes, compression ratio, storage efficiency

### Build Time Optimization
- **Baseline**: Measure clean and cached build times
- **Target**:
  - Clean builds: <10 minutes
  - Cached builds: <2 minutes
- **Metrics**: Stage execution time, cache hit rate, parallel efficiency

### Security Posture
- **Baseline**: Vulnerability scan results
- **Target**: Zero critical, <5 high-severity vulnerabilities
- **Metrics**: CVE count, severity distribution, fix availability

---

## 🚨 Common Pitfalls & Solutions

### Pitfall 1: Poor Layer Ordering
**Problem**: Frequent cache invalidation
**Solution**:
```dockerfile
# Bad: Changes invalidate dependency cache
COPY . .
RUN npm install

# Good: Dependencies cached separately
COPY package*.json ./
RUN npm install
COPY . .
```
**Learn From**: `docker/docs/content/build/cache/`

### Pitfall 2: Large Image Sizes
**Problem**: Multi-stage build still produces large images
**Solution**:
- Use minimal base images (Alpine, Distroless, Scratch)
- Clean up build artifacts
- Use multi-stage to separate build tools from runtime
**Learn From**: Size optimization examples

### Pitfall 3: Insecure Practices
**Problem**: Running as root, secrets in layers
**Solution**:
- Create non-root user
- Use --mount=type=secret
- Scan images regularly
**Learn From**: `docker/docs/content/security/`

### Pitfall 4: Inefficient Cache Usage
**Problem**: Not leveraging BuildKit cache features
**Solution**:
- Use cache mounts for package managers
- Implement bind mounts for unchanged files
- Configure external cache backends
**Learn From**: BuildKit cache documentation

---

## 🔬 Advanced Topics

### Custom Base Image Creation
- **Purpose**: Create optimized, organization-specific base images
- **Strategy**: Multi-stage builds with common dependencies
- **Use Cases**: Standardized toolchains, security baselines

### Build Matrix Optimization
- **Purpose**: Optimize builds across multiple variants
- **Approach**: Shared base stages, parallel execution
- **Use Cases**: Multi-version support, platform variants

### Dynamic Dockerfile Generation
- **Purpose**: Generate Dockerfiles programmatically
- **Tools**: Templates, scripts, build tools
- **Use Cases**: Complex configurations, automated optimization

---

## 📖 Recommended Reading Order

1. **Start**: `docker/docs/content/build/building/multi-stage.md` → Foundation
2. **Core**: `docker/docs/content/build/building/best-practices.md` → Best practices
3. **Optimization**: `docker/docs/content/build/cache/` → Cache mastery
4. **Security**: `docker/docs/content/security/` → Secure practices
5. **Examples**: `docker/awesome-compose/` → Real-world patterns
6. **Reference**: `docker/docs/content/build/dockerfile/reference.md` → Complete reference

---

## 🎯 Success Criteria for Domain Mastery

- [ ] Write optimized multi-stage Dockerfiles for any tech stack
- [ ] Achieve <100MB images for typical applications
- [ ] Reduce build times by 70%+ through caching
- [ ] Implement security best practices consistently
- [ ] Debug and optimize existing Dockerfiles
- [ ] Design multi-architecture build strategies
- [ ] Create reusable base images for organization
- [ ] Audit and improve image security posture

---

**Related Domains**:
- **Previous**: [DEVCONTAINERS_DOMAIN.md](./DEVCONTAINERS_DOMAIN.md) - DevContainers
- **Tooling**: [TOOLING_GUIDE.md](./TOOLING_GUIDE.md) - Indexing and parsing tools
