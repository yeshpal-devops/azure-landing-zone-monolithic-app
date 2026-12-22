"""Verify signature and digest bindings for a normalized release manifest."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
PIN = re.compile(r"^[^\s@]+@sha256:[a-f0-9]{64}$")
HASH = re.compile(r"^[a-f0-9]{64}$")
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def verify(manifest, signature, public_key, sbom, scan):
    # Pin the exact signed bytes before interpreting their contents.
    manifest_bytes=manifest.read_bytes()
    proc=subprocess.run(["openssl","dgst","-sha256","-verify",str(public_key.resolve()),"-signature",str(signature.resolve())],input=manifest_bytes,capture_output=True,timeout=15)
    if proc.returncode: raise ValueError("Signature verification failed")
    data=json.loads(manifest_bytes)
    if not isinstance(data,dict) or data.get("schema")!=1 or not isinstance(data.get("image"),str) or not PIN.fullmatch(data["image"]):
        raise ValueError("Pinned image and schema required")
    sbom_bytes,scan_bytes=sbom.read_bytes(),scan.read_bytes()
    for field,content in (("sbom_sha256",sbom_bytes),("scan_sha256",scan_bytes)):
        if not isinstance(data.get(field),str) or not HASH.fullmatch(data[field]) or hashlib.sha256(content).hexdigest()!=data[field]:
            raise ValueError(field+" mismatch")
    inventory=json.loads(sbom_bytes)
    if not isinstance(inventory,dict) or inventory.get("bomFormat")!="CycloneDX" or not isinstance(inventory.get("components"),list) or not inventory["components"]:
        raise ValueError("CycloneDX components required")
    results=json.loads(scan_bytes)
    if not isinstance(results,dict) or results.get("image")!=data["image"] or not isinstance(results.get("findings"),list):
        raise ValueError("Scanner evidence must name same image")
    for finding in results["findings"]:
        if not isinstance(finding,dict) or finding.get("severity") not in {"LOW","MEDIUM","HIGH","CRITICAL"}:
            raise ValueError("Unknown finding severity")
        if finding["severity"] in {"HIGH","CRITICAL"}:
            raise ValueError("Unresolved high/critical finding")
    return {"passed":True,"image":data["image"],"components":len(inventory["components"]),"findings":len(results["findings"])}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("manifest","signature","public-key","sbom","scan"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    try: print(json.dumps(verify(a.manifest,a.signature,a.public_key,a.sbom,a.scan),indent=2))
    except (ValueError,OSError,subprocess.SubprocessError,TypeError) as exc:
        print("REJECTED:",exc);return 1
    return 0
if __name__=="__main__": raise SystemExit(main())
