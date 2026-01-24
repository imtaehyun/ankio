# Ankio Incident Response Guide

## Table of Contents
1. [Overview](#overview)
2. [Incident Severity Levels](#incident-severity-levels)
3. [Incident Response Process](#incident-response-process)
4. [Roles and Responsibilities](#roles-and-responsibilities)
5. [Communication Protocols](#communication-protocols)
6. [Runbooks](#runbooks)
7. [Post-Incident Process](#post-incident-process)
8. [Contact Information](#contact-information)

## Overview

This guide outlines the incident response process for the Ankio application. It provides procedures for detecting, responding to, and recovering from production incidents.

### Incident Definition

An incident is any event that:
- Causes service degradation or outage
- Impacts user experience
- Compromises data security or integrity
- Violates SLA commitments
- Requires immediate attention

## Incident Severity Levels

### SEV-1: Critical

**Definition**: Complete service outage or critical security breach

**Impact**:
- All users affected
- Core functionality unavailable
- Data loss or corruption risk
- Security breach confirmed

**Response Time**: < 15 minutes

**Examples**:
- Application completely down
- Database corruption
- Payment system failure
- Customer data breach

### SEV-2: Major

**Definition**: Significant service degradation affecting many users

**Impact**:
- >30% of users affected
- Key features unavailable
- Performance severely degraded
- Potential data integrity issues

**Response Time**: < 30 minutes

**Examples**:
- Authentication service down
- API response times >5 seconds
- Search functionality broken
- Partial database outage

### SEV-3: Minor

**Definition**: Limited service degradation affecting some users

**Impact**:
- <30% of users affected
- Non-critical features unavailable
- Moderate performance degradation
- Workarounds available

**Response Time**: < 2 hours

**Examples**:
- Slow page loads for specific regions
- Email notifications delayed
- Minor UI issues
- Non-critical API endpoints failing

### SEV-4: Low

**Definition**: Minor issues with minimal user impact

**Impact**:
- Individual users affected
- Cosmetic issues
- Minor inconveniences
- No data or security impact

**Response Time**: < 24 hours

**Examples**:
- UI alignment issues
- Typos in error messages
- Non-critical log errors
- Development environment issues

## Incident Response Process

### 1. Detection

**Automated Detection**:
- Monitoring alerts (Prometheus/Grafana)
- Error tracking (Sentry)
- Health check failures
- Log anomalies

**Manual Detection**:
- User reports
- Support tickets
- Internal testing
- Security scans

### 2. Triage

```mermaid
flowchart TD
    A[Incident Detected] --> B{Assess Severity}
    B -->|SEV-1| C[Page On-Call]
    B -->|SEV-2| D[Alert Team]
    B -->|SEV-3| E[Create Ticket]
    B -->|SEV-4| F[Log Issue]
    C --> G[Form Response Team]
    D --> G
    E --> H[Schedule Fix]
    F --> H
```

**Triage Checklist**:
- [ ] Determine impact scope
- [ ] Assess severity level
- [ ] Check for security implications
- [ ] Identify affected services
- [ ] Estimate time to resolution

### 3. Response

#### Immediate Actions

**SEV-1/SEV-2**:
1. Acknowledge incident in PagerDuty
2. Join incident Slack channel (#incident-YYYY-MM-DD-XXX)
3. Start incident timeline document
4. Notify stakeholders
5. Begin investigation

**SEV-3/SEV-4**:
1. Create Jira ticket
2. Assign to appropriate team
3. Update status page if needed

#### Investigation Steps

1. **Gather Information**:
   ```bash
   # Check service status
   ./scripts/health-check.sh

   # View recent deployments
   railway deployments
   vercel ls

   # Check error logs
   railway logs --service backend --lines 100
   kubectl logs -f deployment/backend

   # Query metrics
   curl http://prometheus:9090/api/v1/query?query=up
   ```

2. **Identify Root Cause**:
   - Review recent changes
   - Check monitoring dashboards
   - Analyze error patterns
   - Examine system resources

3. **Mitigation**:
   - Apply immediate fix
   - Rollback if necessary
   - Scale resources if needed
   - Implement workaround

### 4. Resolution

#### Rollback Procedures

**Quick Rollback**:
```bash
# Vercel (Frontend)
vercel rollback

# Railway (Backend)
railway rollback --previous

# Docker
docker-compose down
docker-compose up -d --scale backend=0
docker-compose up -d
```

#### Emergency Fixes

**Database Issues**:
```sql
-- Kill long-running queries
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE state = 'active'
  AND query_start < now() - interval '5 minutes';

-- Reset connections
ALTER DATABASE ankio_production
CONNECTION LIMIT 0;

ALTER DATABASE ankio_production
CONNECTION LIMIT 100;
```

**Cache Issues**:
```bash
# Flush Redis cache
redis-cli FLUSHALL

# Restart Redis
docker restart ankio-redis
```

**Resource Scaling**:
```bash
# Scale Railway service
railway service update backend --replicas 5

# Scale Kubernetes deployment
kubectl scale deployment backend --replicas=5

# Increase memory limits
railway service update backend --memory 2048
```

### 5. Recovery

**Verification Steps**:
- [ ] Run health checks
- [ ] Verify key user flows
- [ ] Check error rates
- [ ] Monitor performance metrics
- [ ] Confirm data integrity

**Communication**:
- Update status page
- Notify stakeholders
- Send user communication if needed

## Roles and Responsibilities

### Incident Commander (IC)

**Responsibilities**:
- Overall incident coordination
- Decision making authority
- External communication
- Resource allocation

**Not Responsible For**:
- Technical investigation
- Implementing fixes

### Technical Lead

**Responsibilities**:
- Technical investigation
- Solution development
- Coordinate engineering response
- Technical documentation

### Communications Lead

**Responsibilities**:
- Status page updates
- Stakeholder notifications
- Customer communication
- Internal updates

### Scribe

**Responsibilities**:
- Document timeline
- Record decisions
- Track action items
- Prepare post-incident report

## Communication Protocols

### Internal Communication

**Slack Channels**:
- `#incident-active`: Active incident coordination
- `#incident-YYYY-MM-DD-XXX`: Specific incident channel
- `#engineering`: Engineering updates
- `#customer-support`: Support team updates

**Status Updates**:
- Every 30 minutes for SEV-1
- Every hour for SEV-2
- As needed for SEV-3/4

### External Communication

**Status Page Updates**:

Template:
```markdown
**Investigating** - We are investigating reports of [issue description].
Our team is actively working on identifying the cause.

**Identified** - We have identified the issue as [root cause].
A fix is being implemented.

**Monitoring** - A fix has been implemented and we are monitoring the results.

**Resolved** - This incident has been resolved.
```

**Customer Email Template**:

```markdown
Subject: [Service Name] Service Disruption - [Date]

Dear Customer,

We experienced a service disruption affecting [affected service]
between [start time] and [end time] UTC.

Impact:
- [Specific impact description]

Resolution:
- [What was done to fix]

We apologize for any inconvenience this may have caused.

Best regards,
The Ankio Team
```

## Runbooks

### Service Down Runbook

```bash
#!/bin/bash
# Service recovery runbook

# 1. Check service status
kubectl get pods -n production
docker ps

# 2. Check recent deployments
kubectl rollout history deployment/backend

# 3. Check logs for errors
kubectl logs -f deployment/backend --tail=100

# 4. Restart service if needed
kubectl rollout restart deployment/backend

# 5. Scale if necessary
kubectl scale deployment/backend --replicas=5

# 6. Verify recovery
curl https://api.yourdomain.com/health
```

### Database Recovery Runbook

```bash
#!/bin/bash
# Database recovery runbook

# 1. Check database status
psql -h localhost -U ankio -c "SELECT 1"

# 2. Check connections
psql -c "SELECT count(*) FROM pg_stat_activity"

# 3. Kill zombie connections
psql -c "SELECT pg_terminate_backend(pid)
         FROM pg_stat_activity
         WHERE state = 'idle in transaction'
         AND state_change < now() - interval '10 minutes'"

# 4. Restore from backup if needed
./scripts/restore-backup.sh latest

# 5. Verify data integrity
psql -c "SELECT COUNT(*) FROM users"
```

### High Load Runbook

```bash
#!/bin/bash
# High load mitigation runbook

# 1. Identify load source
netstat -an | grep :8000 | wc -l

# 2. Enable rate limiting
redis-cli SET rate_limit_enabled true

# 3. Scale services
railway service update backend --replicas 10

# 4. Enable CDN caching
curl -X POST https://api.cloudflare.com/client/v4/zones/ZONE_ID/cache_level \
  -H "Authorization: Bearer TOKEN" \
  -d '{"value":"aggressive"}'

# 5. Monitor improvement
watch -n 5 'curl -s http://prometheus:9090/api/v1/query?query=rate(http_requests_total[1m])'
```

## Post-Incident Process

### Timeline

- **T+0**: Incident resolved
- **T+24h**: Initial incident report due
- **T+48h**: Post-incident review meeting
- **T+72h**: Final report and action items
- **T+1w**: Action items progress check

### Post-Incident Report Template

```markdown
# Incident Report: [Incident ID]

## Summary
- **Date**: [Date]
- **Duration**: [Duration]
- **Severity**: [SEV-X]
- **Impact**: [User impact]

## Timeline
- [Time]: Detection
- [Time]: Response initiated
- [Time]: Root cause identified
- [Time]: Fix implemented
- [Time]: Resolution confirmed

## Root Cause
[Detailed root cause analysis]

## Contributing Factors
1. [Factor 1]
2. [Factor 2]

## Resolution
[What was done to resolve]

## Lessons Learned
### What Went Well
- [Item 1]
- [Item 2]

### What Could Be Improved
- [Item 1]
- [Item 2]

## Action Items
- [ ] [Action 1] - Owner - Due Date
- [ ] [Action 2] - Owner - Due Date

## Prevention Measures
[Steps to prevent recurrence]
```

### Blameless Post-Mortem

**Guidelines**:
- Focus on improving systems, not blaming individuals
- Assume everyone did their best with available information
- Identify process improvements
- Share learnings broadly
- Create actionable items

## Contact Information

### On-Call Rotation

**PagerDuty**: https://ankio.pagerduty.com

**Schedule**:
- Primary: Rotates weekly
- Secondary: Rotates weekly
- Manager: Always escalation point

### Escalation Chain

1. **Level 1**: On-call Engineer
   - Response time: 15 minutes
   - Phone: Via PagerDuty

2. **Level 2**: Technical Lead
   - Response time: 30 minutes
   - Phone: Via PagerDuty

3. **Level 3**: Engineering Manager
   - Response time: 45 minutes
   - Phone: +1-XXX-XXX-XXXX

4. **Level 4**: VP of Engineering
   - Response time: 60 minutes
   - Phone: +1-XXX-XXX-XXXX

### Key Contacts

| Role | Name | Contact | When to Contact |
|------|------|---------|-----------------|
| DevOps Lead | John Doe | john@ankio.com | Infrastructure issues |
| Backend Lead | Jane Smith | jane@ankio.com | API/Backend issues |
| Frontend Lead | Bob Wilson | bob@ankio.com | UI/Frontend issues |
| Security Lead | Alice Brown | alice@ankio.com | Security incidents |
| Database Admin | Charlie Davis | charlie@ankio.com | Database issues |
| Customer Success | Eve Johnson | eve@ankio.com | Customer communication |

### External Contacts

| Service | Contact | Account # | Use For |
|---------|---------|-----------|---------|
| AWS Support | 1-800-XXX-XXXX | 123456789 | AWS infrastructure |
| Railway Support | support@railway.app | UID-XXX | Railway deployment |
| Vercel Support | support@vercel.com | team_XXX | Vercel deployment |
| Cloudflare | support@cloudflare.com | ACC-XXX | CDN/DNS issues |

## Training and Drills

### Incident Response Training

**Frequency**: Quarterly

**Topics**:
- Incident classification
- Communication protocols
- Tool usage
- Runbook execution

### Game Days

**Frequency**: Monthly

**Scenarios**:
- Service outage simulation
- Database failure
- DDoS attack
- Data breach response

### Chaos Engineering

**Tools**:
- Chaos Monkey
- Gremlin
- Litmus

**Tests**:
- Random pod deletion
- Network latency injection
- CPU/Memory stress
- Database connection limits

## Appendix

### Useful Commands

```bash
# System status
systemctl status ankio-*

# Docker status
docker stats

# Kubernetes status
kubectl get all -A

# Database queries
psql -c "SELECT * FROM pg_stat_activity"

# Redis status
redis-cli INFO

# Network connections
ss -tulpn

# Disk usage
df -h

# Memory usage
free -h

# CPU usage
top -b -n 1
```

### Log Locations

- Backend: `/var/log/ankio/backend.log`
- Frontend: `/var/log/ankio/frontend.log`
- Nginx: `/var/log/nginx/access.log`
- PostgreSQL: `/var/log/postgresql/postgresql.log`
- System: `/var/log/syslog`

### Monitoring URLs

- Grafana: https://monitoring.yourdomain.com
- Prometheus: http://prometheus.internal:9090
- Sentry: https://sentry.io/organizations/ankio
- Status Page: https://status.yourdomain.com