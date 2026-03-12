# eShop Developer Onboarding Guide

Welcome to the **eShop** reference application! This guide will help you get up to speed quickly.

---

## Table of Contents

1. [Business Purpose](#1-business-purpose)
2. [Main Features](#2-main-features)
3. [Architecture Overview](#3-architecture-overview)
4. [Key Technologies](#4-key-technologies)
5. [Repository Structure](#5-repository-structure)
6. [Important Entry Points](#6-important-entry-points)
7. [Key Architectural Patterns](#7-key-architectural-patterns)
8. [Getting Started Locally](#8-getting-started-locally)
9. [Testing](#9-testing)
10. [Key Files Reference](#10-key-files-reference)

---

## 1. Business Purpose

**eShop** is a production-quality reference implementation of a cloud-native .NET e-commerce platform. It showcases modern architecture patterns including microservices, Domain-Driven Design (DDD), CQRS, and event-driven communication — all orchestrated with **.NET Aspire**.

The application is a fully functional online store ("AdventureWorks") that covers:

- Browsing and purchasing products
- Shopping cart management
- Order processing and fulfillment
- Payment processing
- User authentication and identity management
- Webhook notifications for external system integrations

---

## 2. Main Features

### User-Facing
- **Product Catalog** — Browse, search, and filter products; AI-powered semantic search (via Azure OpenAI or Ollama, optional)
- **Shopping Basket** — Add/remove items; backed by Redis for fast persistence
- **Checkout & Orders** — Multi-step checkout, order creation and status tracking
- **Authentication** — OAuth2/OpenID Connect login via Duende IdentityServer
- **Payment Processing** — Integrated payment validation and confirmation

### Platform/Backend
- **Event Bus** — Async inter-service communication via RabbitMQ
- **Order Workflow** — Automated order and payment processing via background workers
- **Webhooks** — External system notifications with retry logic
- **Health Checks & Observability** — OpenTelemetry tracing, metrics, and structured logging across all services

---

## 3. Architecture Overview

eShop is a **microservices** application. Each service is independently deployable, owns its own database, and communicates with other services either synchronously (HTTP/gRPC) or asynchronously (RabbitMQ integration events).

```
┌─────────────────────────────────────────────────────────────┐
│              .NET Aspire Orchestrator (AppHost)              │
└─────────────────────────────────────────────────────────────┘
         │ manages lifecycle of all services & infrastructure
         ▼
┌─────────────┐   ┌───────────────────┐   ┌──────────┐
│  PostgreSQL  │   │     RabbitMQ      │   │  Redis   │
│ (4 databases)│   │   (event bus)     │   │(sessions)│
└─────────────┘   └───────────────────┘   └──────────┘

Frontend Applications:
  WebApp (Blazor)    ←→  Identity.API (OAuth2/OIDC)
  ClientApp (MAUI)   ←→  Mobile BFF (YARP proxy)
  HybridApp (MAUI+Blazor)

Backend Microservices:
  Catalog.API   — Product catalog & AI search
  Basket.API    — Shopping cart (gRPC + Redis)
  Ordering.API  — Order management (CQRS + DDD)
  Webhooks.API  — External notifications

Background Workers:
  OrderProcessor    — Processes order events
  PaymentProcessor  — Handles payment confirmation
```

### Communication Patterns

| Pattern | Used For |
|---------|----------|
| **HTTP/REST** | WebApp ↔ all backend APIs |
| **gRPC** | Basket.API (efficient binary protocol for cart ops) |
| **RabbitMQ Events** | Async cross-service workflows (order placed → clear basket → confirm payment) |
| **Outbox Pattern** | Guarantees transactional event publishing |

### Example: Order Flow

```
1. User submits order in WebApp
2. POST /api/ordering → Ordering.API
3. MediatR CreateOrderCommandHandler runs:
   - Creates Order aggregate (DDD)
   - Persists to PostgreSQL + Outbox
4. Outbox publishes OrderStartedIntegrationEvent → RabbitMQ
5. Handlers react:
   - Basket.API clears the cart
   - PaymentProcessor initiates payment
6. Payment confirmed → OrderStatusChangedToPaidIntegrationEvent
7. WebApp receives real-time status update
```

---

## 4. Key Technologies

| Category | Technology | Version |
|----------|-----------|---------|
| **Runtime** | .NET | 10.0 |
| **Orchestration** | .NET Aspire | 9.1 |
| **Web Frontend** | ASP.NET Core + Blazor (Interactive Server) | 10.0 |
| **Mobile** | .NET MAUI | 10.0 |
| **ORM** | Entity Framework Core | 10.0 |
| **Database** | PostgreSQL + pgvector extension | 16 |
| **Cache/Session** | Redis | latest |
| **Message Bus** | RabbitMQ | latest |
| **Identity** | Duende IdentityServer | 7.x |
| **Auth** | JWT Bearer / OAuth2 / OIDC | — |
| **CQRS** | MediatR | 13.0 |
| **Validation** | FluentValidation | 12.0 |
| **Observability** | OpenTelemetry | 1.14 |
| **AI (optional)** | Azure OpenAI / Ollama + pgvector | — |
| **E2E Testing** | Playwright (TypeScript) | — |
| **Unit Testing** | MSTest SDK + NSubstitute | 4.0.2 / 5.3 |

> **All NuGet package versions are centrally managed** in [`Directory.Packages.props`](./Directory.Packages.props).

---

## 5. Repository Structure

```
eShop/
├── src/
│   ├── eShop.AppHost/          # ★ Aspire host — the single entry point that wires everything together
│   ├── eShop.ServiceDefaults/  # Shared config: OpenTelemetry, health checks, resilience, auth defaults
│   │
│   ├── Identity.API/           # OAuth2/OIDC provider (Duende IdentityServer), user management
│   ├── Catalog.API/            # Product catalog REST API; AI-powered semantic search via pgvector
│   ├── Basket.API/             # Shopping cart via gRPC; Redis-backed persistence
│   ├── Ordering.API/           # Order management REST API; CQRS with MediatR
│   ├── Ordering.Domain/        # DDD domain model: Order aggregate, domain events, value objects
│   ├── Ordering.Infrastructure/# EF Core context, migrations, repositories, outbox
│   ├── OrderProcessor/         # Background worker: consumes order integration events
│   ├── PaymentProcessor/       # Background worker: processes payments via integration events
│   ├── Webhooks.API/           # Webhook subscription management and delivery
│   ├── WebhookClient/          # Sample webhook receiver (Razor Pages)
│   │
│   ├── WebApp/                 # ★ Primary web frontend (Blazor Server + Razor Components)
│   ├── WebAppComponents/       # Shared Razor component library (catalog search, item list)
│   ├── ClientApp/              # .NET MAUI mobile app (iOS, Android, Windows, macOS)
│   ├── HybridApp/              # Blazor Hybrid app (MAUI + Razor, shared web/native components)
│   │
│   ├── EventBus/               # Abstraction layer: IEventBus, IntegrationEvent base class
│   ├── EventBusRabbitMQ/       # RabbitMQ implementation of IEventBus
│   ├── IntegrationEventLogEF/  # Outbox pattern: transactional event log via EF Core
│   └── Shared/                 # Cross-cutting helpers: OpenTelemetry extensions, DB migration utilities
│
├── tests/
│   ├── Basket.UnitTests/           # Unit tests for Basket.API logic
│   ├── Catalog.FunctionalTests/    # Integration tests for Catalog.API endpoints
│   ├── Ordering.UnitTests/         # Unit tests for Order aggregate and domain logic
│   ├── Ordering.FunctionalTests/   # Integration tests for Ordering.API (CQRS handlers)
│   └── ClientApp.UnitTests/        # Unit tests for MAUI app viewmodels/services
│
├── e2e/                        # Playwright end-to-end tests (TypeScript): login, browse, cart flows
├── build/                      # Build scripts and CI helpers
│
├── eShop.slnx                  # Full solution (all ~21 projects)
├── eShop.Web.slnf              # Filtered solution for web-only development
├── Directory.Packages.props    # Central NuGet version management
├── Directory.Build.props       # Global MSBuild properties
├── global.json                 # .NET SDK version pin
└── playwright.config.ts        # E2E test configuration
```

---

## 6. Important Entry Points

### Starting the Application

The **single entry point** for local development is:

```bash
dotnet run --project src/eShop.AppHost/eShop.AppHost.csproj
```

This launches all services, databases (PostgreSQL, Redis, RabbitMQ) as Docker containers, and opens the **Aspire Dashboard** for monitoring.

### Service URLs (local)

| Service | URL | Purpose |
|---------|-----|---------|
| **WebApp** | http://localhost:5500 | Main e-commerce frontend |
| **Aspire Dashboard** | http://localhost:19888 | Monitoring, logs, traces |
| **Identity.API** | https://localhost:5501 | Auth/login |
| **Catalog.API** | https://localhost:7200 | Product catalog REST |
| **Basket.API** | https://localhost:7153 | Cart (gRPC) |
| **Ordering.API** | https://localhost:7243 | Orders REST |
| **Webhooks.API** | https://localhost:7269 | Webhook management |
| **RabbitMQ Dashboard** | http://localhost:15672 | guest/guest |

### Key Source Files

| File | Why It Matters |
|------|---------------|
| `src/eShop.AppHost/Program.cs` | **Start here** — defines the entire system topology |
| `src/eShop.ServiceDefaults/Extensions.cs` | Shared Aspire service configuration applied to every service |
| `src/WebApp/Program.cs` | Blazor web app startup |
| `src/Ordering.API/Program.cs` | CQRS + MediatR wiring for ordering |
| `src/Ordering.Domain/AggregatesModel/` | DDD Order aggregate (core business logic) |
| `src/EventBus/Events/IntegrationEvent.cs` | Base class for all async inter-service events |

---

## 7. Key Architectural Patterns

### Domain-Driven Design (DDD) — `src/Ordering.Domain`

The **Order** is the canonical DDD example in this codebase:

```
Order (AggregateRoot)
├── OrderItems   (Entity collection — can't be modified directly)
├── Buyer        (Entity reference)
├── Address      (Value Object — immutable, equality by value)
└── OrderStatus  (Enumeration)
```

Base classes live in `Ordering.Domain/SeedWork/`: `Entity`, `AggregateRoot`, `ValueObject`, `IRepository<T>`.

### CQRS with MediatR — `src/Ordering.API`

Commands (writes) and Queries (reads) are fully separated:

- `CreateOrderCommand` → `CreateOrderCommandHandler` (creates aggregate, saves, publishes event)
- `GetOrderByIdQuery` → `GetOrderByIdQueryHandler` (read-only projection)
- Cross-cutting behaviors: `LoggingBehavior`, `ValidatorBehavior` (registered as MediatR pipeline behaviors)

### Event-Driven Integration — `src/EventBus`, `src/EventBusRabbitMQ`

```
Domain Event (in-memory, inside aggregate)
    ↓  dispatched on SaveChanges
Integration Event (cross-service, via RabbitMQ)
    ↓  persisted in Outbox first (IntegrationEventLogEF)
    ↓  then published to RabbitMQ
Event Handler in receiving service reacts
```

All integration events inherit from `IntegrationEvent` (has `Id` and `CreationDate`). Subscribe by registering `IIntegrationEventHandler<TEvent>` in the service's `Program.cs`.

### Outbox Pattern — `src/IntegrationEventLogEF`

Ensures events are never lost even if the service crashes after writing to the DB but before publishing to RabbitMQ. Events are written to an `IntegrationEventLog` table in the same transaction as the business data, then a background process publishes them.

---

## 8. Getting Started Locally

### Prerequisites

- [.NET 10 SDK](https://dotnet.microsoft.com/download)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (for PostgreSQL, Redis, RabbitMQ containers)
- [Node.js](https://nodejs.org/) (for E2E tests only)

### Run the Application

```bash
# Clone the repo
git clone https://github.com/dotnet/eShop.git
cd eShop

# Start everything (Aspire will pull and run Docker containers automatically)
dotnet run --project src/eShop.AppHost/eShop.AppHost.csproj
```

The Aspire Dashboard link (with login token) will be printed to the terminal. The WebApp opens at http://localhost:5500.

### Azure Deployment

```bash
azd init    # Initialize Azure Developer CLI
azd up      # Deploy all services to Azure
```

### Optional: AI-Powered Search

In `src/eShop.AppHost/Program.cs`, set:

```csharp
bool useOpenAI = true;   // Use Azure OpenAI
// or
bool useOllama = true;   // Use local Ollama LLM
```

---

## 9. Testing

### Unit & Functional Tests

```bash
# All tests
dotnet test

# Specific project
dotnet test tests/Ordering.UnitTests/
dotnet test tests/Catalog.FunctionalTests/
```

| Project | Type | Tests |
|---------|------|-------|
| `Basket.UnitTests` | Unit | Basket logic, Redis repository |
| `Catalog.FunctionalTests` | Integration | Catalog API endpoints + DB |
| `Ordering.UnitTests` | Unit | Order aggregate, domain events, value objects |
| `Ordering.FunctionalTests` | Integration | Ordering API, CQRS handlers, transactions |
| `ClientApp.UnitTests` | Unit | MAUI viewmodels and services |

### End-to-End Tests (Playwright)

```bash
npm install
npx playwright test
```

Covers: login, catalog browsing, add-to-cart, remove-from-cart flows against a running instance.

---

## 10. Key Files Reference

| Path | Purpose |
|------|---------|
| `global.json` | .NET SDK version (10.0) + test runner config |
| `Directory.Packages.props` | Central NuGet package version management |
| `eShop.slnx` | Full solution with all 21 projects |
| `eShop.Web.slnf` | Filtered solution for web-focused development |
| `src/eShop.AppHost/Program.cs` | **System topology** — defines all services, DBs, and wiring |
| `src/eShop.ServiceDefaults/Extensions.cs` | Shared Aspire/service configuration |
| `src/Ordering.Domain/AggregatesModel/` | DDD aggregates (Order, Buyer) |
| `src/Ordering.Infrastructure/OrderingContext.cs` | EF Core DB context for orders |
| `src/Ordering.API/Extensions/` | MediatR CQRS setup |
| `src/EventBus/Events/IntegrationEvent.cs` | Base class for integration events |
| `src/EventBusRabbitMQ/RabbitMQEventBus.cs` | Concrete RabbitMQ event bus |
| `src/WebApp/Program.cs` | Blazor web app entry point |
| `playwright.config.ts` | E2E test configuration |

---

*This document was generated to help new developers ramp up quickly. For more detail, see the [official .NET eShop documentation](https://github.com/dotnet/eShop) and the inline code comments throughout the repository.*
