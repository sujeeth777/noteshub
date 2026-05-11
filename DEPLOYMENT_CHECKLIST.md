# Deployment Checklist

Use this checklist before deploying NotesHub to production.

## Pre-Deployment (1 week before)

### Security
- [ ] Generate production `SECRET_KEY`: `python -c 'import secrets; print(secrets.token_hex(32))'`
- [ ] Review and customize privacy policy in `PRIVACY.md`
- [ ] Review and customize terms of service in `TERMS.md`
- [ ] Set up security email: security@notesapp.com
- [ ] Plan incident response procedures
- [ ] Setup backup admin account(s)

### Infrastructure
- [ ] Choose hosting provider (AWS/Heroku/DigitalOcean/etc.)
- [ ] Reserve domain name
- [ ] Request SSL certificate or plan Let's Encrypt setup
- [ ] Plan database strategy (RDS, managed PostgreSQL, etc.)
- [ ] Plan file storage strategy (S3, MinIO, local)
- [ ] Setup monitoring and alerting (Sentry, CloudWatch)
- [ ] Setup log aggregation (CloudWatch, ELK, etc.)

### Testing
- [ ] Run full test suite: `pytest tests/ -v --cov`
- [ ] All tests passing ✓
- [ ] Code review complete
- [ ] Load testing completed (optional but recommended)
- [ ] Backup and restore process tested
- [ ] Failover procedures tested

### Documentation
- [ ] Update README with production URL
- [ ] Create incident response runbook
- [ ] Document backup/restore procedures
- [ ] Create admin guide
- [ ] Document monitoring dashboards

## Deployment Day (2-4 hours)

### Pre-Deployment Verification
- [ ] Final code review
- [ ] All tests passing
- [ ] Database backup completed
- [ ] Rollback plan documented
- [ ] Team on standby for monitoring

### Configuration
- [ ] `.env` file with production values
- [ ] Database connection tested
- [ ] Email service configured and tested
- [ ] Error tracking (Sentry) configured
- [ ] CDN/S3 configured (if using)
- [ ] SSL certificate installed

### Infrastructure Setup
- [ ] Server/instance provisioned and secured
- [ ] Database created and migrated
- [ ] Load balancer configured
- [ ] DNS records updated (but not yet pointing to new server)
- [ ] Monitoring and alerts active
- [ ] Backup schedule configured

### Application Deployment
- [ ] Build Docker image: `docker build -t notesapp:1.0.0 .`
- [ ] Push to registry: `docker push ...`
- [ ] Run migrations: `flask db upgrade`
- [ ] Create admin user: `flask shell` → create User
- [ ] Verify health check: `/health` returns 200
- [ ] Test core flows in staging

### Post-Deployment Verification
- [ ] Home page loads (/) → 200
- [ ] Explore page loads (/explore) → 200
- [ ] Registration works (/register)
- [ ] Login works (/login)
- [ ] Upload works (/notes/upload)
- [ ] Health check works (/health) → 200
- [ ] Static assets load (CSS, images)
- [ ] Email notifications work (if applicable)
- [ ] Error tracking working (test 500 error)
- [ ] Monitoring dashboards show data

### Switch Over
- [ ] Update DNS records to point to new server
- [ ] Monitor error rates (should be near 0%)
- [ ] Monitor response times
- [ ] Check logs for any issues
- [ ] Verify database backups running
- [ ] Announce production launch

## Post-Deployment (1-2 days)

### Monitoring
- [ ] Monitor error logs hourly for first 24 hours
- [ ] Check performance metrics
- [ ] Verify backup processes completed
- [ ] Monitor user sign-ups and activity
- [ ] Check for any 5XX errors
- [ ] Verify SSL certificate valid

### Communication
- [ ] Announce launch to users
- [ ] Send status email to stakeholders
- [ ] Update social media (if applicable)
- [ ] Monitor support channels for issues

### Documentation
- [ ] Document deployment process and timing
- [ ] Update wiki/docs with new URLs
- [ ] Record lessons learned
- [ ] Update runbooks based on actual experience

## One Week Post-Deployment

### Stability Verification
- [ ] Application still running smoothly
- [ ] No unexpected errors
- [ ] Database performing well
- [ ] Backups completed successfully
- [ ] Monitoring system working

### Cleanup
- [ ] Remove old development data from staging
- [ ] Rotate temporary credentials
- [ ] Archive deployment logs
- [ ] Update version info in documentation

## Monthly Tasks

- [ ] Review security logs
- [ ] Update dependencies and security patches
- [ ] Verify backup restore works
- [ ] Check monitoring alerts configuration
- [ ] Review user feedback and issues
- [ ] Performance analysis

## Critical Alerts to Setup

- [ ] Application down (health check failing)
- [ ] High error rate (> 5%)
- [ ] Database connection failures
- [ ] Disk space running low
- [ ] CPU usage sustained > 80%
- [ ] Memory usage sustained > 80%
- [ ] SSL certificate expiring (14 days)

## Rollback Plan

**If something goes wrong:**

1. **Immediate actions** (within 5 minutes)
   - Switch DNS back to old server
   - Disable new deployment
   - Alert team

2. **Investigation** (within 30 minutes)
   - Check application logs
   - Check database logs
   - Review metrics and dashboards

3. **Recovery** (immediate or rollback)
   - Restart with last known good configuration
   - Restore database from backup if needed
   - Verify application works

4. **Post-incident** (after stabilization)
   - Document root cause
   - Create fix
   - Test fix thoroughly
   - Plan for re-deployment

## Deployment Commands Reference

```bash
# Build Docker image
docker build -t notesapp:1.0.0 .

# Run with docker-compose (local)
docker-compose up -d

# SSH into production server
ssh -i key.pem user@production-url

# Check application status
systemctl status notesapp          # systemd
supervisorctl status               # supervisor
docker ps                          # Docker

# View logs
tail -f /var/log/notesapp/gunicorn.log
docker logs notesapp-web

# Restart application
systemctl restart notesapp
docker-compose restart web

# Database migration
flask db upgrade

# Create backup
pg_dump dbname > backup.sql
gzip backup.sql

# Restore backup
gunzip backup.sql.gz
psql dbname < backup.sql

# Test health check
curl https://notesapp.com/health
```

## Emergency Contacts

- **DevOps Lead**: [name] [phone/email]
- **Database Admin**: [name] [phone/email]
- **Security Team**: [name] [phone/email]
- **On-Call**: [escalation process]

---

✅ **All items checked? You're ready to deploy!**

Last Updated: May 2026
