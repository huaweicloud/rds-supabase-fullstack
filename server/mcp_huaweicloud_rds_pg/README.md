# mcp-huaweicloud-rds-pg（RDS for PostgreSQL 实例运维）

> **语言切换：** [English](./README_en.md) | 中文

## 版本

1.0.0

## 概述

华为云 RDS for PostgreSQL 的 MCP Server。让 MCP 客户端通过场景化工具完成实例
全生命周期运维：创建编排（规格基线 + 两段式提交）、连接与安全组、备份与库账号、
变更（规格/磁盘/HA 转换）、日志与监控、参数模板与扩展管理、网络与 EIP。
本服务只管理 PostgreSQL 引擎实例。

> 里程碑：M1 实例生命周期骨架 + 两段式管线；M2 创建编排/连接/备份/库账号；
> M3 变更/监控/日志/参数/扩展；M4/M4b 网络与 EIP 通道。

## 快速开始

三步跑通第一个工具调用（只读模式）。

**1. 前置条件**：Python 3.10+、[uv](https://docs.astral.sh/uv/)、具备 RDS 查询
权限的华为云 AK/SK 凭证（最小权限见文末「IAM 权限建议」，起步只读即可）。

**2. 设置凭证并克隆启动**（推荐首跑加 `HUAWEICLOUD_MCP_READ_ONLY=true`）：

```bash
export HUAWEICLOUD_ACCESS_KEY=<你的AK>
export HUAWEICLOUD_SECRET_KEY=<你的SK>
export HUAWEICLOUD_REGION=cn-north-4

git clone https://github.com/huaweicloud/huaweicloud-mcp.git
cd huaweicloud-mcp/server/mcp_huaweicloud_rds_pg
uv sync --frozen
HUAWEICLOUD_MCP_READ_ONLY=true uv run mcp-huaweicloud-rds-pg   # stdio 只读模式
```

> PyPI 发布后可一行启动：`uvx mcp-huaweicloud-rds-pg`（待发布，发布前请用
> 上面的源码方式）。

**3. 接入 MCP 客户端**（Claude Code / Cursor / Claude Desktop 的 stdio 配置，
可整段复制）：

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
                "HUAWEICLOUD_ACCESS_KEY": "<你的AK>",
                "HUAWEICLOUD_SECRET_KEY": "<你的SK>",
                "HUAWEICLOUD_REGION": "cn-north-4",
                "HUAWEICLOUD_MCP_READ_ONLY": "true"
            }
        }
    }
}
```

**4. 验证**：先调用 `list_pg_instances` 或 `plan_pg_instance_creation`——
一次调用即可验证区域、凭证权限与 Project 自动发现是否全部就绪。

完整安装细节、凭证配置与远程（streamable-http）部署见下文「使用指引」与
「配置」。

## 分类

数据库 / RDS

## 功能

- 实例清单/详情/异步任务回查（分页、引擎过滤、可选服务端等待终态）
- 创建编排：plan 工具产出实时基线 + 决策清单（计费项 user-only），create 两段式
- 生命周期：重启/停止/启动（DANGEROUS + confirm 两段式）
- 连接管理：连接信息、SSL 证书、端口/安全组变更、pg_hba、内网域名
- 备份：策略查看/设置、手动备份、备份清单与下载链接
- 库与账号：库/schema/用户创建、密码（经本地 request 文件间接层）、授权
- 变更：规格/磁盘扩缩、自动扩容策略、Single→Ha、运维窗口
- 监控：CES 指标查询、告警规则创建
- 日志：错误/慢 SQL/审计日志（列表、下载链接、慢 SQL 聚合分析）
- 参数：实例参数查看/修改（写前安全校验链：readonly 拒绝/区间校验/无变化
  no-op/高风险分类）、参数模板（列表/应用/对比）
- 扩展：PG 扩展安装/卸载
- 网络：VPC/子网/安全组/企业项目发现与创建、EIP 创建与绑定/解绑
- 全部写工具统一走预览/确认两段式（plan_id 10 分钟 TTL、单次、参数变更即失效）

## 工具清单（75 个，按功能组）

> 工具均为「动词_对象」命名，风险级别由 @guard 声明：READ 只读 / WRITE 写 /
> DANGEROUS 高危（两段式 + 二次防线）。每组 API 文档可从
> [RDS API Explorer](https://support.huaweicloud.com/api-rds/rds_04_0001.html)
> 按工具对应的 OpenAPI 名称检索；VPC/EPS/CES 组见各服务 API 文档。

| 组 | 工具（风险） | 一句话 |
|---|---|---|
| **实例生命周期** | list_pg_instances (READ) | 实例清单（分页、引擎过滤） |
| | show_pg_instance (READ) | 单实例详情 |
| | show_pg_instance_job (READ) | 异步 job 回查（可选服务端等待终态） |
| | reboot_pg_instance (DANGEROUS) | 重启（两段式） |
| | stop_pg_instance (DANGEROUS) | 停机，仅 postPaid（两段式） |
| | start_pg_instance (DANGEROUS) | 启动（两段式） |
| **创建编排** | list_pg_flavors (READ) | 版本对应规格清单 |
| | list_pg_datastores (READ) | 可用 PG 版本 |
| | list_pg_storage_types (READ) | 可用磁盘类型 |
| | show_pg_quotas (READ) | 实例/资源配额 |
| | plan_pg_instance_creation (READ) | 创建计划：基线+决策清单+步骤 |
| | write_pg_secret_request (WRITE) | 密码落地本地 0600 文件，返回 ref |
| | create_pg_instance (DANGEROUS) | 创建实例（两段式、创建即计费） |
| | reset_pg_admin_password (WRITE) | 重置 root 密码（两段式） |
| **连接** | show_pg_connection_info (READ) | 连接参数（IP/端口/HA） |
| | download_pg_ssl_cert (READ) | SSL 证书下载链接 |
| | change_pg_instance_port (DANGEROUS) | 改端口（重启 DB，两段式） |
| | change_pg_security_group (DANGEROUS) | 换安全组（两段式） |
| | show_pg_dns_name (READ) | 内网域名状态 |
| | create_pg_dns_name (WRITE) | 开启内网域名（两段式） |
| | update_pg_dns_name (WRITE) | 自定义域名（两段式） |
| | list_pg_hba_conf (READ) | pg_hba 规则清单 |
| | change_pg_hba_conf (WRITE) | 修改 pg_hba（两段式） |
| **备份** | show_pg_backup_policy (READ) | 备份策略 |
| | set_pg_backup_policy (WRITE) | 设置备份策略（两段式） |
| | create_pg_manual_backup (WRITE) | 手动备份（两段式） |
| | list_pg_backups (READ) | 备份清单 |
| | show_pg_backup_download_link (READ) | 备份下载链接 |
| | list_pg_restore_times (READ) | 可恢复时间窗（信息性） |
| **数据库/账号** | list_pg_databases (READ) | 数据库清单 |
| | create_pg_database (WRITE) | 建库（两段式） |
| | list_pg_schemas (READ) | schema 清单 |
| | create_pg_schema (WRITE) | 建 schema（两段式） |
| | list_pg_db_users (READ) | 用户清单 |
| | create_pg_db_user (WRITE) | 建用户（两段式、密码经 ref） |
| | set_pg_db_user_password (WRITE) | 改用户密码（两段式、密码经 ref） |
| | update_pg_db_user_comment (WRITE) | 改用户备注 |
| | grant_pg_db_privilege (WRITE) | 授权（只读/读写，两段式） |
| **变更** | resize_pg_flavor (DANGEROUS) | 改规格（两段式） |
| | extend_pg_volume (DANGEROUS) | 扩磁盘（两段式） |
| | reduce_pg_volume (DANGEROUS) | 缩磁盘（PG17+，两段式） |
| | set_pg_auto_enlarge_policy (WRITE) | 自动扩容策略（两段式） |
| | switch_pg_single_to_ha (DANGEROUS) | Single→Ha（两段式） |
| | change_pg_ops_window (WRITE) | 运维窗口（两段式） |
| | list_pg_read_replicas (READ) | 只读副本清单 |
| **监控（CES）** | show_pg_metric_data (READ) | 指标查询 |
| | create_pg_alarm_rule (WRITE) | 建告警规则 |
| | list_pg_resource_metrics (READ) | 可用指标目录 |
| **日志** | list_pg_error_logs (READ) | 错误日志 |
| | list_pg_slow_logs (READ) | 慢 SQL |
| | analyze_pg_slow_sql (READ) | 慢 SQL 聚合分析（Top N 重语句） |
| | download_pg_error_log (READ) | 错误日志下载链接 |
| | download_pg_slow_log (READ) | 慢日志下载链接 |
| | set_pg_audit_log_policy (WRITE) | 审计策略（两段式） |
| | list_pg_audit_logs (READ) | 审计事件 |
| **参数** | show_pg_parameters (READ) | 实例参数（含 readonly/区间） |
| | update_pg_parameter (WRITE) | 改参数（两段式、写前安全校验链） |
| | list_pg_configurations (READ) | 参数模板清单 |
| | apply_pg_configuration (WRITE) | 应用模板（两段式、批量≤100） |
| | compare_pg_configurations (READ) | 模板差异对比 |
| **扩展** | list_pg_extensions (READ) | 扩展清单 |
| | install_pg_extension (WRITE) | 装扩展（两段式） |
| | uninstall_pg_extension (WRITE) | 卸载扩展（两段式） |
| **网络/EIP** | discover_pg_network (READ) | 网络发现+放置建议+SG 方案 |
| | list_pg_enterprise_projects (READ) | 企业项目清单 |
| | list_pg_vpcs (READ) | VPC 清单 |
| | list_pg_subnets (READ) | 子网清单 |
| | list_pg_security_groups (READ) | 安全组清单（含 open_5432 标记） |
| | create_pg_vpc (WRITE) | 建 VPC（两段式） |
| | create_pg_subnet (WRITE) | 建子网（两段式） |
| | create_pg_security_group (WRITE) | 建安全组（两段式） |
| | create_pg_enterprise_project (WRITE) | 建企业项目（两段式） |
| | create_pg_eip (WRITE) | 建 EIP（两段式、计费 user-only） |
| | bind_pg_instance_eip (DANGEROUS) | 绑 EIP（两段式、公网暴露） |
| | unbind_pg_instance_eip (DANGEROUS) | 解绑 EIP（两段式） |

**「先用哪个」指引**：

- 新建实例：plan_pg_instance_creation → write_pg_secret_request → create_pg_instance
  （confirm=false 预览 → confirm=true 提交）→ show_pg_instance_job → show_pg_instance
- 排查问题：list_pg_instances → show_pg_instance → show_pg_metric_data /
  analyze_pg_slow_sql
- 改配置：show_pg_parameters → update_pg_parameter（两段式）
- 公网访问：create_pg_eip → bind_pg_instance_eip（均两段式）

**非默认风险定级理由**（与动词表默认映射的偏离，加严方向）：restart 类
（reboot/stop/start）= 连接全断 + 规范动词表加严；create_pg_instance = 计费不可
撤销；change_pg_instance_port/change_pg_security_group/bind/unbind_pg_instance_eip =
变更实例访问路径（网络暴露面）。可恢复操作 stop/start 保留 DANGEROUS 属历史定级，
理由 = 实例不可用影响业务。完整口径与 tests/test_tools.py 的 EXPECTED_TOOLS 一致。

**命名说明**：目录/包名 `mcp_huaweicloud_rds_pg` 为有意命名（用户指定），与仓级
`mcp_server_*` 目录惯例的偏离已记录在规范审核报告中（doc/rds-pg-spec-compliance-review.md
P1-8）；dist/script 名 `mcp-huaweicloud-rds-pg` 遵循仓级惯例。暂不改动。

## 使用指引

### 前置条件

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

### 安装

```bash
git clone https://github.com/huaweicloud/huaweicloud-mcp.git
cd huaweicloud-mcp/server/mcp_huaweicloud_rds_pg
uv sync --frozen
uv run mcp-huaweicloud-rds-pg          # stdio（默认）
uv run mcp-huaweicloud-rds-pg -t streamable-http   # 默认绑定 127.0.0.1:8000
```

## 配置

### 环境变量

| 变量 | 必填 | 说明 | 默认值 |
|---|---|---|---|
| `HUAWEICLOUD_ACCESS_KEY` | 是 | 账号 AK | - |
| `HUAWEICLOUD_SECRET_KEY` | 是 | 账号 SK | - |
| `HUAWEICLOUD_REGION` | 是 | 资源所在区域（如 `cn-north-4`） | - |
| `HUAWEICLOUD_PROJECT_ID` | 否 | 手动覆盖 project_id（默认经 IAM 自动解析） | 自动解析 |
| `HUAWEICLOUD_DOMAIN_ID` | 否 | 账号级（全局）资源场景使用的域 ID；本服务用不到时无需设置（project 级凭证自动解析） | - |
| `HUAWEICLOUD_SECURITY_TOKEN` | 否 | STS 临时凭证 token | - |
| `HUAWEICLOUD_MCP_READ_ONLY` | 否 | `true` 拦截所有 WRITE/DANGEROUS 工具（全局只读熔断，推荐首跑） | `false` |
| `HUAWEICLOUD_MCP_RDS_PG_ENABLE_WRITES` | 否 | 本服务写开关（推荐新名）；`false` 禁写 | `true` |
| `HUAWEICLOUD_MCP_RDS_PG_STATE_FILE` | 否 | 两段式 plan 账本路径（推荐新名） | `~/.local/state/huaweicloud-rds-pg/plans.sqlite3` |
| `HUAWEICLOUD_MCP_RDS_PG_REQUESTS_DIR` | 否 | 密码 request 文件目录（推荐新名） | `~/.local/state/huaweicloud-rds-pg/requests` |
| `HUAWEICLOUD_MCP_RDS_PG_MIN_INTERVAL_SECONDS` | 否 | 云调用最小间隔（IAM 限流保护，推荐新名） | `0.2` |
| `RDS_PG_ENABLE_WRITES` | 否 | 同上（**旧名，已弃用**，新名优先） | `true` |
| `RDS_PG_STATE_FILE` | 否 | 同上（**旧名，已弃用**） | 同上 |
| `RDS_PG_REQUESTS_DIR` | 否 | 同上（**旧名，已弃用**） | 同上 |
| `RDS_PG_MIN_INTERVAL_SECONDS` | 否 | 同上（**旧名，已弃用**） | `0.2` |
| `HUAWEICLOUD_MCP_PROTECTED_IDS` | 否 | 护栏：受保护资源 ID（逗号分隔，命中即 block） | 空 |
| `HUAWEICLOUD_MCP_PROTECTED_NAMES` | 否 | 护栏：受保护资源名称（逗号分隔，命中即 block） | 空 |
| `HUAWEICLOUD_MCP_PROTECTED_TAGS` | 否 | 护栏：受保护标签（逗号分隔 `k` 或 `k=v`） | 空 |
| `HUAWEICLOUD_MCP_GUARDRAILS_CONFIG` | 否 | 复杂规则文件 `guardrails.yaml` 路径 | 空 |
| `HUAWEICLOUD_MCP_AUDIT_FILE` | 否 | 审计 JSONL 文件路径（审计始终开启，默认写 stderr） | 空 |
| `MCP_SERVER_PORT` | 否 | streamable-http 端口 | `8000` |
| `MCP_SERVER_HOST` | 否 | streamable-http 绑定地址（本服务默认收窄为 `127.0.0.1`，容器部署时显式设 `0.0.0.0`） | `127.0.0.1` |

### 本地安装运行（推荐）

按「快速开始」克隆仓库后，客户端直接指向本地路径（无网络依赖、
连接池热路径最优）：

```json
{
    "mcpServers": {
        "huaweicloud-rds-pg": {
            "command": "uv",
            "args": ["run", "--directory", "/absolute/path/to/huaweicloud-mcp/server/mcp_huaweicloud_rds_pg", "mcp-huaweicloud-rds-pg"],
            "env": {
                "HUAWEICLOUD_ACCESS_KEY": "<你的AK>",
                "HUAWEICLOUD_SECRET_KEY": "<你的SK>",
                "HUAWEICLOUD_REGION": "cn-north-4"
            }
        }
    }
}
```

### uvx 运行（免克隆备选）

不想克隆源码时，用 uvx 直接从 git 拉取（每次冷启动较慢）：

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
                "HUAWEICLOUD_ACCESS_KEY": "<你的AK>",
                "HUAWEICLOUD_SECRET_KEY": "<你的SK>",
                "HUAWEICLOUD_REGION": "cn-north-4"
            }
        }
    }
}
```

