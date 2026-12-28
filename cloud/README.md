## 実行方法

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
