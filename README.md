# Azure Landing Zone — Monolithic Application

**Terraform · Microsoft Azure · Azure DevOps · Environment Governance**

![Azure landing zone delivery architecture](docs/engineering-architecture.svg)

[Technical design notes](docs/engineering-notes.md) · [Original high-level architecture image](docs/Architecture.png) · [HLD](docs/HLD.md) · [LLD](docs/LLD.md)

## Engineering objective

This repository models a reviewable multi-environment IaC release process. Dev, QA, UAT and Prod directories call reusable modules; the core environment roots reference resource groups, storage, virtual networking and subnets. Other compute, security, load-balancing and monitoring modules remain building blocks. These are reference configurations, not a verified landing-zone deployment.

| Layer | Current implementation |
|---|---|
| Environment configuration | Dev / QA / UAT / Prod Terraform roots and state key definitions |
| Core modules | Resource group, storage, VNet and subnet |
| Other module scaffolds | Application Gateway, load balancer, identity, Key Vault, Windows VM, SQL, monitoring, recovery |
| CI | Backend-free validation and Checkov security scan in opt-in Azure DevOps |
| Release | Manual Dev plan only; automatic apply removed |
| State | Azure Storage backend pattern; tenant-specific details must be replaced and verified |
| Production | Approval, isolation, identity and operational controls require implementation and testing |

## Structure

```text
environments/{dev,qa,uat,prod}/    # Environment roots + state settings
modules/                         # Reusable AzureRM building blocks
azure-pipelines/terraform-ci.yml   # Backend-free validation and IaC scan
azure-pipelines/terraform-cd.yml   # Manual plan-only review template
docs/                            # Architecture, HLD, LLD, Flow, labs
security/                        # Security tool configuration scaffolds
scripts/                         # Helper script scaffolds
.github/                         # Review templates
```

## Validate without deployment

Run from the repo root using Terraform compatible with the environment provider constraints.

```bash
cd environments/dev
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
```

The CI definition validates the Dev root without state or Azure credentials and runs Checkov. Scanner findings must be reviewed; a successful static check is not proof of a deployed resource or a complete security assessment. YAML CI trigger support depends on the repository provider. Configure branch build validation and approvals in Azure DevOps separately.

## Manual review-only plan

The CD template is deliberately manual, requires an approved Azure service connection, and performs a Dev plan; it does not apply or publish a potentially sensitive saved plan. Before running, an owner must review and replace the backend identifiers, validate module code and inputs, confirm the sandbox subscription and authorize the appropriate state access. CI uses no deployment credentials. Do not run this template against production.

## Environment and state model

Each environment has a distinct root and state key. A distinct key alone is not separate identity or infrastructure isolation. Use an approved remote state store with encryption, restricted access, locking, recovery, monitored access, and separate deployment identities. Never commit state, plans, real tenant identifiers or secret inputs.

## Acceptance criteria and production roadmap

1. Credential-free validation works for the Dev root; triage all scanner findings.
2. Review the exact Dev plan in an authorized sandbox, with state and scope confirmed.
3. Validate the other three roots independently. Promote immutable reviewed changes only through protected environments, with approval and rollback evidence.
4. Implement least-privilege workload identity, private connectivity, observability/diagnostics, policy gates, cost budgets, backup/restore and handover.

## Further design material

- [HLD](docs/HLD.md) · [LLD](docs/LLD.md) · [Flow](docs/Flow.md)
- [Production change control](docs/terraform-production-change-control-lab.md)
- [Terraform state lab](docs/terraform-production-state-lab.md)
- [DevSecOps pipeline security](docs/devsecops-pipeline-security.md)
- [AKS production readiness checklist](docs/aks-production-readiness-checklist.md)

These are design and learning artifacts. Review them against the actual root modules; no production deployment or customer delivery is claimed.
