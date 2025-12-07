# Docker Bake configuration for agent-orchestration
# Modern BuildKit-based multi-platform builds with Hadolint integration

# Variables
variable "REGISTRY" {
  default = "ghcr.io"
}

variable "IMAGE_NAME" {
  default = "rmanaloto-tastytrade/agent-orchestration"
}

variable "VERSION" {
  default = "0.1.0"
}

variable "PYTHON_VERSION" {
  default = "3.13"
}

# Default group - builds all targets
group "default" {
  targets = ["app"]
}

# Development group - includes dev tools
group "dev" {
  targets = ["app-dev"]
}

# Hadolint group - lints Dockerfiles
group "lint" {
  targets = ["hadolint"]
}

# Base target for common configuration
target "base" {
  dockerfile = "Dockerfile"
  platforms = ["linux/amd64", "linux/arm64"]
  labels = {
    "org.opencontainers.image.title"       = "Agent Orchestration"
    "org.opencontainers.image.description" = "Multi-domain AI agent orchestration with RAG capabilities"
    "org.opencontainers.image.version"     = "${VERSION}"
    "org.opencontainers.image.vendor"      = "TastyTrade"
    "org.opencontainers.image.authors"     = "Ray Manaloto <ray.manaloto@tastytrade.com>"
    "org.opencontainers.image.source"      = "https://github.com/rmanaloto-tastytrade/agent-orchestration"
  }
  args = {
    PYTHON_VERSION = "${PYTHON_VERSION}"
  }
}

# Production application image
target "app" {
  inherits = ["base"]
  target   = "app"
  tags = [
    "${REGISTRY}/${IMAGE_NAME}:${VERSION}",
    "${REGISTRY}/${IMAGE_NAME}:latest",
  ]
  cache-from = [
    "type=registry,ref=${REGISTRY}/${IMAGE_NAME}:buildcache"
  ]
  cache-to = [
    "type=registry,ref=${REGISTRY}/${IMAGE_NAME}:buildcache,mode=max"
  ]
  output = ["type=docker"]
}

# Development image with additional tools
target "app-dev" {
  inherits = ["base"]
  target   = "dev"
  tags = [
    "${REGISTRY}/${IMAGE_NAME}:${VERSION}-dev",
    "${REGISTRY}/${IMAGE_NAME}:dev",
  ]
  cache-from = [
    "type=registry,ref=${REGISTRY}/${IMAGE_NAME}:buildcache-dev"
  ]
  cache-to = [
    "type=registry,ref=${REGISTRY}/${IMAGE_NAME}:buildcache-dev,mode=max"
  ]
  output = ["type=docker"]
}

# Hadolint target for Dockerfile linting
target "hadolint" {
  dockerfile = "Dockerfile"
  target = "hadolint"
  output = ["type=cacheonly"]
  platforms = ["linux/amd64"]
}

# Testing target - runs tests in container
target "test" {
  inherits = ["base"]
  target = "test"
  output = ["type=cacheonly"]
}

# Multi-platform build for release
target "release" {
  inherits = ["app"]
  platforms = ["linux/amd64", "linux/arm64"]
  output = ["type=registry"]
  tags = [
    "${REGISTRY}/${IMAGE_NAME}:${VERSION}",
    "${REGISTRY}/${IMAGE_NAME}:latest",
  ]
}

# ARM64-specific build for Apple Silicon development
target "arm64-dev" {
  inherits = ["app-dev"]
  platforms = ["linux/arm64"]
  tags = [
    "${REGISTRY}/${IMAGE_NAME}:${VERSION}-dev-arm64",
  ]
}
