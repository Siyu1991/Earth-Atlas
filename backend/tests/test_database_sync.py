import unittest
from unittest.mock import patch

from scripts.sync_local_to_remote import (
    PROJECT_ROOT,
    incremental_filter,
    migrate_remote,
    normalize_column_type,
)


class DatabaseSyncTests(unittest.TestCase):
    def test_normalizes_mysql_integer_display_widths(self) -> None:
        self.assertEqual(normalize_column_type("int(11)"), "int")
        self.assertEqual(normalize_column_type("BIGINT(20) unsigned"), "bigint unsigned")
        self.assertEqual(normalize_column_type("varchar(255)"), "varchar(255)")

    @patch("scripts.sync_local_to_remote.subprocess.run")
    def test_remote_migration_uses_explicit_alembic_url(self, run) -> None:
        remote_url = "mysql+pymysql://user:secret@db.example/earth_atlas"
        migrate_remote(remote_url)

        command = run.call_args.args[0]
        options = run.call_args.kwargs
        self.assertEqual(command[1:], ["-m", "alembic", "upgrade", "head"])
        self.assertEqual(options["cwd"], PROJECT_ROOT / "backend")
        self.assertEqual(options["env"]["ALEMBIC_DATABASE_URL"], remote_url)
        self.assertTrue(options["check"])

    @patch("scripts.sync_local_to_remote.columns")
    def test_incremental_filter_uses_remote_updated_at_watermark(self, table_columns) -> None:
        table_columns.return_value = [{"Field": "id"}, {"Field": "updated_at"}]
        remote = unittest.mock.MagicMock()
        remote.cursor.return_value.__enter__.return_value.fetchone.return_value = (
            "2026-08-11 18:00:00",
        )

        clause, params = incremental_filter(unittest.mock.MagicMock(), remote, "species")

        self.assertEqual(clause, "`updated_at` >= %s")
        self.assertEqual(params, ("2026-08-11 18:00:00",))


if __name__ == "__main__":
    unittest.main()
