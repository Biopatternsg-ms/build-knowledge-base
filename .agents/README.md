# Agent & Developer Engineering Guide

This directory contains the **architecture blueprint**, **engineering rules**, and **SpecKit skills** for developing and maintaining Python microservices.

These documents are intentionally **service-agnostic** so they can be shared consistently across microservices without coupling to any single domain or service implementation.

---

## 1. Documentation Index

| Document | Purpose |
|---|---|
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | Hexagonal / Clean Architecture & DDD blueprint, layer responsibilities, directory layout, and extension guides. |
| **[architecture_rules.md](architecture_rules.md)** | Mandatory architectural rules: dependency direction, Use Cases vs. Services, Ports & Adapters, DI container, testing pyramid, and Use Case checklist. |
| **[python_rules.md](python_rules.md)** | Mandatory Python language standards: typing, PEP 8, immutability, error handling, logging, resource management, security hygiene, and `pytest` conventions. |
| **[skills/](skills/)** | SpecKit workflow skills (`specify`, `clarify`, `plan`, `tasks`, `implement`, `analyze`, `checklist`, `constitution`, `converge`). |

---

## 2. Core Principles at a Glance

- **Inward Dependencies Only**: `Domain` has zero framework or I/O dependencies. `Infrastructure` depends on `Application` and `Domain` through abstract Ports.
- **Thin Use Cases, Rich Context Services**: Use cases (~50–100 LOC) orchestrate; bounded-context services under `src/application/services/<context>/` implement focused domain logic (SRP).
- **Clean Delivery & Adapters**: Controllers only handle DTO serialization and invoke use cases; adapters only handle I/O and protocol translation.
- **Single Composition Root**: All dependency wiring lives in `src/infrastructure/container.py`.
- **Strict Python Hygiene**: Full type annotations, structured models over raw dicts, explicit exception chaining, `logging` instead of `print()`, and deterministic `pytest` suites.

---

## 3. Standard Verification Commands

Run the test suite locally:
```bash
PYTHONPATH=. pytest tests/ -v
```

Run tests inside a Docker container (example):
```bash
docker build -t <service-name>:test .
docker run --rm -v "$PWD/tests:/app/tests:ro" --entrypoint pytest <service-name>:test tests/ -v -p no:cacheprovider
```
