## サンプルデータの挿入

クラウドの上のoceanbase cloudに挿入するデータを作成します。

```sql
docker exec -i oceanbase-ce obclient \
  -h127.0.0.1 -P2881 -uroot@sys -Dtest -A <<'SQL'
SET time_zone = '+00:00';

CREATE TABLE users (
    id BIGINT PRIMARY KEY,
    name VARCHAR(100),
    created_at TIMESTAMP NULL
) DEFAULT CHARSET=utf8mb4;

INSERT INTO users (id, name, created_at) VALUES
    (1, '山田', '2026-12-28 09:00:00'),
    (2, '佐藤', '2026-12-28 09:01:00'),
    (3, '鈴木', '2026-12-28 09:02:00');

COMMIT;
SELECT id, name, created_at FROM users ORDER BY id;
SQL
```

## データの確認

クラウド上のOceanbaseに移行するまえにデータを確認します。

```sql
docker exec oceanbase-ce obclient \
  -h127.0.0.1 -P2881 -uroot@sys -Dtest -A \
  -e "SHOW CREATE TABLE users; SELECT id, name, created_at FROM users LIMIT 3;"
```

## 実行方法

マイグレートを実行して、データをクラウド上のOceanBaseに移行します。

```bash
export OCEANBASE_HOST='接続先のホスト名'
export OCEANBASE_PORT='3306'
```

```bash
export OCEANBASE_USER='demo_migrator'
export OCEANBASE_DATABASE='default_database'
mkdir $HOME/.config/oceanbase
export OCEANBASE_SSL_CA="$HOME/.config/oceanbase/ca.pem"
unset OCEANBASE_PASSWORD
```

```bash
uv run --locked python cloud/connect/migrate_users.py
```

## Oceanbase Cloud上のデータを確認する

```sql
SELECT id, name, created_at FROM default_database.users ORDER BY id;
```

## option: 文字化け回避

```sql
docker exec -i oceanbase-ce obclient \
  -h127.0.0.1 -P2881 -uroot@sys -Dtest -A <<'SQL'
SET NAMES utf8mb4;

UPDATE users
SET name = CASE id
    WHEN 1 THEN '山田'
    WHEN 2 THEN '佐藤'
    WHEN 3 THEN '鈴木'
END
WHERE id IN (1, 2, 3);

COMMIT;
SELECT id, name, HEX(name) AS name_hex FROM users ORDER BY id;
SQL
```
