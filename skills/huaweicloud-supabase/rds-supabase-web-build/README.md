# rds-supabase-web-build · RDS Supabase 全栈开发编排技能

用户以单句自然语言需求（如"创建一个网站"）触发，AI Agent 完成 RDS Supabase 上从需求到上线的完整链路：需求澄清与设计、后端声明式配置（DDL/GRANT/RLS/RPC）生成部署、前端代码生成、本地测试验证、OBS+CDN 全托管、端到端上线验收与生命周期管理（更新/回滚/下线/密钥轮换）。本技能是厚工作流编排者——九步状态机、通过条件、失败处置、断点续作；各环节深度内容由六个专项技能承载，仅执行路由，不复制内容。

执行逻辑见 [SKILL.md](SKILL.md)。

## 整体交互链路框架图

![RDS Supabase 全栈开发编排 · 交互链路框架图](assets/framework.svg)

五区带自上而下：编排条（web-build + webapp.json 状态机）→ 步骤一–九流水线 → 步骤路由卡（技能/双 MCP）→ 云资源底座（RDS Supabase 实例 + OBS/CDN）→ 终端用户运行态链路。

## 安装

快速安装（**含全部配套技能，`skills/huaweicloud-supabase/` 下七技能必须一次装齐，缺一不可**）：

```bash
npx skills add huaweicloud/rds-supabase-fullstack \
  --skill rds-supabase-web-build --skill huawei-cloud-rds-supabase-mgr --skill huawei-cloud-rds-supabase \
  --skill huawei-cloud-rds-supabase-usage --skill rds-supabase-frontend \
  --skill huawei-cloud-rds-supabase-best-practices --skill rds-supabase-function-graph \
  -a <宿主> -y
```

（Node.js ≥ 22.20；详见 [INSTALL.md](INSTALL.md)）

## MCP 安装来源（工作流动态安装时使用；唯一允许的完整 URL）

两台 MCP 不在安装阶段出现，由技能工作流按需动态安装（管理面 → 步骤三、数据面 → 步骤四）。动态安装时可直接复制使用，本地未克隆仓库也不必搜索。**注册位置强约束**：动态安装后只注册进**当前项目的项目级 MCP 配置**（Claude Code `.mcp.json`、CodeArts `.codeartsdoer/`、opencode `opencode.json`；禁止一切用户级/系统级位置）：

| MCP | 入口脚本 | README（完整 URL） |
|---|---|---|
| 管理面（步骤三启动） | `mcp-huaweicloud-rds-supabase-mgr` | https://github.com/huaweicloud/rds-supabase-fullstack/blob/main/server/mcp_huaweicloud_rds_supabase_mgr/README.md |
| 数据面（步骤四动态安装） | `mcp-huaweicloud-rds-supabase` | https://github.com/huaweicloud/rds-supabase-fullstack/blob/main/server/mcp_huaweicloud_rds_supabase/README.md |

```bash
# 管理面（步骤三启动）
uv run --directory server/mcp_huaweicloud_rds_supabase_mgr mcp-huaweicloud-rds-supabase-mgr
# 数据面（步骤四动态安装，实例凭据就绪后）
uv run --directory server/mcp_huaweicloud_rds_supabase mcp-huaweicloud-rds-supabase
```

本地已克隆仓库时可用 `uv run --directory server/<目录> <入口脚本>` 等价替代；PyPI 安装可按需 pin 版本（如 `uv run --directory server/mcp_huaweicloud_rds_supabase_mgr mcp-huaweicloud-rds-supabase-mgr@0.4.0`）。**技能目录里没有 `server/` 子目录属预期行为**——服务器不在技能包内，所有仓内路径引用均应以上表 URL 为准；两个规范包全名之外的近名第三方包禁止安装。

## 价值对比

建站模式价值对比（传统自行搭建 vs 全托管；演示材料，不参与技能运行）见 [showcase.md](showcase.md)。

## 许可

MIT（见 [LICENSE.txt](LICENSE.txt)）
