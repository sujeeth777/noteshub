# Deployment Guide

Complete guide for deploying NotesHub to production environments.

## Table of Contents

1. [Pre-Deployment Checklist](#pre-deployment-checklist)
2. [AWS EC2 + RDS Deployment](#aws-ec2--rds-deployment)
3. [Heroku Deployment](#heroku-deployment)
4. [DigitalOcean App Platform](#digitalocean-app-platform)
5. [Docker Kubernetes (K8s)](#docker-kubernetes)
6. [Monitoring and Maintenance](#monitoring-and-maintenance)

## Pre-Deployment Checklist

- [ ] Generate strong `SECRET_KEY`: `python -c 'import secrets; print(secrets.token_hex(32))'`
- [ ] Database backups configured
- [ ] SSL/HTTPS certificates ready
- [ ] Environment variables set (no hardcoded secrets)
- [ ] All tests passing: `pytest tests/ -v`
- [ ] Static files collected and served via CDN
- [ ] Error tracking (Sentry) configured
- [ ] Rate limiting configured
- [ ] Email service configured (SendGrid/Mailgun)
- [ ] Security headers enabled
- [ ] Database migrations tested
- [ ] Health check endpoint tested
- [ ] Logging configured and tested

## AWS EC2 + RDS Deployment

### Step 1: Create RDS PostgreSQL Instance

```bash
# Using AWS CLI
aws rds create-db-instance \
  --db-instance-identifier notesapp-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --master-username dbadmin \
  --master-user-password "strong-password-here" \
  --allocated-storage 20 \
  --storage-type gp2 \
  --publicly-accessible false \
  --multi-az \
  --backup-retention-period 30 \
  --region us-east-1

# Note the endpoint (e.g., notesapp-db.xxx.us-east-1.rds.amazonaws.com)
```

### Step 2: Launch EC2 Instance

```bash
# Create security group
aws ec2 create-security-group \
  --group-name notesapp-sg \
  --description "Security group for NotesHub" \
  --region us-east-1

# Add inbound rules
aws ec2 authorize-security-group-ingress \
  --group-name notesapp-sg \
  --protocol tcp --port 80 --cidr 0.0.0.0/0 \
  --region us-east-1

aws ec2 authorize-security-group-ingress \
  --group-name notesapp-sg \
  --protocol tcp --port 443 --cidr 0.0.0.0/0 \
  --region us-east-1

# Launch instance (Ubuntu 22.04)
aws ec2 run-instances \
  --image-id ami-0c55b159cbfafe1f0 \
  --instance-type t3.medium \
  --security-groups notesapp-sg \
  --key-name your-key-pair \
  --region us-east-1
```

### Step 3: Configure EC2 Instance

```bash
# SSH into instance
ssh -i your-key.pem ec2-user@your-instance-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3.11 python3-pip python3-venv \
  postgresql-client nginx supervisor git

# Clone repository
git clone https://github.com/yourorg/notesapp.git
cd notesapp

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install Python packages
pip install -r requirements.txt

# Create .env file with production values
cat > .env << EOF
FLASK_ENV=production
SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
DATABASE_URL=postgresql://dbadmin:password@notesapp-db.xxx.us-east-1.rds.amazonaws.com:5432/notesapp
SESSION_COOKIE_SECURE=True
LOG_LEVEL=INFO
SENTRY_DSN=<your-sentry-dsn>
EOF

# Initialize database
flask db upgrade

# Create admin user
flask shell
>>> from models import db, User
>>> admin = User(username='admin', email='admin@example.com')
>>> admin.set_password('strong-admin-password')
>>> db.session.add(admin)
>>> db.session.commit()
>>> exit()
```

### Step 4: Configure Nginx

```bash
# Create Nginx configuration
sudo tee /etc/nginx/sites-available/notesapp > /dev/null <<EOF
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Redirect to HTTPS
    return 301 https://\$server_name\$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;
    
    # SSL certificates (Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    
    client_max_body_size 50M;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_redirect off;
        
        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
    }
    
    location /static/ {
        alias /home/ec2-user/notesapp/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
EOF

# Enable site
sudo ln -s /etc/nginx/sites-available/notesapp /etc/nginx/sites-enabled/

# Test configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

### Step 5: Configure Supervisor

```bash
# Create Gunicorn service
sudo tee /etc/supervisor/conf.d/notesapp.conf > /dev/null <<EOF
[program:notesapp]
directory=/home/ec2-user/notesapp
command=/home/ec2-user/notesapp/venv/bin/gunicorn \
    --workers 4 \
    --worker-class sync \
    --bind 127.0.0.1:5000 \
    --timeout 120 \
    --access-logfile /var/log/notesapp/access.log \
    --error-logfile /var/log/notesapp/error.log \
    app:app
user=ec2-user
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/notesapp/gunicorn.log
environment=PATH="/home/ec2-user/notesapp/venv/bin",\
    FLASK_ENV="production",\
    DATABASE_URL="postgresql://...",\
    SECRET_KEY="..."
EOF

# Create log directory
sudo mkdir -p /var/log/notesapp
sudo chown ec2-user:ec2-user /var/log/notesapp

# Update supervisor
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start notesapp
```

### Step 6: Setup HTTPS with Let's Encrypt

```bash
# Install certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtain certificate
sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# Auto-renewal (already enabled by default)
sudo systemctl status certbot.timer
```

### Step 7: Database Backups

```bash
# Create backup script
cat > ~/backup-db.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/home/ec2-user/backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="$BACKUP_DIR/notesapp_$TIMESTAMP.sql"

mkdir -p $BACKUP_DIR

# Backup RDS database
PGPASSWORD="your-password" pg_dump -h notesapp-db.xxx.rds.amazonaws.com \
    -U dbadmin notesapp > $BACKUP_FILE

# Compress
gzip $BACKUP_FILE

# Keep only last 30 days
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete

# Upload to S3
aws s3 cp "$BACKUP_FILE.gz" s3://notesapp-backups/

echo "Backup completed: $BACKUP_FILE.gz"
EOF

chmod +x ~/backup-db.sh

# Schedule with cron (daily at 2 AM)
(crontab -l 2>/dev/null; echo "0 2 * * * /home/ec2-user/backup-db.sh") | crontab -
```

## Heroku Deployment

### One-Click Deployment

```bash
# Login to Heroku
heroku login

# Create app
heroku create notesapp

# Add PostgreSQL addon
heroku addons:create heroku-postgresql:standard-0 --app notesapp

# Set environment variables
heroku config:set FLASK_ENV=production --app notesapp
heroku config:set SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))') --app notesapp
heroku config:set SENTRY_DSN=<your-sentry-dsn> --app notesapp

# Add buildpacks
heroku buildpacks:add heroku/python --app notesapp

# Create Procfile
echo "web: gunicorn app:app" > Procfile
echo "release: flask db upgrade" >> Procfile

# Deploy
git push heroku main

# View logs
heroku logs --tail --app notesapp

# Open app
heroku open --app notesapp
```

## DigitalOcean App Platform

### Deploy via DigitalOcean CLI

```bash
# Install doctl
# https://github.com/digitalocean/doctl

# Authenticate
doctl auth init

# Create app from specification
cat > app-spec.yaml << EOF
name: notesapp
services:
  - name: web
    github:
      repo: yourorg/notesapp
      branch: main
    build_command: pip install -r requirements.txt
    run_command: gunicorn app:app
    envs:
      - key: FLASK_ENV
        value: production
      - key: SECRET_KEY
        scope: RUN_AND_BUILD_TIME
        value: <secret>
    http_port: 5000
databases:
  - name: db
    engine: PG
    version: 14
EOF

# Deploy
doctl apps create --spec app-spec.yaml
```

## Docker Kubernetes

### Build and Push Docker Image

```bash
# Build image
docker build -t notesapp:1.0.0 .

# Tag for registry
docker tag notesapp:1.0.0 gcr.io/your-project/notesapp:1.0.0

# Push to Google Container Registry
docker push gcr.io/your-project/notesapp:1.0.0
```

### Deploy to GKE

```bash
# Create Kubernetes deployment
cat > k8s-deployment.yaml << EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: notesapp
spec:
  replicas: 3
  selector:
    matchLabels:
      app: notesapp
  template:
    metadata:
      labels:
        app: notesapp
    spec:
      containers:
      - name: notesapp
        image: gcr.io/your-project/notesapp:1.0.0
        ports:
        - containerPort: 5000
        env:
        - name: FLASK_ENV
          value: production
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: database-url
        resources:
          requests:
            memory: "128Mi"
            cpu: "100m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 30
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: notesapp-service
spec:
  type: LoadBalancer
  ports:
  - protocol: TCP
    port: 80
    targetPort: 5000
  selector:
    app: notesapp
EOF

# Deploy
kubectl apply -f k8s-deployment.yaml

# Check deployment
kubectl get deployments
kubectl get pods
```

## Monitoring and Maintenance

### Health Checks

```bash
# Manual health check
curl https://yourdomain.com/health

# Expected response:
# {"status": "healthy", "timestamp": "2024-05-11T10:30:00Z"}
```

### Log Aggregation

```bash
# View Gunicorn logs (EC2)
sudo tail -f /var/log/notesapp/gunicorn.log

# View application logs
curl https://yourdomain.com/logs -H "Authorization: Bearer <admin-token>"
```

### Performance Monitoring

- Set up CloudWatch (AWS) or Stackdriver (GCP)
- Monitor CPU, memory, disk usage
- Track request latency and error rates
- Set up alerts for critical metrics

### Regular Maintenance

- **Weekly**: Check logs for errors
- **Monthly**: Update dependencies (`pip list --outdated`)
- **Quarterly**: Security audit and penetration test
- **Annually**: SOC 2 compliance review

### Rollback Strategy

```bash
# Keep previous deployments available
docker tag notesapp:current notesapp:1.0.0-backup

# Roll back to previous version
docker tag notesapp:previous notesapp:current
docker push notesapp:current
```

---

For questions or issues, contact [support@notesapp.com](mailto:support@notesapp.com)
