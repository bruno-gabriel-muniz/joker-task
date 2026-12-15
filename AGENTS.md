
# JokerTask — Agent Instructions

## Project Overview

JokerTask is a flexible task management API designed to remain
agnostic to specific productivity methodologies.

The project provides minimal organizational structures that
can be freely combined by users.

Prioritize simplicity, modularity, testability, architectural
consistency, and incremental development.

## Development Environment

- This project uses Poetry for dependency management and
  packaging.
- Install dependencies with `poetry install`.
- Install the Poe the Poet plugin with
  `poetry self add 'poethepoet[poetry_plugin]'`.
- Run the application with `poetry app`.
- Run tests with `poetry test`.
- Run previously failed tests with `poetry test-lf`.
- Format the code with `poetry format`.
- Run lint checks with `poetry lint`.
- Integration tests require Docker and use PostgreSQL 16
  through Testcontainers.

## Testing and Code Quality

- For new features, add unit and integration tests to maintain
  100% code coverage.
- For changes to existing features, update only the unit and
  integration tests needed to validate the changes and
  maintain coverage.
- Prioritize meaningful behavioral tests over tests written
  exclusively to increase coverage.
- Do not weaken existing tests or exclude code from coverage
  merely to achieve the coverage target.
- Follow the project's formatting style.
- Run `poetry format` before submitting a pull request.
- Note that `poetry test` also formats the code.
- Report any validation steps that could not be executed.

## Architectural Contracts

- Follow the provided interfaces. Do not change them without
  explicit permission.
- Treat interface signatures and docstrings as architectural
  and behavioral contracts.
- Do not modify or violate these contracts without explicit
  approval.
- If you identify a better implementation or an interface
  improvement, discuss it with the user first.
- Keep routers focused on HTTP handling and coordinating
  calls to the provided service interfaces.
- Keep business rules, date calculations, and data preparation
  in services.
- If the existing interfaces prevent this separation, explain
  the specific limitation and request approval before changing
  an interface or moving business logic into a router.
- Prefer existing components over new abstractions whenever
  their responsibilities are compatible.
- Avoid unrelated refactoring and unnecessary architectural
  complexity.

## Architecture Quick Reference

This section provides a concise map of the project's
architecture to help agents locate relevant components and
understand their responsibilities.

Use it as a navigation guide, not as a replacement for reading
the relevant interfaces, implementations, and tests.

### Application Layers

| Location | Responsibility |
| --- | --- |
| `joker_task/router/` | HTTP handling, service orchestration, transaction coordination, and response handling. |
| `joker_task/interfaces/` | Architectural and behavioral contracts for services, strategies, and mappers. |
| `joker_task/service/` | Business rules, domain operations, data preparation, and specialized calculations. |
| `joker_task/db/` | Database configuration, ORM models, relationships, and persistence constraints. |
| `joker_task/schemas.py` | Request validation and public API representations. |
| `joker_task/settings.py` | Application configuration and environment settings. |
| `joker_task/app.py` | Application initialization and router registration. |
| `migrations/` | Database schema evolution through Alembic. |
| `tests/` | Automated unit and integration tests. |

### General Request Flow

```text
HTTP Request
    |
    v
Router
    |
    v
Service interfaces
    |
    v
Service implementations
    |
    v
SQLAlchemy / Database
    |
    v
Service results
    |
    v
Router
    |
    v
Mapper
    |
    v
Public schema / HTTP Response
```

This flow represents the general architectural direction.
Individual endpoints may require fewer steps.

### Service Responsibilities

All service paths below are relative to `joker_task/service/`.

| Module | Responsibility |
| --- | --- |
| `dependencies.py` | Configure dependency injection and connect interfaces to implementations. |
| `security.py` | Authentication, token handling, password hashing, and security validation. |
| `task_service.py` | Create and update task attributes. |
| `task_collector.py` | Retrieve tasks and apply dynamic filters. |
| `make_filters.py` | Translate filtering rules into SQLAlchemy expressions through specialized strategies. |
| `tags_service.py` | Manage tags, naming conflicts, and task associations. |
| `workbench_service.py` | Manage workbenches, naming conflicts, and task associations. |
| `view_service.py` | Manage reusable views and their filtering configurations. |
| `occurrence_service.py` | Validate, create, retrieve, update, and remove task occurrences. |
| `recurrence_service.py` | Capture recurrence events, select strategies, calculate dates, and coordinate recurrence generation. |
| `mapper.py` | Convert ORM models and service results into public API schemas. |

