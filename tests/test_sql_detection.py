"""Regression tests for content-based SQL dialect detection."""

from pathlib import Path

import pytest

from legacy2mcp.analysis.pipeline import run_analysis
from legacy2mcp.analysis.sql_detection import is_oracle_sql, is_tsql, sql_language
from legacy2mcp.analysis.walk import walk

FIXTURES = Path(__file__).parent / "fixtures" / "analyze"


@pytest.mark.parametrize(
    "source",
    [
        "CREATE OR REPLACE PACKAGE billing AS END billing;",
        "CREATE PROCEDURE p AS BEGIN NULL; END;\n/",
        "BEGIN DBMS_JOB.SUBMIT(1); END;",
        "BEGIN ORDS.DEFINE_MODULE('billing', '/billing/'); END;",
        "BEGIN UTL_HTTP.REQUEST('example'); END;",
        "BEGIN NULL; END;\n/",
    ],
)
def test_detects_oracle_sql(source):
    assert is_oracle_sql(source)


@pytest.mark.parametrize(
    "source",
    [
        "CREATE FUNCTION f() RETURNS int AS $$ "
        "BEGIN RETURN 1; END; $$ LANGUAGE plpgsql;",
        "CREATE PROCEDURE p AS BEGIN SELECT 1; END;\nGO",
        "DELIMITER //\nCREATE PROCEDURE p() BEGIN SELECT 1; END//",
        "SELECT * FROM customers;",
        "-- DBMS_JOB.SUBMIT(1);\nSELECT 1;",
        "/* CREATE PACKAGE billing AS */ SELECT 1;",
        "SELECT 'CREATE PACKAGE billing';",
        "SELECT q'[it's DBMS_JOB.SUBMIT(1)]' FROM dual;",
        "SELECT nq'{it's ORDS.DEFINE_MODULE(1)}' FROM dual;",
        "SELECT $tag$ UTL_HTTP.REQUEST(1) $tag$;",
        "SELECT $a$ $b$ UTL_HTTP.REQUEST(1) $a$;",
        "",
    ],
)
def test_rejects_non_oracle_sql(source):
    assert not is_oracle_sql(source)


@pytest.mark.parametrize(
    "source",
    [
        "CREATE PROCEDURE p AS SELECT 1\nGO",
        "SELECT 1\n  go 5  \nSELECT 2",
        "SET NOCOUNT ON; SELECT 1;",
        "SELECT * FROM dbo.Orders;",
        "SELECT * FROM [dbo].[Orders];",
        "SELECT [Bob's id] FROM dbo.Orders;",
        "CREATE OR ALTER VIEW v AS SELECT 1 AS a;",
        "CREATE PROC sales.close_order @id INT AS SELECT 1;",
        "CREATE FUNCTION f(@id INT) RETURNS INT BEGIN RETURN 1 END",
        "DECLARE @id INT = 1;",
        "BEGIN TRY SELECT 1 END TRY BEGIN CATCH THROW END CATCH",
        "EXEC sp_add_jobstep @job_name = N'x';",
    ],
)
def test_detects_tsql(source):
    assert is_tsql(source)
    assert sql_language(source) == "tsql"


@pytest.mark.parametrize(
    "source",
    [
        # No T-SQL signal
        "SELECT * FROM customers;",
        "CREATE PROCEDURE p AS BEGIN SELECT 1; END;",
        "-- GO\nSELECT 'dbo.orders', \"dbo.x\";",
        "/*\nGO\n*/ SELECT 1;",
        "",
        # A T-SQL signal next to another dialect's syntax
        "CREATE OR REPLACE FUNCTION dbo.f() RETURNS int AS $$ SELECT 1 $$ LANGUAGE sql;",
        "SELECT * FROM `dbo`.`orders`; SELECT * FROM dbo.orders;",
        "DELIMITER //\nCREATE PROCEDURE dbo.p() BEGIN SELECT 1; END//",
        "CREATE TABLE dbo.t (id INT AUTO_INCREMENT);",
        "CREATE PROCEDURE dbo.p AS v VARCHAR2(10); BEGIN v := 'x'; END;",
        "BEGIN EXECUTE IMMEDIATE 'DROP TABLE dbo.t'; END;",
        "CREATE PACKAGE billing AS END billing;\nGO",
    ],
)
def test_rejects_non_tsql(source):
    assert not is_tsql(source)


