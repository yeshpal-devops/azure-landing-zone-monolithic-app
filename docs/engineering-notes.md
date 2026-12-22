# Azure Landing Zone Delivery — engineering design

![Reference architecture](engineering-architecture.svg)

## Design and scope

Environment roots call reusable resource group, storage, VNet and subnet modules; other module scaffolds are present.

## Security boundaries

Separate state keys alone do not establish security or account isolation; configure protected state and identity.

The revision replaces automatic apply with a manual plan-only template. No plan is deployed.

## Verification and failure behavior

CI performs backend-free validation and optional security scan; actual Azure DevOps branch policy is configured externally.

Review the README and CI results for reproducible commands. Do not present a passing static or mock test as evidence of production deployment or live control effectiveness.

## Production evolution

Complete and validate four environment configurations, use workload identity, add approved plan-artifact controls, rollback and monitoring.