### Interface Organization

All interface paths below are relative to
`joker_task/interfaces/`.

| Interface module | Implementation module |
| --- | --- |
| `task_service.py` | `service/task_service.py` |
| `task_collector.py` | `service/task_collector.py` |
| `make_filters.py` | `service/make_filters.py` |
| `tags_service.py` | `service/tags_service.py` |
| `workbench_service.py` | `service/workbench_service.py` |
| `view_service.py` | `service/view_service.py` |
| `occurrence_service.py` | `service/occurrence_service.py` |
| `recurrence.py` | `service/recurrence_service.py` |
| `mapper.py` | `service/mapper.py` |

Read the corresponding interface before implementing or
modifying a service.

### Task Occurrence and Recurrence Flow

```text
Task router
    |
    +--> OccurrenceService
    |       Validate occurrence changes
    |
    +--> recurrence_events
    |       Capture creation and completion events
    |
    +--> OccurrenceService
    |       Apply requested occurrence changes
    |
    +--> RecurrenceService
    |       |
    |       +--> RecurrenceMode
    |       |       Select reference dates
    |       |
    |       +--> Strategies Dictionary
    |       |       Select recurrence strategy
    |       |
    |       +--> Recurrence Strategy
    |       |       Calculate recurring dates
    |       |
    |       +--> OccurrenceService
    |               Persist missing occurrences
    |
    +--> Transaction commit
    |
    +--> Mapper
            Build public response
```

This is a conceptual flow. Creation and update endpoints may
perform validation and event capture in different orders.

### Recurrence Rules

- `scheduled`: calculate recurring dates from the scheduled
  occurrence date.
- `completion`: calculate recurring dates from the actual
  completion date when available.
- Both modes use the scheduled date when no completion date
  is available.
- Supported recurrence codes include `daily`, `weekly`,
  `biweekly`, and seven-character weekday masks.
- Weekday masks are ordered from Sunday to Saturday.
- Recurrence strategies perform date calculations without
  accessing or modifying the database.
- Batch calculations return sorted, unique dates.
- The `quantity` parameter specifies the number of dates
  calculated per reference date.
- The default quantity is one.
- The recurrence service delegates persistence to the
  occurrence service.
- Existing occurrences must preserve their completion state.
- Newly generated occurrences must be incomplete.
- Generated occurrences must not recursively trigger further
  recurrence generation.
- Recurrence generation must not independently commit the
  transaction.
- Recurrence generation is event-driven and does not require
  a background scheduler.

## Architecture Documentation Maintenance

- Keep the Architecture Quick Reference consistent with the
  actual project architecture.
- Whenever an authorized change modifies architectural
  responsibilities, interfaces, dependencies, module
  organization, or application flows, review and update the
  affected parts of the Architecture Quick Reference.
- Review the README whenever changes affect public behavior,
  supported features, database structure, architecture,
  installation instructions, or project organization.
- Update affected documentation as part of the same task
  that introduces the corresponding change.
- Do not document planned or hypothetical functionality as
  already implemented.
- Keep architectural summaries concise. Reference the
  relevant interfaces instead of duplicating their complete
  contracts.
- Verify documentation against the actual implementation
  and tests before completing the task.
- If the implementation conflicts with an architectural
  contract, report the inconsistency and request approval
  before changing the contract.
- Do not use documentation updates to silently authorize
  architectural changes.
- Do not modify unrelated agent instructions without
  explicit approval.
- Keep the README's "Novidades" section concise and focused
  on recent, relevant project changes.
- When introducing significant new features, update this
  section and integrate lasting information into the
  appropriate permanent documentation sections.
- Do not turn the README into a cumulative changelog.
  Use the Git commit history for detailed historical changes.
- Keep the current status, recent changes, architectural
  documentation, and usage instructions distinct.
- Avoid duplicating detailed explanations across sections.


## Git and Versioning

- Create commits only when the user explicitly requests them.
- Group related changes into focused commits, each with a
  single purpose.
- Leave unrelated changes out of commits.
- Follow Conventional Commits.
- Write commit messages in English, using lowercase and
  a scope in parentheses.
- Keep commit messages concise and omit trailing periods.

Example:

```text
feat(recurrence): generate task occurrences in batches
```

- Add version tags following Semantic Versioning only to
  commits that modify functionality or refactor the code
  itself.
- Push only when the user explicitly requests it.
- Use `git push --tags` unless the user specifies otherwise.
