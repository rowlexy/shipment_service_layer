# Shipment Service Layer

A Python-based logistics backend project that implements shipment lifecycle management, business rule validation, controlled cancellation, structured logging and automated testing.

## Business problem

Logistics systems need to manage shipments consistently across customers and operational teams. Invalid status transitions, duplicate shipment identifiers and unauthorized cancellations can compromise operational data integrity.

This project implements a service layer that centralizes these business rules independently of an API or database. It is a learning and portfolio project designed to evolve into a tested, integrated logistics backend.

## Current features

- Create shipments with validated data and unique shipment identifiers.
- Retrieve individual shipments or all shipments.
- Filter shipments by status or customer.
- Enforce permitted shipment status transitions.
- Restrict cancellation to internal users before loading begins.
- Preserve cancelled shipment records instead of physically deleting them.
- Raise domain-specific exceptions for rejected operations.
- Record operational events using centralized logging and rotating log files.
- Verify business behavior using automated pytest tests.

## Technology stack

| Technology | Purpose |
| --- | --- |
| Python | Business logic and object-oriented design |
| Pydantic | Shipment model and input validation |
| Python logging | Operational logging and diagnostics |
| pytest | Automated unit tests |
| pytest-cov | Statement coverage measurement |
| Python dictionary | Temporary in-memory storage |

## Project structure

```text
shipment_service_layer/
├── model.py           # Shipment data model and validation
├── service.py         # Business rules and in-memory storage
├── exceptions.py      # Domain-specific exceptions
├── logging_config.py  # Centralized logging configuration
├── main.py            # Manual demonstration and entry point
├── test_service.py    # Automated service tests
└── README.md          # Project documentation
```

## Architecture

```mermaid
flowchart TD
    A[Application entry point] --> B[ShipmentService]
    B --> C[Shipment model]
    B --> D[In-memory shipment dictionary]
    B --> E[Domain exceptions]
    B --> F[Logging]
    G[pytest test suite] --> B
```

The service currently owns both business logic and storage operations. A repository layer will separate these responsibilities in the next development phase.

## Shipment model

| Field | Type | Validation |
| --- | --- | --- |
| `load_id` | str | Exactly 6 characters; unique within storage |
| `customer_id` | str | Exactly 7 characters |
| `origin` | str | At least 2 characters |
| `destination` | str | At least 2 characters |
| `weight` | StrictInt | Greater than zero |
| `status` | str | Defaults to `Ordered`; creation requires `Ordered` |

Pydantic validates the data model. The service enforces business rules such as uniqueness, initial status and permitted transitions.

## Shipment lifecycle

```mermaid
flowchart LR
    O[Ordered] --> T[Tendered]
    T --> B[Booked]
    B --> L[Loading]
    L --> P[Picked Up]
    P --> U[Unloading]
    U --> D[Delivered]
    O --> C[Cancelled]
    T --> C
    B --> C
```

| Current status | Permitted next statuses |
| --- | --- |
| Ordered | Tendered, Cancelled |
| Tendered | Booked, Cancelled |
| Booked | Loading, Cancelled |
| Loading | Picked Up |
| Picked Up | Unloading |
| Unloading | Delivered |
| Delivered | None |
| Cancelled | None |

Cancellation must use the dedicated cancellation method and is permitted only for an internal user. Delivered and Cancelled are terminal statuses. Physical deletion is not supported under the project's business requirements.

## Service operations

| Method | Responsibility |
| --- | --- |
| `create_shipments(shipment)` | Validate initial status, reject duplicates and store shipment |
| `get_shipment(load_id)` | Retrieve a shipment by identifier |
| `update_shipment(load_id, new_status)` | Enforce permitted operational transitions; reject cancellation requests |
| `get_all_shipments()` | Return all stored shipments |
| `get_shipment_by_status(status)` | Return shipments matching a recognized status |
| `get_shipments_by_customer(customer)` | Return shipments matching a customer |
| `cancel_shipment(load_id, user)` | Enforce cancellation permission and lifecycle restrictions |

Collection retrieval returns an empty list when no records match.

## Exception handling

| Exception | Reason |
| --- | --- |
| `DuplicateShipmentError` | Shipment identifier already exists |
| `InvalidInitialStatusError` | New shipment does not have Ordered status |
| `ShipmentNotFoundError` | Requested shipment does not exist |
| `InvalidStatusError` | Unrecognized status in a validated operation |
| `InvalidStatusTransitionError` | Requested transition or cancellation is prohibited |
| `UnauthorizedCancellationError` | Unauthorized cancellation or cancellation through the general update method |

## Getting started

