# RDS Supabase Data MCP Server

> **Language:** English | [中文](./README.md)

## Version

Current version: 0.1.0; Python 3.10+; MCP Python SDK 2.x; transports: stdio and
Streamable HTTP; license: MIT (see repository NOTICE for the upstream
derivation chain of the upstream TypeScript project).

## Overview

This server runs on the shared
`huaweicloud_mcp_core` runtime: three-layer architecture (tools → service →
client), three-tier risk guardrails (READ / WRITE / DANGEROUS lanes, read-only
mode, protection lists, structured audit), and a hardened in-database
`execute_sql` RPC function. All tool names, parameters, defaults, return
shapes and error messages are kept identical to the upstream TypeScript
server; the adaptation adds the platform guardrail layer on top.


## Category

Database / self-hosted Supabase on managed PostgreSQL / operations automation.

## Features

- 38 tools across six families — database, project, auth users, storage,
  platform and inspection — with stable names, parameters, defaults, return
  shapes and error messages.
- SQL execution over the Kong gateway via the hardened `execute_sql` RPC
  (service-role key) with an in-database `read_only` statement whitelist;
  direct database connections are not supported.
- Shared-core guardrails: risk lanes per tool, read-only mode, guardrail rules
  (block / confirm / warn), protected lists, JSONL audit, output masking.
- Tools-config whitelist (`{"enabledTools": [...]}`) with upstream fallback
  semantics.
- Startup probe of the `execute_sql` function (deploy `sql/mcp-execute-sql.sql`
  once via the management console).
- Dual transport (stdio and Streamable HTTP) with the standard runner.


## Available Tools

