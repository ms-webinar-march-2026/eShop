# eShop — Developer Onboarding Guide

> **Target audience:** New developers joining the eShop project.
> **Purpose:** Provide a concise but complete ramp-up reference covering business context, architecture, technologies, and key entry points.

---

## 1. Business Purpose

eShop ("AdventureWorks") is a **reference .NET e-commerce application** built to demonstrate cloud-native microservices architecture best practices.

It simulates a real online store where customers can:

- Browse and search a product catalog
- Add items to a shopping basket
- Place and track orders
- Receive order status updates via webhooks

It is also used as a learning and demonstration platform for .NET Aspire, Domain-Driven Design (DDD), event-driven architecture, and AI-assisted features.

---

## 2. Main Features

| Feature | Description |
| --- | --- |
| **Product Catalog** | Browse, search, and filter products; AI-generated descriptions via OpenAI/Ollama |
| **Shopping Basket** | Add/remove items, persist basket per user via Redis (gRPC service) |
| **Order Management** | Create, cancel, ship orders through well-defined states |
| **Payment Processing** | Background payment validation with event-driven confirmation |
| **Stock Management** | Real-time inventory validation before order confirmation |
| **Authentication** | OAuth2/OpenID Connect via Duende IdentityServer |
| **Webhooks** | Push order status notifications to external subscribers |
| **Cross-Platform UI** | Blazor web app + .NET MAUI iOS/Android/macOS/Windows client |
| **AI Integration** | Optional Azure OpenAI or local Ollama for product intelligence |
| **Observability** | Full distributed tracing and metrics via OpenTelemetry |

---

## 3. Architecture Overview

eShop uses a **microservices architecture** orchestrated by **.NET Aspire**. Services communicate via REST, gRPC, and asynchronous events over RabbitMQ.

```
┌──────────────────────────────────────────────────────────────────┐
│                           CLIENTS                                │
│        WebApp (Blazor)          │  ClientApp / HybridApp (MAUI)  │
└────────────────────────────┬─────────────────────────────────────┘
                             │
              ┌──────────────▼──────────────┐
              │   YARP Reverse Proxy (BFF)  │
              │       mobile-bff            │
              └──────┬───────────┬──────────┘
                     │           │
     ┌───────────────▼───┐   ┌───▼───────────────────┐
     │    Catalog API    │   │      Ordering API      │
     │  (REST + pgvector)│   │   (REST + CQRS/MediatR)│
     └────────┬──────────┘   └──────────┬─────────────┘
              │                         │
     ┌────────▼──────────┐   ┌──────────▼────────────┐
     │    Basket API     │   │     Identity API       │
     │  (gRPC + Redis)   │   │  (Duende IdentityServer│
     └────────┬──────────┘   │   OAuth2/OIDC)         │
              │              └───────────────────────-─┘
              │
     ┌────────▼──────────────────────────────────────┐
     │              RabbitMQ Event Bus               │
     │   (async integration events between services) │
     └───┬──────────────┬──────────────┬─────────────┘
         │              │              │
┌────────▼──────┐ ┌─────▼────────┐ ┌──▼────────────────┐
│ OrderProcessor│ │PaymentProcess│ │   Webhooks API     │
│ (Background)  │ │or (Background│ │ (event subscribers)│
└───────────────┘ └──────────────┘ └────────────────────┘
```

**Key patterns:**

- **Saga / event choreography** — Order state machine driven by integration events
- **Outbox pattern** — `IntegrationEventLogEF` ensures at-least-once event delivery
- **CQRS** — Ordering API uses MediatR Commands/Queries/Handlers
- **Domain-Driven Design** — `Ordering.Domain` contains the `Order` aggregate root

---

## 4. Key Technologies & Frameworks

| Layer | Technology | Version |
| --- | --- | --- |
| Runtime | .NET SDK | 10.0.100 |
| Web Framework | ASP.NET Core (Minimal APIs) | 10.0.x |
| Orchestration | .NET Aspire | 13.1.0 |
| ORM | Entity Framework Core + Npgsql | 10.0.x |
| Database | PostgreSQL (with pgvector) | via Aspire |
| Cache | Redis | via Aspire |
| Message Bus | RabbitMQ | via Aspire |
| Service Communication | gRPC | 2.71.0 |
| Identity | Duende IdentityServer | 7.3.2 |
| Authentication | JWT Bearer / OpenID Connect | 10.0.x |
| Mediation / CQRS | MediatR | 13.0.0 |
| Validation | FluentValidation | 12.0.0 |
| UI (Web) | Blazor (ASP.NET Core) | 10.0.x |
| UI (Mobile/Desktop) | .NET MAUI | 9.0.x |
| AI (cloud) | Azure OpenAI | via Aspire |
| AI (local) | Ollama | via CommunityToolkit.Aspire |
| Observability | OpenTelemetry | 1.14.0 |
| API Versioning | Asp.Versioning | 8.1.0 |
| API Docs | Scalar UI + OpenAPI | 2.8.6 / 2.3.x |
| Testing | MSTest + xUnit v3 | 4.0.2 / 3.2.x |
| E2E Testing | Playwright | via npm |
| CI/CD | GitHub Actions | — |

---

## 5. Repository Structure