PyPI 版（发布后）：`args` 改为 `["mcp-huaweicloud-rds-pg"]` 即可（**待发布**）。

## 护栏与保护名单

护栏由 `huaweicloud_mcp_core.build_server` 自动装配，每个工具调用经过：只读检查 →
风险声明校验 → 保护规则（参数级匹配）→ confirm → 执行 → 输出脱敏（不可关）→
JSONL 审计。

**参数级匹配的已知盲区（重要）：** 保护规则的参数级匹配只覆盖工具参数中出现的
资源 ID、名称类参数与显式传入的标签。仅在云侧打了保护标签（或名称与参数不一致）
的资源，第一道防线可能放行。第二道防线弥补：所有变更类工具在执行前会
`assert_not_protected` 用云上真实属性（id/name/tags）再次校验；创建类工具
（create_pg_instance）对拟创建的实例名做名字级校验。此外域特定防线会拒绝绑定
AI 应用（Supabase/GraphRAG 等）的实例的实例级写操作。

**写默认开启建议：** 本服务写操作默认开启（开箱即用）。首次在生产账号运行建议
先只跑只读工具（或临时设 `HUAWEICLOUD_MCP_READ_ONLY=true`），确认清单与保护名单
配置无误后再放开写。

**配置保护名单的两种方式：**

