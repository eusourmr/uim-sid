"""Native local control center / Central local nativa."""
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
import resilience

ROOT=Path(__file__).resolve().parent.parent
WORDS={
"pt-BR":{
"title":"Central de controle","subtitle":"Questionar. Verificar. Proteger.","disclaimer":"Observação somente leitura • cobertura não comprova segurança",
"start":"Observar","stop":"Encerrar observação","duration":"Duração","idle":"Sem sessão iniciada pelo painel","starting":"Iniciando observador…","stopping":"Encerramento solicitado…","exit":"Observador encerrado","error":"Não foi possível iniciar; verifique integridade e Python",
"recent":"Relatos recentes","none":"Nenhum relato recente","history":"Linha do tempo","all":"Todos","changes":"Mudanças","lifecycle":"Ciclo de vida","time":"Hora","event":"Evento","coverage":"Cobertura","reason":"Motivo",
"policy":"Política vigente (somente leitura)","resources":"Memória do painel","no_sample":"Sem amostra","Security_gap":"Security indisponível","System_gap":"System indisponível","network_gap":"Rede indisponível","peer_gap":"Memória cooperativa indisponível","local_signals":"Sinais locais reportados","peer_reports":"Relatos cooperativos","coverage_gap":"Cobertura incompleta","no_reported_signal":"Nenhum sinal reportado",
"normal":"Observar","investigate":"Investigar","ready":"Disponível","recovered":"Recuperado","gap":"Lacuna","unavailable":"Indisponível","unknown":"Desconhecido","started":"Início","state_change":"Mudança","ended":"Encerrado","interrupted":"Interrompido","failed":"Falha","observer":"Observador","broker":"Broker","yes":"Completa","no":"Parcial","stale":"Relato antigo","clock_uncertain":"Relógio incerto","waiting":"Aguardando amostra","closed":"Encerrado","recent_state":"Recente","history_error":"Histórico indisponível","footer":"Sem bloqueios reais. Encerrar afeta apenas o observador iniciado por este painel.","threshold":"Limiar de falhas","window":"Janela (s)","max_sources":"Máx. fontes","close_wait":"Aguardando encerramento do observador…"},
"en":{
"title":"Control center","subtitle":"Question. Verify. Protect.","disclaimer":"Read-only observation • coverage does not prove security",
"start":"Observe","stop":"Stop observation","duration":"Duration","idle":"No panel-managed session","starting":"Starting observer…","stopping":"Stop requested…","exit":"Observer exited","error":"Launch failed; check integrity and Python",
"recent":"Recent reports","none":"No recent reports","history":"Timeline","all":"All","changes":"Changes","lifecycle":"Lifecycle","time":"Time","event":"Event","coverage":"Coverage","reason":"Reason",
"policy":"Current policy (read-only)","resources":"Dashboard memory","no_sample":"No sample","Security_gap":"Security unavailable","System_gap":"System unavailable","network_gap":"Network unavailable","peer_gap":"Cooperative memory unavailable","local_signals":"Local reported signals","peer_reports":"Cooperative reports","coverage_gap":"Incomplete coverage","no_reported_signal":"No reported signal",
"normal":"Observe","investigate":"Investigate","ready":"Available","recovered":"Recovered","gap":"Gap","unavailable":"Unavailable","unknown":"Unknown","started":"Started","state_change":"Changed","ended":"Ended","interrupted":"Interrupted","failed":"Failed","observer":"Observer","broker":"Broker","yes":"Complete","no":"Partial","stale":"Stale report","clock_uncertain":"Uncertain clock","waiting":"Waiting for sample","closed":"Closed","recent_state":"Recent","history_error":"History unavailable","footer":"No real blocking. Stop affects only the observer launched by this panel.","threshold":"Failure threshold","window":"Window (s)","max_sources":"Max sources","close_wait":"Waiting for observer shutdown…"}}

WORDS["pt-BR"].update(running="Processo iniciado; verifique relatos",elapsed="Desde início",remaining="Restante estimado")
WORDS["en"].update(running="Process launched; check reports",elapsed="Since launch",remaining="Estimated remaining")

def stamp(value):
    return datetime.datetime.fromtimestamp(value).strftime("%Y-%m-%d %H:%M:%S")

def render(path):
    return history.read(path)

def filtered(events,mode):
    if mode=="changes":
        return [e for e in events if e["kind"]=="state_change"]
    if mode=="lifecycle":
        return [e for e in events if e["kind"]!="state_change"]
    if mode!="all":
        raise ValueError("invalid filter / filtro invalido")
    return events

