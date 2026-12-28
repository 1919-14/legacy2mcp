"""Conservative identification of Oracle PL/SQL and T-SQL in generic SQL files."""

from __future__ import annotations

import re

_NON_CODE = re.compile(
    r"--[^\n]*"
    r"|/\*[\s\S]*?\*/"
    r"|(?P<dollar>\$(?:[a-zA-Z_][a-zA-Z_0-9]*)?\$)"
    r"[\s\S]*?(?P=dollar)"
    r"|(?<![\w$#])(?:nq|q)'(?:"
    r"\[[\s\S]*?\]'"
    r"|\{[\s\S]*?\}'"
    r"|\([\s\S]*?\)'"
    r"|<[\s\S]*?>'"
    r"|(?P<delimiter>[^\s\[\{\(<])"
    r"[\s\S]*?(?P=delimiter)'"
    r")"
    r"|'(?:''|[^'])*'"
    r'|"(?:""|[^"])*"',
    re.IGNORECASE,
)


_PACKAGE = re.compile(
    r"\bcreate\s+(?:or\s+replace\s+)?"
    r"(?:(?:non)?editionable\s+)?package\b",
    re.IGNORECASE,
)

_ORACLE_CALL = re.compile(
    r"\b(?:dbms_[a-z0-9_]+|utl_[a-z0-9_]+|ords|apex_mail)"
    r"\s*\.\s*[a-z_][a-z0-9_]*\s*\(",
    re.IGNORECASE,
)

_BLOCK = re.compile(
    r"\b(?:begin|declare)\b",
    re.IGNORECASE,
)

_BLOCK_END = re.compile(
    r"\bend(?:\s+[a-z_][a-z0-9_$#]*)?\s*;"
    r"\s*^[ \t]*/[ \t]*$",
    re.IGNORECASE | re.MULTILINE,
)

_OTHER_DIALECT = re.compile(
    r"\blanguage\s+(?:plpgsql|plpython\w*|sql)\b"
    r"|^[ \t]*go(?:[ \t]+\d+)?[ \t]*$"
    r"|^[ \t]*delimiter\b",
    re.IGNORECASE | re.MULTILINE,
)


def _mask_non_code(match: re.Match[str]) -> str:
    """Hide comments and literals while preserving line boundaries."""
    return "".join(
        "\n" if character == "\n" else " "
        for character in match.group()
    )


def is_oracle_sql(text: str) -> bool:
    """Return whether SQL contains recognizable Oracle-specific syntax."""
    code = _NON_CODE.sub(_mask_non_code, text)

    if _OTHER_DIALECT.search(code):
        return False

    if _PACKAGE.search(code):
        return True

    if _ORACLE_CALL.search(code):
        return True

    return bool(
        _BLOCK.search(code) and _BLOCK_END.search(code)
    )


# [name] is a quoted name, and [Bob's orders] must not open a string.
_TSQL_NON_CODE = re.compile(
    r"--[^\n]*"
    r"|/\*(?:[\s\S]*?\*/|[\s\S]*)"
    r"|'(?:''|[^'])*'"
    r'|"(?:""|[^"])*"'
    r"|\[(?!dbo\])[^\[\]\n]*\]",
    re.IGNORECASE,
)

_TSQL = re.compile(
    r"^[ \t]*go(?:[ \t]+\d+)?[ \t]*$"
    r"|\bset\s+(?:nocount|xact_abort|ansi_nulls|quoted_identifier)\s+(?:on|off)\b"
    r"|\bdbo\]?\s*\."
    r"|\bcreate\s+or\s+alter\b"
    r"|\b(?:proc|procedure|function)\s+[^\s(]+\s*\(?\s*@\w"
    r"|\bdeclare\s+@\w"
    r"|\bbegin\s+(?:try|catch)\b"
    r"|@@(?:rowcount|trancount|fetch_status|error)\b"
    r"|\b(?:sp_executesql|xp_cmdshell|sp_add_jobstep|sp_send_dbmail)\b",
    re.IGNORECASE | re.MULTILINE,
)

_NOT_TSQL = re.compile(
    r"\blanguage\s+'?(?:plpgsql|plpython\w*|sql)\b"
    r"|\$(?:[a-z_]\w*)?\$"
    r"|^[ \t]*delimiter[ \t]+[^\s\w]"
    r"|\bcreate\s+or\s+replace\b"
    r"|\bexecute\s+immediate\b"
    r"|\bvarchar2\b"
    r"|\bauto_increment\b"
    r"|:="
    r"|`",
    re.IGNORECASE | re.MULTILINE,
)


def is_tsql(text: str) -> bool:
    """Return whether SQL contains T-SQL syntax and none from another dialect."""
    code = _TSQL_NON_CODE.sub(_mask_non_code, text)

    return bool(_TSQL.search(code)) and not (
        _NOT_TSQL.search(code)
        or _PACKAGE.search(code)
        or _ORACLE_CALL.search(code)
    )


def sql_language(text: str) -> str | None:
    """The analyzer language of a `.sql` file, or None for any other dialect."""
    text = text.replace("\r\n", "\n")

    if is_oracle_sql(text):
        return "plsql"

    return "tsql" if is_tsql(text) else None
