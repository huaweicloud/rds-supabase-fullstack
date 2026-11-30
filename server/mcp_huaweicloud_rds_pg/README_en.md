# mcp-huaweicloud-rds-pg (RDS for PostgreSQL instance operations)

> **Language:** English | [中文](./README.md)

## Version

1.0.0

## Overview

MCP Server for Huawei Cloud RDS for PostgreSQL. Lets MCP clients run
scenario-based instance operations end to end: creation orchestration (live
sizing baseline + two-stage submit), connection and security-group management,
backups and database accounts, changes (flavor/volume/HA conversion), logs and
monitoring, parameter templates and extensions, network and EIP. This service
manages PostgreSQL-engine instances only.

> Milestones: M1 instance lifecycle skeleton + two-stage pipeline; M2 creation
> orchestration / connection / backup / database accounts; M3 changes /
> monitoring / logs / parameters / extensions; M4/M4b network and EIP channels.

## Quick Start

Get your first tool call working in three steps (read-only mode).

**1. Prerequisites**: Python 3.10+, [uv](https://docs.astral.sh/uv/), and
Huawei Cloud AK/SK credentials with RDS read permission (least-privilege
guidance in "IAM Permission Recommendations" below - read-only is enough to
start).

**2. Set credentials and launch from source** (read-only mode recommended
for the first run):

```bash
export HUAWEICLOUD_ACCESS_KEY=<YOUR_AK>
export HUAWEICLOUD_SECRET_KEY=<YOUR_SK>
export HUAWEICLOUD_REGION=cn-north-4

git clone https://github.com/huaweicloud/huaweicloud-mcp.git
cd huaweicloud-mcp/server/mcp_huaweicloud_rds_pg
uv sync --frozen
HUAWEICLOUD_MCP_READ_ONLY=true uv run mcp-huaweicloud-rds-pg   # stdio, read-only
```

> Once published to PyPI, a one-liner will work: `uvx mcp-huaweicloud-rds-pg`
> (pending - use the source path above until then).

**3. Register with an MCP client** (Claude Code / Cursor / Claude Desktop
stdio config, copy-paste ready):

```json
{
    "mcpServers": {
        "huaweicloud-rds-pg": {
            "command": "uv",
            "args": [
                "run",
                "--directory",
                "/absolute/path/to/huaweicloud-mcp/server/mcp_huaweicloud_rds_pg",
                "mcp-huaweicloud-rds-pg"
            ],
            "env": {
                "HUAWEICLOUD_ACCESS_KEY": "<YOUR_AK>",
                "HUAWEICLOUD_SECRET_KEY": "<YOUR_SK>",
                "HUAWEICLOUD_REGION": "cn-north-4",
                "HUAWEICLOUD_MCP_READ_ONLY": "true"
            }
        }
    }
}
```

**4. Verify**: call `list_pg_instances` or `plan_pg_instance_creation` first -
a single call verifies the region, the credential permissions and the
automatic Project discovery at once.

Full installation details, credential configuration and remote
(streamable-http) deployment are in "Usage Guide" and "Configuration" below.

## Category

Database / RDS

## Features

- Instance inventory/detail/async job polling (paginated, engine-filtered,
  optional server-side wait-to-terminal)
- Creation orchestration: plan tool returns a live baseline + decision
  checklist (billing items are user-only); create is two-stage
- Lifecycle: reboot/stop/start (DANGEROUS + confirm two-stage)
- Connection management: connection info, SSL cert, port/security-group
  changes, pg_hba, intranet DNS name
- Backups: policy show/set, manual backups, backup listing and download links
- Databases and accounts: database/schema/user creation, passwords (via a
  local request-file indirection), privileges
- Changes: flavor/volume resize, auto-enlarge policy, Single-to-HA, ops window
- Monitoring: CES metric queries, alarm rule creation
- Logs: error/slow/audit logs (listing, download links, slow-SQL aggregation)
- Parameters: instance parameter show/update (pre-write safety chain:
  readonly rejection / range validation / no-change no-op / high-risk
  classification), parameter templates (list/apply/compare)
- Extensions: PG extension install/uninstall
- Network: VPC/subnet/security-group/enterprise-project discovery and
  creation, EIP creation and bind/unbind
- Every write tool runs the preview/confirm two-stage pipeline (plan_id with a
  10-minute TTL, single use, invalidated on argument change)

## Available Tools (75, grouped)

> Tools follow `verb_object` naming; risk is declared per tool via @guard:
> READ / WRITE / DANGEROUS (two-stage + second defense line). API docs per
> group are searchable in the
> [RDS API Explorer](https://support.huaweicloud.com/api-rds/rds_04_0001.html)
> by each tool's underlying OpenAPI name; see the VPC/EPS/CES service API docs
> for those groups.

| Group | Tool (risk) | One-liner |
|---|---|---|
| **Instance lifecycle** | list_pg_instances (READ) | Instance inventory (paginated, engine-filtered) |
| | show_pg_instance (READ) | Single-instance detail |
| | show_pg_instance_job (READ) | Async job polling (optional server-side wait) |
| | reboot_pg_instance (DANGEROUS) | Reboot (two-stage) |
| | stop_pg_instance (DANGEROUS) | Stop, postPaid only (two-stage) |
| | start_pg_instance (DANGEROUS) | Start (two-stage) |
| **Creation orchestration** | list_pg_flavors (READ) | Flavors for a version |
| | list_pg_datastores (READ) | Available PG versions |
| | list_pg_storage_types (READ) | Available disk types |
| | show_pg_quotas (READ) | Instance/resource quotas |
| | plan_pg_instance_creation (READ) | Creation plan: baseline + checklist + steps |
| | write_pg_secret_request (WRITE) | Store password in a local 0600 file, return ref |
| | create_pg_instance (DANGEROUS) | Create instance (two-stage, billed from creation) |
| | reset_pg_admin_password (WRITE) | Reset root password (two-stage) |
| **Connection** | show_pg_connection_info (READ) | Connection parameters (IP/port/HA) |
| | download_pg_ssl_cert (READ) | SSL certificate download link |
| | change_pg_instance_port (DANGEROUS) | Change port (restarts DB, two-stage) |
| | change_pg_security_group (DANGEROUS) | Swap security group (two-stage) |
| | show_pg_dns_name (READ) | Intranet DNS name status |
| | create_pg_dns_name (WRITE) | Enable intranet DNS (two-stage) |
| | update_pg_dns_name (WRITE) | Custom domain name (two-stage) |
| | list_pg_hba_conf (READ) | pg_hba rule listing |
| | change_pg_hba_conf (WRITE) | Modify pg_hba (two-stage) |
| **Backups** | show_pg_backup_policy (READ) | Backup policy |
| | set_pg_backup_policy (WRITE) | Set backup policy (two-stage) |
| | create_pg_manual_backup (WRITE) | Manual backup (two-stage) |
| | list_pg_backups (READ) | Backup listing |
| | show_pg_backup_download_link (READ) | Backup download link |
| | list_pg_restore_times (READ) | Restore windows (informational) |
| **Databases/accounts** | list_pg_databases (READ) | Database listing |
| | create_pg_database (WRITE) | Create database (two-stage) |
| | list_pg_schemas (READ) | Schema listing |
| | create_pg_schema (WRITE) | Create schema (two-stage) |
| | list_pg_db_users (READ) | User listing |
| | create_pg_db_user (WRITE) | Create user (two-stage, password via ref) |
| | set_pg_db_user_password (WRITE) | Change user password (two-stage, ref) |
| | update_pg_db_user_comment (WRITE) | Update user comment |
| | grant_pg_db_privilege (WRITE) | Grant privileges (ro/rw, two-stage) |
| **Changes** | resize_pg_flavor (DANGEROUS) | Change flavor (two-stage) |
| | extend_pg_volume (DANGEROUS) | Extend disk (two-stage) |
| | reduce_pg_volume (DANGEROUS) | Reduce disk (PG17+, two-stage) |
| | set_pg_auto_enlarge_policy (WRITE) | Auto-enlarge policy (two-stage) |
| | switch_pg_single_to_ha (DANGEROUS) | Single-to-HA (two-stage) |
| | change_pg_ops_window (WRITE) | Ops window (two-stage) |
| | list_pg_read_replicas (READ) | Read-replica listing |
| **Monitoring (CES)** | show_pg_metric_data (READ) | Metric query |
| | create_pg_alarm_rule (WRITE) | Create alarm rule |
| | list_pg_resource_metrics (READ) | Metric catalogue |
| **Logs** | list_pg_error_logs (READ) | Error logs |
| | list_pg_slow_logs (READ) | Slow SQL |
| | analyze_pg_slow_sql (READ) | Slow-SQL aggregation (Top N statements) |
| | download_pg_error_log (READ) | Error-log download links |
| | download_pg_slow_log (READ) | Slow-log download links |
| | set_pg_audit_log_policy (WRITE) | Audit policy (two-stage) |
| | list_pg_audit_logs (READ) | Audit events |
| **Parameters** | show_pg_parameters (READ) | Instance parameters (incl. readonly/range) |
| | update_pg_parameter (WRITE) | Update parameter (two-stage, pre-write safety chain) |
| | list_pg_configurations (READ) | Parameter-template listing |
| | apply_pg_configuration (WRITE) | Apply template (two-stage, batch <=100) |
| | compare_pg_configurations (READ) | Template diff |
| **Extensions** | list_pg_extensions (READ) | Extension listing |
| | install_pg_extension (WRITE) | Install extension (two-stage) |
| | uninstall_pg_extension (WRITE) | Uninstall extension (two-stage) |
| **Network/EIP** | discover_pg_network (READ) | Network discovery + placement + SG plan |
| | list_pg_enterprise_projects (READ) | Enterprise-project listing |
| | list_pg_vpcs (READ) | VPC listing |
| | list_pg_subnets (READ) | Subnet listing |
| | list_pg_security_groups (READ) | Security-group listing (with open_5432 flag) |
| | create_pg_vpc (WRITE) | Create VPC (two-stage) |
| | create_pg_subnet (WRITE) | Create subnet (two-stage) |
| | create_pg_security_group (WRITE) | Create security group (two-stage) |
| | create_pg_enterprise_project (WRITE) | Create enterprise project (two-stage) |
| | create_pg_eip (WRITE) | Create EIP (two-stage, billing is user-only) |
| | bind_pg_instance_eip (DANGEROUS) | Bind EIP (two-stage, public exposure) |
| | unbind_pg_instance_eip (DANGEROUS) | Unbind EIP (two-stage) |

**"Which tool first" routing:**

- New instance: plan_pg_instance_creation → write_pg_secret_request →
  create_pg_instance (confirm=false preview → confirm=true submit) →
  show_pg_instance_job → show_pg_instance
- Troubleshooting: list_pg_instances → show_pg_instance → show_pg_metric_data
  / analyze_pg_slow_sql
- Config change: show_pg_parameters → update_pg_parameter (two-stage)
- Public access: create_pg_eip → bind_pg_instance_eip (both two-stage)

**Non-default risk grading rationale** (deviations from the verb-table default
mapping, all in the stricter direction): restart-class operations
(reboot/stop/start) = every connection drops + stricter verb table;
create_pg_instance = billing starts at creation and is non-refundable;
change_pg_instance_port / change_pg_security_group / bind/unbind_pg_instance_eip
= they change the instance's access path (network exposure). Recoverable
operations stop/start keep DANGEROUS as a historical grading decision - the
instance is unavailable to business while stopped. The full mapping matches
tests/test_tools.py EXPECTED_TOOLS.

**Naming note:** the directory/package name `mcp_huaweicloud_rds_pg` is
intentional (user-specified); its deviation from the repo-level
`mcp_server_*` directory convention is recorded in the spec compliance review
(doc/rds-pg-spec-compliance-review.md P1-8). The dist/script name
`mcp-huaweicloud-rds-pg` follows the repo convention. No change for now.

## Usage Guide

### Prerequisites

- Python 3.10+
- UV

**Linux/macOS:**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows:**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Installation

```bash
git clone https://github.com/huaweicloud/huaweicloud-mcp.git
cd huaweicloud-mcp/server/mcp_huaweicloud_rds_pg
uv sync --frozen
uv run mcp-huaweicloud-rds-pg          # stdio (default)
uv run mcp-huaweicloud-rds-pg -t streamable-http   # binds 127.0.0.1:8000 by default
```

## Configuration

### Environment variables

| Variable | Required | Description | Default |
|---|---|---|---|
| `HUAWEICLOUD_ACCESS_KEY` | yes | Account AK | - |
| `HUAWEICLOUD_SECRET_KEY` | yes | Account SK | - |
| `HUAWEICLOUD_REGION` | yes | Region (e.g. `cn-north-4`) | - |
| `HUAWEICLOUD_PROJECT_ID` | no | Override project_id (auto-resolved via IAM by default) | auto |
| `HUAWEICLOUD_DOMAIN_ID` | no | Domain (account-level) id for global-credential scenarios; not needed for this service's project-scoped credentials | - |
| `HUAWEICLOUD_SECURITY_TOKEN` | no | STS temporary token | - |
| `HUAWEICLOUD_MCP_READ_ONLY` | no | `true` blocks all WRITE/DANGEROUS tools (global kill switch, recommended first run) | `false` |
| `HUAWEICLOUD_MCP_RDS_PG_ENABLE_WRITES` | no | Service write switch (new recommended name); `false` disables writes | `true` |
| `HUAWEICLOUD_MCP_RDS_PG_STATE_FILE` | no | Two-stage plan ledger path (new recommended name) | `~/.local/state/huaweicloud-rds-pg/plans.sqlite3` |
| `HUAWEICLOUD_MCP_RDS_PG_REQUESTS_DIR` | no | Password request-file dir (new recommended name) | `~/.local/state/huaweicloud-rds-pg/requests` |
| `HUAWEICLOUD_MCP_RDS_PG_MIN_INTERVAL_SECONDS` | no | Minimum cloud-call interval (IAM throttling protection, new name) | `0.2` |
| `RDS_PG_ENABLE_WRITES` | no | Same as above (**legacy name, deprecated**; new name wins) | `true` |
| `RDS_PG_STATE_FILE` | no | Same as above (**legacy, deprecated**) | same |
| `RDS_PG_REQUESTS_DIR` | no | Same as above (**legacy, deprecated**) | same |
| `RDS_PG_MIN_INTERVAL_SECONDS` | no | Same as above (**legacy, deprecated**) | `0.2` |
| `HUAWEICLOUD_MCP_PROTECTED_IDS` | no | Guardrail: protected resource IDs (comma-separated, block on hit) | empty |
| `HUAWEICLOUD_MCP_PROTECTED_NAMES` | no | Guardrail: protected resource names (comma-separated, block on hit) | empty |
| `HUAWEICLOUD_MCP_PROTECTED_TAGS` | no | Guardrail: protected tags (comma-separated `k` or `k=v`) | empty |
| `HUAWEICLOUD_MCP_GUARDRAILS_CONFIG` | no | Complex rules file `guardrails.yaml` path | empty |
| `HUAWEICLOUD_MCP_AUDIT_FILE` | no | Audit JSONL file path (audit always on, stderr by default) | empty |
| `MCP_SERVER_PORT` | no | streamable-http port | `8000` |
| `MCP_SERVER_HOST` | no | streamable-http bind address (this service narrows the default to `127.0.0.1`; set `0.0.0.0` explicitly for container deployments) | `127.0.0.1` |

### Local install (recommended)

After cloning the repo (see Quick Start), point the client at the local
path (no network dependency, warmest connection path):

```json
{
    "mcpServers": {
        "huaweicloud-rds-pg": {
            "command": "uv",
            "args": ["run", "--directory", "/absolute/path/to/huaweicloud-mcp/server/mcp_huaweicloud_rds_pg", "mcp-huaweicloud-rds-pg"],
            "env": {
                "HUAWEICLOUD_ACCESS_KEY": "<YOUR_AK>",
                "HUAWEICLOUD_SECRET_KEY": "<YOUR_SK>",
                "HUAWEICLOUD_REGION": "cn-north-4"
            }
        }
    }
}
```

### Run with uvx (clone-free alternative)

Without cloning the source, pull directly from git via uvx (slower cold
starts):

```json
{
    "mcpServers": {
        "huaweicloud-rds-pg": {
            "command": "uvx",
            "args": [
                "--from",
                "git+https://github.com/huaweicloud/huaweicloud-mcp#subdirectory=server/mcp_huaweicloud_rds_pg",
                "mcp-huaweicloud-rds-pg"
            ],
            "env": {
                "HUAWEICLOUD_ACCESS_KEY": "<YOUR_AK>",
                "HUAWEICLOUD_SECRET_KEY": "<YOUR_SK>",
                "HUAWEICLOUD_REGION": "cn-north-4"
            }
        }
    }
}
```

PyPI version (once published): change `args` to `["mcp-huaweicloud-rds-pg"]`
(**pending publication**).

## Guardrails and the Protection List

Guardrails are auto-installed by `huaweicloud_mcp_core.build_server`; every
tool call passes through: read-only check → risk-declaration validation →
protection rules (parameter-level matching) → confirm → execution → output
masking (always on) → JSONL audit.

**Known blind spot of parameter-level matching (important):** the protection
rules' parameter-level matching only covers resource IDs, name-like
parameters and explicitly passed tags present in tool arguments. A resource
that is protected only by a cloud-side tag (or whose name differs from the
argument) may pass the first line of defense. The second line closes this:
every change-class tool runs `assert_not_protected` against the resource's
real cloud attributes (id/name/tags) before executing; the creation-class
tool (create_pg_instance) name-checks the intended instance name. A
domain-specific defense additionally rejects instance-level writes on
instances bound to AI applications (Supabase/GraphRAG/...).

**Writes are on by default - recommendation:** this service enables writes by
default (out-of-the-box usability). On first use against a production
account, prefer running read-only tools first (or temporarily set
`HUAWEICLOUD_MCP_READ_ONLY=true`), verify the inventory and the protection
list, then open up writes.

**Two ways to configure the protection list:**

Environment variables (simple cases, comma-separated):

```bash
export HUAWEICLOUD_MCP_PROTECTED_IDS="instance-id-1,instance-id-2"
export HUAWEICLOUD_MCP_PROTECTED_NAMES="prod-keeper,pg-main"
export HUAWEICLOUD_MCP_PROTECTED_TAGS="protected=true,env=prod"
```

`guardrails.yaml` (complex rules: per-tool/risk/prefix/regex with
block/confirm/warn actions; full sample at
[examples/guardrails.example.yaml](./examples/guardrails.example.yaml)):

```yaml
rules:
  - id: block-prod-reboot
    action: block
    message: "Production instances must not be rebooted via MCP"
    match:
      tools: ["reboot_*", "stop_*"]
      resources:
        name_patterns: ["^prod-"]
  - id: confirm-expensive
    action: confirm
    message: "Expensive operation - user confirmation required"
    match:
      resources:
        ids: ["inst-expensive-1"]
  - id: warn-prod-prefix
    action: warn
    message: "Instance name looks production-like"
    match:
      resources:
        name_patterns: ["^prod-"]
```

## Client Compatibility

| Client | How to connect | Notes |
|---|---|---|
| Claude Code | stdio (`.mcp.json`) | `uv run --directory ... mcp-huaweicloud-rds-pg`; baseline config at [examples/client-claude-code.json](./examples/client-claude-code.json) |
| Cursor | stdio (`mcp.json`) | Same baseline; see [examples/client-cursor.json](./examples/client-cursor.json) |
| Claude Desktop | stdio | Fill into the Claude Desktop MCP config file; same command |
| Any MCP client | stdio or streamable-http | HTTP mode: `uv run mcp-huaweicloud-rds-pg -t streamable-http` (default `127.0.0.1:8000`, `/health` liveness, `/mcp` protocol endpoint) |

## Examples

Ready-made client configs and guardrail samples live in
[examples/](./examples/) (credentials are placeholders only - never commit
real ones):

- `client-claude-code.json` / `client-cursor.json` - stdio baseline configs
- `credentials.example.json` - credential-file placeholder template (0600)
- `guardrails.example.yaml` - block/confirm/warn three-rule sample

### Natural-language examples

Fill the JSON config into your MCP client with credentials, then use natural
language:

- "Plan a new PG instance for me" → `plan_pg_instance_creation` (baseline +
  decision checklist)
- "Create it" → `write_pg_secret_request` (password) → `create_pg_instance`
  (confirm=false preview → confirm=true submit)
- "What's the state of instance 123" → `show_pg_instance` /
  `show_pg_instance_job`
- "Pull the slow SQL and show the heaviest" → `analyze_pg_slow_sql`
  (Top N aggregation)
- "Reboot prod-db" → `reboot_pg_instance` (preview first, execute on confirm)

## IAM Permission Recommendations

- **Read-only start (recommended first run)**: system policies
  `RDS ReadOnlyAccess` + `CES ReadOnlyAccess` cover every READ tool.
- **Full operations**: `RDS Administrator` (or Action-level narrowing) +
  `CES alarm:put`; in production, narrow the Resource to the concrete
  instance list.
- Per-tool RDS/CES Action mapping, least-privilege policy JSON and the
  403 `DBS.280015` handling flow: see the skill reference
  [skills/database/rds/huaweicloud-rds-pg-ops/references/iam-policies.md](../../skills/database/rds/huaweicloud-rds-pg-ops/references/iam-policies.md).

## Testing

```bash
uv run ruff check && uv run mypy && uv run pytest --cov   # cov>=80 gate
```

## License

MIT
