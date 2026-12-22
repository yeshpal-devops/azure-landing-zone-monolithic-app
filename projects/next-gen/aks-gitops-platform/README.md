# AKS GitOps Platform — Argo CD promotion reference

Kustomize base with staging/production overlays and an Argo CD AppProject restricted to the two target namespaces and this source repository. Both Application manifests are manual-sync to prevent accidental deployment. No real AKS cluster, Argo CD installation, ACR, or app image is provisioned.

```bash
kubectl kustomize overlays/staging
kubectl kustomize overlays/production
```

Run these commands in a sandbox with kubectl; they render locally. The digest is deliberately synthetic. Replace the image with the same verified, built OCI digest in staging and production, ensure app listens on 8080 and /health is implemented, validate manifests, create namespaces and install Argo CD using approved permissions. Set targetRevision to a reviewed commit/tag for controlled promotion. Apply AppProject and Applications only after review; sync staging, validate it, then approve production. Use Git revert to restore a reviewed version. Do not enable automatic pruning until a recovery strategy is tested.

Schema/path structure tests in `validate.py` can run with PyYAML installed. These do not replace Kustomize rendering or API-server dry-run. Next: workload identity, ingress/TLS, NetworkPolicy, signed-image admission, SLOs and automated staging promotion with approval.
