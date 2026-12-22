"""Offline, fail-closed checks for recognized Kubernetes workload kinds."""
import argparse
import json
import re
import sys
from pathlib import Path

KINDS = {"Pod", "Deployment", "StatefulSet", "DaemonSet", "Job", "CronJob"}
DIGEST = re.compile(r"^[^\s@]+@sha256:[a-f0-9]{64}$")

def objects(data):
    if isinstance(data, list):
        for item in data:
            yield from objects(item)
    elif isinstance(data, dict) and data.get("kind") == "List":
        yield from objects(data.get("items", []))
    elif isinstance(data, dict) and isinstance(data.get("kind"), str):
        yield data
    else:
        raise ValueError("Expected Kubernetes object or list")

def pod_spec(obj):
    spec = obj.get("spec")
    if not isinstance(spec, dict):
        raise ValueError("Missing workload spec")
    if obj["kind"] == "Pod":
        return spec
    if obj["kind"] == "CronJob":
        return spec["jobTemplate"]["spec"]["template"]["spec"]
    return spec["template"]["spec"]

def check(data):
    findings = []
    evaluated = 0
    skipped = []
    def add(subject, control, message):
        findings.append({"subject": subject, "control": control, "message": message})
    for obj in objects(data):
        kind = obj["kind"]
        name = obj.get("metadata", {}).get("name", "<unnamed>")
        subject = f"{kind}/{name}"
        if kind not in KINDS:
            skipped.append(subject)
            continue
        evaluated += 1
        try:
            spec = pod_spec(obj)
            if not isinstance(spec, dict):
                raise ValueError("Pod spec must be an object")
            if any(spec.get(k, False) is not False for k in ("hostNetwork", "hostPID", "hostIPC")):
                add(subject, "K001", "Host namespaces must be disabled")
            if any("hostPath" in volume for volume in spec.get("volumes", [])):
                add(subject, "K002", "hostPath volumes are not allowed")
            if spec.get("automountServiceAccountToken") is not False:
                add(subject, "K003", "Disable automatic service account token mounting")
            pod = spec.get("securityContext", {})
            if not isinstance(spec.get("containers"), list) or not spec["containers"]:
                raise ValueError("At least one container required")
            for bucket in ("containers", "initContainers", "ephemeralContainers"):
                for container in spec.get(bucket, []):
                    c = f"{subject}/{bucket}/{container.get('name', '<unnamed>')}"
                    sc = container.get("securityContext", {})
                    caps = sc.get("capabilities", {})
                    if sc.get("runAsNonRoot", pod.get("runAsNonRoot")) is not True or sc.get("runAsUser", pod.get("runAsUser")) == 0:
                        add(c, "K004", "Run as non-root")
                    if sc.get("privileged", False) is not False or sc.get("allowPrivilegeEscalation") is not False:
                        add(c, "K005", "Disable privilege escalation and privileged mode")
                    if sc.get("readOnlyRootFilesystem") is not True:
                        add(c, "K006", "Use a read-only root filesystem")
                    if "ALL" not in caps.get("drop", []) or caps.get("add"):
                        add(c, "K007", "Drop ALL capabilities and add none")
                    if sc.get("seccompProfile", pod.get("seccompProfile", {})).get("type") != "RuntimeDefault":
                        add(c, "K008", "Use RuntimeDefault seccomp")
                    if not DIGEST.fullmatch(container.get("image", "")):
                        add(c, "K009", "Pin image by SHA-256 digest")
                    # Ephemeral containers cannot specify resources in Kubernetes.
                    if bucket != "ephemeralContainers":
                        res = container.get("resources", {})
                        for key in ("requests", "limits"):
                            if not all(str(res.get(key, {}).get(r, "")).strip() for r in ("cpu", "memory")):
                                add(c, "K010", f"Set CPU and memory {key}")
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            add(subject, "K000", f"Invalid workload shape: {type(exc).__name__}")
    if evaluated == 0:
        add("bundle", "K000", "No recognized workload in bundle")
    return {"passed": not findings, "evaluated": evaluated, "skipped": skipped, "findings": findings}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        bundle = [json.loads(path.read_text(encoding="utf-8")) for path in args.paths]
        result = check(bundle)
    except (OSError, ValueError, TypeError) as exc:
        print(f"Invalid input: {type(exc).__name__}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for finding in result["findings"]:
            print(f"{finding['control']} {finding['subject']}: {finding['message']}")
        print(f"Evaluated {result['evaluated']} workload(s); skipped {len(result['skipped'])}; " + ("PASS" if result["passed"] else "FAIL"))
    return 0 if result["passed"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
