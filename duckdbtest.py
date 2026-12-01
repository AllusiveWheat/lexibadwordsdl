import json
import os
from itertools import batched
from pathlib import Path

import duckdb
from dotenv import dotenv_values
from psycopg2.extras import Json


def _literal(value):
    if isinstance(value, Json):
        value = value.dumps(value.adapted)
    return str(duckdb.ConstantExpression(value))


def _query_parts(sql):
    """Split at positional parameters, keeping quoted text and comments intact."""
    source = sql.encode()
    # DuckDB's tokenizer reports UTF-8 byte offsets. Keep them valid for %s.
    tokens = duckdb.tokenize(sql.replace("%s", "? "))
    start = 0
    for offset, kind in tokens:
        if kind != duckdb.token_type.operator:
            continue
        if source.startswith(b"%s", offset):
            size = 2
        elif source.startswith(b"?", offset):
            size = 1
        else:
            continue
        yield source[start:offset].decode()
        start = offset + size
    yield source[start:].decode()


class querywrapper:
    def __init__(self):
        uri = os.getenv("DUCKDB_URI", "quack:duckdb")
        token = os.getenv("DUCKDB_AUTH_TOKEN")
        if token is None:
            token = dotenv_values(Path(__file__).with_name(".env"))["DUCKDB_AUTH_TOKEN"]

        self.conn = duckdb.connect()
        self.c = self.conn
        self._in_transaction = False
        try:
            self.conn.execute("CREATE SECRET (TYPE quack, TOKEN ?, SCOPE ?)", [token, uri])
            self.conn.execute(f"ATTACH {_literal(uri)} AS remote (DISABLE_SSL true)")
            self.conn.execute("CONNECT remote")
        except BaseException:
            self.cleanup()
            raise

    def __enter__(self):
        return self

    def execute(self, sql, params=None):
        if params is not None:
            # CONNECT routes SQL text to Quack. Render each argument with DuckDB's
            # own typed literal writer because the remote rejects prepared parameters.
            first, *rest = _query_parts(sql)
            sql = first + "".join(
                f" ({_literal(value)}) {part}"
                for value, part in zip(params, rest, strict=True)
            )
        if not self._in_transaction:
            self.conn.execute("BEGIN")
            self._in_transaction = True
        self.c.execute(sql)

    def execute_values(self, sql, rows, page_size=500):
        before, after = _query_parts(sql)
        for page in batched(rows, page_size):
            values = ", ".join(
                "(" + ", ".join(_literal(value) for value in row) + ")" for row in page
            )
            self.execute(before + values + after)

    def _json_columns(self):
        return [i for i, column in enumerate(self.c.description) if str(column[1]) == "JSON"]

    @staticmethod
    def _decode_row(row, columns):
        values = list(row)
        for i in columns:
            if values[i] is not None:
                values[i] = json.loads(values[i])
        return tuple(values)

    def fetchall(self):
        columns = self._json_columns()
        rows = self.c.fetchall()
        return [self._decode_row(row, columns) for row in rows] if columns else rows

    def fetchone(self):
        columns = self._json_columns()
        row = self.c.fetchone()
        return self._decode_row(row, columns) if columns and row is not None else row

    def commit(self):
        if self._in_transaction:
            self.conn.execute("COMMIT")
            self._in_transaction = False

    def rollback(self):
        if self._in_transaction:
            self.conn.execute("ROLLBACK")
            self._in_transaction = False

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type is None:
                self.commit()
            else:
                self.rollback()
        finally:
            self.cleanup()

    def cleanup(self):
        self.conn.close()


def init():
    with querywrapper() as query:
        query.execute(
            """
            CREATE TABLE IF NOT EXISTS match (
                match_id INTEGER,
                game_mode TEXT,
                game_mode_id INTEGER,
                game_build INTEGER,
                duration_s INTEGER,
                match_mode TEXT,
                match_mode_id INTEGER,
                outcome TEXT,
                outcome_id INTEGER,
                players JSON,
                account_ids INTEGER[],
                teams JSON,
                unix INTEGER,
                winning_team INTEGER,
                parsedcorrectly BOOLEAN,
                PRIMARY KEY (match_id)
            )
            """
        )
        query.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                assists JSON,
                killer_account_id INTEGER,
                killer_class_id INTEGER,
                killer_entity_class TEXT,
                killer_ability_id BIGINT,
                game_time INTEGER,
                first_blood BOOLEAN,
                match_id INTEGER,
                type TEXT,
                victim_account_id INTEGER,
                victim_class_id INTEGER,
                victim_entity_class TEXT,
                event_number INTEGER,
                PRIMARY KEY(match_id, event_number)
            )
            """
        )
        query.execute(
            """
            CREATE TABLE IF NOT EXISTS chat (
                game_time INTEGER,
                all_chat BOOLEAN,
                account_id INTEGER,
                kills INTEGER,
                deaths INTEGER,
                assists INTEGER,
                souls INTEGER,
                text TEXT,
                match_id INTEGER,
                chat_number INTEGER,
                PRIMARY KEY(match_id, chat_number)
            )
            """
        )
        query.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                game_time INTEGER,
                imbuedability BIGINT[],
                account_id INTEGER,
                kills INTEGER,
                deaths INTEGER,
                assists INTEGER,
                souls INTEGER,
                tick INTEGER,
                match_id INTEGER,
                item_number INTEGER,
                item BIGINT,
                bought BOOLEAN,
                PRIMARY KEY(match_id, item_number)
            )
            """
        )
        query.execute(
            """
            CREATE TABLE IF NOT EXISTS players (
                match_ids INTEGER[],
                account_id INTEGER,
                profileurl TEXT,
                avatar TEXT,
                last_updated INTEGER,
                personaname TEXT,
                PRIMARY KEY (account_id)
            )
            """
        )
        query.execute(
            """
            CREATE TABLE IF NOT EXISTS playermatches (
                match_id INTEGER,
                account_id INTEGER,
                PRIMARY KEY (account_id,match_id)
            )
            """
        )
        query.execute(
            """
            CREATE TABLE IF NOT EXISTS aliases (
                last_match_id INTEGER,
                first_match_id INTEGER,
                account_id INTEGER,
                personaname TEXT,
                PRIMARY KEY (account_id,personaname)
            )
            """
        )
        query.execute("ALTER TABLE chat ADD COLUMN IF NOT EXISTS tick INTEGER")
        query.execute("ALTER TABLE events ADD COLUMN IF NOT EXISTS tick INTEGER")
        query.execute("CREATE INDEX IF NOT EXISTS idx_events_killer_account_id ON events (killer_account_id)")
        query.execute("CREATE INDEX IF NOT EXISTS idx_events_victim_account_id ON events (victim_account_id)")
        query.execute("CREATE INDEX IF NOT EXISTS idx_chat_account_id ON chat (account_id)")
        query.execute("CREATE INDEX IF NOT EXISTS idx_events_match_id ON events (match_id)")
        query.execute("CREATE INDEX IF NOT EXISTS idx_chat_match_id ON chat (match_id)")
        query.execute("CREATE INDEX IF NOT EXISTS idx_items_match_id ON items (match_id)")
        query.execute("CREATE INDEX IF NOT EXISTS idx_items_account_id ON items (account_id)")
        query.execute("CREATE INDEX IF NOT EXISTS idx_match_parsedcorrectly ON match (parsedcorrectly)")
        query.commit()
        print("e")

if __name__ == "__main__":
    init()
