#!/bin/bash

# Backup Script for Ankio Production
# Performs database backup, file backup, and uploads to S3

set -euo pipefail

# Configuration
BACKUP_DIR="${BACKUP_DIR:-/var/backups/ankio}"
S3_BUCKET="${S3_BUCKET:-ankio-backups}"
DB_HOST="${DB_HOST:-localhost}"
DB_PORT="${DB_PORT:-5432}"
DB_NAME="${DB_NAME:-ankio_production}"
DB_USER="${DB_USER:-ankio}"
DB_PASSWORD="${DB_PASSWORD}"
RETENTION_DAYS="${RETENTION_DAYS:-30}"
SLACK_WEBHOOK="${SLACK_WEBHOOK:-}"
LOG_FILE="/var/log/ankio/backup.log"

# Timestamp for backup naming
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
TODAY=$(date +"%Y-%m-%d")

# Exit codes
EXIT_OK=0
EXIT_ERROR=1

# Logging function
log() {
    local level=$1
    shift
    local message="$@"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo "[$timestamp] [$level] $message" | tee -a "$LOG_FILE"
}

# Send notification to Slack
send_notification() {
    local status=$1
    local message=$2

    if [ -n "$SLACK_WEBHOOK" ]; then
        local color="good"
        [ "$status" = "ERROR" ] && color="danger"
        [ "$status" = "WARNING" ] && color="warning"

        curl -X POST "$SLACK_WEBHOOK" \
            -H 'Content-Type: application/json' \
            -d "{
                \"attachments\": [{
                    \"color\": \"$color\",
                    \"title\": \"Backup Notification - $status\",
                    \"text\": \"$message\",
                    \"timestamp\": $(date +%s)
                }]
            }" 2>/dev/null || log "WARNING" "Failed to send Slack notification"
    fi
}

# Create backup directory
create_backup_dir() {
    local dir="$BACKUP_DIR/$TODAY"
    if [ ! -d "$dir" ]; then
        mkdir -p "$dir"
        log "INFO" "Created backup directory: $dir"
    fi
    echo "$dir"
}

# Backup PostgreSQL database
backup_database() {
    log "INFO" "Starting database backup..."
    local backup_dir=$1
    local db_backup_file="$backup_dir/database_${DB_NAME}_${TIMESTAMP}.sql.gz"

    export PGPASSWORD="$DB_PASSWORD"

    if pg_dump -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" \
        --no-owner --no-acl --clean --if-exists \
        --exclude-table-data='*.logs' \
        --exclude-table-data='*.sessions' | gzip -9 > "$db_backup_file"; then

        local size=$(du -h "$db_backup_file" | cut -f1)
        log "INFO" "Database backup completed: $db_backup_file (Size: $size)"
        echo "$db_backup_file"
        return 0
    else
        log "ERROR" "Database backup failed"
        send_notification "ERROR" "Database backup failed for $DB_NAME"
        return 1
    fi
}

# Backup Redis data
backup_redis() {
    log "INFO" "Starting Redis backup..."
    local backup_dir=$1
    local redis_backup_file="$backup_dir/redis_${TIMESTAMP}.rdb"

    if redis-cli -h "${REDIS_HOST:-localhost}" -p "${REDIS_PORT:-6379}" \
        ${REDIS_PASSWORD:+-a "$REDIS_PASSWORD"} --rdb "$redis_backup_file" &>/dev/null; then

        gzip -9 "$redis_backup_file"
        local size=$(du -h "${redis_backup_file}.gz" | cut -f1)
        log "INFO" "Redis backup completed: ${redis_backup_file}.gz (Size: $size)"
        echo "${redis_backup_file}.gz"
        return 0
    else
        log "WARNING" "Redis backup failed (non-critical)"
        return 0  # Don't fail the entire backup for Redis
    fi
}

# Backup application files
backup_files() {
    log "INFO" "Starting file backup..."
    local backup_dir=$1
    local files_backup_file="$backup_dir/files_${TIMESTAMP}.tar.gz"

    local dirs_to_backup=(
        "/app/uploads"
        "/app/config"
        "/etc/nginx/sites-available"
        "/etc/systemd/system/ankio*"
    )

    local exclude_patterns=(
        "*.log"
        "*.tmp"
        "*.cache"
        "node_modules"
        "__pycache__"
        ".git"
    )

    # Build exclude arguments
    local exclude_args=""
    for pattern in "${exclude_patterns[@]}"; do
        exclude_args="$exclude_args --exclude='$pattern'"
    done

    # Create tar archive
    if eval "tar czf '$files_backup_file' $exclude_args ${dirs_to_backup[*]} 2>/dev/null"; then
        local size=$(du -h "$files_backup_file" | cut -f1)
        log "INFO" "File backup completed: $files_backup_file (Size: $size)"
        echo "$files_backup_file"
        return 0
    else
        log "WARNING" "Some files could not be backed up (non-critical)"
        return 0
    fi
}

# Backup Docker volumes
backup_docker_volumes() {
    log "INFO" "Starting Docker volume backup..."
    local backup_dir=$1
    local volume_backup_file="$backup_dir/docker_volumes_${TIMESTAMP}.tar.gz"

    local volumes=(
        "ankio-postgres-data"
        "ankio-redis-data"
        "ankio-backend-uploads"
    )

    local temp_dir="/tmp/docker_volume_backup_${TIMESTAMP}"
    mkdir -p "$temp_dir"

    for volume in "${volumes[@]}"; do
        if docker run --rm -v "$volume:/data" -v "$temp_dir:/backup" \
            alpine tar czf "/backup/${volume}.tar.gz" -C /data . 2>/dev/null; then
            log "INFO" "Backed up Docker volume: $volume"
        else
            log "WARNING" "Failed to backup Docker volume: $volume"
        fi
    done

    # Combine all volume backups
    if tar czf "$volume_backup_file" -C "$temp_dir" . 2>/dev/null; then
        rm -rf "$temp_dir"
        local size=$(du -h "$volume_backup_file" | cut -f1)
        log "INFO" "Docker volume backup completed: $volume_backup_file (Size: $size)"
        echo "$volume_backup_file"
        return 0
    else
        rm -rf "$temp_dir"
        log "WARNING" "Docker volume backup failed (non-critical)"
        return 0
    fi
}

