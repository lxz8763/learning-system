#!/bin/bash

# 备份脚本
# 用于定期备份数据库和上传文件

BACKUP_DIR="/backup/learning-system"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
DB_PATH="/home/user/system_app/backend/learning_system.db"
UPLOAD_PATH="/home/user/system_app/backend/uploads"

# 创建备份目录
mkdir -p "$BACKUP_DIR"

# 备份数据库
echo "备份数据库..."
sqlite3 "$DB_PATH" ".backup '$BACKUP_DIR/db_$TIMESTAMP.db'"

# 备份上传文件
echo "备份上传文件..."
tar -czf "$BACKUP_DIR/uploads_$TIMESTAMP.tar.gz" -C "$(dirname $UPLOAD_PATH)" uploads/

# 删除 30 天前的备份
echo "清理旧备份..."
find "$BACKUP_DIR" -name "*.db" -mtime +30 -delete
find "$BACKUP_DIR" -name "*.tar.gz" -mtime +30 -delete

echo "备份完成: $TIMESTAMP"