环境变量（简单场景，逗号分隔）：

```bash
export HUAWEICLOUD_MCP_PROTECTED_IDS="instance-id-1,instance-id-2"
export HUAWEICLOUD_MCP_PROTECTED_NAMES="prod-keeper,pg-main"
export HUAWEICLOUD_MCP_PROTECTED_TAGS="protected=true,env=prod"
```

`guardrails.yaml`（复杂规则：按工具/风险/前缀/正则细分动作 block/confirm/warn；
完整样板见 [examples/guardrails.example.yaml](./examples/guardrails.example.yaml)）：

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

## 客户端兼容性

| 客户端 | 接入方式 | 说明 |
|---|---|---|
| Claude Code | stdio（`.mcp.json`） | 用 `uv run --directory ... mcp-huaweicloud-rds-pg`；基线配置见 [examples/client-claude-code.json](./examples/client-claude-code.json) |
| Cursor | stdio（`mcp.json`） | 同上基线；见 [examples/client-cursor.json](./examples/client-cursor.json) |
| Claude Desktop | stdio | 填入 Claude Desktop 的 MCP 配置文件，命令与上同 |
| 通用 MCP 客户端 | stdio 或 streamable-http | HTTP 模式 `uv run mcp-huaweicloud-rds-pg -t streamable-http`（默认 `127.0.0.1:8000`，`/health` 探活，`/mcp` 协议端点） |