def gui(path):
    import tkinter as tk
    from tkinter import ttk
    import windows_native as native
    if os.name=="nt" and native.elevated():
        raise ValueError("ordinary terminal required / terminal comum exigido")
    root=tk.Tk()
    root.geometry("980x680")
    root.minsize(760,540)
    root.configure(bg="#f7f8fa")
    style=ttk.Style(root)
    style.theme_use("clam")
    style.configure(".",font=("Segoe UI",10),background="#f7f8fa",foreground="#20252b")
    style.configure("TButton",padding=8)
    style.configure("Treeview",rowheight=28,background="#ffffff",fieldbackground="#ffffff")
    style.configure("Treeview.Heading",font=("Segoe UI",10,"bold"))
    content=ttk.Frame(root,padding=20);content.pack(fill="both",expand=True)
    head=ttk.Frame(content);head.pack(fill="x")
    canvas=tk.Canvas(head,width=62,height=72,bg="#f7f8fa",highlightthickness=0)
    canvas.pack(side="left")
    canvas.create_polygon(31,4,56,15,56,35,49,49,31,66,13,49,6,35,6,15,outline="#203846",fill="",width=2)
    canvas.create_text(31,31,text="00111111",font=("Consolas",8,"bold"),fill="#203846")
    brand=ttk.Frame(head);brand.pack(side="left",padx=10)
    ttk.Label(brand,text="UIM / SID  0.7.7",font=("Segoe UI",22,"bold")).pack(anchor="w")
    subtitle=ttk.Label(brand);subtitle.pack(anchor="w")
    language=tk.StringVar(value="pt-BR")
    langs=ttk.Combobox(head,textvariable=language,values=("pt-BR","en"),state="readonly",width=8)
    langs.pack(side="right",anchor="n")
    notice=ttk.Label(content);notice.pack(anchor="w",pady=(8,10))
    toolbar=ttk.Frame(content);toolbar.pack(fill="x")
    duration=tk.StringVar(value="120")
    duration_label=ttk.Label(toolbar);duration_label.pack(side="left")
    ttk.Combobox(toolbar,textvariable=duration,values=("120","300","600","1800","3600"),state="readonly",width=7).pack(side="left",padx=5)
    child=None
    launched_at=None
    launch_duration=0
    stopping=False
    closing=False
    exit_code=None
    launch_key="idle"
    def tr(k):
        return WORDS[language.get()].get(k,k)
    def start():
        nonlocal child,stopping,exit_code,launch_key,launched_at,launch_duration
        if child is not None:
            return
        try:
            import observer
            if observer.integrity()["status"]!="match":
                raise ValueError("integrity")
            seconds=int(duration.get())
            if seconds not in (120,300,600,1800,3600):
                raise ValueError("duration")
            child=subprocess.Popen([sys.executable,"-B",str(ROOT/"core/observer.py"),"--duration",str(seconds),"--history",str(path),"--managed-stdin"],cwd=str(ROOT),stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            stopping=False;exit_code=None;launch_key="running";launched_at=time.monotonic();launch_duration=seconds
        except (OSError,ValueError):
            launch_key="error"
        update_buttons()
    def stop():
        nonlocal stopping,launch_key
        if child is not None and child.poll() is None and not stopping:
            stopping=True;launch_key="stopping"
            try:
                child.stdin.close()  # EOF on private inherited pipe.
            except OSError:
                pass
        update_buttons()
    start_button=ttk.Button(toolbar,command=start);start_button.pack(side="left",padx=5)
    stop_button=ttk.Button(toolbar,command=stop);stop_button.pack(side="left")
    launch=ttk.Label(toolbar);launch.pack(side="left",padx=10)
    def update_buttons():
        start_button.configure(text=tr("start"));stop_button.configure(text=tr("stop"))
        start_button.state(["disabled"] if child is not None or os.name!="nt" or closing else ["!disabled"])
        stop_button.state(["!disabled"] if child is not None and not stopping else ["disabled"])
        launch.configure(text=tr(launch_key)+((": %d"%exit_code) if exit_code is not None else ""))
    timer=ttk.Label(content);timer.pack(anchor="w",pady=(8,0))
    status=ttk.Label(content,justify="left",wraplength=890,font=("Segoe UI",11));status.pack(anchor="w",pady=12)
    policy=ttk.Label(content,wraplength=890);policy.pack(anchor="w")
    metrics=ttk.Label(content);metrics.pack(anchor="w",pady=(4,10))
    timeline=ttk.Frame(content);timeline.pack(fill="x")
    heading=ttk.Label(timeline,font=("Segoe UI",14,"bold"));heading.pack(side="left")
    filter_mode=tk.StringVar(value="all")
    filter_buttons={}
    for mode in ("all","changes","lifecycle"):
        b=ttk.Radiobutton(timeline,variable=filter_mode,value=mode);b.pack(side="right",padx=5);filter_buttons[mode]=b
    table=ttk.Frame(content);table.pack(fill="both",expand=True,pady=8)
    tree=ttk.Treeview(table,columns=("time","event","level","coverage","reason"),show="headings")
    for col,width in (("time",150),("event",100),("level",95),("coverage",95),("reason",350)):
        tree.column(col,width=width)
    scroll=ttk.Scrollbar(table,orient="vertical",command=tree.yview);tree.configure(yscrollcommand=scroll.set)
    scroll.pack(side="right",fill="y");tree.pack(fill="both",expand=True)
    footer=ttk.Label(content,wraplength=890);footer.pack(anchor="w")
    def refresh():
        nonlocal child,exit_code,launch_key,stopping
        if child is not None and child.poll() is not None:
            exit_code=child.returncode
            if child.stdin and not child.stdin.closed:
                child.stdin.close()
            child=None;stopping=False;launch_key="exit"
        if closing and child is None:
            root.destroy();return
        root.title("UIM/SID — "+tr("title"));subtitle.configure(text=tr("subtitle"));notice.configure(text=tr("disclaimer"))
        duration_label.configure(text=tr("duration")+" (s)");heading.configure(text=tr("history"))
        footer.configure(text=tr("close_wait" if closing else "footer"))
        update_buttons()
        if child is not None and launched_at is not None:
            elapsed=int(time.monotonic()-launched_at)
            timer.configure(text=tr("elapsed")+" %ds · "%elapsed+tr("remaining")+" ~%ds"%max(0,launch_duration-elapsed))
        else:
            timer.configure(text="")
        for mode,b in filter_buttons.items():b.configure(text=tr(mode))
        for col in ("time","event","coverage","reason"):tree.heading(col,text=tr(col))
        tree.heading("level",text="Aegis")
        try:
            import uim
            pol=uim.load_policy(ROOT/"policy/default.json")
            policy.configure(text=tr("policy")+": "+" · ".join(tr(k)+" "+str(v) for k,v in pol.items()))
        except (OSError,ValueError):
            policy.configure(text=tr("policy")+": "+tr("unavailable"))
        try:
            ws=native.working_set()
            metrics.configure(text=tr("resources")+": %.2f MiB"%(ws/1048576))
        except (OSError,AttributeError):
            metrics.configure(text=tr("resources")+": —")
        try:
            data=render(path)
            now=int(time.time())
            lines=[]
            for s in data["sessions"][:4]:
                state=resilience.session_state(s,now)
                v=s["snapshot"]
                if state!="recent":
                    lines.append(tr(s["mode"])+" · "+tr(state));continue
                n=v["network"] or {};ws=v["working_set_bytes"]
                mem="—" if ws is None else "%.2f MiB"%(ws/1048576)
                lines.append("%s · Security %s · System %s · TCP %s · %s · Aegis %s — %s"%(tr(s["mode"]),tr(v["channels"]["Security"]),tr(v["channels"]["System"]),n.get("established_tcp","—"),mem,tr(v["level"]),", ".join(tr(r) for r in resilience.reasons(v))))
            fresh=sum(s["fresh_report"] for s in data["sessions"])
            status.configure(text=tr("recent")+": "+str(fresh)+"\n"+("\n".join(lines) if lines else tr("none")))
            tree.delete(*tree.get_children())
            for e in filtered(data["events"],filter_mode.get())[:100]:
                v=e["snapshot"]
                tree.insert("","end",values=(stamp(e["ts"]),tr(e["kind"]),tr(v["level"]) if v else "—",tr("yes" if v["coverage"] else "no") if v else "—",", ".join(tr(r) for r in resilience.reasons(v)) if v else "—"))
        except (OSError,ValueError,TypeError,KeyError,OverflowError,sqlite3.Error,RecursionError):
            status.configure(text=tr("history_error"));tree.delete(*tree.get_children())
        root.after(2000,refresh)
    def close():
        nonlocal closing
        closing=True
        stop()
        if child is None:root.destroy()
    root.protocol("WM_DELETE_WINDOW",close)
    refresh();root.mainloop()

def main():
    p=argparse.ArgumentParser(description="Local control center / Central local de controle")
    p.add_argument("--history",default=str(history.default_path()))
    p.add_argument("--json",action="store_true")
    a=p.parse_args()
    try:
        if a.json:print(json.dumps(render(a.history),ensure_ascii=True))
        else:gui(Path(a.history).resolve())
        return 0
    except (ImportError,OSError,ValueError,TypeError,KeyError,sqlite3.Error,RuntimeError,OverflowError):
        print("Dashboard unavailable; try --json / Painel indisponivel; tente --json");return 2
    except Exception as exc:
        if type(exc).__name__=="TclError":
            print("Tk unavailable; try --json / Tk indisponivel; tente --json");return 2
        raise

if __name__=="__main__":
    raise SystemExit(main())
