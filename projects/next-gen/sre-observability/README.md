# SRE Reliability and Incident Monitor

Evaluate request-based availability SLOs using synthetic one-minute request/error buckets. A 60-minute and 5-minute burn-rate pair at a 99.9% objective provides a local demonstration of multi-window alert logic. Unknown/incomplete data never silently passes.

```bash
python -m unittest -v
python slo.py sample-metrics.csv
```

The CLI evaluates exactly the newest 60 contiguous minutes; it reports request/error counts, availability, burn rate and a multi-window alert. Empty traffic is inconclusive. This is a lab, not live monitoring or a measured production SLO. Choose business-approved objectives, service boundaries, latency SLIs, longer windows, severity and escalation rules before deployment. Next: Prometheus recording rules, Grafana dashboard, alert routing, trace correlation and rehearsed incident playbooks.
