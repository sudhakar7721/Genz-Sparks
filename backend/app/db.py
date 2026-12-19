import re
from contextlib import contextmanager
import mysql.connector
from .config import DB_ENGINE, MYSQL_CONFIG


def _mysql_sql(sql):
 sql = re.sub(r'\bINSERT\s+OR\s+IGNORE\b', 'INSERT IGNORE', sql, flags=re.IGNORECASE)
 sql = re.sub(r'\s+COLLATE\s+NOCASE\b', '', sql, flags=re.IGNORECASE)
 sql = re.sub(
     r'\bON\s+CONFLICT(?:\s*\([^)]*\))?\s+DO\s+UPDATE\s+SET\b',
     'ON DUPLICATE KEY UPDATE',
     sql,
     flags=re.IGNORECASE,
 )
 sql = re.sub(
     r'\bexcluded\.([A-Za-z_][A-Za-z0-9_]*)',
     r'VALUES(\1)',
     sql,
     flags=re.IGNORECASE,
 )
 return sql.replace('?', '%s')


class Row(dict):
 def __getitem__(self, key):
  if isinstance(key, int):
   return tuple(self.values())[key]
  return super().__getitem__(key)


class MySQLCursor:
 def __init__(self, cursor):
  self._cursor = cursor

 @property
 def lastrowid(self):
  return self._cursor.lastrowid

 def fetchone(self):
  result = self._cursor.fetchone()
  return Row(result) if result else None

 def fetchall(self):
  return [Row(result) for result in self._cursor.fetchall()]


class MySQLConnection:
 def __init__(self):
  self._connection = mysql.connector.connect(**MYSQL_CONFIG)
  self._cursor = self._connection.cursor(dictionary=True, buffered=True)
  self._result_cursor = MySQLCursor(self._cursor)

 def execute(self, sql, parameters=()):
  self._cursor.execute(_mysql_sql(sql), parameters)
  return self._result_cursor

 def commit(self):
  self._connection.commit()

 def rollback(self):
  self._connection.rollback()

 def close(self):
  self._cursor.close()
  self._connection.close()


def connect():
 if DB_ENGINE != 'mysql':
  raise RuntimeError(f'Unsupported database engine: {DB_ENGINE}')
 return MySQLConnection()


@contextmanager
def get_db():
 c=connect()
 try: yield c; c.commit()
 except Exception: c.rollback(); raise
 finally: c.close()


def rows(cur): return [dict(x) for x in cur.fetchall()]


def row(cur):
 x=cur.fetchone(); return Row(x) if x else None
