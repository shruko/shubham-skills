---
name: laravel-development
description: Develop, test, and maintain Laravel PHP applications using the project's installed Laravel version and established conventions. Use only when working in a Laravel project.
---

# Laravel development

1. Inspect composer.json, installed framework version, project instructions, routes, modules and tests. Use the documentation for that version.
2. Trace the normal entry point and follow established application conventions for validation, authorization, data access and response shape.
3. Use framework features and existing project patterns for migrations, models, policies, queues and events. Avoid exposing sensitive fields or embedding secrets.
4. Preserve existing behavior, handle retries and data consistency, and use transactions where atomic writes matter. Review migrations for data-loss risk before execution.
5. Run focused existing tests, formatting and static analysis according to the repository's documented commands. Report commands and actual outcomes.

Never apply Laravel architecture or tooling to unrelated projects. Respect project-specific package requirements and deployment workflows.
