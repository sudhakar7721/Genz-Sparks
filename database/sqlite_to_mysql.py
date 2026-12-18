"""Copy the SQLite database to an empty MySQL database without overwriting data."""
import os
import sqlite3
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
load_dotenv(BACKEND / ".env.local")
load_dotenv(BACKEND / ".env")

SQLITE_PATH = Path(
    os.getenv("EDUNEXA_DB_PATH", BACKEND / "data" / "edunexa.db")
)
if not SQLITE_PATH.is_absolute():
    SQLITE_PATH = BACKEND / SQLITE_PATH


def mysql_type(declared, name, default, indexed):
    data_type = (declared or "").upper()
    column_name = name.lower()

    if "INT" in data_type:
        return "BIGINT"
    if any(part in data_type for part in ("REAL", "FLOA", "DOUB")):
        return "DOUBLE"
    if "BLOB" in data_type:
        return "LONGBLOB"
    if "DATE" in data_type or "TIME" in data_type:
        if default and default.upper() == "CURRENT_TIMESTAMP":
            return "TIMESTAMP"
        return "VARCHAR(64)"
    if "NUM" in data_type:
        return "DECIMAL(20,6)"
    if indexed or default is not None:
        if default and default.upper() == "CURRENT_TIMESTAMP":
            return "TIMESTAMP"
        return "VARCHAR(255)"
    if column_name.endswith(("_at", "_date", "_time")):
        return "VARCHAR(64)"
    if any(part in data_type for part in ("CHAR", "CLOB", "TEXT")) or not data_type:
        return "LONGTEXT"
    return "LONGTEXT"


def mysql_default(value):
    if value is None:
        return ""
    value = str(value)
    if value.upper() in ("CURRENT_TIMESTAMP", "NULL"):
        return f" DEFAULT {value}"
    if value.startswith("'") or value.replace(".", "", 1).lstrip("-").isdigit():
        return f" DEFAULT {value}"
    return ""


