"""Guided local entry point; no network or elevation by default."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parent
MENU={
"pt-BR":("UIM/SID 0.7.7 - Inicio seguro","Experimental: nao substitui antivirus nem garante protecao integral.","1. Abrir painel de observacao (Windows)","2. Verificar ambiente e testes","3. Demonstrar cooperacao local (dados sinteticos)","4. Opcoes profissionais","0. Sair","Escolha: ","Opcao indisponivel ou invalida. Consulte PILOT.md."),
"en":("UIM/SID 0.7.7 - Safe start","Experimental: not an antivirus replacement; no full protection.","1. Open observation dashboard (Windows)","2. Check environment and tests","3. Demonstrate local cooperation (synthetic data)","4. Professional options","0. Exit","Choice: ","Unavailable or invalid option. See PILOT.en.md.")}
def command(choice):
    return {"1":["dashboard.py"],"2":["doctor.py","--self-test"],"3":["pilot.py","demo"],"4":["pilot.py","--help"]}.get(choice)
def main(argv=None):
    p=argparse.ArgumentParser()
    p.add_argument("--lang",choices=MENU,default="pt-BR")
    p.add_argument("--choice",choices=("1","2","3","4"))
    a=p.parse_args(argv)
    words=MENU[a.lang]
    if os.name=="nt":
        import windows_native as n
        if n.elevated():
            print("Use a normal terminal / Use um terminal comum.")
            return 2
    print("\n".join(words[:7]))
    try:
        choice=a.choice or input(words[7]).strip()
    except (EOFError,KeyboardInterrupt):
        return 0
    if choice=="0":
        return 0
    cmd=command(choice)
    if cmd is None or choice=="1" and os.name!="nt":
        print(words[8]);return 2
    try:
        return subprocess.call([sys.executable,"-B",str(ROOT/cmd[0]),*cmd[1:]],cwd=str(ROOT.parent))
    except OSError:
        print(words[8]);return 2
if __name__=="__main__":
    raise SystemExit(main())
