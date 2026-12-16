"""Local read-only control center / Central local somente leitura.
Tk imported only here. Explicit ordinary observer launch; no elevation.
"""
import argparse
import datetime
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time
import history

ROOT=Path(__file__).resolve().parent.parent

def stamp(value):
    return datetime.datetime.fromtimestamp(value).strftime("%Y-%m-%d %H:%M:%S")

def render(path):
    return history.read(path)

def gui(path):
    import tkinter as tk
    from tkinter import ttk
    import windows_native as native
    if os.name=="nt" and native.elevated():
        raise ValueError("ordinary terminal required / terminal comum exigido")
    root=tk.Tk()
    root.title("UIM/SID 0.6.4 — Control Center / Central de controle")
    root.geometry("880x580")
    root.minsize(650,430)
    content=ttk.Frame(root,padding=16)
    content.pack(fill="both",expand=True)
    ttk.Label(content,text="UIM / SID   00111111",font=("Segoe UI",20,"bold")).pack(anchor="w")
    ttk.Label(content,text="Question. Verify. Protect. / Questionar. Verificar. Proteger.").pack(anchor="w",pady=(0,12))
    ttk.Label(content,text="Read-only reports; not protection status / Relatos somente leitura; nao comprovam protecao").pack(anchor="w")
    toolbar=ttk.Frame(content)
    toolbar.pack(fill="x",pady=8)
    launch_status=tk.StringVar(value="")
    child=None
    def start():
        nonlocal child
        if child is not None and child.poll() is None:
            return
        try:
            import observer
            if observer.integrity()["status"]!="match":
                raise ValueError("integrity")
            child=subprocess.Popen([sys.executable,"-B",str(ROOT/"core/observer.py"),"--duration","120","--history",str(path)],
                                   cwd=str(ROOT),stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            launch_status.set("Observer started for 120 s / Observador iniciado por 120 s")
        except (OSError,ValueError):
            launch_status.set("Launch rejected; check integrity / Inicio recusado; verifique integridade")
    button=ttk.Button(toolbar,text="Observe 120 s / Observar 120 s",command=start)
    button.pack(side="left")
    if os.name!="nt":
        button.state(["disabled"])
    ttk.Label(toolbar,textvariable=launch_status).pack(side="left",padx=8)
    status=tk.StringVar(value="Waiting / Aguardando")
    ttk.Label(content,textvariable=status,justify="left",wraplength=820).pack(anchor="w",pady=8)
    tree=ttk.Treeview(content,columns=("time","event","level","coverage"),show="headings",height=10)
    for col,label,width in (("time","Time / Hora",165),("event","Event / Evento",155),("level","Aegis",150),("coverage","Coverage / Cobertura",155)):
        tree.heading(col,text=label)
        tree.column(col,width=width)
    scroll=ttk.Scrollbar(content,orient="vertical",command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    scroll.pack(side="right",fill="y")
    tree.pack(fill="both",expand=True)
    ttk.Label(content,text="Closing the panel does not stop an already started bounded session. / Fechar o painel nao encerra uma sessao limitada ja iniciada.",wraplength=820).pack(anchor="w",pady=(8,0))
    def refresh():
        nonlocal child
        try:
            data=render(path)
            sessions=data["sessions"]
            fresh=[s for s in sessions if s["fresh_report"]]
            if fresh:
                # Show all recent sessions as separate rows, never merge their coverage.
                lines=[]
                for s in fresh[:4]:
                    v=s["snapshot"];n=v["network"] or {};ws=v["working_set_bytes"]
                    mem="—" if ws is None else "%.2f MiB"%(ws/1048576)
                    lines.append("%s | Security %s | System %s | TCP %s | %s | Aegis %s"%(s["mode"],v["channels"]["Security"],v["channels"]["System"],n.get("established_tcp","—"),mem,v["level"]))
                status.set("Recent reports / Relatos recentes: %d\n"%len(fresh)+"\n".join(lines))
            else:
                status.set("No fresh session reports / Nenhum relato recente de sessao")
            tree.delete(*tree.get_children())
            for e in data["events"][:100]:
                v=e["snapshot"] or {}
                tree.insert("","end",values=(stamp(e["ts"]),e["kind"],v.get("level","—"),str(v.get("coverage","—"))))
        except (OSError,ValueError,TypeError,KeyError,OverflowError,sqlite3.Error):
            status.set("History unavailable / Historico indisponivel")
            tree.delete(*tree.get_children())
        if child is not None:
            code=child.poll()
            if code is None:
                button.state(["disabled"])
            else:
                launch_status.set("Observer exited / Observador terminou: %d"%code)
                child=None
                if os.name=="nt":
                    button.state(["!disabled"])
        root.after(2000,refresh)
    refresh()
    root.mainloop()

def main():
    p=argparse.ArgumentParser(description="Local control center / Central local de controle")
    p.add_argument("--history",default=str(history.default_path()))
    p.add_argument("--json",action="store_true",help="Read-only headless report / Relatorio sem interface")
    a=p.parse_args()
    try:
        if a.json:
            print(json.dumps(render(a.history),ensure_ascii=True))
        else:
            gui(Path(a.history).resolve())
        return 0
    except (ImportError,OSError,ValueError,TypeError,KeyError,sqlite3.Error,RuntimeError,OverflowError):
        print("Dashboard unavailable; try --json / Painel indisponivel; tente --json")
        return 2
    except Exception as exc:
        if type(exc).__name__=="TclError":
            print("Tk unavailable; try --json / Tk indisponivel; tente --json")
            return 2
        raise

if __name__=="__main__":
    raise SystemExit(main())
