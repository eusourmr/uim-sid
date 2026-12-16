"""Run both implementations and compare results / Comparar as duas implementacoes."""
import json
from pathlib import Path
import subprocess
import sys
import shutil

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"core"))
import governance

def main():
    cargo=shutil.which("cargo")
    if cargo is None:
        print("Cargo unavailable; Rust not qualified / Cargo indisponivel; Rust nao homologado",file=sys.stderr)
        return 2
    try:
        expected=governance.conformance()
        run=subprocess.run([cargo,"run","--locked","--offline","--quiet","--manifest-path",str(ROOT/"rust/Cargo.toml"),"--","--conformance"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding="utf-8",timeout=180,check=True)
        actual=run.stdout.splitlines()
        if actual!=expected:
            print("Python/Rust mismatch / Divergencia Python/Rust",file=sys.stderr)
            return 2
        print(json.dumps({"schema":"uim.conformance.v1","cases":len(expected),"python_rust_match":True,"action":"none","applied":False}))
        return 0
    except (OSError,ValueError,subprocess.SubprocessError) as e:
        print("Conformance failed / Conformidade falhou: "+str(e),file=sys.stderr)
        if isinstance(e,subprocess.CalledProcessError) and e.stderr:print(e.stderr,file=sys.stderr)
        return 2
if __name__=="__main__":
    raise SystemExit(main())
