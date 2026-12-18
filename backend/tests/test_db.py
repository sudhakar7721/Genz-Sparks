import unittest

from app.db import _mysql_sql


class MySQLSQLCompatibilityTests(unittest.TestCase):
    def test_translates_sqlite_upsert_and_placeholders(self):
        sql = _mysql_sql(
            "INSERT INTO marks(student_id,mark) VALUES(?,?) "
            "ON CONFLICT(student_id) DO UPDATE SET mark=excluded.mark"
        )

        self.assertEqual(
            sql,
            "INSERT INTO marks(student_id,mark) VALUES(%s,%s) "
            "ON DUPLICATE KEY UPDATE mark=VALUES(mark)",
        )

    def test_translates_ignore_and_case_insensitive_collation(self):
        self.assertEqual(
            _mysql_sql("INSERT OR IGNORE INTO users(email) VALUES(?)"),
            "INSERT IGNORE INTO users(email) VALUES(%s)",
        )
        self.assertEqual(
            _mysql_sql("SELECT id FROM users WHERE email=? COLLATE NOCASE"),
            "SELECT id FROM users WHERE email=%s",
        )


if __name__ == "__main__":
    unittest.main()