# Upload to S3
upload_to_s3() {
    local file=$1
    local s3_key="backups/$TODAY/$(basename "$file")"

    log "INFO" "Uploading to S3: s3://$S3_BUCKET/$s3_key"

    if aws s3 cp "$file" "s3://$S3_BUCKET/$s3_key" \
        --storage-class STANDARD_IA \
        --server-side-encryption AES256 \
        --metadata "backup-date=$TODAY,retention-days=$RETENTION_DAYS"; then

        log "INFO" "Successfully uploaded to S3: $s3_key"
        return 0
    else
        log "ERROR" "Failed to upload to S3: $file"
        return 1
    fi
}

# Clean up old backups
cleanup_old_backups() {
    log "INFO" "Cleaning up old backups..."

    # Clean local backups
    find "$BACKUP_DIR" -type f -mtime +7 -delete 2>/dev/null
    find "$BACKUP_DIR" -type d -empty -delete 2>/dev/null

    # Clean S3 backups
    local cutoff_date=$(date -d "$RETENTION_DAYS days ago" +%Y-%m-%d)
    aws s3 ls "s3://$S3_BUCKET/backups/" --recursive | while read -r line; do
        local file_date=$(echo "$line" | awk '{print $1}')
        local file_key=$(echo "$line" | awk '{print $4}')

        if [[ "$file_date" < "$cutoff_date" ]]; then
            aws s3 rm "s3://$S3_BUCKET/$file_key"
            log "INFO" "Deleted old backup: $file_key"
        fi
    done

    log "INFO" "Cleanup completed"
}

# Verify backup integrity
verify_backup() {
    local file=$1

    if [ ! -f "$file" ]; then
        log "ERROR" "Backup file not found: $file"
        return 1
    fi

    # Check if file is not empty
    if [ ! -s "$file" ]; then
        log "ERROR" "Backup file is empty: $file"
        return 1
    fi

    # Test gzip integrity if it's a gzipped file
    if [[ "$file" == *.gz ]]; then
        if gzip -t "$file" 2>/dev/null; then
            log "INFO" "Backup integrity verified: $file"
            return 0
        else
            log "ERROR" "Backup file is corrupted: $file"
            return 1
        fi
    fi

    return 0
}

# Generate backup report
generate_report() {
    local backup_dir=$1
    local report_file="$backup_dir/backup_report_${TIMESTAMP}.txt"

    {
        echo "Ankio Backup Report"
        echo "==================="
        echo "Date: $TODAY"
        echo "Timestamp: $TIMESTAMP"
        echo ""
        echo "Backup Files:"
        ls -lh "$backup_dir" | grep -E "\.gz$|\.tar$"
        echo ""
        echo "Disk Usage:"
        df -h "$BACKUP_DIR"
        echo ""
        echo "S3 Storage:"
        aws s3 ls "s3://$S3_BUCKET/backups/$TODAY/" --human-readable --summarize
    } > "$report_file"

    log "INFO" "Backup report generated: $report_file"
    cat "$report_file"
}

# Main execution
main() {
    local exit_code=$EXIT_OK

    log "INFO" "========================================="
    log "INFO" "Starting Ankio Production Backup"
    log "INFO" "Timestamp: $TIMESTAMP"
    log "INFO" "========================================="

    # Create log directory if it doesn't exist
    mkdir -p "$(dirname "$LOG_FILE")"

    # Create backup directory
    local backup_dir=$(create_backup_dir)

    # Perform backups
    local backup_files=()

    # Database backup (critical)
    if db_file=$(backup_database "$backup_dir"); then
        verify_backup "$db_file" && backup_files+=("$db_file")
    else
        exit_code=$EXIT_ERROR
    fi

    # Redis backup (non-critical)
    if redis_file=$(backup_redis "$backup_dir"); then
        verify_backup "$redis_file" && backup_files+=("$redis_file")
    fi

    # File backup (non-critical)
    if files_file=$(backup_files "$backup_dir"); then
        verify_backup "$files_file" && backup_files+=("$files_file")
    fi

    # Docker volume backup (non-critical)
    if volume_file=$(backup_docker_volumes "$backup_dir"); then
        verify_backup "$volume_file" && backup_files+=("$volume_file")
    fi

    # Upload to S3
    if [ ${#backup_files[@]} -gt 0 ]; then
        log "INFO" "Uploading ${#backup_files[@]} backup files to S3..."
        for file in "${backup_files[@]}"; do
            upload_to_s3 "$file" || exit_code=$EXIT_ERROR
        done
    else
        log "ERROR" "No backup files to upload"
        exit_code=$EXIT_ERROR
    fi

    # Clean up old backups
    cleanup_old_backups

    # Generate report
    generate_report "$backup_dir"

    # Send notification
    if [ $exit_code -eq $EXIT_OK ]; then
        log "INFO" "Backup completed successfully"
        send_notification "SUCCESS" "Backup completed successfully. ${#backup_files[@]} files uploaded to S3."
    else
        log "ERROR" "Backup completed with errors"
        send_notification "ERROR" "Backup completed with errors. Please check logs."
    fi

    log "INFO" "========================================="
    log "INFO" "Backup process completed"
    log "INFO" "========================================="

    exit $exit_code
}

# Run main function
main "$@"