## 示例

现成的客户端配置与护栏样板在 [examples/](./examples/) 目录（凭证一律占位符，
永不入库）：

- `client-claude-code.json` / `client-cursor.json` — stdio 基线配置
- `credentials.example.json` — 凭证文件占位模板（0600）
- `guardrails.example.yaml` — block/confirm/warn 三条规则样板

### 自然语言示例

将上述 JSON 配置填入 MCP 客户端并填入凭证，然后自然语言使用：

- "帮我规划一个新 PG 实例" → `plan_pg_instance_creation`（返回基线与决策清单）
- "创建它" → `write_pg_secret_request`（密码）→ `create_pg_instance`（confirm=false
  预览 → confirm=true 提交）
- "实例 123 状态怎么样" → `show_pg_instance` / `show_pg_instance_job`
- "把慢 SQL 拉出来看看，哪些最重" → `analyze_pg_slow_sql`（聚合 Top N）
- "重启 prod-db" → `reboot_pg_instance`（先返回预览，确认后执行）

## IAM 权限建议

- **只读起步（推荐首跑）**：系统策略 `RDS ReadOnlyAccess` + `CES ReadOnlyAccess`
  即可覆盖全部 READ 工具。
- **全量运维**：`RDS Administrator`（或按 Action 细化）+ `CES alarm:put`；
  生产环境建议把 Resource 收敛到具体实例列表。
- 逐工具的 RDS/CES Action 映射表、最小权限策略 JSON 与 403 `DBS.280015`
  处置流程，见 Skill 参考
  [skills/database/rds/huaweicloud-rds-pg-ops/references/iam-policies.md](../../skills/database/rds/huaweicloud-rds-pg-ops/references/iam-policies.md)。

## 测试

```bash
uv run ruff check && uv run mypy && uv run pytest --cov   # cov≥80 门禁
```

## 许可证

MIT
