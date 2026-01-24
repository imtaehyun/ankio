# Ankio Monitoring Guide

## Table of Contents
1. [Overview](#overview)
2. [Monitoring Stack](#monitoring-stack)
3. [Metrics Collection](#metrics-collection)
4. [Logging](#logging)
5. [Alerting](#alerting)
6. [Dashboards](#dashboards)
7. [Performance Monitoring](#performance-monitoring)
8. [Troubleshooting](#troubleshooting)

## Overview

This guide covers the monitoring and observability setup for the Ankio application, including metrics collection, logging, alerting, and performance monitoring.

### Monitoring Architecture

```
Application → Metrics → Prometheus → Grafana
     ↓          ↓           ↓           ↓
    Logs → Fluent Bit → Elasticsearch → Kibana
     ↓                       ↓
   Errors → Sentry      AlertManager → Slack/PagerDuty
```

## Monitoring Stack

### Components

| Component | Purpose | Access URL |
|-----------|---------|------------|
| Prometheus | Metrics collection | http://prometheus.internal:9090 |
| Grafana | Visualization | https://monitoring.yourdomain.com |
| AlertManager | Alert routing | http://alertmanager.internal:9093 |
| Sentry | Error tracking | https://sentry.io/organizations/ankio |
| Elasticsearch | Log storage | http://elasticsearch.internal:9200 |
| Kibana | Log analysis | https://logs.yourdomain.com |
| Fluent Bit | Log forwarding | N/A (agent) |

### Installation

#### Docker Compose Setup

```yaml
# monitoring/docker-compose.yml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus:latest
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
    ports:
      - "9090:9090"

  grafana:
    image: grafana/grafana:latest
    volumes:
      - ./grafana/grafana.ini:/etc/grafana/grafana.ini
      - grafana_data:/var/lib/grafana
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=${GRAFANA_PASSWORD}
    ports:
      - "3000:3000"

  alertmanager:
    image: prom/alertmanager:latest
    volumes:
      - ./alertmanager.yml:/etc/alertmanager/alertmanager.yml
    ports:
      - "9093:9093"
```

## Metrics Collection

### Application Metrics

#### Backend (FastAPI)

```python
# app/metrics.py
from prometheus_client import Counter, Histogram, Gauge, generate_latest
from fastapi import Response

# Define metrics
request_count = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

request_duration = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration',
    ['method', 'endpoint']
)

active_users = Gauge(
    'active_users',
    'Number of active users'
)

# Metrics endpoint
@app.get("/metrics")
async def metrics():
    return Response(
        content=generate_latest(),
        media_type="text/plain"
    )
```

#### Frontend (Next.js)

```javascript
// pages/api/metrics.js
import { register, collectDefaultMetrics } from 'prom-client';

// Collect default metrics
collectDefaultMetrics({ register });

export default function handler(req, res) {
  res.setHeader('Content-Type', register.contentType);
  res.end(register.metrics());
}
```

### Infrastructure Metrics

#### Node Exporter

```bash
# Install node exporter
docker run -d \
  --name node-exporter \
  -p 9100:9100 \
  prom/node-exporter:latest
```

#### Database Metrics

```bash
# PostgreSQL exporter
docker run -d \
  --name postgres-exporter \
  -e DATA_SOURCE_NAME="postgresql://user:password@localhost:5432/db?sslmode=disable" \
  -p 9187:9187 \
  wrouesnel/postgres_exporter:latest

# Redis exporter
docker run -d \
  --name redis-exporter \
  -e REDIS_ADDR="redis://localhost:6379" \
  -p 9121:9121 \
  oliver006/redis_exporter:latest
```

### Custom Metrics

```python
# Track business metrics
@app.post("/api/v1/orders")
async def create_order(order: Order):
    # Increment business metric
    order_total.inc(order.amount)

    # Track processing time
    with order_processing_time.time():
        result = await process_order(order)

    return result
```

## Logging

### Log Levels

| Level | Usage | Example |
|-------|-------|---------|
| DEBUG | Detailed debugging | Variable values, function entry/exit |
| INFO | General information | Request received, process started |
| WARNING | Warning conditions | Deprecated API usage, retry attempts |
| ERROR | Error conditions | Database connection failed, API error |
| CRITICAL | Critical issues | System failure, data corruption |

### Structured Logging

#### Backend Configuration

```python
# app/logging_config.py
import logging
import json
from pythonjsonlogger import jsonlogger

# Configure JSON formatter
logHandler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter(
    fmt='%(timestamp)s %(level)s %(name)s %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logHandler.setFormatter(formatter)

# Set up logger
logger = logging.getLogger()
logger.addHandler(logHandler)
logger.setLevel(logging.INFO)

# Add request context
class RequestContextFilter(logging.Filter):
    def filter(self, record):
        record.request_id = get_request_id()
        record.user_id = get_current_user_id()
        return True

logger.addFilter(RequestContextFilter())
```

#### Frontend Configuration

```javascript
// lib/logger.js
import winston from 'winston';

const logger = winston.createLogger({
  level: process.env.LOG_LEVEL || 'info',
  format: winston.format.json(),
  defaultMeta: {
    service: 'frontend',
    environment: process.env.NODE_ENV
  },
  transports: [
    new winston.transports.Console(),
    new winston.transports.File({
      filename: 'error.log',
      level: 'error'
    })
  ]
});

export default logger;
```

### Log Aggregation

#### Fluent Bit Configuration

See `logging/fluent-bit.conf` for full configuration.

Key features:
- Collects logs from all containers
- Parses JSON logs
- Adds metadata
- Forwards to multiple destinations
- Filters sensitive data

### Log Queries

#### Kibana Queries

```
# Find all errors in the last hour
level:ERROR AND @timestamp:[now-1h TO now]

# Find slow API requests
duration:>1000 AND service:backend

# Find failed login attempts
event:login_failed AND ip:*

# Find database errors
logger:database AND level:ERROR
```

## Alerting

### Alert Rules

#### Prometheus Alert Rules

```yaml
# monitoring/alert_rules.yml
groups:
  - name: application
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          description: "Error rate is {{ $value }} errors per second"

      - alert: HighResponseTime
        expr: histogram_quantile(0.95, http_request_duration_seconds) > 1
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "High response time"
          description: "95th percentile response time is {{ $value }}s"

      - alert: DatabaseDown
        expr: up{job="postgresql"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Database is down"
          description: "PostgreSQL database is not responding"

      - alert: DiskSpacelow
        expr: node_filesystem_avail_bytes / node_filesystem_size_bytes < 0.1
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Low disk space"
          description: "Less than 10% disk space remaining"
```

### AlertManager Configuration

```yaml
# monitoring/alertmanager.yml
global:
  resolve_timeout: 5m
  slack_api_url: ${SLACK_WEBHOOK}

route:
  group_by: ['alertname', 'cluster', 'service']
  group_wait: 10s
  group_interval: 10s
  repeat_interval: 12h
  receiver: 'default'

  routes:
    - match:
        severity: critical
      receiver: 'pagerduty'
      continue: true

    - match:
        severity: warning
      receiver: 'slack'

receivers:
  - name: 'default'
    slack_configs:
      - channel: '#alerts'
        title: 'Alert: {{ .GroupLabels.alertname }}'
        text: '{{ range .Alerts }}{{ .Annotations.description }}{{ end }}'

  - name: 'pagerduty'
    pagerduty_configs:
      - service_key: ${PAGERDUTY_KEY}
        description: '{{ .GroupLabels.alertname }}'

  - name: 'slack'
    slack_configs:
      - channel: '#warnings'
        send_resolved: true
```

### Sentry Alerts

```javascript
// Sentry alert configuration
Sentry.init({
  beforeSend(event, hint) {
    // Custom alert logic
    if (event.level === 'error') {
      // Send critical errors to Slack
      notifySlack(event);
    }
    return event;
  }
});
```

## Dashboards

### Grafana Dashboard Setup

#### Application Dashboard

Key panels:
- Request rate (requests/second)
- Error rate (errors/minute)
- Response time (p50, p95, p99)
- Active users
- Database connections
- Cache hit rate

#### Infrastructure Dashboard

Key panels:
- CPU usage
- Memory usage
- Disk I/O
- Network traffic
- Container stats
- Database performance

#### Business Dashboard

Key panels:
- User registrations
- Active sessions
- API usage by endpoint
- Feature adoption
- Revenue metrics
- User engagement

### Dashboard JSON

```json
{
  "dashboard": {
    "title": "Ankio Production",
    "panels": [
      {
        "title": "Request Rate",
        "targets": [
          {
            "expr": "rate(http_requests_total[5m])"
          }
        ]
      },
      {
        "title": "Error Rate",
        "targets": [
          {
            "expr": "rate(http_requests_total{status=~\"5..\"}[5m])"
          }
        ]
      }
    ]
  }
}
```

## Performance Monitoring

### Application Performance Monitoring (APM)

#### Backend Performance

```python
# Trace performance with OpenTelemetry
from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

# Instrument FastAPI
FastAPIInstrumentor.instrument_app(app)

# Custom spans
tracer = trace.get_tracer(__name__)

@app.get("/api/v1/users/{user_id}")
async def get_user(user_id: int):
    with tracer.start_as_current_span("get_user"):
        with tracer.start_as_current_span("database_query"):
            user = await fetch_user(user_id)

        with tracer.start_as_current_span("cache_update"):
            await update_cache(user)

        return user
```

#### Frontend Performance

```javascript
// Web Vitals monitoring
import { getCLS, getFID, getFCP, getLCP, getTTFB } from 'web-vitals';

function sendToAnalytics(metric) {
  // Send to monitoring service
  fetch('/api/metrics', {
    method: 'POST',
    body: JSON.stringify(metric),
    headers: { 'Content-Type': 'application/json' }
  });
}

getCLS(sendToAnalytics);
getFID(sendToAnalytics);
getFCP(sendToAnalytics);
getLCP(sendToAnalytics);
getTTFB(sendToAnalytics);
```

### Database Performance

```sql
-- Slow query monitoring
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

-- View slow queries
SELECT
  query,
  calls,
  total_time,
  mean_time,
  max_time
FROM pg_stat_statements
WHERE mean_time > 100
ORDER BY mean_time DESC
LIMIT 10;
```

### Load Testing

```bash
# Using k6 for load testing
k6 run --vus 100 --duration 30s load-test.js

# Using locust
locust -f locustfile.py --host=https://api.yourdomain.com
```

## Troubleshooting

### Common Issues

#### 1. Missing Metrics

```bash
# Check Prometheus targets
curl http://prometheus:9090/api/v1/targets

# Verify metrics endpoint
curl http://backend:8000/metrics
```

#### 2. Log Ingestion Issues

```bash
# Check Fluent Bit status
docker logs fluent-bit

# Verify Elasticsearch
curl http://elasticsearch:9200/_cluster/health
```

#### 3. Alert Not Firing

```bash
# Test alert rule
promtool check rules alert_rules.yml

# Check AlertManager
curl http://alertmanager:9093/api/v1/alerts
```

#### 4. Dashboard Not Loading

```bash
# Check Grafana datasource
curl -u admin:password http://grafana:3000/api/datasources

# Test Prometheus query
curl http://prometheus:9090/api/v1/query?query=up
```

### Debug Commands

```bash
# View real-time logs
docker logs -f backend

# Check metrics
curl http://localhost:8000/metrics | grep http_requests_total

# Test alerting
curl -X POST http://alertmanager:9093/api/v1/alerts \
  -H "Content-Type: application/json" \
  -d '[{
    "labels": {
      "alertname": "test",
      "severity": "warning"
    }
  }]'

# Query Prometheus
curl 'http://prometheus:9090/api/v1/query?query=rate(http_requests_total[5m])'
```

## Best Practices

1. **Use structured logging** for better querying
2. **Set appropriate log levels** to avoid noise
3. **Create actionable alerts** with clear remediation steps
4. **Use dashboards** for different audiences (ops, business, dev)
5. **Regular review** of metrics and alerts
6. **Implement SLIs/SLOs** for critical services
7. **Practice incident response** with monitoring tools
8. **Document** dashboard queries and alert thresholds
9. **Automate** common troubleshooting tasks
10. **Retain logs** according to compliance requirements

## Additional Resources

- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)
- [Elasticsearch Documentation](https://www.elastic.co/guide/)
- [Sentry Documentation](https://docs.sentry.io/)
- [OpenTelemetry Documentation](https://opentelemetry.io/docs/)