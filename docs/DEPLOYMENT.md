# Ankio Deployment Guide

## Table of Contents
1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Environment Setup](#environment-setup)
4. [Deployment Platforms](#deployment-platforms)
5. [Deployment Process](#deployment-process)
6. [Post-Deployment](#post-deployment)
7. [Rollback Procedures](#rollback-procedures)
8. [Troubleshooting](#troubleshooting)

## Overview

This guide covers the deployment process for the Ankio application, including both frontend (Next.js) and backend (FastAPI) components.

### Architecture

- **Frontend**: Next.js application deployed to Vercel
- **Backend**: FastAPI application deployed to Railway
- **Database**: PostgreSQL (Railway managed)
- **Cache**: Redis (Railway managed)
- **CDN**: Cloudflare (optional)
- **Monitoring**: Prometheus + Grafana
- **Error Tracking**: Sentry

## Prerequisites

### Required Tools

```bash
# Install required CLI tools
npm install -g vercel
npm install -g @railway/cli

# AWS CLI (for backups and S3)
brew install awscli  # macOS
# or
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip && sudo ./aws/install

# Docker
# Install from https://docs.docker.com/get-docker/
```

### Access Requirements

- GitHub repository access
- Vercel account with project access
- Railway account with project access
- AWS account (for S3 backups)
- Domain registrar access (for DNS configuration)

## Environment Setup

### 1. Environment Variables

Copy the environment template and configure:

```bash
cp .env.production.template .env.production
# Edit .env.production with actual values
```

### 2. Secrets Management

#### Vercel Environment Variables

**⚠️ Important**: Environment variables should be set via Vercel dashboard, not in `vercel.json`.

**Via Dashboard (Recommended)**:
1. Go to Project Settings → Environment Variables
2. Add required variables:
   - `NEXT_PUBLIC_API_URL`
   - `NEXT_PUBLIC_CONVEX_URL`
   - `NEXT_PUBLIC_SENTRY_DSN`
3. Select environment: Production, Preview, Development
4. Click **Save**

**Via CLI (Alternative)**:
```bash
# Set production environment variables
vercel env add NEXT_PUBLIC_API_URL production
vercel env add NEXT_PUBLIC_CONVEX_URL production
vercel env add NEXT_PUBLIC_SENTRY_DSN production
```

**Hobby Plan Limitations**:
- Environment variables cannot be referenced from `vercel.json` using `@secret` syntax
- All secrets must be configured directly in Vercel dashboard
- No programmatic secret management on Hobby plan

#### Railway Environment Variables

```bash
# Set via Railway CLI
railway variables set DATABASE_URL="postgresql://..."
railway variables set REDIS_URL="redis://..."
railway variables set JWT_SECRET_KEY="your-secret-key"
```

### 3. SSL Certificates

For custom domains, SSL certificates are automatically managed by:
- Vercel: Automatic SSL via Let's Encrypt
- Railway: Automatic SSL via Let's Encrypt
- Cloudflare: Universal SSL (if using Cloudflare)

## Deployment Platforms

### Vercel (Frontend)

#### Initial Setup

```bash
# Link project to Vercel
cd frontend
vercel link

# Configure project settings
vercel project edit
```

**⚠️ Important: Configure Root Directory**

Since this is a monorepo, you MUST configure the Root Directory in Vercel dashboard:

1. Go to Project Settings → General
2. Find **Root Directory** setting
3. Set value to: `frontend`
4. Click **Save**

Without this setting, Vercel cannot find Next.js and deployment will fail.

#### Deployment Configuration

The `frontend/vercel.json` file configures:
- Headers and security (CSP, HSTS, X-Frame-Options)
- Redirects and rewrites
- Cron jobs (daily schedule only on Hobby plan)

**Note**: Build settings are auto-detected by Vercel. Do not manually configure:
- `buildCommand`
- `installCommand`
- `outputDirectory`

These settings cause conflicts and should be left to auto-detection.

### Railway (Backend)

#### Initial Setup

```bash
# Login to Railway
railway login

# Link project
cd backend
railway link

# Initialize services
railway service create backend
railway service create postgres
railway service create redis
```

#### Deployment Configuration

The `railway.toml` file configures:
- Docker build settings
- Resource limits
- Auto-scaling
- Health checks
- Volumes

## Deployment Process

### Pre-Deployment Checklist

- [ ] All tests passing
- [ ] Code reviewed and approved
- [ ] Environment variables configured
- [ ] Database migrations prepared
- [ ] Backup current production data
- [ ] Update version numbers
- [ ] Create release notes

### Frontend Deployment (Vercel)

#### Automatic Deployment (Recommended)

Push to main branch triggers automatic deployment:

```bash
git push origin main
```

#### Manual Deployment

```bash
cd frontend
npm run build
vercel --prod
```

#### Verify Deployment

```bash
# Check deployment status
vercel ls

# View logs
vercel logs

# Run health check
curl https://yourdomain.com/api/health
```

### Backend Deployment (Railway)

#### Automatic Deployment (Recommended)

Push to main branch triggers automatic deployment:

```bash
git push origin main
```

#### Manual Deployment

```bash
cd backend
railway up

# Or with specific service
railway up --service backend
```

#### Database Migrations

```bash
# Run migrations before deployment
railway run alembic upgrade head

# Or as part of deployment
# Configured in Dockerfile CMD
```

#### Verify Deployment

```bash
# Check deployment status
railway status

# View logs
railway logs

# Run health check
curl https://api.yourdomain.com/health
```

### Docker Deployment (Alternative)

#### Build and Push Images

```bash
# Build images
docker build -t ankio/backend:latest ./backend
docker build -t ankio/frontend:latest ./frontend

# Push to registry
docker push ankio/backend:latest
docker push ankio/frontend:latest
```

#### Deploy with Docker Compose

```bash
# Production deployment
docker-compose -f docker-compose.yml --profile production up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

## Post-Deployment

### 1. Health Checks

Run comprehensive health checks:

```bash
./scripts/health-check.sh
```

### 2. Smoke Tests

```bash
# Test critical endpoints
curl https://api.yourdomain.com/health
curl https://api.yourdomain.com/api/v1/users
curl https://yourdomain.com

# Run automated smoke tests
npm run test:e2e:production
```

### 3. Monitor Metrics

- Check Grafana dashboards: https://monitoring.yourdomain.com
- Review Sentry for new errors: https://sentry.io
- Monitor application logs

### 4. Performance Verification

```bash
# Run performance tests
npm run test:performance

# Check Core Web Vitals
lighthouse https://yourdomain.com --view
```

### 5. Security Scan

```bash
# Run security audit
npm audit
pip-audit

# Check SSL configuration
nmap --script ssl-cert,ssl-enum-ciphers -p 443 yourdomain.com
```

## Rollback Procedures

### Vercel Rollback

#### Via Dashboard

1. Go to Vercel dashboard
2. Select project
3. Go to "Deployments"
4. Find previous stable deployment
5. Click "..." menu → "Promote to Production"

#### Via CLI

```bash
# List deployments
vercel ls

# Rollback to specific deployment
vercel rollback [deployment-url]

# Or rollback to previous
vercel rollback
```

### Railway Rollback

#### Via Dashboard

1. Go to Railway dashboard
2. Select project and service
3. Go to "Deployments"
4. Find previous stable deployment
5. Click "Rollback"

#### Via CLI

```bash
# Rollback to previous deployment
railway rollback --previous

# Or rollback to specific deployment
railway rollback [deployment-id]
```

### Database Rollback

```bash
# Rollback migrations
railway run alembic downgrade -1

# Restore from backup
./scripts/restore-backup.sh [backup-date]
```

## Troubleshooting

### Common Issues

#### 0. Vercel Hobby Plan Limitations

**Error: "Cron expression would run more than once per day"**
```
Solution: Change cron schedule to daily execution only
Example: "0 9 * * *" (daily at 9 AM)
```

**Error: "Multi-region deployment restricted to Pro/Enterprise"**
```
Solution: Remove "regions" array from vercel.json
Vercel will auto-select the best region
```

**Error: "No Next.js version detected"**
```
Solution: Configure Root Directory in Vercel dashboard
Set Root Directory to: frontend
```

**Error: "Environment Variable references Secret which does not exist"**
```
Solution: Remove env/build.env from vercel.json
Set environment variables directly in Vercel dashboard
```

**Error: "Function timeout exceeds plan limit"**
```
Solution: Remove or reduce maxDuration in functions config
Hobby plan limit: 10 seconds
Pro plan limit: 60 seconds
```

#### 1. Build Failures

**Vercel Build Failure:**
```bash
# Check build logs
vercel logs --scope build

# Clear cache and rebuild
vercel --force
```

**Railway Build Failure:**
```bash
# Check build logs
railway logs --service backend

# Rebuild without cache
railway up --no-cache
```

#### 2. Environment Variable Issues

```bash
# Verify Vercel env vars
vercel env ls production

# Verify Railway env vars
railway variables
```

#### 3. Database Connection Issues

```bash
# Test database connection
railway run python -c "from app.database import engine; print(engine.url)"

# Check database status
railway service status postgres
```

#### 4. Memory Issues

```bash
# Increase Railway memory limit
railway service update backend --memory 1024

# Check current usage
railway metrics backend
```

#### 5. SSL/Certificate Issues

```bash
# Check certificate
openssl s_client -connect yourdomain.com:443 -servername yourdomain.com

# Force SSL renewal (Vercel)
vercel certs rm yourdomain.com
vercel certs add yourdomain.com
```

### Debug Mode

Enable debug logging:

```bash
# Vercel
vercel env add DEBUG true production

# Railway
railway variables set DEBUG=true LOG_LEVEL=DEBUG
```

### Support Contacts

- **Technical Issues**: tech-support@yourdomain.com
- **Urgent Issues**: Use PagerDuty or on-call rotation
- **Slack Channel**: #ankio-production-support

## Deployment Schedule

### Regular Deployments

- **Production**: Tuesdays and Thursdays, 10 AM PST
- **Staging**: Daily at 2 PM PST
- **Hotfixes**: As needed with approval

### Maintenance Windows

- **Scheduled**: First Sunday of month, 2-4 AM PST
- **Database**: Quarterly, announced 2 weeks prior
- **Emergency**: As needed with incident commander approval

## Best Practices

1. **Always backup before deployment**
2. **Deploy to staging first**
3. **Use feature flags for gradual rollout**
4. **Monitor metrics during and after deployment**
5. **Keep deployment documentation updated**
6. **Maintain runbooks for common issues**
7. **Practice rollback procedures regularly**
8. **Conduct post-deployment reviews**

## Additional Resources

- [Vercel Documentation](https://vercel.com/docs)
- [Railway Documentation](https://docs.railway.app)
- [Docker Documentation](https://docs.docker.com)
- [Monitoring Guide](./MONITORING.md)
- [Incident Response Guide](./INCIDENT-RESPONSE.md)