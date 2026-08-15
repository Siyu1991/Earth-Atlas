from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import pymysql
from sqlalchemy.engine import make_url

from app.config import get_settings


PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKUP_ROOT = PROJECT_ROOT / "tmp" / "db-sync" / "backups"
LOG_ROOT = PROJECT_ROOT / "tmp" / "db-sync" / "logs"
EXCLUDED_TABLES = {"alembic_version"}
INCREMENTAL_TIMESTAMP_COLUMNS = {
    "species_enrichment_staging": ["imported_at", "reviewed_at", "fetched_at"],
}
PREFERRED_TABLE_ORDER = [
    "users",
    "species",
    "achievements",
    "missions",
    "observations",
    "relationships",
    "knowledge_graph_nodes",
    "knowledge_graph_edges",
    "posts",
    "comments",
    "user_achievements",
    "user_missions",
    "community_topics",
    "community_organizations",
    "community_events",
    "event_schedule_items",
    "event_highlights",
    "event_registrations",
    "event_favorites",
    "event_inquiries",
    "post_images",
    "post_topics",
    "post_species",
    "post_likes",
    "post_favorites",
    "user_follows",
    "direct_messages",
    "species_assets",
    "species_distributions",
    "species_enrichment_staging",
]


def connection_args(database_url: str) -> dict[str, Any]:
    url = make_url(database_url)
    if not url.host or not url.database:
        raise ValueError("Database URL must include host and database")
    return {
        "host": url.host,
        "port": url.port or 3306,
        "user": url.username,
        "password": url.password,
        "database": url.database,
        "charset": "utf8mb4",
        "autocommit": False,
        "connect_timeout": 10,
        "read_timeout": 120,
        "write_timeout": 120,
    }


def find_mysqldump() -> Path:
    configured = os.environ.get("MYSQLDUMP_PATH")
    candidates = [
        Path(configured) if configured else None,
        Path(r"G:\phpStudy_64\phpstudy_pro\Extensions\MySQL8.0.12\bin\mysqldump.exe"),
        Path(shutil.which("mysqldump")) if shutil.which("mysqldump") else None,
    ]
    for candidate in candidates:
        if candidate and candidate.is_file():
            return candidate
    raise FileNotFoundError("mysqldump was not found; set MYSQLDUMP_PATH")


def backup_remote(remote_url: str) -> Path:
    args = connection_args(remote_url)
    BACKUP_ROOT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output = BACKUP_ROOT / f"remote_before_sync_{stamp}.sql"
    command = [
        str(find_mysqldump()),
        "--protocol=TCP",
        "-h",
        args["host"],
        "-P",
        str(args["port"]),
        "-u",
        args["user"],
        "--default-character-set=utf8mb4",
        "--single-transaction",
        "--quick",
        "--routines",
        "--events",
        "--triggers",
        "--hex-blob",
        "--set-gtid-purged=OFF",
        "--databases",
        args["database"],
        f"--result-file={output}",
    ]
    env = os.environ.copy()
    env["MYSQL_PWD"] = args["password"] or ""
    try:
        subprocess.run(command, env=env, check=True)
    except Exception:
        if output.exists():
            output.unlink()
        raise
    if output.stat().st_size < 1024:
        raise RuntimeError(f"Remote backup is unexpectedly small: {output}")

    backups = sorted(BACKUP_ROOT.glob("remote_before_sync_*.sql"), reverse=True)
    for old_backup in backups[14:]:
        old_backup.unlink()
    return output


def migrate_remote(remote_url: str) -> None:
    env = os.environ.copy()
    env["ALEMBIC_DATABASE_URL"] = remote_url
    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=PROJECT_ROOT / "backend",
        env=env,
        check=True,
    )


def normalize_column_type(value: str) -> str:
    return re.sub(
        r"\b(tinyint|smallint|mediumint|int|integer|bigint)\(\d+\)",
        r"\1",
        value.lower(),
    )


