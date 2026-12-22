# Secure Software Supply Chain — signed release gate

Local release verification of a signed manifest that binds an immutable OCI image reference to an SBOM and vulnerability report by SHA-256. OpenSSL verifies the signature using an independently trusted public key. A high/critical finding, malformed metadata or digest mismatch fails the gate. This is a compact educational gate, not a replacement for Cosign, registry attestation, a real vulnerability scanner or enterprise trust policy.

```bash
python -m unittest -v
python gate.py --help
```

Tests generate temporary throwaway RSA keys and synthetic SBOM/scanner data; no keys or vulnerability evidence are committed. The test verifies a valid release, then rejects modified evidence and high findings even with a valid signature.

Real integration: build reproducibly; generate an actual CycloneDX SBOM and scanner report from the exact image digest; use normalized scanner output and trusted signing; configure signing identity outside the repository; run this gate before promotion. Require signed provenance from the trusted build system and verify the registry digest separately. Do not trust arbitrary SBOMs or user-supplied public keys. No build, registry push, deployment or vulnerability assessment performed.
