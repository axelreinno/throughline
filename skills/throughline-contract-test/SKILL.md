---
name: throughline-contract-test
description: Throughline extension (hook, after-verify, optional, APIs). Check the running API against its OpenAPI contract - every operation the feature touches is called with valid and invalid input, and status codes, headers and response bodies are validated against the schemas, including error responses - and fail on any drift between code and contract. Runs when registered under extensions in .throughline/config.yml, or when the user asks for "contract test", "OpenAPI validation", "schema check", "API sesuai kontrak", "uji kontrak", "cek respons API".
---

# Contract test

**Iron law: every operation the feature adds or changes is called against the running app in this session and each response is validated against the contract's schema; the contract wins over the code.**

## Interface

- Reads: the OpenAPI file (`extensions.api-contract.options.file`, else `openapi.*`/`swagger.*`), SPEC.md `## Ext: api-contract`, the branch diff, `commands.contract` if the project has one.
- Writes: `## Ext: contract-test` in PLAN.md; contract tests in the project's test suite when the project already validates schemas there.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-verify`; drift is fixed in the code through `throughline-implement`, or, when the contract was wrong, by a contract change the user approves (an ADR if the operation already shipped).
- Options: `serve` (command that starts the API), `base_url`, `auth` (how to get a test token; never a production credential).

No contract in the repo → record `skipped: no contract` and pass (register `throughline-api-contract` to have one).

## 1. Pick the operations

Operations whose handler or schema the diff touches, plus every operation with `x-throughline-ac` naming one of this feature's ACs.

## 2. Choose the runner

1. `commands.contract` set → run it.
2. The project already has a schema validator (ajv, openapi-response-validator, jsonschema, schemathesis, dredd) → write or extend tests in the project's suite that call each operation and validate the response.
3. Neither → a temporary run without adding dependencies: `npx --yes @stoplight/prism-cli proxy <file> <base_url> --errors` and send the requests through the proxy, or `uvx schemathesis run <file> --base-url <base_url>`. Adding a tool to the project is a dependency (ADR).

## 3. Exercise each operation

Start the API. For each operation: one valid request (expect the documented success code and schema), and one request per documented error (missing auth → 401, other tenant → 404/403, invalid body → 400/422). Also check undocumented responses: a status code or field the contract does not list is drift.

Stop every process you started.

## 4. Record and gate

```markdown
## Ext: contract-test (<date>)
Contract: docs/api/openapi.yaml · runner: prism proxy · app: npm start
| Operation | Request | Expected | Got | Result |
|-----------|---------|----------|-----|--------|
| createInvoice | valid body | 201 Invoice | 201, matches | ✅ |
| createInvoice | missing customer | 422 Error | 400, body {msg} | ❌ status and schema |
```

Pass when every row passes. Fail with each drift and which side should change; when the contract is the side that is wrong, ask the user before editing it.

## Red flags

Editing the contract to match the code without the user · testing only the happy path · validating only the status code · using a production token · a passing run against a mock instead of the app.