```
eShop/
├── src/
│   ├── eShop.AppHost/             # .NET Aspire host — orchestrates all services & containers
│   ├── eShop.ServiceDefaults/     # Shared telemetry, health checks, service discovery defaults
│   │
│   ├── Catalog.API/               # Product catalog (REST, EF Core, pgvector for AI search)
│   ├── Basket.API/                # Shopping basket (gRPC, Redis-backed)
│   ├── Ordering.API/              # Order management (REST, CQRS via MediatR, EF Core)
│   ├── Ordering.Domain/           # DDD aggregate root: Order, OrderItem, OrderStatus
│   ├── Ordering.Infrastructure/   # EF DbContext + repositories for Ordering
│   ├── Identity.API/              # OAuth2/OIDC server (Duende IdentityServer + ASP.NET Identity)
│   ├── Webhooks.API/              # Webhook subscription management and delivery
│   │
│   ├── OrderProcessor/            # Background worker: processes order state transitions
│   ├── PaymentProcessor/          # Background worker: simulates payment gateway
│   │
│   ├── WebApp/                    # Blazor Server web application (main UI)
│   ├── WebAppComponents/          # Shared Razor component library
│   ├── ClientApp/                 # .NET MAUI cross-platform client (iOS/Android/Win/Mac)
│   ├── HybridApp/                 # .NET MAUI Blazor Hybrid variant
│   ├── WebhookClient/             # Demo client for receiving webhook notifications
│   │
│   ├── EventBus/                  # IEventBus abstraction + event base types
│   ├── EventBusRabbitMQ/          # RabbitMQ implementation of IEventBus
│   ├── IntegrationEventLogEF/     # Outbox pattern: persists events before publishing
│   └── Shared/                    # Cross-cutting utilities (OpenTelemetry helpers, EF migrations)
│
├── tests/
│   ├── Basket.UnitTests/          # Unit tests for Basket API
│   ├── Catalog.FunctionalTests/   # Functional tests for Catalog API (uses WebApplicationFactory)
│   ├── Ordering.FunctionalTests/  # Functional tests for Ordering API
│   ├── Ordering.UnitTests/        # Unit tests for Ordering domain and command handlers
│   └── ClientApp.UnitTests/       # Unit tests for MAUI client app
│
├── e2e/                           # End-to-end Playwright tests
├── build/                         # Build scripts
├── docs/                          # Developer documentation (this file)
├── img/                           # Architecture and UI screenshots
│
├── eShop.slnx                     # Full solution (all projects)
├── eShop.Web.slnf                 # Web-only solution filter (no MAUI, faster to load)
├── global.json                    # .NET SDK version pin
├── Directory.Build.props          # Shared build properties
├── Directory.Packages.props       # Central NuGet package version management
└── ci.yml                         # GitHub Actions CI pipeline
```

---

## 6. Important Entry Points

### Starting the Application

```powershell
# Prerequisites: Docker Desktop must be running
dotnet run --project src/eShop.AppHost/eShop.AppHost.csproj
```

The Aspire Dashboard URL is printed to the console:

```
Login to the dashboard at: http://localhost:19888/login?t=<token>
```

### Key Source Files to Read First

| File | Why it matters |
| --- | --- |
| `src/eShop.AppHost/Program.cs` | Defines all services, containers, and their wiring — the "map" of the system |
| `src/Catalog.API/Apis/CatalogApi.cs` | Example Minimal API with versioning (v1/v2) |
| `src/Basket.API/Proto/basket.proto` | gRPC service contract for the basket |
| `src/Ordering.API/Application/Commands/` | CQRS command handlers using MediatR |
| `src/Ordering.Domain/AggregateRoot/Order.cs` | Core DDD aggregate — order state machine |
| `src/EventBus/IEventBus.cs` | Central event bus abstraction |
| `src/EventBusRabbitMQ/RabbitMQEventBus.cs` | RabbitMQ implementation of the event bus |
| `src/IntegrationEventLogEF/` | Outbox pattern implementation |
| `src/eShop.ServiceDefaults/Extensions.cs` | Applied to every service: telemetry, health checks, service discovery |
| `src/Identity.API/Config.cs` | OAuth2 scopes, clients, and resources |

### Service URLs (after `dotnet run`)

| Service | Default URL |
| --- | --- |
| Aspire Dashboard | `http://localhost:19888` |
| Web App | `https://localhost:5173` |
| Catalog API | auto-assigned by Aspire |
| Ordering API | auto-assigned by Aspire |
| Basket API | auto-assigned by Aspire |
| Identity API | auto-assigned by Aspire |

---

## 7. Integration Event Flow (Order Placement Example)

Understanding how a single action fans out across services helps grasp the event-driven design:

```
User clicks "Place Order" in WebApp
    │
    ▼
Ordering API ──── CreateOrderCommand (MediatR) ──── OrderStartedIntegrationEvent ──►  Basket API (clears basket)
    │                                                                               ──►  Catalog API (validates stock)
    │
    ▼ (stock confirmed)
OrderStockConfirmedIntegrationEvent ──► OrderProcessor ──── ConfirmOrderCommand
    │
    ▼ (payment)
OrderPaymentSucceededIntegrationEvent ──► Catalog API (deduct stock) + Webhooks API (notify subscribers)
```

---

## 8. Running Tests

```powershell
# All tests
dotnet test

# Specific project
dotnet test tests/Ordering.UnitTests/

# E2E (Playwright, requires running app)
npm ci
npx playwright test
```

---

## 9. Optional AI Features

| Feature | Configuration |
| --- | --- |
| **Azure OpenAI** | Set `useOpenAI = true` in `AppHost/Program.cs`; add connection string to `appsettings.json` |
| **Ollama (local LLM)** | Set `useOllama = true` in `AppHost/Program.cs`; Docker pulls the model automatically |

---

## 10. Cloud Deployment (Azure)

```sh
azd auth login
azd init      # Select "Use code in the current directory" → confirm .NET Aspire
azd up        # Provisions Azure resources and deploys all services
```

See [eShop on Azure](https://github.com/Azure-Samples/eShopOnAzure) for an Azure-optimised variant.
