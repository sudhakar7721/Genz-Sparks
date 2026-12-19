"""Copy all tables and rows from the original SQLite DB into a MySQL database.
This is a data migration utility; it does not switch the current FastAPI runtime driver.
Set MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE first.
"""
import os, sqlite3, sys
from pathlib import Path
import mysql.connector

ROOT=Path(__file__).resolve().parents[1]
SQLITE_PATH=Path(os.getenv("EDUNEXA_DB_PATH",ROOT/"backend"/"data"/"edunexa.db"))
def mysql_type(declared):
    t=(declared or "").upper()
    if "INT" in t: return "BIGINT"
    if any(x in t for x in ("REAL","FLOA","DOUB")): return "DOUBLE"
    if "BLOB" in t: return "LONGBLOB"
    if "DATE" in t or "TIME" in t: return "VARCHAR(64)"
    if "CHAR" in t or "CLOB" in t or "TEXT" in t or not t: return "LONGTEXT"
    if "NUM" in t: return "DECIMAL(20,6)"
    return "LONGTEXT"
def main():
    if not SQLITE_PATH.exists(): raise SystemExit(f"SQLite source not found: {SQLITE_PATH}")
    cfg={"host":os.getenv("MYSQL_HOST","127.0.0.1"),"port":int(os.getenv("MYSQL_PORT","3306")),
         "user":os.environ["MYSQL_USER"],"password":os.environ["MYSQL_PASSWORD"],
         "database":os.environ["MYSQL_DATABASE"]}
    src=sqlite3.connect(SQLITE_PATH); src.row_factory=sqlite3.Row
    dst=mysql.connector.connect(**cfg); cur=dst.cursor()
    names=[r[0] for r in src.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    # Create base tables first, preserving primary/unique keys and defaults.
    for table in names:
        cols=src.execute(f'PRAGMA table_info("{table}")').fetchall()
        defs=[]
        pk=[c["name"] for c in cols if c["pk"]]
        for c in cols:
            typ=mysql_type(c["type"])
            if c["pk"] and "INT" in (c["type"] or "").upper(): typ="BIGINT"
            null="NOT NULL" if c["notnull"] or c["pk"] else "NULL"
            default=""
            if c["dflt_value"] is not None:
                dv=str(c["dflt_value"])
                if dv.upper() in ("CURRENT_TIMESTAMP","NULL") or dv.startswith("'") or dv.replace(".","",1).lstrip("-").isdigit():
                    default=f" DEFAULT {dv}"
            auto=" AUTO_INCREMENT" if c["pk"] and "INT" in (c["type"] or "").upper() else ""
            defs.append(f'`{c["name"]}` {typ}{auto} {null}{default}')
        if pk: defs.append("PRIMARY KEY ("+",".join(f"`{x}`" for x in pk)+")")
        for idx in src.execute(f'PRAGMA index_list("{table}")').fetchall():
            if idx["unique"] and not idx["origin"]=="pk":
                ixcols=[x["name"] for x in src.execute(f'PRAGMA index_info("{idx["name"]}")')]
                if ixcols: defs.append("UNIQUE KEY `uq_"+table+"_"+str(idx["seq"])+"` ("+",".join(f"`{x}`" for x in ixcols)+")")
        cur.execute(f'DROP TABLE IF EXISTS `{table}`')
        cur.execute(f'CREATE TABLE `{table}` ({",".join(defs)}) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4')
    # Load data in batches and verify every source/target row count.
    counts={}
    for table in names:
        rows=src.execute(f'SELECT * FROM "{table}"').fetchall()
        if rows:
            columns=list(rows[0].keys()); sql=f'INSERT INTO `{table}` ('+",".join(f'`{c}`' for c in columns)+') VALUES ('+",".join(["%s"]*len(columns))+')'
            batch=[tuple(r[c] for c in columns) for r in rows]
            cur.executemany(sql,batch)
        counts[table]=len(rows)
    # Add foreign keys after all data is present; preserve declared relationships.
    for table in names:
        for fk in src.execute(f'PRAGMA foreign_key_list("{table}")').fetchall():
            name=f"fk_{table}_{fk['id']}_{fk['seq']}"
            on_delete=(fk["on_delete"] or "RESTRICT").upper()
            on_update=(fk["on_update"] or "RESTRICT").upper()
            allowed={"RESTRICT","CASCADE","SET NULL","NO ACTION"}
            if on_delete not in allowed: on_delete="RESTRICT"
            if on_update not in allowed: on_update="RESTRICT"
            cur.execute(f'ALTER TABLE `{table}` ADD CONSTRAINT `{name}` FOREIGN KEY (`{fk["from"]}`) REFERENCES `{fk["table"]}` (`{fk["to"]}`) ON UPDATE {on_update} ON DELETE {on_delete}')
    # Recreate non-unique indexes for the common lookup paths.
    for table in names:
        for idx in src.execute(f'PRAGMA index_list("{table}")').fetchall():
            if not idx["unique"] and idx["origin"] == "c":
                ixcols=[x["name"] for x in src.execute(f'PRAGMA index_info("{idx["name"]}")')]
                if ixcols:
                    safe_name=("ix_"+table+"_"+str(idx["seq"]))[:60]
                    cur.execute(f'CREATE INDEX `{safe_name}` ON `{table}` ('+",".join(f'`{x}`' for x in ixcols)+')')
    dst.commit()
    print("Migration complete. Verified row counts:")
    for table,expected in counts.items():
        cur.execute(f'SELECT COUNT(*) FROM `{table}`'); actual=cur.fetchone()[0]
        print(f"  {table}: SQLite={expected}, MySQL={actual}")
        if actual!=expected: raise RuntimeError(f"Count mismatch for {table}")
    cur.close();dst.close();src.close()
if __name__=="__main__": main()
