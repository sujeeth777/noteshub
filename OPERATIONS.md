# Operations Guide

How to run and maintain NotesHub in production.

## Table of Contents

1. [Daily Operations](#daily-operations)
2. [Monitoring](#monitoring)
3. [Backups and Recovery](#backups-and-recovery)
4. [Scaling](#scaling)
5. [Troubleshooting](#troubleshooting)
6. [Emergency Procedures](#emergency-procedures)

## Daily Operations

### Start Application

#### With systemd (Linux)
```bash
sudo systemctl start notesapp
sudo systemctl status notesapp
sudo systemctl enable notesapp  # Auto-start on boot
```

#### With Supervisor
```bash
sudo supervisorctl start notesapp
sudo supervisorctl status notesapp
```

#### With Docker
```bash
docker-compose up -d
docker ps  # Verify containers running
```

### Monitor Key Metrics

```bash
# Application logs
tail -f /var/log/notesapp/gunicorn.log

# System resources
htop
free -h
df -h

# Database connections
psql -c "SELECT datname, usename, count(*) FROM pg_stat_activity GROUP BY datname, usename;"

# Check health endpoint
curl https://notesapp.com/health
```

### Restart Application

```bash
# Graceful restart (drains connections, no downtime during LB rotation)
sudo systemctl restart notesapp

# Force restart (immediate, may drop connections)
sudo kill -9 $(pgrep -f "gunicorn.*app:app")
sudo systemctl start notesapp
```

## Monitoring

### Health Check

The `/health` endpoint returns application status:

```bash
curl https://notesapp.com/health

# Response:
{
  "status": "healthy",
  "timestamp": "2024-05-11T10:30:00",
  "checks": {
    "database": "healthy",
    "version": "1.0.0"
  }
}
```

**Status codes:**
- `200`: Healthy
- `503`: Degraded (check database)

### Key Metrics to Monitor

#### Application Metrics
- Request latency (p50, p95, p99)
- Error rate (5XX, 4XX)
- Active connections
- Gunicorn worker pool utilization

#### Database Metrics
- Connection count
- Query latency
- Slow queries (> 1 second)
- Cache hit ratio (if using Redis)
- Disk usage

#### Infrastructure Metrics
- CPU usage
- Memory usage
- Disk I/O
- Network throughput
- Disk space available

### Setup Alerting

#### Example Alert Rules

```yaml
- Alert: HighErrorRate
  Condition: error_rate > 5% for 5 minutes
  Action: Notify #ops, page on-call

- Alert: DatabaseDown
  Condition: health_check != 200 for 2 minutes
  Action: Notify #ops, page DBA

- Alert: HighLatency
  Condition: p99_latency > 3 seconds for 10 minutes
  Action: Notify #ops

- Alert: OutOfDiskSpace
  Condition: disk_usage > 90%
  Action: Notify #ops immediately

- Alert: SSLCertExpiring
  Condition: ssl_expiry < 14 days
  Action: Notify #ops weekly
```

## Backups and Recovery

### Automated Daily Backups

```bash
# Schedule backup at 2 AM daily
0 2 * * * /usr/local/bin/backup-database.sh

# Backup script example:
#!/bin/bash
BACKUP_DIR="/backups/notesapp"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Backup PostgreSQL
PGPASSWORD="$DB_PASSWORD" pg_dump \
  -h $DB_HOST \
  -U $DB_USER \
  $DB_NAME | gzip > $BACKUP_DIR/notesapp_$TIMESTAMP.sql.gz

# Backup uploaded files (if using local storage)
tar -czf $BACKUP_DIR/uploads_$TIMESTAMP.tar.gz /app/uploads/

# Upload to S3
aws s3 cp $BACKUP_DIR/notesapp_$TIMESTAMP.sql.gz s3://backups-notesapp/

# Keep only last 30 days
find $BACKUP_DIR -name "*.gz" -mtime +30 -delete

echo "Backup completed: $TIMESTAMP"
```

### Manual Backup

```bash
# Database backup
pg_dump notesapp > backup_$(date +%Y%m%d).sql
gzip backup_*.sql

# File uploads backup
tar -czf uploads_backup_$(date +%Y%m%d).tar.gz /app/uploads/

# Upload to S3
aws s3 cp backup_*.sql.gz s3://notesapp-backups/
aws s3 cp uploads_backup_*.tar.gz s3://notesapp-backups/
```

### Restore from Backup

```bash
# Restore database
gunzip < backup_20240511.sql.gz | psql notesapp

# Or from S3
aws s3 cp s3://notesapp-backups/backup_20240511.sql.gz -
gunzip | psql notesapp

# Restore file uploads
tar -xzf uploads_backup_20240511.tar.gz -C /app/
```

### Test Backup Process

**Monthly task**: Restore backup to staging to verify integrity

```bash
# Create staging database
createdb notesapp_staging

# Restore backup
gunzip < latest_backup.sql.gz | psql notesapp_staging

# Verify data
psql notesapp_staging -c "SELECT COUNT(*) FROM note;"
psql notesapp_staging -c "SELECT COUNT(*) FROM \"user\";"

# Check file integrity
tar -tzf latest_uploads.tar.gz | head -20
```

## Scaling

### Horizontal Scaling (Multiple Instances)

```bash
# Scale to 3 instances (modify docker-compose or K8s)
docker-compose scale web=3

# Or with Kubernetes
kubectl scale deployment notesapp --replicas=3
```

### Load Balancing

```nginx
upstream app_backend {
    server app1.internal:5000;
    server app2.internal:5000;
    server app3.internal:5000;
}

server {
    listen 443 ssl http2;
    
    location / {
        proxy_pass http://app_backend;
        proxy_http_version 1.1;
        proxy_set_header Connection "";
    }
}
```

### Database Optimization

```bash
# Analyze query performance
EXPLAIN ANALYZE SELECT * FROM note WHERE is_public = TRUE ORDER BY created_at DESC LIMIT 10;

# Add indexes for common queries
CREATE INDEX idx_note_public_date ON note(is_public, created_at DESC);
CREATE INDEX idx_user_downloads ON note(user_id, downloads DESC);

# Vacuum and analyze (maintenance)
VACUUM ANALYZE;
```

### Caching Strategy

```python
# Example: Cache expensive queries with Redis
@app.route('/explore')
@cache.cached(timeout=300)  # Cache for 5 minutes
def explore():
    notes = Note.query.filter_by(is_public=True).order_by(Note.created_at.desc()).limit(50).all()
    return render_template('explore.html', notes=notes)
```

## Troubleshooting

### Application Won't Start

```bash
# Check logs
journalctl -u notesapp -n 50  # systemd
tail -f /var/log/notesapp/gunicorn.log
docker logs notesapp-web

# Common issues:
# 1. Port already in use
lsof -i :5000
kill -9 <PID>

# 2. Missing environment variables
env | grep DATABASE_URL

# 3. Database connection failed
psql -h $DB_HOST -U $DB_USER -d $DB_NAME -c "SELECT 1;"

# 4. Permission issues
ls -la /app/uploads/
chmod 755 /app/uploads/
```

### High Memory Usage

```bash
# Find memory leaks
ps aux | grep gunicorn
# If memory grows over time, restart workers:
supervisorctl restart notesapp

# Or scale down and up:
docker-compose down
docker-compose up -d
```

### Slow Queries

```bash
# Enable PostgreSQL query logging
ALTER SYSTEM SET log_min_duration_statement = 1000;  # Log queries > 1 second
SELECT pg_reload_conf();

# Check logs
sudo tail -f /var/log/postgresql/postgresql.log

# Analyze slow query
EXPLAIN ANALYZE SELECT ...;

# Add index if needed
CREATE INDEX idx_name ON table(column);
```

### High Error Rate

```bash
# Check error logs
tail -f /var/log/notesapp/error.log
curl https://notesapp.com/health

# Check Sentry dashboard for errors

# Roll back recent changes if necessary
git log --oneline | head -5
git revert <commit-hash>
```

### Out of Disk Space

```bash
# Check disk usage
df -h

# Find large files
du -sh /var/log/*
du -sh /app/uploads/*

# Clean up
# Logs (keep 30 days)
find /var/log -name "*.log" -mtime +30 -delete

# Temp files
rm -rf /tmp/*

# Old backups
find /backups -mtime +90 -delete
```

## Emergency Procedures

### Incident Response

**In case of total outage (site down):**

1. **Immediate (< 5 min)**
   - Alert team and stakeholders
   - Check health endpoint: `curl /health`
   - Check system resources: `htop`, `df -h`
   - Check logs for errors

2. **Investigation (< 15 min)**
   ```bash
   # Check all services
   systemctl status notesapp
   systemctl status postgresql
   systemctl status redis
   
   # Verify database
   psql -c "SELECT 1;"
   
   # Restart if needed
   sudo systemctl restart notesapp
   ```

3. **If database is down**
   ```bash
   sudo systemctl start postgresql
   psql -c "SELECT 1;"
   ```

4. **If still not working, try reboot** (last resort)
   ```bash
   # Warning: Only if other troubleshooting fails
   sudo systemctl reboot
   # Monitor and restart services as needed
   ```

5. **If outage persists**
   - Check backups are accessible
   - Prepare to restore from backup
   - Notify users of estimated recovery time

### Rollback Procedure

```bash
# If recent deployment caused issues
docker-compose down
docker pull notesapp:previous  # Pull previous version
docker tag notesapp:previous notesapp:latest
docker-compose up -d

# Verify
curl https://notesapp.com/health
tail -f logs

# Document incident
echo "Rolled back from v1.0.1 to v1.0.0 due to [issue]" >> /var/log/deployments.log
```

### Database Recovery

```bash
# If database is corrupted or need to restore
1. Stop application
sudo systemctl stop notesapp

2. Backup current database (if possible)
pg_dump notesapp > corrupted_backup.sql

3. Drop and recreate database
psql -c "DROP DATABASE notesapp;"
psql -c "CREATE DATABASE notesapp;"

4. Restore from backup
gunzip < backup_20240511.sql.gz | psql notesapp

5. Restart application
sudo systemctl start notesapp

6. Verify
curl https://notesapp.com/health
```

### Performance Degradation

```bash
# If site is slow but not down
1. Check database connections
SELECT datname, count(*) FROM pg_stat_activity GROUP BY datname;

2. Check for slow queries
SELECT query, calls, total_time FROM pg_stat_statements ORDER BY total_time DESC LIMIT 10;

3. Restart worker pool
supervisorctl restart notesapp

4. Clear cache
redis-cli FLUSHALL

5. Check for DOS/abuse
tail -f access.log | grep -v "GET /static"
# If unusual traffic, consider enabling WAF rules
```

## On-Call Runbook Summary

### Critical Alerts

| Alert | Check First | Fix |
|-------|-------------|-----|
| Application Down | Health endpoint | Restart app service |
| High Error Rate | Logs, Sentry | Check recent commits, rollback if needed |
| Database Down | systemctl status postgresql | Restart database, check disk space |
| Out of Disk | df -h, du -sh /* | Delete old logs/backups |
| High Latency | EXPLAIN ANALYZE slow query | Add index, scale horizontally |

### Contact Tree

```
Page On-Call Engineer
  → Check health endpoint, logs
  → If can't fix in 15 min → Page Engineering Lead
    → Decide: rollback or restore from backup
    → If need DBA → Page Database Administrator
    → If need Infra → Page Infrastructure Lead
```

---

**Last Updated**: May 2026  
**On-Call rotation**: See Pagerduty/Opsgenie schedule
**Escalation policy**: [Link to escalation policy]
