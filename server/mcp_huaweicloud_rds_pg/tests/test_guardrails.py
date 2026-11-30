# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Guardrail rule hit tests (warn / confirm / block actions) and the
create-path name-level second defense line (P0-4).

Spec: 07-testing §7.5 - block/confirm/warn rule classes each need a hit test.
The rules are injected through a temporary guardrails.yaml loaded via
HUAWEICLOUD_MCP_GUARDRAILS_CONFIG (the production loading path), then the
middleware is exercised directly at the tools/call boundary.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from huaweicloud_mcp_core.errors import McpToolError
from huaweicloud_mcp_core.guardrails.middleware import GuardrailsMiddleware
from huaweicloud_mcp_core.guardrails.rules import load_rules
from huaweicloud_mcp_core.security import get_tool_risk

import mcp_huaweicloud_rds_pg.server  # noqa: F401  (import registers all tools)
from conftest import FakeSdkRdsClient
from mcp_huaweicloud_rds_pg.service.create_service import CreationService
from mcp_huaweicloud_rds_pg.service.plans import PlanStore

_RULES_YAML = """
rules:
  - id: warn-prod-prefix
    action: warn
    message: "Instance name looks production-like"
    match:
      resources:
        name_patterns: ["^prod-"]
  - id: confirm-expensive
    action: confirm
    message: "Expensive operation on this resource needs confirmation"
    match:
      resources:
        ids: ["inst-expensive"]
"""


@pytest.fixture
def rules_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "guardrails.yaml"
    path.write_text(_RULES_YAML)
    monkeypatch.setenv("HUAWEICLOUD_MCP_GUARDRAILS_CONFIG", str(path))
    return path


def _middleware() -> GuardrailsMiddleware:
    """Middleware with rules loaded from the env-configured YAML file."""
    return GuardrailsMiddleware(rules=load_rules())


def _pre_check(
    mw: GuardrailsMiddleware, tool: str, arguments: dict[str, Any]
) -> tuple[str, list[Any]] | None:
    return mw._pre_check(tool, get_tool_risk(tool), arguments)


# ---------------------------------------------------------------------------
# warn rule: hits inject a warnings payload into the (masked) result
# ---------------------------------------------------------------------------