Use Python 3.13 (the learning environment used for this project) or a compatible Python version. Open a terminal in the project directory.

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it on macOS/Linux:

```bash
source venv/bin/activate
```

Or on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install pydantic pytest pytest-cov
```

Run the manual demonstration:

```bash
python main.py
```

## Usage example

```python
from model import Shipment
from service import ShipmentService

service = ShipmentService()
shipment = Shipment(
    load_id="SHP001",
    customer_id="CUST001",
    origin="Wroclaw",
    destination="Berlin",
    weight=1500,
)

service.create_shipments(shipment)
service.update_shipment("SHP001", "Tendered")
service.update_shipment("SHP001", "Booked")

result = service.get_shipment("SHP001")
print(result.status)  # Booked

service.cancel_shipment("SHP001", "internal")
print(service.get_shipment("SHP001").status)  # Cancelled
```

The example uses temporary in-memory data. Records do not persist after the process ends.

## Logging

Logging is configured centrally at the application entry point. The service uses a named module logger.

- DEBUG: operation initiation and retrieval details.
- INFO: successful creation, updates and cancellations.
- WARNING: rejected business operations.
- Rotating file handler: limits log growth (1 MiB per file, up to three backups in the current configuration).
- Console handler: displays INFO and higher severity messages.

## Automated testing

The test suite uses Arrange–Act–Assert, standard fixtures, fixture factories, parameterization and `pytest.raises()` to verify successful operations and rejected business actions.

Run all tests:

```bash
python -m pytest -v
```

Run a specific test:

```bash
python -m pytest test_service.py::test_complete_shipment_lifecycle -v
```

Show print output while testing:

```bash
python -m pytest -v -s
```

Generate the service coverage report:

```bash
python -m pytest --cov=service --cov-report=term-missing
```

### Latest confirmed coverage — December 12, 2026

```text
Name            Stmts   Miss  Cover   Missing
---------------------------------------------
repository.py      35      0   100%
service.py         76      0   100%
---------------------------------------------
TOTAL             111      0   100%

60 passed
```

The latest regression test execution confirmed that all 60 automated tests passed:

- 47 service-layer tests.
- 13 repository-layer tests.
- Zero test failures.
- 100% combined statement coverage across `service.py` and `repository.py`.

Service test scenarios include successful service operations, custom exceptions, valid and invalid status transitions, permitted and prohibited cancellations, cancellation bypass attempts, the complete shipment lifecycle, empty storage, unmatched filters and cancellation with inconsistent status data.

Repository test scenarios include shipment creation, duplicate rejection, retrieval, existence checks, filtering by status and customer, record updates, rejection of nonexistent record updates and defensive copying during addition, retrieval, bulk retrieval and updates.

The repository refactoring preserves the existing shipment business rules while separating business logic from data storage and retrieval.

Defensive copying prevents unintended modifications to stored shipment objects through references returned by public repository methods. Changes to stored records require explicit persistence through the repository.

Regression testing was performed using:

```bash
python -m pytest -v --cov=service --cov=repository --cov-report=term-missing
```

100% statement coverage applies to `service.py` and `repository.py`. It does not establish complete branch coverage, security, concurrency safety or absence of defects.

## Current limitations

- Storage remains temporary and process-local. Shipment records are lost when the application terminates.
- PostgreSQL integration, database transactions, schema management and persistent storage have not yet been implemented.
- Defensive copying protects stored shipment objects from unintended reference-based modifications through repository methods. However, the internal storage dictionary remains directly accessible.
- The repository is a data-access component and does not independently enforce shipment lifecycle or authorization rules. Business operations should be performed through the service layer.
- The internal-user role remains a simulated string argument rather than an authenticated identity or production authorization mechanism.
- Status validation is not fully centralized at model level. Inconsistent current statuses may require additional defensive handling in update operations.
- The service currently depends on a concrete repository implementation rather than a formal repository interface or protocol.
- No HTTP API, concurrency guarantees, production authentication or deployment infrastructure has been implemented yet.

## Development roadmap

- [x] Python OOP and Pydantic models
- [x] Shipment service and lifecycle rules
- [x] Custom exceptions
- [x] Centralized logging
- [x] Automated service testing and statement coverage
- [x] Repository layer and dependency injection
- [ ] Persistent relational database integration
- [ ] FastAPI endpoints and HTTP error mapping
- [ ] Authentication and role-based authorization
- [ ] Database and API integration tests

## Portfolio objective

Demonstrate the ability to translate logistics business requirements into maintainable Python software, enforce operational rules, handle failures, and verify behavior through automated tests. This project forms the foundation for future logistics systems integration and API development.
