"""
Winspeed MSSQL — Open WebUI Tool
title: Winspeed MSSQL Query
author: Pragma Technology / Malai Agent
description: Query Winspeed accounting database (read-only). Supports SELECT queries,
             listing tables, and describing columns. Uses MSSQL via pymssql.
required_open_webui_version: 0.4.0
version: 1.0.0
licence: MIT
"""

import os
import json
import subprocess
import sys
from pathlib import Path
from pydantic import BaseModel, Field


class Tools:
    class Valves(BaseModel):
        WINSPEED_SERVER: str = Field(
            default="192.168.30.135", description="MSSQL server hostname or IP"
        )
        WINSPEED_PORT: int = Field(default=1433, description="MSSQL port")
        WINSPEED_USERNAME: str = Field(default="bot01", description="MSSQL username")
        WINSPEED_PASSWORD: str = Field(default="", description="MSSQL password")
        WINSPEED_DATABASE: str = Field(
            default="Winspeed_Pragma2018", description="Database name"
        )
        MAX_ROWS: int = Field(
            default=500, description="Maximum rows to return per query"
        )

    def __init__(self):
        self.valves = self.Valves()

    def _get_connection(self):
        try:
            import pymssql
        except ImportError:
            raise RuntimeError(
                "pymssql is not installed. Run: pip install pymssql"
            )
        return pymssql.connect(
            server=self.valves.WINSPEED_SERVER,
            port=self.valves.WINSPEED_PORT,
            user=self.valves.WINSPEED_USERNAME,
            password=self.valves.WINSPEED_PASSWORD,
            database=self.valves.WINSPEED_DATABASE,
            as_dict=True,
            login_timeout=10,
            charset="TIS-620",
        )

    def _decode_row(self, row: dict) -> dict:
        """Decode TIS-620 bytes in row values to proper UTF-8 strings."""
        result = {}
        for k, v in row.items():
            if isinstance(v, bytes):
                try:
                    result[k] = v.decode("tis-620")
                except Exception:
                    result[k] = v.decode("utf-8", errors="replace")
            else:
                result[k] = v
        return result

    def query_winspeed(self, sql: str) -> str:
        """
        Run a read-only SELECT query against the Winspeed MSSQL database.
        Returns results as a JSON string. Only SELECT statements are allowed.

        :param sql: SQL SELECT query to execute (e.g. "SELECT TOP 10 * FROM SOInvHD")
        :return: JSON array of result rows, or an error message string
        """
        sql_stripped = sql.strip().upper()
        forbidden = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "EXEC", "TRUNCATE"]
        if not sql_stripped.startswith("SELECT") and not sql_stripped.startswith("WITH"):
            return "Error: Only SELECT (or WITH ... SELECT) queries are allowed."
        for word in forbidden:
            if word in sql_stripped:
                return f"Error: {word} statements are not allowed. Read-only access only."

        try:
            conn = self._get_connection()
            cur = conn.cursor()
            cur.execute(sql)
            rows = cur.fetchmany(self.valves.MAX_ROWS)
            conn.close()
            decoded = [self._decode_row(r) for r in rows]
            return json.dumps(decoded, default=str, ensure_ascii=False, indent=2)
        except Exception as e:
            return f"Error: {e}"

    def list_tables(self) -> str:
        """
        List all tables and views in the Winspeed database.

        :return: JSON array of {TABLE_NAME, TABLE_TYPE} objects
        """
        sql = """
        SELECT TABLE_NAME, TABLE_TYPE
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_TYPE IN ('BASE TABLE','VIEW')
        ORDER BY TABLE_TYPE, TABLE_NAME
        """
        try:
            conn = self._get_connection()
            cur = conn.cursor()
            cur.execute(sql)
            rows = cur.fetchmany(2000)
            conn.close()
            return json.dumps(rows, default=str, ensure_ascii=False, indent=2)
        except Exception as e:
            return f"Error: {e}"

    def describe_table(self, table_name: str) -> str:
        """
        Describe columns of a given table in the Winspeed database.

        :param table_name: Name of the table to describe (e.g. "SOInvHD")
        :return: JSON array of column definitions
        """
        sql = f"""
        SELECT COLUMN_NAME, DATA_TYPE, CHARACTER_MAXIMUM_LENGTH,
               IS_NULLABLE, COLUMN_DEFAULT
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = '{table_name.replace("'", "''")}'
        ORDER BY ORDINAL_POSITION
        """
        try:
            conn = self._get_connection()
            cur = conn.cursor()
            cur.execute(sql)
            rows = cur.fetchmany(500)
            conn.close()
            return json.dumps(rows, default=str, ensure_ascii=False, indent=2)
        except Exception as e:
            return f"Error: {e}"
