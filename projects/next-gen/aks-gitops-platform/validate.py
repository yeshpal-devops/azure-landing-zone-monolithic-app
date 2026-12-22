"""Offline structure checks. Requires PyYAML, not a Kubernetes client."""
import json,unittest
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parent
def read(path):return yaml.safe_load((ROOT/path).read_text())
class GitOpsTest(unittest.TestCase):
    def test_app_projects(self):
        project=read("argocd/project.yaml")["spec"]
        for env in ("staging","production"):
            spec=read(f"argocd/{env}.yaml")["spec"]
            self.assertIn(spec["destination"],project["destinations"])
            self.assertIn(spec["source"]["repoURL"],project["sourceRepos"])
            self.assertNotIn("automated",spec.get("syncPolicy",{}))
            rel=spec["source"]["path"].split("aks-gitops-platform/",1)[1]
            self.assertTrue((ROOT/rel/"kustomization.yaml").is_file())
    def test_overlays(self):
        for env,count in (("staging",1),("production",3)):
            k=read(f"overlays/{env}/kustomization.yaml")
            self.assertEqual(k["replicas"][0]["count"],count)
            self.assertEqual(k["namespace"],f"portfolio-{env}")
            self.assertTrue((ROOT/"overlays"/env/k["resources"][0]/"kustomization.yaml").is_file())
    def test_base(self):
        dep=json.loads((ROOT/"base/deployment.json").read_text())
        svc=json.loads((ROOT/"base/service.json").read_text())
        pod=dep["spec"]["template"]["spec"]
        self.assertFalse(pod["automountServiceAccountToken"])
        self.assertTrue(pod["securityContext"]["runAsNonRoot"])
        self.assertEqual(svc["spec"]["selector"],dep["spec"]["selector"]["matchLabels"])
if __name__=="__main__":unittest.main()