def table_names(connection: pymysql.Connection) -> list[str]:
    with connection.cursor() as cursor:
        cursor.execute("SHOW FULL TABLES WHERE Table_type = 'BASE TABLE'")
        return [row[0] for row in cursor.fetchall() if row[0] not in EXCLUDED_TABLES]


def columns(connection: pymysql.Connection, table: str) -> list[dict[str, Any]]:
    with connection.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute(f"SHOW COLUMNS FROM `{table}`")
        return list(cursor.fetchall())


def primary_keys(connection: pymysql.Connection, table: str) -> list[str]:
    with connection.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute(f"SHOW KEYS FROM `{table}` WHERE Key_name = 'PRIMARY'")
        return [row["Column_name"] for row in sorted(cursor.fetchall(), key=lambda row: row["Seq_in_index"])]


def validate_schema(
    local: pymysql.Connection, remote: pymysql.Connection, tables: list[str]
) -> None:
    remote_tables = set(table_names(remote))
    missing_tables = [table for table in tables if table not in remote_tables]
    if missing_tables:
        raise RuntimeError(f"Remote schema is missing tables: {missing_tables}")

    def signature(connection: pymysql.Connection, table: str) -> dict[str, tuple[str, str]]:
        result = {}
        for row in columns(connection, table):
            normalized_type = normalize_column_type(row["Type"])
            # Upserts always specify column names, so physical column order is irrelevant.
            # The name, normalized type and nullability must still match exactly.
            result[row["Field"]] = (normalized_type, row["Null"])
        return result

    for table in tables:
        local_columns = signature(local, table)
        remote_columns = signature(remote, table)
        if local_columns != remote_columns:
            raise RuntimeError(f"Schema mismatch for table {table}")
        if not primary_keys(local, table):
            raise RuntimeError(f"Table {table} has no primary key")


def ordered_tables(names: list[str]) -> list[str]:
    preferred = [name for name in PREFERRED_TABLE_ORDER if name in names]
    return preferred + sorted(set(names) - set(preferred))


def sync_table(
    local: pymysql.Connection,
    remote: pymysql.Connection,
    table: str,
    batch_size: int,
    where_clause: str | None = None,
    where_params: tuple[Any, ...] = (),
) -> int:
    column_names = [row["Field"] for row in columns(local, table)]
    keys = set(primary_keys(local, table))
    update_columns = [name for name in column_names if name not in keys]
    quoted_columns = ", ".join(f"`{name}`" for name in column_names)
    placeholders = ", ".join(["%s"] * len(column_names))
    updates = ", ".join(
        f"`{name}` = VALUES(`{name}`)" for name in update_columns
    )
    sql = f"INSERT INTO `{table}` ({quoted_columns}) VALUES ({placeholders})"
    if updates:
        sql += f" ON DUPLICATE KEY UPDATE {updates}"

    with local.cursor() as source:
        select_sql = f"SELECT {quoted_columns} FROM `{table}`"
        if where_clause:
            select_sql += f" WHERE {where_clause}"
        source.execute(select_sql, where_params)
        rows = source.fetchall()
    if not rows:
        return 0
    with remote.cursor() as target:
        for start in range(0, len(rows), batch_size):
            target.executemany(sql, rows[start : start + batch_size])
    return len(rows)


def incremental_filter(
    local: pymysql.Connection,
    remote: pymysql.Connection,
    table: str,
) -> tuple[str | None, tuple[Any, ...]]:
    """Build a stateless high-water-mark filter for tables with reliable timestamps.

    Tables without an update timestamp intentionally fall back to a full idempotent
    upsert so mutable counters/status fields cannot be missed.
    """
    available = {row["Field"] for row in columns(local, table)}
    if "updated_at" in available:
        timestamp_columns = ["updated_at"]
    else:
        timestamp_columns = [
            name
            for name in INCREMENTAL_TIMESTAMP_COLUMNS.get(table, [])
            if name in available
        ]
    if not timestamp_columns:
        return None, ()

    if len(timestamp_columns) == 1:
        expression = f"`{timestamp_columns[0]}`"
    else:
        fallbacks = ", ".join(
            f"COALESCE(`{name}`, '1000-01-01 00:00:00')"
            for name in timestamp_columns
        )
        expression = f"GREATEST({fallbacks})"

    with remote.cursor() as cursor:
        cursor.execute(f"SELECT MAX({expression}) FROM `{table}`")
        watermark = cursor.fetchone()[0]
    if watermark is None:
        return None, ()
    # Include the boundary value deliberately; upsert makes this safe and avoids
    # missing rows that share the same timestamp precision.
    return f"{expression} >= %s", (watermark,)