@pytest.mark.parametrize("extension", [".pks", ".pkb", ".prc", ".fnc"])
def test_explicit_plsql_extensions(tmp_path, extension):
    path = tmp_path / f"billing{extension}"
    path.write_text("invalid source", encoding="utf-8")

    result = walk(tmp_path)

    assert len(result.files) == 1
    assert result.files[0].language == "plsql"


def test_other_dialects_are_skipped_and_counted(tmp_path):
    sources = {
        "postgres.sql": (
            "CREATE FUNCTION f() RETURNS int AS $$ "
            "BEGIN RETURN 1; END; $$ LANGUAGE plpgsql;"
        ),
        "mysql.sql": (
            "DELIMITER //\nCREATE PROCEDURE p() "
            "BEGIN SELECT 1; END//"
        ),
        "ordinary.sql": "SELECT * FROM customers;",
    }

    for name, source in sources.items():
        (tmp_path / name).write_text(source, encoding="utf-8")

    result = run_analysis(tmp_path)

    assert result.scan.included_files == 0
    assert not result.modules
    assert not result.entry_points
    assert not result.flows
    assert not result.scan.notes
    assert result.scan.excluded == {"sql_dialect": 3}
    assert "plsql" not in result.summary.frameworks


def test_mixed_sql_repository(tmp_path):
    (tmp_path / "oracle.sql").write_text(
        "CREATE PROCEDURE billing AS BEGIN NULL; END;\n/",
        encoding="utf-8",
    )
    (tmp_path / "postgres.sql").write_text(
        "CREATE FUNCTION f() RETURNS int AS $$ "
        "BEGIN RETURN 1; END; $$ LANGUAGE plpgsql;",
        encoding="utf-8",
    )

    result = run_analysis(tmp_path)

    assert result.scan.included_files == 1
    assert len(result.modules) == 1
    assert result.modules[0].path == "oracle.sql"
    assert result.modules[0].parse_error is None
    assert len(result.entry_points) == 1
    assert result.entry_points[0].kind == "stored_procedure"
    assert "plsql" in result.summary.frameworks


def test_plsql_and_tsql_files_are_each_claimed_once(tmp_path):
    (tmp_path / "oracle.sql").write_text(
        "CREATE PROCEDURE billing AS BEGIN DELETE FROM invoices; END;\n/",
        encoding="utf-8",
    )
    (tmp_path / "server.sql").write_text(
        "CREATE PROCEDURE dbo.Billing AS BEGIN DELETE FROM dbo.Invoices; END;\nGO",
        encoding="utf-8",
    )

    result = run_analysis(tmp_path)

    assert [(m.path, m.language, m.parse_error) for m in result.modules] == [
        ("oracle.sql", "plsql", None),
        ("server.sql", "tsql", None),
    ]
    assert sorted((e.file, e.framework, e.name) for e in result.entry_points) == [
        ("oracle.sql", "plsql", "billing"),
        ("server.sql", "tsql", "dbo.Billing"),
    ]
    assert result.scan.excluded == {}


@pytest.mark.parametrize(
    ("project", "language"),
    [("plsql_billing", "plsql"), ("tsql_payroll", "tsql")],
)
def test_fixture_apps_are_read_as_one_dialect(project, language):
    assert {f.language for f in walk(FIXTURES / project).files} == {language}


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig", "utf-16", "cp1252"])
def test_files_saved_by_management_studio(tmp_path, encoding):
    (tmp_path / "script.sql").write_bytes(
        "CREATE PROC p AS\r\nDELETE FROM Gehälter\r\nGO\r\n".encode(encoding)
    )

    result = run_analysis(tmp_path)

    (function,) = result.modules[0].functions
    assert [(e.detail, e.line) for e in function.side_effects] == [("Gehälter", 2)]


def test_comment_only_sql_is_skipped(tmp_path):
    (tmp_path / "example.sql").write_text(
        "-- Oracle SQL",
        encoding="utf-8",
    )

    result = walk(tmp_path)

    assert not result.files
