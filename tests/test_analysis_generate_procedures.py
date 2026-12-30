"""generate for stored procedures: they go into a type: db adapter."""

from __future__ import annotations

from pathlib import Path

import pytest

from legacy2mcp.analysis.generate import GenerateError, build_config
from legacy2mcp.analysis.pipeline import run_analysis

FIXTURES = Path(__file__).parent / "fixtures" / "analyze"


def _adapters(result) -> dict:
    return {a["type"]: a["config"] for a in result.config["adapters"]}


def test_procedures_only_writes_just_a_db_adapter():
    result = build_config(run_analysis(FIXTURES / "tsql_payroll"))

    adapters = _adapters(result)
    assert list(adapters) == ["db"]
    assert adapters["db"]["dialect"] == "mssql"
    assert adapters["db"]["dsn_env"] == "LEGACY2MCP_DB_DSN"
    assert {p["name"] for p in adapters["db"]["procedures"]} == {"fn_NetPay", "usp_GetPayslip"}
    assert not any("base_url" in todo for todo in result.todos)


@pytest.mark.parametrize("allow_writes", [False, True])
def test_write_procedures_follow_allow_writes(allow_writes):
    analysis = run_analysis(FIXTURES / "tsql_payroll")

    result = build_config(analysis, flows=["dbo_usp_run_payroll"], allow_writes=allow_writes)

    db = _adapters(result)["db"]
    assert db["allow_write_operations"] is allow_writes
    assert db["procedures"] == [{"name": "usp_RunPayroll", "schema": "dbo", "read_only": False}]


def test_mixed_selection_writes_both_adapters(tmp_path):
    (tmp_path / "app.py").write_text(
        "from flask import Flask\napp = Flask(__name__)\n\n"
        "@app.get('/orders')\ndef list_orders():\n    return []\n",
        encoding="utf-8",
    )
    procedure = FIXTURES / "tsql_payroll" / "procedures" / "usp_GetPayslip.sql"
    (tmp_path / "usp_GetPayslip.sql").write_text(procedure.read_text(encoding="utf-8"), encoding="utf-8")

    result = build_config(run_analysis(tmp_path))

    assert set(_adapters(result)) == {"rest", "db"}
    ids = [a["id"] for a in result.config["adapters"]]
    assert len(set(ids)) == 2


def test_standalone_oracle_procedure_uses_the_oracle_dialect(tmp_path):
    (tmp_path / "get_total.sql").write_text(
        "CREATE OR REPLACE PROCEDURE get_total IS\n  n NUMBER;\n"
        "BEGIN\n  SELECT COUNT(*) INTO n FROM invoices;\nEND get_total;\n/\n",
        encoding="utf-8",
    )

    result = build_config(run_analysis(tmp_path))

    db = _adapters(result)["db"]
    assert db["dialect"] == "oracle"
    assert db["procedures"] == [{"name": "get_total", "read_only": True}]


def test_packaged_oracle_procedures_are_skipped():
    analysis = run_analysis(FIXTURES / "plsql_billing")

    with pytest.raises(GenerateError, match="billing.get_balance"):
        build_config(analysis, flows=["billing_get_balance"])