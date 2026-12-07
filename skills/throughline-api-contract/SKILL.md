---
name: throughline-api-contract
description: Throughline extension (hook, after-spec, optional). Turn the HTTP endpoints in an approved SPEC.md into an OpenAPI 3.1 contract - paths, request and response schemas, error responses, auth - validated and approved before any code, so clients, mocks, docs and contract tests share one source. A change to an existing contract proposes a public-api ADR. Runs when registered under extensions in .throughline/config.yml, or when the user asks for "API contract", "OpenAPI", "swagger", "kontrak API", "spesifikasi endpoint".
---

# API contract

**Iron law: the contract is written and approved before the endpoint is coded, and an existing contract never changes without a public-api ADR.**

## Interface

- Reads: SPEC.md (ACs, endpoints, who may call them), the existing contract (`options.file`, or an `openapi.*`/`swagger.*` file in the repo), existing handlers for naming and error shape, ADRs.
- Writes: the OpenAPI file; `## Ext: api-contract` in SPEC.md; an ADR `Proposed` when an existing operation changes.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-write-spec`, which hands off to `throughline-write-plan`; tasks cite operation ids, and `throughline-contract-test` checks the built API against this file.
- Options (`extensions.api-contract.options`): `file` (default `docs/api/openapi.yaml`), `lint` (a command; default: none).

## 1. List the operations

For each AC that involves the API, name the operation: method, path, `operationId`, caller and auth, request body, success response, and every error the AC implies (400 validation, 401, 403/404 for resources the caller may not see, 409, 422, 429). Follow the repo's existing conventions (path style, error body, pagination); do not invent a second style.

Done when every API-facing AC maps to at least one operation and every operation maps to an AC.

## 2. Write or extend the contract

- No contract yet: create `file` as OpenAPI 3.1 with `info.version`, `servers`, `components.securitySchemes`, and only the operations in this feature plus the ones you can read from existing code that they depend on.
- Contract exists: add new operations. **Changing** an existing operation (removed or renamed field, new required input, changed status code or type) is a breaking change: write an ADR `Proposed` with `Trigger: public-api` and wait for the gate.
- Schemas in `components.schemas`, reused, with `required`, formats, limits (`maxLength`, `maximum`) and one `example` each. Error responses share one schema.
- Mark each operation with `x-throughline-ac: [AC-1]` so tests and reviews can trace it.

## 3. Validate

Run `options.lint` when set. Otherwise check that the file parses as YAML/JSON, that every `$ref` resolves, and that every operation has `operationId`, a success response and at least one error. Paste the command output; "looks valid" is not evidence.

Offer a mock only if the project already has a mock tool or the user asks; adding one is a dependency (ADR trigger).

## 4. Gate

Show the operations as a short table (method, path, auth, success, errors, AC) and any breaking change with its ADR. Ask for approval, then end your turn.

Approved → record, with the user's name only now:

```markdown
## Ext: api-contract (<date>)
File: docs/api/openapi.yaml · operations: createInvoice (AC-1), getInvoice (AC-2)
Breaking changes: none | ADR-000n
Validation: <command> → <result>
Approved: <user> in chat
```

## Red flags

Code before the contract · a second error format · an operation with no AC · "additive" changes that add a required field · editing an existing operation without an ADR · examples containing real personal data or secrets.