| Tool | Scenario | Risk | API docs |
|---|---|---|---|
| `list_tables` | List accessible tables grouped by schema | READ | [Supabase REST API](https://supabase.com/docs/reference/api/introduction) |
| `list_extensions` | List installed PostgreSQL extensions | READ | [PostgreSQL catalogs](https://www.postgresql.org/docs/current/catalogs.html) |
| `execute_sql` | Run arbitrary SQL via the hardened RPC (service-role key); deploys init.sql migration batches and their companion cleanup scripts (deletion scenarios, on user request) | WRITE | [Supabase RPC channel](https://supabase.com/docs/reference/api/introduction) |
| `get_database_connections` | Active client backends from pg_stat_activity | READ | [pg_stat_activity](https://www.postgresql.org/docs/current/monitoring-stats.html) |
| `get_database_stats` | pg_stat_database + pg_stat_bgwriter snapshot | READ | [pg_stat_database](https://www.postgresql.org/docs/current/monitoring-stats.html) |
| `get_project_url` | Return the configured Supabase project URL | READ | [Supabase API](https://supabase.com/docs/reference/api/introduction) |
| `generate_typescript_types` | Generate TS types via the Supabase CLI | WRITE | [Supabase CLI](https://supabase.com/docs/reference/cli/introduction) |
| `rebuild_hooks` | Restart the pg_net worker | WRITE | [Supabase API](https://supabase.com/docs/reference/api/introduction) |
| `verify_jwt_secret` | Check whether the JWT secret is configured | READ | [GoTrue / JWT](https://supabase.com/docs/reference/api/introduction) |
| `list_auth_users` | List auth users via the auth admin API | READ | [GoTrue Admin API](https://supabase.com/docs/reference/api/introduction) |
| `get_auth_user` | Fetch one auth user by ID (auth admin API) | READ | [GoTrue Admin API](https://supabase.com/docs/reference/api/introduction) |
| `delete_auth_user` | Delete an auth user by ID (auth admin API) | WRITE | [GoTrue Admin API](https://supabase.com/docs/reference/api/introduction) |
| `create_auth_user` | Create an auth user (auth admin API, hashing by GoTrue) | WRITE | [GoTrue Admin API](https://supabase.com/docs/reference/api/introduction) |
| `update_auth_user` | Update auth user fields (auth admin API) | WRITE | [GoTrue Admin API](https://supabase.com/docs/reference/api/introduction) |
| `list_storage_buckets` | List storage buckets (direct-connection channel, unavailable in this deployment) | READ | [Storage API](https://supabase.com/docs/reference/api/introduction) |
| `list_storage_objects` | List objects in a bucket with prefix filter | READ | [Storage API](https://supabase.com/docs/reference/api/introduction) |
| `list_realtime_publications` | List publications (direct-connection channel, unavailable in this deployment) | READ | [Realtime](https://supabase.com/docs/reference/api/introduction) |
| `list_cron_jobs` | List pg_cron jobs (empty when not installed) | READ | [pg_cron](https://github.com/citusdata/pg_cron) |
| `list_vector_indexes` | List ivfflat / hnsw indexes | READ | [pgvector](https://github.com/pgvector/pgvector) |
| `get_logs` | Service logs (analytics → CSV → none cascade) | READ | [Supabase API](https://supabase.com/docs/reference/api/introduction) |
| `get_advisors` | Security / performance advisory checks | READ | [Supabase advisors](https://supabase.com/docs/reference/api/introduction) |
| `get_storage_config` | Storage bucket configuration | READ | [Storage API](https://supabase.com/docs/reference/api/introduction) |
| `update_storage_config` | Update bucket limits / MIME types / visibility | WRITE | [Storage API](https://supabase.com/docs/reference/api/introduction) |
| `list_table_columns` | Column metadata for a table | READ | [PostgreSQL catalogs](https://www.postgresql.org/docs/current/catalogs.html) |
| `list_indexes` | Indexes with definitions and sizes | READ | [PostgreSQL catalogs](https://www.postgresql.org/docs/current/catalogs.html) |
| `list_constraints` | PK / FK / UNIQUE / CHECK / EXCLUDE constraints | READ | [PostgreSQL catalogs](https://www.postgresql.org/docs/current/catalogs.html) |
| `list_foreign_keys` | Foreign-key relationships | READ | [PostgreSQL catalogs](https://www.postgresql.org/docs/current/catalogs.html) |
| `list_rls_policies` | Row Level Security policies | READ | [PostgreSQL RLS](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) |
| `list_triggers` | Table triggers | READ | [PostgreSQL catalogs](https://www.postgresql.org/docs/current/catalogs.html) |
| `list_database_functions` | User-defined functions | READ | [PostgreSQL catalogs](https://www.postgresql.org/docs/current/catalogs.html) |
| `get_function_definition` | Full source of a database function | READ | [PostgreSQL catalogs](https://www.postgresql.org/docs/current/catalogs.html) |
| `get_trigger_definition` | Full definition of a trigger | READ | [PostgreSQL catalogs](https://www.postgresql.org/docs/current/catalogs.html) |
| `get_rls_status` | RLS enablement status per table | READ | [PostgreSQL RLS](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) |
| `list_available_extensions` | Extensions available for installation | READ | [PostgreSQL catalogs](https://www.postgresql.org/docs/current/catalogs.html) |
| `get_cron_job_history` | pg_cron job execution history | READ | [pg_cron](https://github.com/citusdata/pg_cron) |
| `get_index_stats` | Usage statistics for one index | READ | [pg_stat_user_indexes](https://www.postgresql.org/docs/current/monitoring-stats.html) |
| `get_vector_index_stats` | Usage statistics for vector indexes | READ | [pgvector](https://github.com/pgvector/pgvector) |
| `explain_query` | EXPLAIN a query with optional ANALYZE | READ | [EXPLAIN](https://www.postgresql.org/docs/current/sql-explain.html) |

Seven tools mutate state (`WRITE`): `execute_sql`,
`generate_typescript_types`, `rebuild_hooks`, `delete_auth_user`,
`create_auth_user`, `update_auth_user` and `update_storage_config`. Upstream
tools carry no `confirm` parameter, so no tool is classified DANGEROUS — the
default behaviour stays identical to the TypeScript server. Operators who
want explicit confirmation can add a `confirm` guardrail rule (see
Configuration) without changing tool signatures.


### execute_sql channel and the hardened function

`execute_sql` calls the `public.execute_sql(query, read_only)` RPC with the
service-role key — the only supported SQL channel. The repo ships the hardened
function definition at `sql/mcp-execute-sql.sql` (service_role-only access,
in-database `read_only` statement whitelist, first-keyword dispatch, grants
restricted to service_role). Deploy it once through the cloud management
console (for example the postgres-meta `/pg/query` channel); the server probes
for it at startup and logs a warning until it is deployed.


## Usage Guide

### Prerequisites

- Python 3.10+ and [uv](https://docs.astral.sh/uv/)
- A running RDS Supabase (or self-hosted Supabase) instance
- An anon key plus a service-role key (SQL channel + auth admin API);
  direct database connections are not supported


### Installation
Published on PyPI — one command runs it (no checkout, no pip):

```bash
uv run mcp-huaweicloud-rds-supabase
```

Or install then run:

```bash
pip install ./server/mcp_huaweicloud_rds_supabase
mcp-huaweicloud-rds-supabase
```

From the source workspace:

```bash
cd /absolute/path/to/rds-supabase-fullstack/server/mcp_huaweicloud_rds_supabase
uv sync --frozen
uv run mcp-huaweicloud-rds-supabase
```


### Quick start

```bash
# Read-only mode against a running instance.
# HUAWEICLOUD_MCP_RDS_SUPABASE_URL is the Kong gateway address: http(s)://<rds_supabase_eip>:<rds_supabase_port>
#   <rds_supabase_eip>   the elastic public IP bound to the RDS Supabase
#                          application (the "public_ip" in the application detail)
#   <rds_supabase_port>  the Kong gateway entry port, fixed at 8443
#   http(s)                https with the SSL switch on, http otherwise
# Filled example below: SSL disabled, EIP 123.60.101.251
HUAWEICLOUD_MCP_READ_ONLY=true \
HUAWEICLOUD_MCP_RDS_SUPABASE_URL=http://123.60.101.251:8443 \
HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY=<anon-key> \
HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY=<service-role-key> \
uv run mcp-huaweicloud-rds-supabase
```

Standard stdio client configuration (template):

```json
{
  "mcpServers": {
    "rds-supabase": {
      "command": "uv",
      "args": [
        "--directory", "<仓库路径>/server/mcp_huaweicloud_rds_supabase",
        "run", "mcp-huaweicloud-rds-supabase"
      ],
      "env": {
        "HUAWEICLOUD_MCP_RDS_SUPABASE_URL": "http(s)://<rds_supabase_eip>:<rds_supabase_port>",
        "HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY": "<anon-key>",
        "HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY": "<service-role-key>"
      }
    }
  }
}
```

Template parameters:

- `<rds_supabase_eip>` — the elastic public IP bound to the RDS Supabase
  application (the `public_ip` shown in the application detail; without a
  bound EIP the instance is reachable only from inside the VPC)
- `<rds_supabase_port>` — the Kong gateway entry port, fixed at **8443**
- `http(s)` — protocol follows the application SSL switch: `https` when
  enabled, `http` when not
- `<anon-key>` (`HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY`) — the anonymous API key: an anon-role
  JWT starting with `eyJ`
- `<service-role-key>` (`HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY`) — the service_role API
  key (JWT starting with `eyJ`); required for `execute_sql` and auth-user
  management; it bypasses RLS — trusted environments only

Filled example (SSL disabled, EIP `123.60.101.251`, port `8443`):

```json
{
  "mcpServers": {
    "rds-supabase": {
      "command": "uv",
      "args": [
        "--directory", "<仓库路径>/server/mcp_huaweicloud_rds_supabase",
        "run", "mcp-huaweicloud-rds-supabase"
      ],
      "env": {
        "HUAWEICLOUD_MCP_RDS_SUPABASE_URL": "http://123.60.101.251:8443",
        "HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY": "<anon-key>",
        "HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY": "<service-role-key>"
      }
    }
  }
}
```


## Configuration

| Variable | Required | Description |
|---|---|---|
| `HUAWEICLOUD_MCP_RDS_SUPABASE_URL` | Yes | Kong gateway address: `http(s)://<rds_supabase_eip>:<rds_supabase_port>` — parameters explained under Quick start |
| `HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY` | Yes | Anonymous key |
| `HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY` | No | Service-role key; enables the RPC SQL channel |
| `HUAWEICLOUD_MCP_RDS_SUPABASE_AUTH_JWT_SECRET` | No | JWT secret (checked by `verify_jwt_secret`) |
| `RDS_HUAWEICLOUD_MCP_RDS_SUPABASE_WORKSPACE_PATH` | No | Workspace root for file outputs (default: cwd) |
| `RDS_HUAWEICLOUD_MCP_RDS_SUPABASE_TOOLS_CONFIG` | No | Path to `{"enabledTools": [...]}` JSON whitelist |
| `HUAWEICLOUD_MCP_READ_ONLY` | No | `true` blocks every WRITE tool |
| `HUAWEICLOUD_MCP_GUARDRAILS_CONFIG` | No | YAML guardrail rules (block / confirm / warn) |
| `HUAWEICLOUD_MCP_PROTECTED_IDS` | No | Comma-separated protected resource IDs |
| `HUAWEICLOUD_MCP_PROTECTED_NAMES` | No | Comma-separated protected names |
| `HUAWEICLOUD_MCP_PROTECTED_TAGS` | No | Comma-separated protected tags |
| `HUAWEICLOUD_MCP_AUDIT_FILE` | No | JSONL audit file (audit always emits to stderr) |
| `MCP_SERVER_HOST` / `MCP_SERVER_PORT` | No | Streamable HTTP listen address (0.0.0.0:8000) |

Notes:

- Without `HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY`, SQL tools return a configuration
  error. Storage/publication listing tools report that direct connections
  are unsupported (RPC rework pending). Auth user tools use the auth admin
  API (service-role key only).
- The guardrail middleware masks secret-like keys and values in tool output
  (a shared-core security property that cannot be disabled).
- A `confirm` rule example: requests confirmation before every `execute_sql`
  execution while leaving all tool signatures unchanged.

```yaml
rules:
  - id: confirm-execute-sql
    action: confirm
    message: "Review the SQL statement before executing it."
    match:
      tools: ["execute_sql"]
```


### Running

#### Method 1: run with the stdio protocol (recommended for local use)

The Agent spawns the local process directly. Once the package is published, uvx
resolves it; with OpenCode as the example:

```json
{
  "mcpServers": {
    "rds-supabase": {
      "command": [
        "uvx",
        "mcp-huaweicloud-rds-supabase@latest"
      ],
      "env": {
        "HUAWEICLOUD_MCP_RDS_SUPABASE_URL": "http(s)://<rds_supabase_eip>:<rds_supabase_port>",
        "HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY": "<anon-key>",
        "HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY": "<service-role-key>"
      }
    }
  }
}
```

Replace the variables with real values; pin an exact version instead of
`@latest` in production. Before the package is published, or for local
debugging, run from a checkout (see the Quick start section above).

#### Method 2: run as a Streamable HTTP service

```bash
MCP_SERVER_HOST=0.0.0.0 MCP_SERVER_PORT=8000 \
uv run mcp-huaweicloud-rds-supabase -t streamable-http
```

The endpoint is `/mcp` (bound to `0.0.0.0:8000` by default). The upstream
TypeScript HTTP authentication middleware (JWT bearer, role permissions,
CORS, rate limiting) is out of scope for this port — stdio is the primary
transport; protect the HTTP mode at the network layer and front it with HTTPS
and client authentication in production.

Notes
- Agent configuration fields differ across hosts; follow each Agent's official documentation.
- The service-role key bypasses RLS: install it only in trusted environments, never in repositories or conversations.
- Prefer stdio for local development; use Streamable HTTP for remote access with network-layer hardening.

## Examples

### Cursor / Claude Desktop / Trae

Fill the JSON configuration into the MCP client, add credentials, then use natural language:

- "Show me the tables in the database" → `list_tables`
- "Deploy this init.sql migration for me" → `execute_sql` (migration batches)
- "Check whether row-level security is enabled" → `get_rls_status` + `get_advisors` (security lint)
- "Create a test user" → `create_auth_user`
- "Why is this SQL slow? Show the execution plan" → `explain_query`

### Workflow: survey the schema, then verify RLS


Inspect schema, then verify RLS posture:

1. `list_tables` → discover `public.students`
2. `get_rls_status` → check whether RLS is enabled
3. `get_advisors` with `type="security"` → review advisory issues
4. `execute_sql` with `read_only=true` for further SELECT investigation


## Client compatibility

| Client | Transport | Notes |
|---|---|---|
| Any MCP client (Claude Code, opencode, AgentArts, ...) | stdio | Primary mode |
| HTTP clients | Streamable HTTP | Endpoint `/mcp`; add network auth |

## Permissions

- Read-only operations: anon key + service-role key for the RPC channel.
- Write operations (7 WRITE tools): service-role key, the only privileged
  channel; consider `HUAWEICLOUD_MCP_READ_ONLY=true` for inspection-only agents.
- Only the service-role key is required (RPC + auth admin API channels).

## Development, testing, and release

```bash
uv sync --frozen --all-packages --all-groups
uv run --package mcp-huaweicloud-rds-supabase ruff check server/mcp_huaweicloud_rds_supabase/src server/mcp_huaweicloud_rds_supabase/tests
(cd server/mcp_huaweicloud_rds_supabase && uv run --package mcp-huaweicloud-rds-supabase mypy src)
uv run --package mcp-huaweicloud-rds-supabase pytest server/mcp_huaweicloud_rds_supabase/tests
uv build --package huaweicloud-mcp-core && uv build --package mcp-huaweicloud-rds-supabase
```

## Contributing and support

See the repository root CONTRIBUTING.md. Report security issues privately via
SECURITY.md; never paste keys into issues.

## License

MIT. The Python implementation derives from the MIT-licensed upstream
`rds-supabase-mcp` (HenkDz and contributors); see NOTICE.