def write_log(summary: dict[str, Any]) -> Path:
    LOG_ROOT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = LOG_ROOT / f"sync_{stamp}.json"
    path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Upsert the local database into remote")
    parser.add_argument("--batch-size", type=int, default=200)
    parser.add_argument("--skip-backup", action="store_true")
    parser.add_argument("--migrate-remote", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--full", action="store_true", help="Disable timestamp watermarks")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    settings = get_settings()
    if not settings.REMOTE_DATABASE_URL:
        print("REMOTE_DATABASE_URL is not configured", file=sys.stderr)
        return 2

    local_args = connection_args(settings.DATABASE_URL)
    remote_args = connection_args(settings.REMOTE_DATABASE_URL)
    if local_args["host"].lower() not in {"localhost", "127.0.0.1", "::1"}:
        print("Refusing to sync because DATABASE_URL is not local", file=sys.stderr)
        return 2
    if remote_args["host"].lower() in {"localhost", "127.0.0.1", "::1"}:
        print("REMOTE_DATABASE_URL must not point to localhost", file=sys.stderr)
        return 2
    if args.dry_run and args.migrate_remote:
        print("--migrate-remote cannot be combined with --dry-run", file=sys.stderr)
        return 2

    summary: dict[str, Any] = {
        "started_at": datetime.now().isoformat(),
        "remote_host": remote_args["host"],
        "backup": None,
        "migration_requested": args.migrate_remote,
        "remote_migrated": False,
        "dry_run": args.dry_run,
        "sync_mode": "full" if args.full else "incremental",
        "tables": {},
    }
    local = None
    remote = None
    try:
        if not args.skip_backup and not args.dry_run:
            backup = backup_remote(settings.REMOTE_DATABASE_URL)
            summary["backup"] = str(backup)
            print(f"remote backup: {backup}")

        if args.migrate_remote:
            migrate_remote(settings.REMOTE_DATABASE_URL)
            summary["remote_migrated"] = True
            print("remote schema migrated to Alembic head")

        local = pymysql.connect(**local_args)
        remote = pymysql.connect(**remote_args)
        tables = ordered_tables(table_names(local))
        validate_schema(local, remote, tables)
        if args.dry_run:
            for table in tables:
                with local.cursor() as cursor:
                    cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
                    summary["tables"][table] = cursor.fetchone()[0]
        else:
            for table in tables:
                where_clause, where_params = (None, ())
                if not args.full:
                    where_clause, where_params = incremental_filter(local, remote, table)
                count = sync_table(
                    local,
                    remote,
                    table,
                    args.batch_size,
                    where_clause,
                    where_params,
                )
                summary["tables"][table] = count
                print(f"synced {table}: {count}")
            remote.commit()
        summary["status"] = "success"
        summary["finished_at"] = datetime.now().isoformat()
        log_path = write_log(summary)
        print(f"sync log: {log_path}")
        return 0
    except Exception as exc:
        if remote is not None:
            remote.rollback()
        summary["status"] = "failed"
        summary["error"] = str(exc)
        summary["finished_at"] = datetime.now().isoformat()
        log_path = write_log(summary)
        print(f"sync failed: {exc}", file=sys.stderr)
        print(f"sync log: {log_path}", file=sys.stderr)
        return 1
    finally:
        if local is not None:
            local.close()
        if remote is not None:
            remote.close()


if __name__ == "__main__":
    raise SystemExit(main())
