import json,subprocess,tempfile,unittest
from pathlib import Path
from gate import sha,verify
class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        d=Path(self.temp.name)
        self.key=d/"key.pem";self.pub=d/"public.pem";self.man=d/"manifest.json";self.sig=d/"signature.bin";self.sbom=d/"sbom.json";self.scan=d/"scan.json"
        self.image="example.invalid/app@sha256:"+"a"*64
        subprocess.run(["openssl","genpkey","-algorithm","RSA","-pkeyopt","rsa_keygen_bits:2048","-out",str(self.key)],check=True,capture_output=True)
        subprocess.run(["openssl","pkey","-in",str(self.key),"-pubout","-out",str(self.pub)],check=True,capture_output=True)
        self.sbom.write_text(json.dumps({"bomFormat":"CycloneDX","components":[{"name":"synthetic","version":"1"}]}))
        self.write_scan([]);self.sign()
    def write_scan(self,f): self.scan.write_text(json.dumps({"image":self.image,"findings":f}))
    def sign(self):
        self.man.write_text(json.dumps({"schema":1,"image":self.image,"sbom_sha256":sha(self.sbom),"scan_sha256":sha(self.scan)}))
        subprocess.run(["openssl","dgst","-sha256","-sign",str(self.key),"-out",str(self.sig),str(self.man)],check=True,capture_output=True)
    def run_gate(self): return verify(self.man,self.sig,self.pub,self.sbom,self.scan)
    def test_pass(self): self.assertTrue(self.run_gate()["passed"])
    def test_tamper(self):
        self.write_scan([{"severity":"LOW"}])
        with self.assertRaisesRegex(ValueError,"mismatch"): self.run_gate()
    def test_vuln(self):
        self.write_scan([{"severity":"HIGH"}]);self.sign()
        with self.assertRaisesRegex(ValueError,"high/critical"): self.run_gate()
    def test_invalid_signature(self):
        self.sig.write_bytes(b"invalid")
        with self.assertRaisesRegex(ValueError,"Signature"): self.run_gate()
if __name__=="__main__": unittest.main()