def main():
    if not SQLITE_PATH.exists():
        raise SystemExit(f"SQLite source not found: {SQLITE_PATH}")

    required = ("MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE")
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise SystemExit(
            "Set the required MySQL settings in backend/.env: "
            + ", ".join(missing)
        )

    config = {
        "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.environ["MYSQL_USER"],
        "password": os.environ["MYSQL_PASSWORD"],
        "database": os.environ["MYSQL_DATABASE"],
        "charset": "utf8mb4",
        "use_unicode": True,
    }

    source = sqlite3.connect(SQLITE_PATH)
    source.row_factory = sqlite3.Row
    target = mysql.connector.connect(**config)
    cursor = target.cursor()

    try:
        cursor.execute("SHOW TABLES")
        existing_tables = cursor.fetchall()
        if existing_tables:
            raise RuntimeError(
                f"Target database {config['database']!r} is not empty. "
                "Migration stopped without changing it."
            )

        tables = [
            row[0]
            for row in source.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ]
        if not tables:
            raise RuntimeError(f"No tables found in {SQLITE_PATH}")

        table_columns = {}
        table_foreign_keys = {}
        for table in tables:
            quoted_table = table.replace('"', '""')
            columns = source.execute(
                f'PRAGMA table_info("{quoted_table}")'
            ).fetchall()
            indexes = source.execute(
                f'PRAGMA index_list("{quoted_table}")'
            ).fetchall()
            indexed_columns = set()
            for index in indexes:
                quoted_index = index["name"].replace('"', '""')
                indexed_columns.update(
                    item["name"]
                    for item in source.execute(
                        f'PRAGMA index_info("{quoted_index}")'
                    ).fetchall()
                )

            definitions = []
            primary_key = [column["name"] for column in columns if column["pk"]]
            for column in columns:
                sql_type = mysql_type(
                    column["type"],
                    column["name"],
                    column["dflt_value"],
                    column["name"] in indexed_columns,
                )
                not_null = " NOT NULL" if column["notnull"] or column["pk"] else ""
                auto_increment = (
                    " AUTO_INCREMENT"
                    if column["pk"] and "INT" in (column["type"] or "").upper()
                    else ""
                )
                definitions.append(
                    f'`{column["name"]}` {sql_type}{auto_increment}'
                    f'{not_null}{mysql_default(column["dflt_value"])}'
                )

            if primary_key:
                keys = ",".join(f"`{name}`" for name in primary_key)
                definitions.append(f"PRIMARY KEY ({keys})")

            for index in indexes:
                if index["unique"] and index["origin"] != "pk":
                    quoted_index = index["name"].replace('"', '""')
                    index_columns = [
                        item["name"]
                        for item in source.execute(
                            f'PRAGMA index_info("{quoted_index}")'
                        ).fetchall()
                    ]
                    if index_columns:
                        names = ",".join(f"`{name}`" for name in index_columns)
                        definitions.append(
                            f"UNIQUE KEY `uq_{table}_{index['seq']}` ({names})"
                        )

            cursor.execute(
                f'CREATE TABLE `{table}` ({",".join(definitions)}) '
                "ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 "
                "COLLATE=utf8mb4_unicode_ci"
            )
            table_columns[table] = columns
            table_foreign_keys[table] = source.execute(
                f'PRAGMA foreign_key_list("{quoted_table}")'
            ).fetchall()

        expected_counts = {}
        for table in tables:
            records = source.execute(f'SELECT * FROM "{table}"').fetchall()
            columns = [column["name"] for column in table_columns[table]]
            if records:
                names = ",".join(f"`{name}`" for name in columns)
                placeholders = ",".join(["%s"] * len(columns))
                statement = f"INSERT INTO `{table}` ({names}) VALUES ({placeholders})"
                cursor.executemany(
                    statement,
                    [tuple(record[name] for name in columns) for record in records],
                )
            expected_counts[table] = len(records)

        for table in tables:
            for foreign_key in table_foreign_keys[table]:
                name = f"fk_{table}_{foreign_key['id']}_{foreign_key['seq']}"
                on_delete = (foreign_key["on_delete"] or "RESTRICT").upper()
                on_update = (foreign_key["on_update"] or "RESTRICT").upper()
                allowed_actions = {"RESTRICT", "CASCADE", "SET NULL", "NO ACTION"}
                if on_delete not in allowed_actions:
                    on_delete = "RESTRICT"
                if on_update not in allowed_actions:
                    on_update = "RESTRICT"
                cursor.execute(
                    f"ALTER TABLE `{table}` ADD CONSTRAINT `{name}` "
                    f"FOREIGN KEY (`{foreign_key['from']}`) "
                    f"REFERENCES `{foreign_key['table']}` (`{foreign_key['to']}`) "
                    f"ON UPDATE {on_update} ON DELETE {on_delete}"
                )

        for table in tables:
            quoted_table = table.replace('"', '""')
            indexes = source.execute(
                f'PRAGMA index_list("{quoted_table}")'
            ).fetchall()
            for index in indexes:
                if not index["unique"] and index["origin"] == "c":
                    quoted_index = index["name"].replace('"', '""')
                    columns = [
                        item["name"]
                        for item in source.execute(
                            f'PRAGMA index_info("{quoted_index}")'
                        ).fetchall()
                    ]
                    if columns:
                        name = f"ix_{table}_{index['seq']}"[:60]
                        names = ",".join(f"`{column}`" for column in columns)
                        cursor.execute(
                            f"CREATE INDEX `{name}` ON `{table}` ({names})"
                        )

        for table, expected in expected_counts.items():
            cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
            actual = cursor.fetchone()[0]
            if actual != expected:
                raise RuntimeError(
                    f"Row-count mismatch for {table}: SQLite={expected}, MySQL={actual}"
                )
        target.commit()
        print(
            f"Migration complete: copied and verified {len(tables)} tables "
            f"from {SQLITE_PATH} into MySQL database {config['database']!r}."
        )
    except Exception:
        target.rollback()
        raise
    finally:
        cursor.close()
        target.close()
        source.close()


if __name__ == "__main__":
    main()
