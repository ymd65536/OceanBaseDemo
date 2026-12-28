import os
import sys
import ssl
from getpass import getpass

import pymysql
from pymysql.cursors import SSCursor

BATCH_SIZE = 500

UPSERT = """
    INSERT INTO users (id, name, created_at)
    VALUES (%s, %s, %s)
    ON DUPLICATE KEY UPDATE
        name = VALUES(name),
        created_at = VALUES(created_at)
"""


def main():
    required = (
        "OCEANBASE_HOST",
        "OCEANBASE_PORT",
        "OCEANBASE_USER",
        "OCEANBASE_DATABASE",
        "OCEANBASE_SSL_CA",
    )
    missing = [key for key in required if not os.getenv(key, "").strip()]

    if missing:
        print("未設定の環境変数: " + ", ".join(missing), file=sys.stderr)
        raise SystemExit(2)

    tls = ssl.create_default_context(cafile=os.environ["OCEANBASE_SSL_CA"])
    tls.minimum_version = ssl.TLSVersion.TLSv1_2

    with pymysql.connect(
        host="127.0.0.1",
        port=2881,
        user="root@sys",
        password="",
        database="test",
        charset="utf8mb4",
        cursorclass=SSCursor,
    ) as source, pymysql.connect(
        host=os.environ["OCEANBASE_HOST"],
        port=int(os.environ["OCEANBASE_PORT"]),
        user=os.environ["OCEANBASE_USER"],
        password=os.getenv("OCEANBASE_PASSWORD") or getpass("OceanBase password: "),
        database=os.environ["OCEANBASE_DATABASE"],
        charset="utf8mb4",
        ssl=tls,
        autocommit=False,
    ) as target:
        count = 0
        with source.cursor() as src, target.cursor() as dst:
            src.execute("SET time_zone = '+00:00'")
            dst.execute("SET time_zone = '+00:00'")

            dst.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id BIGINT PRIMARY KEY,
                    name VARCHAR(100),
                    created_at TIMESTAMP NULL
                ) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
            """)

            src.execute("SELECT id, name, created_at FROM users")
            try:
                while rows := src.fetchmany(BATCH_SIZE):
                    dst.executemany(UPSERT, rows)
                    count += len(rows)
                target.commit()
            except Exception:
                target.rollback()
                raise

    print(f"処理件数: {count}")


if __name__ == "__main__":
    main()
