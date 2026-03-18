# eShop Developer Onboarding Guide

> **Audience:** Mid-level engineer joining the team for the first time.  
> **Goal:** Get you from zero to making your first contribution as fast as possible.

---

## Table of Contents

1. [Business Purpose](#1-business-purpose)
2. [Main Features](#2-main-features)
3. [Architecture Overview](#3-architecture-overview)
4. [Key Technologies](#4-key-technologies)
5. [Repository Structure](#5-repository-structure)
6. [Getting Started](#6-getting-started)
7. [Key Architectural Patterns](#7-key-architectural-patterns)
8. [Testing Guide](#8-testing-guide)
9. [Key Files Reference](#9-key-files-reference)

---

## 1. Business Purpose

**eShop** is a production-quality reference implementation of a cloud-native .NET e-commerce platform, published by Microsoft as a learning resource. It demonstrates how to build real-world distributed systems using the modern .NET stack.

**Who uses it?**
- **Developers** learning microservices, DDD, CQRS, and .NET Aspire
- **Architects** evaluating patterns for cloud-native .NET applications
- **Teams** using it as a starting point for their own e-commerce platforms

The storefront is branded "AdventureWorks" and sells fictional products with AI-generated names and images.

---

## 2. Main Features

### User-Facing

| Feature | Description |
| ------- | ----------- |
| **Product Catalog** | Browse, search, and filter products by brand and type |
| **AI-powered search** | Semantic product search via Azure OpenAI or Ollama (optional) |
| **Shopping Basket** | Add/remove items; persisted in Redis across sessions |
| **Checkout & Orders** | Multi-step checkout, order creation and real-time status tracking |
| **Authentication** | OAuth2/OpenID Connect login (Duende IdentityServer) |
| **Multi-platform** | Full web app (Blazor) + native mobile app (.NET MAUI) + Hybrid app |

### Backend / Admin

| Feature | Description |
| ------- | ----------- |
| **Event Bus** | Async inter-service communication via RabbitMQ |
| **Order Workflow** | Automated order and payment processing via background workers |
| **Webhooks** | External system notifications with configurable retry logic |
| **Observability** | OpenTelemetry traces, metrics, and structured logs across all services |
| **Health Checks** | Liveness and readiness endpoints on every service |

---

## 3. Architecture Overview

eShop is a **microservices** application. Each service is independently deployable, owns its own database, and communicates with other services either synchronously (HTTP/gRPC) or asynchronously (RabbitMQ integration events). All services are orchestrated locally by **.NET Aspire**.

### Service Topology

```text
┌──────────────────────────────────────────────────────────┐
│              eShop.AppHost  (.NET Aspire)                 │
│   Orchestrates all services, databases, and containers    │
└──────────────────────────────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
  ┌──────────┐     ┌──────────────┐     ┌──────────┐
  │PostgreSQL│     │   RabbitMQ   │     │  Redis   │
  │(4 DBs)   │     │  (event bus) │     │ (basket/ │
  │+pgvector │     │              │     │ sessions)│
  └──────────┘     └──────────────┘     └──────────┘

  Frontend
  ├── WebApp          (Blazor Server — main storefront)
  ├── ClientApp       (.NET MAUI — iOS, Android, Windows, macOS)
  ├── HybridApp       (MAUI + Razor hybrid)
  └── WebhookClient   (sample webhook receiver)

  Backend APIs
  ├── Identity.API    (OAuth2/OIDC — Duende IdentityServer)
  ├── Catalog.API     (products, search, pgvector AI embeddings)
  ├── Basket.API      (cart — gRPC service, Redis backend)
  ├── Ordering.API    (orders — CQRS + DDD)
  └── Webhooks.API    (external webhook subscriptions)

  Background Workers
  ├── OrderProcessor  (consumes order integration events)
  └── PaymentProcessor(processes payment events)

  Reverse Proxy
  └── mobile-bff      (YARP — aggregates APIs for mobile clients)
```

### Communication Patterns

| Pattern | Where Used |
| ------- | ---------- |
| **HTTP/REST** | WebApp ↔ Catalog, Ordering, Webhooks APIs |
| **gRPC** | Basket.API (binary protocol for efficient cart ops) |
| **RabbitMQ** (async) | All cross-service integration events |
| **Outbox pattern** | Ordering.API — guarantees event delivery after DB commit |
| **Service Discovery** | Aspire resolves `https+http://catalog-api` style DNS names; no hardcoded URLs |

### End-to-End Flow: Placing an Order

```text
1. User clicks "Place Order" in WebApp
       │
       ▼
2. POST /api/v1/orders  →  Ordering.API
       │
       ▼
3. MediatR dispatches CreateOrderCommand
       │
       ▼
4. CreateOrderCommandHandler:
   a. Creates Order aggregate (DDD)
   b. Queues OrderStartedIntegrationEvent in Outbox
   c. Saves Order + Outbox entry to PostgreSQL (single transaction)
       │
       ▼
5. Outbox dispatcher publishes OrderStartedIntegrationEvent → RabbitMQ
       │
       ├──▶ Basket.API handler  →  clears the user's cart
       └──▶ PaymentProcessor   →  initiates payment
                │
                ▼
6. PaymentProcessor publishes OrderPaymentSucceededIntegrationEvent
       │
       ▼
7. Ordering.API handler sets order status → "Paid"
       │
       ▼
8. WebApp receives status update (polling / SignalR)
```

---

## 4. Key Technologies

| Category | Technology | Version |
| -------- | ---------- | ------- |
| **Runtime** | .NET SDK | 10.0.100 |
| **Orchestration** | .NET Aspire | 13.1.0 |
| **Web framework** | ASP.NET Core + Blazor (Interactive Server) | 10.0.x |
| **Mobile** | .NET MAUI | 10.0.x |
| **ORM** | Entity Framework Core | 10.0.x |
| **Database** | PostgreSQL (`ankane/pgvector` image) | 16 |
| **Cache / Session** | Redis (StackExchange.Redis) | latest |
| **Message bus** | RabbitMQ | latest |
| **Identity** | Duende IdentityServer | 7.3.1 |
| **Auth** | JWT Bearer / OAuth2 / OIDC | ASP.NET Core 10 |
| **RPC** | gRPC (Grpc.AspNetCore) | 2.71.0 |
| **CQRS mediator** | MediatR | 13.x |
| **Validation** | FluentValidation | 12.x |
| **Resilience** | Microsoft.Extensions.Http.Resilience (Polly) | 10.1.0 |
| **Reverse proxy** | YARP | Aspire-managed |
| **Observability** | OpenTelemetry (traces + metrics + logs) | 1.x |
| **AI (optional)** | Azure OpenAI / Ollama + pgvector | Aspire-managed |
| **Unit testing** | MSTest SDK + NSubstitute | 4.0.2 / 5.3.x |
| **E2E testing** | Playwright (TypeScript) | npm-managed |
| **API docs** | Microsoft.AspNetCore.OpenApi + Scalar UI | 10.0.x |

> All NuGet versions are pinned centrally in [`Directory.Packages.props`](./Directory.Packages.props).

---

## 5. Repository Structure

```text
eShop/
│
├── src/
│   ├── eShop.AppHost/           # ★ START HERE — Aspire host, wires all services together
│   ├── eShop.ServiceDefaults/   # Shared setup: OpenTelemetry, health checks, service discovery, resilience
│   │
│   │── Identity.API/            # OAuth2/OIDC provider (Duende IdentityServer + ASP.NET Identity)
│   ├── Catalog.API/             # Product catalog REST API; optional AI semantic search via pgvector
│   ├── Basket.API/              # Shopping cart gRPC service; Redis-backed persistence
│   ├── Ordering.API/            # Order management REST API; CQRS with MediatR
│   ├── Ordering.Domain/         # DDD domain model: Order aggregate, value objects, domain events
│   ├── Ordering.Infrastructure/ # EF Core context, migrations, repositories, Outbox implementation
│   ├── OrderProcessor/          # Background worker: reacts to order integration events
│   ├── PaymentProcessor/        # Background worker: handles payment integration events
│   ├── Webhooks.API/            # Webhook subscription REST API + RabbitMQ event handlers
│   ├── WebhookClient/           # Sample Razor Pages app that receives webhook callbacks
│   │
│   ├── WebApp/                  # ★ Main web storefront (Blazor Server + Razor Components)
│   ├── WebAppComponents/        # Shared Razor component library (catalog, search, item list)
│   ├── ClientApp/               # .NET MAUI native app (iOS, Android, Windows, macOS)
│   ├── HybridApp/               # Blazor Hybrid app (MAUI shell + Razor components)
│   │
│   ├── EventBus/                # Abstractions: IEventBus, IntegrationEvent base record
│   ├── EventBusRabbitMQ/        # Concrete RabbitMQ IEventBus implementation
│   ├── IntegrationEventLogEF/   # Outbox pattern: EF Core-backed integration event log
│   └── Shared/                  # Helpers: OpenTelemetry activity extensions, DB migration utils
│
├── tests/
│   ├── Basket.UnitTests/        # Unit tests for Basket.API (repositories, handlers)
│   ├── Catalog.FunctionalTests/ # Integration tests for Catalog.API endpoints + DB
│   ├── Ordering.UnitTests/      # Unit tests for Order aggregate, domain events, value objects
│   ├── Ordering.FunctionalTests/# Integration tests for Ordering.API (CQRS pipeline, transactions)
│   └── ClientApp.UnitTests/     # Unit tests for MAUI viewmodels and service layer
│
├── e2e/                         # Playwright E2E tests (TypeScript): login, browse, cart flows
├── build/                       # Build scripts and CI helpers
│
├── eShop.slnx                   # Full solution (~21 projects)
├── eShop.Web.slnf               # Filtered solution for web-only work
├── Directory.Packages.props     # Central NuGet version management (all versions here)
├── Directory.Build.props        # Global MSBuild properties
├── global.json                  # .NET SDK version pin (10.0.100)
└── playwright.config.ts         # Playwright E2E configuration
```

---

## 6. Getting Started

### Prerequisites

| Tool | Purpose | Install |
| ---- | ------- | ------- |
| .NET 10 SDK | Build and run all services | [dot.net/download](https://dot.net/download) |
| Docker Desktop | Runs PostgreSQL, Redis, RabbitMQ containers | [docker.com](https://docs.docker.com/engine/install/) |
| Node.js (optional) | E2E Playwright tests only | [nodejs.org](https://nodejs.org/) |
| Visual Studio 2022 17.10+ (optional) | IDE with Aspire support | Windows only |

> **Docker must be running before you start the app.**

### Run Locally

```bash
# 1. Clone
git clone https://github.com/dotnet/eShop.git
cd eShop

# 2. Start everything (Aspire pulls & starts all containers automatically)
dotnet run --project src/eShop.AppHost/eShop.AppHost.csproj
```

Watch the terminal for this line — it contains your one-time dashboard login token:

```text
Login to the dashboard at: http://localhost:19888/login?t=<your-token>
```

### Service URLs

| Service | URL | Notes |
| ------- | --- | ----- |
| **WebApp** (storefront) | http://localhost:5500 | Main UI — start here |
| **Aspire Dashboard** | http://localhost:19888 | Logs, traces, metrics, service health |
| **Identity.API** | https://localhost:5501 | OAuth2 login |
| **Catalog.API** | https://localhost:7200 | Product REST API |
| **Basket.API** | https://localhost:7153 | Cart gRPC service |
| **Ordering.API** | https://localhost:7243 | Orders REST API |
| **Webhooks.API** | https://localhost:7269 | Webhook management |
| **RabbitMQ UI** | http://localhost:15672 | `guest` / `guest` |

### Enable AI-Powered Search (Optional)

In `src/eShop.AppHost/Program.cs` near the bottom:

```csharp
// set to true if you want to use OpenAI
bool useOpenAI = false;
if (useOpenAI)
{
    builder.AddOpenAI(catalogApi, webApp, OpenAITarget.OpenAI);
}

bool useOllama = false;
if (useOllama)
{
    builder.AddOllama(catalogApi, webApp);
}
```

For Azure OpenAI, also add to `src/eShop.AppHost/appsettings.json`:

```json
"ConnectionStrings": {
  "OpenAi": "Endpoint=https://<your-endpoint>.openai.azure.com/;Key=<your-key>;"
}
```

### Deploy to Azure

```bash
azd auth login
azd init    # select "Use code in the current directory", confirm .NET Aspire
azd up      # provisions Azure resources and deploys all services
```

---

## 7. Key Architectural Patterns

### A. Domain-Driven Design (DDD) — `src/Ordering.Domain`

The `Order` aggregate is the canonical DDD example. Key building blocks:

**`Entity` base class** (`Ordering.Domain/SeedWork/Entity.cs`) — provides identity and a domain events collection:

```csharp
public abstract class Entity
{
    public virtual int Id { get; protected set; }

    private List<INotification> _domainEvents;
    public IReadOnlyCollection<INotification> DomainEvents => _domainEvents?.AsReadOnly();

    public void AddDomainEvent(INotification eventItem) { ... }
    public void ClearDomainEvents() { ... }
}
```

**`Address` Value Object** (`Ordering.Domain/AggregatesModel/OrderAggregate/Address.cs`) — immutable, equality by value:

```csharp
public class Address : ValueObject
{
    public string Street { get; private set; }
    public string City   { get; private set; }
    // ...

    protected override IEnumerable<object> GetEqualityComponents()
    {
        yield return Street;
        yield return City;
        yield return State;
        yield return Country;
        yield return ZipCode;
    }
}
```

**`Order` Aggregate Root** (`Ordering.Domain/AggregatesModel/OrderAggregate/Order.cs`) — enforces invariants, controls access to child entities:

```csharp
public class Order : Entity, IAggregateRoot
{
    // Private collection — outside code CANNOT add items directly
    private readonly List<OrderItem> _orderItems;
    public IReadOnlyCollection<OrderItem> OrderItems => _orderItems.AsReadOnly();

    public Address Address { get; private set; }         // Value Object
    public OrderStatus OrderStatus { get; private set; }

    public Order(string userId, string userName, Address address, ...)
    {
        OrderStatus = OrderStatus.Submitted;
        Address = address;
        // Domain event raised in the constructor
        AddOrderStartedDomainEvent(userId, userName, ...);
    }

    // The ONLY way to add items — enforces business rules
    public void AddOrderItem(int productId, string productName, decimal unitPrice, ...)
    {
        var existing = _orderItems.SingleOrDefault(o => o.ProductId == productId);
        if (existing != null)
            existing.SetNewDiscount(discount);
        else
            _orderItems.Add(new OrderItem(...));
    }
}
```

**Repository contract** (`Ordering.Domain/SeedWork/IRepository.cs`):

```csharp
public interface IRepository<T> where T : IAggregateRoot
{
    IUnitOfWork UnitOfWork { get; }
}
```

### B. CQRS with MediatR — `src/Ordering.API`

Commands (writes) and Queries (reads) are completely separated.

**Command handler** (`Ordering.API/Application/Commands/CreateOrderCommandHandler.cs`):

```csharp
public class CreateOrderCommandHandler : IRequestHandler<CreateOrderCommand, bool>
{
    public async Task<bool> Handle(CreateOrderCommand message, CancellationToken cancellationToken)
    {
        // Queue integration event in the Outbox (same DB transaction as the order)
        var orderStartedEvent = new OrderStartedIntegrationEvent(message.UserId);
        await _orderingIntegrationEventService.AddAndSaveEventAsync(orderStartedEvent);

        // Build the Order aggregate through its constructor (enforces invariants)
        var address = new Address(message.Street, message.City, message.State, message.Country, message.ZipCode);
        var order = new Order(message.UserId, message.UserName, address, message.CardTypeId, ...);

        foreach (var item in message.OrderItems)
            order.AddOrderItem(item.ProductId, item.ProductName, item.UnitPrice, item.Discount, ...);

        _orderRepository.Add(order);
        return await _orderRepository.UnitOfWork.SaveEntitiesAsync(cancellationToken);
    }
}
```

**Query handler** (`Ordering.API/Application/Queries/OrderQueries.cs`) — thin, direct EF Core read with no domain objects involved:

```csharp
public class OrderQueries(OrderingContext context) : IOrderQueries
{
    public async Task<Order> GetOrderAsync(int id)
    {
        var order = await context.Orders
            .Include(o => o.OrderItems)
            .FirstOrDefaultAsync(o => o.Id == id);

        return new Order                       // ← ViewModel, not the domain aggregate
        {
            OrderNumber = order.Id,
            Status      = order.OrderStatus.ToString(),
            Total       = order.GetTotal(),
            // ...
        };
    }
}
```

MediatR pipeline behaviors (cross-cutting concerns) are registered in `Ordering.API/Program.cs` and run automatically on every command/query: `LoggingBehavior`, `ValidatorBehavior` (FluentValidation), `TransactionBehavior`.

### C. Event-Driven Integration — `src/EventBus`, `src/EventBusRabbitMQ`

**`IntegrationEvent` base record** (`EventBus/Events/IntegrationEvent.cs`):

```csharp
public record IntegrationEvent
{
    public IntegrationEvent()
    {
        Id           = Guid.NewGuid();
        CreationDate = DateTime.UtcNow;
    }

    [JsonInclude] public Guid     Id           { get; set; }
    [JsonInclude] public DateTime CreationDate { get; set; }
}
```

All inter-service events inherit from this. Examples from `Ordering.API`:
`OrderStartedIntegrationEvent`, `OrderPaymentSucceededIntegrationEvent`, `OrderStatusChangedToPaidIntegrationEvent`, etc.

**Publishing flow:**

```text
1. Handler calls _orderingIntegrationEventService.AddAndSaveEventAsync(event)
        │
        ▼ (written to IntegrationEventLog table in the same DB transaction)
2. EF Core SaveChanges()  ← business data + event log committed atomically
        │
        ▼
3. Background dispatcher reads unpublished events from the log
        │
        ▼
4. RabbitMQEventBus.PublishAsync(event)  →  RabbitMQ exchange "eshop_event_bus"
        │
        ▼
5. Subscribing services receive the event and invoke their IIntegrationEventHandler<T>
```

### D. Outbox Pattern — `src/IntegrationEventLogEF`

Guarantees at-least-once delivery: events are stored in the same PostgreSQL transaction as business data, so a service crash between "save" and "publish" never silently drops an event.

### E. Shared Service Defaults — `src/eShop.ServiceDefaults`

Every service calls `builder.AddServiceDefaults()` in its `Program.cs`. This one call wires up:
- OpenTelemetry (traces + metrics + logs with OTLP export)
- Health check endpoints (`/health`, `/health/live`, `/health/ready`)
- HTTP client service discovery
- Standard resilience policies (retries, circuit breakers via Polly)

---

## 8. Testing Guide

### Unit Tests

Fast, no infrastructure needed. Use NSubstitute for mocks.

```bash
dotnet test tests/Ordering.UnitTests/
dotnet test tests/Basket.UnitTests/
dotnet test tests/ClientApp.UnitTests/
```

### Functional / Integration Tests

Spin up a real in-process server with `WebApplicationFactory`. Tests hit actual endpoints against a real (test) database.

```bash
dotnet test tests/Catalog.FunctionalTests/
dotnet test tests/Ordering.FunctionalTests/
```

### Run All Tests

```bash
dotnet test   # runs all test projects in the solution
```

### E2E Tests (Playwright)

Requires a running eShop instance (start it first with `dotnet run --project src/eShop.AppHost/...`).

```bash
npm install            # install Playwright and its browsers
npx playwright test    # run all specs
```

Specs are in `e2e/` and cover: login setup, catalog browsing, add-to-cart, remove-from-cart.

For CI, the env var `ESHOP_USE_HTTP_ENDPOINTS=1` forces HTTP mode to avoid certificate issues.

### Test Summary

| Project | Type | What It Covers |
| ------- | ---- | -------------- |
| `Ordering.UnitTests` | Unit | Order aggregate logic, domain events, value object equality |
| `Basket.UnitTests` | Unit | Basket handlers, Redis repository mock |
| `ClientApp.UnitTests` | Unit | MAUI viewmodels, service layer |
| `Catalog.FunctionalTests` | Integration | Catalog REST endpoints, EF Core queries |
| `Ordering.FunctionalTests` | Integration | CQRS command/query pipeline, DB transactions |
| `e2e/` | E2E (Playwright) | Full browser flows: login → browse → checkout |

---

## 9. Key Files Reference

| Path | Why It Matters |
| ---- | -------------- |
| `src/eShop.AppHost/Program.cs` | **Read this first.** Defines every service, database, and connection in the system |
| `src/eShop.ServiceDefaults/Extensions.cs` | One `AddServiceDefaults()` call configures OTel, health checks, and resilience for every service |
| `src/WebApp/Program.cs` | Blazor web app entry point; registers all HTTP clients and authentication |
| `src/Ordering.Domain/AggregatesModel/` | The DDD heart of the app — Order aggregate, Buyer, Address, OrderItem |
| `src/Ordering.Domain/SeedWork/` | Base classes: `Entity`, `IAggregateRoot`, `ValueObject`, `IRepository<T>` |
| `src/Ordering.Infrastructure/OrderingContext.cs` | EF Core DB context for orders; entity configurations and owned types |
| `src/Ordering.API/Application/Commands/` | CQRS command handlers (write side) |
| `src/Ordering.API/Application/Queries/` | CQRS query handlers (read side — thin EF projections) |
| `src/EventBus/Events/IntegrationEvent.cs` | Base record for all integration events |
| `src/EventBusRabbitMQ/RabbitMQEventBus.cs` | Concrete event bus: publishes/subscribes via RabbitMQ with OTel tracing and Polly retries |
| `src/IntegrationEventLogEF/` | Outbox pattern implementation |
| `Directory.Packages.props` | Single source of truth for all NuGet package versions |
| `global.json` | .NET SDK version pin (10.0.100) + MSTest runner config |
| `eShop.Web.slnf` | Filtered solution — open this for web-only work (faster load in IDEs) |
| `playwright.config.ts` | E2E test base URL and browser configuration |

---

*For more context, see [CONTRIBUTING.md](./CONTRIBUTING.md), [CODE-OF-CONDUCT.md](./CODE-OF-CONDUCT.md), and the [official eShop repo](https://github.com/dotnet/eShop).*
