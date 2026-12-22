# Internal Developer Platform — service golden path generator

A local self-service scaffold that produces a minimal health service, non-root Dockerfile, Kubernetes deployment and handover metadata. Names are validated, an explicit immutable image digest is required and existing output directories are never overwritten. No remote repositories or cloud resources are created.

```bash
python -m unittest -v
python scaffold.py demo-api --owner platform-team --image registry.example/demo-api@sha256:REPLACE_WITH_ACTUAL_64_HEX_DIGEST --output ./generated
```

Use your own build's verified digest when generating deployment manifests. The generated Python app listens on port 8080 and responds at /health. The Dockerfile base tag is illustrative; pin the approved base by digest and scan, sign, and validate the build before deployment. The template uses an isolated container runtime and standard resource requests/limits; it is not a production-ready app or exposed endpoint. Next: service catalog API, Backstage integration, OIDC, CI templates, policy gates, SLOs and approved GitOps onboarding.
