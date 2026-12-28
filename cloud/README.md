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
export OCEANBASE_PORT='接続先のポート番号'
export OCEANBASE_USER='接続例のユーザー名'
export OCEANBASE_DATABASE='作成したDB名'
export OCEANBASE_SSL_CA="$HOME/.config/oceanbase/ca.pem"
unset OCEANBASE_PASSWORD
```

```bash
uv run --locked python cloud/connect/migrate_users.py
```