async def test_warn_rule_hit_injects_warnings(
    rules_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mw = _middleware()
    # show_pg_instance is READ; the warn rule matches a name-like parameter.
    arguments = {"instance_id": "inst-1", "name": "prod-db-1"}
    pre = _pre_check(mw, "show_pg_instance", arguments)
    assert pre is not None
    action, hits = pre
    assert action == "warn"
    assert [h.rule.id for h in hits] == ["warn-prod-prefix"]

    # The middleware post-processing injects warnings into dict results.
    out = mw._post_process({"ok": True}, hits)
    assert out is not None
    warnings = out.get("warnings")
    assert warnings, "warn hit must inject a warnings list"
    assert any(
        w.get("rule_id") == "warn-prod-prefix" for w in warnings if isinstance(w, dict)
    ), warnings


async def test_warn_rule_miss_leaves_result_untouched(
    rules_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mw = _middleware()
    pre = _pre_check(mw, "show_pg_instance", {"instance_id": "inst-1"})
    assert pre is None
    out = mw._post_process({"ok": True}, [])
    assert out == {"ok": True}


# ---------------------------------------------------------------------------
# confirm rule: hits upgrade to confirmation_required (tool supports confirm)
# ---------------------------------------------------------------------------


async def test_confirm_rule_hit_upgrades_to_confirmation(
    rules_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mw = _middleware()
    # reboot_pg_instance supports confirm; the rule matches the id argument.
    pre = _pre_check(
        mw, "reboot_pg_instance", {"instance_id": "inst-expensive", "confirm": False}
    )
    assert pre is not None
    action, hits = pre
    assert action == "confirm"
    assert [h.rule.id for h in hits] == ["confirm-expensive"]


async def test_confirm_rule_passes_when_confirm_true(
    rules_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mw = _middleware()
    # confirm=true in the arguments satisfies the rule -> no pre-check hit.
    pre = _pre_check(
        mw, "reboot_pg_instance", {"instance_id": "inst-expensive", "confirm": True}
    )
    assert pre is None


async def test_block_rule_from_env_names(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Block action via env list (the HUAWEICLOUD_MCP_PROTECTED_* channel)."""
    monkeypatch.setenv("HUAWEICLOUD_MCP_PROTECTED_NAMES", "prod-keeper")
    mw = GuardrailsMiddleware(rules=load_rules())
    pre = _pre_check(
        mw, "reboot_pg_instance", {"instance_id": "inst-1", "name": "prod-keeper"}
    )
    assert pre is not None
    action, hits = pre
    assert action == "block"
    assert hits[0].rule.id == "env-protected-names"


# ---------------------------------------------------------------------------
# P0-4: create second defense line - name-level protection on submit
# ---------------------------------------------------------------------------


def _write_secret_request(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    """Create a 0600 request file and return its absolute path."""
    from mcp_huaweicloud_rds_pg.service.request_refs import write_request

    monkeypatch.setenv("HUAWEICLOUD_MCP_RDS_PG_REQUESTS_DIR", str(tmp_path / "req"))
    return str(write_request({"password": "Sup3r-secret"})["request_ref"])


async def test_create_name_hit_protection_blocks_submit(
    tmp_path: Path,
    fake_client: FakeSdkRdsClient,
    plans: PlanStore,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("HUAWEICLOUD_MCP_RDS_PG_ENABLE_WRITES", "true")
    monkeypatch.setenv("HUAWEICLOUD_MCP_PROTECTED_NAMES", "prod-keeper")
    password_ref = _write_secret_request(tmp_path, monkeypatch)

    service = CreationService(client=fake_client, plans=plans)
    preview = await service.create_instance(
        name="prod-keeper",
        flavor_ref="rds.pg.n1.large.2.ha",
        volume_type="CLOUDSSD",
        volume_size=40,
        admin_password_ref=password_ref,
        version="16",
        availability_zone="cn-north-4a,cn-north-4g",
        confirm=False,
    )
    assert preview["status"] == "confirmation_required"

    with pytest.raises(McpToolError) as excinfo:
        await service.create_instance(
            name="prod-keeper",
            flavor_ref="rds.pg.n1.large.2.ha",
            volume_type="CLOUDSSD",
            volume_size=40,
            admin_password_ref=password_ref,
            version="16",
            availability_zone="cn-north-4a,cn-north-4g",
            confirm=True,
            plan_id=preview["plan_id"],
        )
    assert excinfo.value.code == "MCP_GUARDRAIL_BLOCKED"
    assert "prod-keeper" in excinfo.value.message or "protected" in excinfo.value.message.lower()
    # No cloud create call may have leaked.
    assert all(c[0] != "create_instance" for c in fake_client.calls)
    # The plan is not consumed by the blocked submit.
    assert plans.record(preview["plan_id"])["state"] == "prepared"


async def test_create_normal_name_still_works(
    tmp_path: Path,
    fake_client: FakeSdkRdsClient,
    plans: PlanStore,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("HUAWEICLOUD_MCP_RDS_PG_ENABLE_WRITES", "true")
    monkeypatch.setenv("HUAWEICLOUD_MCP_PROTECTED_NAMES", "prod-keeper")
    password_ref = _write_secret_request(tmp_path, monkeypatch)

    async def fake_create(*, body: dict[str, Any]) -> dict[str, Any]:
        fake_client.calls.append(("create_instance", body))
        return {"job_id": "job-create-1"}

    fake_client.create_instance = fake_create  # type: ignore[method-assign]
    service = CreationService(client=fake_client, plans=plans)
    preview = await service.create_instance(
        name="pg-dev-1",
        flavor_ref="rds.pg.n1.large.2.ha",
        volume_type="CLOUDSSD",
        volume_size=40,
        admin_password_ref=password_ref,
        version="16",
        availability_zone="cn-north-4a,cn-north-4g",
        confirm=False,
    )
    result = await service.create_instance(
        name="pg-dev-1",
        flavor_ref="rds.pg.n1.large.2.ha",
        volume_type="CLOUDSSD",
        volume_size=40,
        admin_password_ref=password_ref,
        version="16",
        availability_zone="cn-north-4a,cn-north-4g",
        confirm=True,
        plan_id=preview["plan_id"],
    )
    assert result["status"] == "submitted"


# ---------------------------------------------------------------------------
# P1-9: apply_pg_configuration batch hard limits (empty list, >100)
# ---------------------------------------------------------------------------


async def test_apply_configuration_empty_list_rejected(
    fake_client: FakeSdkRdsClient, plans: PlanStore
) -> None:
    from mcp_huaweicloud_rds_pg.service.m3_service import ParamService

    service = ParamService(client=fake_client, plans=plans)
    with pytest.raises(McpToolError) as excinfo:
        await service.apply_configuration(
            config_id="cfg-1", instance_ids=[], confirm=False, plan_id=None
        )
    assert excinfo.value.code == "MCP_INVALID_ARGS"
    assert "at least one" in excinfo.value.message


async def test_apply_configuration_over_100_rejected(
    fake_client: FakeSdkRdsClient, plans: PlanStore
) -> None:
    from mcp_huaweicloud_rds_pg.service.m3_service import ParamService

    ids = [f"inst-{i}" for i in range(101)]
    service = ParamService(client=fake_client, plans=plans)
    with pytest.raises(McpToolError) as excinfo:
        await service.apply_configuration(
            config_id="cfg-1", instance_ids=ids, confirm=False, plan_id=None
        )
    assert excinfo.value.code == "MCP_INVALID_ARGS"
    assert "100" in excinfo.value.message
