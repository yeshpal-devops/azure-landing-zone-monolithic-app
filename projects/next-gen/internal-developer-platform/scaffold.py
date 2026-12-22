"""Generate a local, non-overwriting service template."""
import argparse,json,re
from pathlib import Path
NAME=re.compile(r"^[a-z][a-z0-9-]{1,30}[a-z0-9]$")
IMAGE=re.compile(r"^[^\s@]+@sha256:[a-f0-9]{64}$")
SERVER="""from http.server import BaseHTTPRequestHandler, HTTPServer
class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            data=b'{"status":"ok"}'
            self.send_response(200)
            self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(data)))
            self.end_headers();self.wfile.write(data)
        else: self.send_error(404)
if __name__=="__main__": HTTPServer(("0.0.0.0",8080),Health).serve_forever()
"""
DOCKER="""FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
COPY app.py .
USER 10001:10001
EXPOSE 8080
CMD ["python","app.py"]
"""
def generate(name,owner,image,output):
    if not isinstance(name,str) or not NAME.fullmatch(name):raise ValueError("Use a DNS-compatible service name")
    if not isinstance(owner,str) or not NAME.fullmatch(owner):raise ValueError("Use a team identifier")
    if not isinstance(image,str) or not IMAGE.fullmatch(image):raise ValueError("Immutable image digest required")
    output=Path(output).resolve()
    output.mkdir(parents=True,exist_ok=True)
    target=output/name
    target.mkdir(exist_ok=False)
    pod={"automountServiceAccountToken":False,"securityContext":{"runAsNonRoot":True,"runAsUser":10001,"runAsGroup":10001,"seccompProfile":{"type":"RuntimeDefault"}},
         "containers":[{"name":"app","image":image,"ports":[{"containerPort":8080}],"securityContext":{"allowPrivilegeEscalation":False,"readOnlyRootFilesystem":True,"capabilities":{"drop":["ALL"]}},"resources":{"requests":{"cpu":"100m","memory":"64Mi"},"limits":{"cpu":"250m","memory":"128Mi"}},"readinessProbe":{"httpGet":{"path":"/health","port":8080}}}]}
    dep={"apiVersion":"apps/v1","kind":"Deployment","metadata":{"name":name,"labels":{"owner":owner}},"spec":{"replicas":1,"selector":{"matchLabels":{"app":name}},"template":{"metadata":{"labels":{"app":name}},"spec":pod}}}
    for path,content in {"app.py":SERVER,"Dockerfile":DOCKER,"deployment.json":json.dumps(dep,indent=2)+"\n","catalog.json":json.dumps({"name":name,"owner":owner,"lifecycle":"sandbox","image":image},indent=2)+"\n","README.md":f"# {name}\nOwner: {owner}\n\nLocal demo: python app.py; GET /health. Build and verify the image before deploying.\n"}.items():
        (target/path).write_text(content,encoding="utf-8")
    return target
def main():
    p=argparse.ArgumentParser();p.add_argument("name");p.add_argument("--owner",required=True);p.add_argument("--image",required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try:print(generate(a.name,a.owner,a.image,a.output))
    except (ValueError,OSError) as e:p.error(str(e))
if __name__=="__main__":main()
