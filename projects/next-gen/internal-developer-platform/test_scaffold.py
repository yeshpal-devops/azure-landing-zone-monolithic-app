import json,tempfile,unittest
from scaffold import generate
IMAGE="registry.example/app@sha256:"+"a"*64
class ScaffoldTest(unittest.TestCase):
    def test_generate(self):
        with tempfile.TemporaryDirectory() as d:
            p=generate("demo-api","platform-team",IMAGE,d)
            self.assertTrue((p/"Dockerfile").is_file())
            dep=json.loads((p/"deployment.json").read_text())
            self.assertEqual(dep["spec"]["template"]["spec"]["containers"][0]["image"],IMAGE)
            compile((p/"app.py").read_text(),"app.py","exec")
            with self.assertRaises(FileExistsError):generate("demo-api","platform-team",IMAGE,d)
    def test_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):generate("../escape","team",IMAGE,d)
    def test_tag(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):generate("demo-api","team","image:latest",d)
if __name__=="__main__":unittest.main()
