#![deny(unsafe_code)]
mod sensor;
mod behavior_cli;
mod edge;
mod evidence_cli;
use uim_core::{evaluate, Origin, Request, Target, VERSION};

const VECTORS: &str = include_str!("../../conformance/governance.tsv");
fn flag(v: &str) -> Result<bool, &'static str> {
    match v { "0" => Ok(false), "1" => Ok(true), _ => Err("invalid flag / flag invalida") }
}
fn number(v: &str) -> Result<u16, &'static str> {
    if v.is_empty() || v.len() > 5 || !v.bytes().all(|b| b.is_ascii_digit())
        || (v.len() > 1 && v.starts_with('0')) {
        return Err("invalid number / numero invalido");
    }
    v.parse().map_err(|_| "invalid number / numero invalido")
}
fn row(line: &str) -> Result<(&str, Request, u16), &'static str> {
    let a: Vec<_> = line.split('\t').collect();
    if a.len() != 12 || a[0].is_empty() || a[0].len() > 64
        || !a[0].bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_') {
        return Err("invalid vector / vetor invalido");
    }
    let target = match a[1] {
        "lab.workload" => Target::LabWorkload, "lab.essential" => Target::Essential,
        "external" => Target::External, _ => return Err("invalid target / alvo invalido"),
    };
    let origin = match a[2] {
        "local" => Origin::Local, "peer" => Origin::Peer,
        _ => return Err("invalid origin / origem invalida"),
    };
    let r = Request { target, origin, coverage: flag(a[3])?, evidence: flag(a[4])?,
        authorization: flag(a[5])?, recovery: flag(a[6])?, proportional: flag(a[7])?,
        critical: flag(a[8])?, budget_available: flag(a[9])?, ttl_seconds: number(a[10])? };
    Ok((a[0], r, number(a[11])?))
}
fn conformance() -> Result<Vec<String>, &'static str> {
    let mut results = Vec::new();
    for line in VECTORS.lines().filter(|l| !l.is_empty() && !l.starts_with('#')) {
        if results.len() >= 128 { return Err("vector limit / limite de vetores"); }
        let (name, r, expected) = row(line)?;
        let d = evaluate(r);
        if d.reasons != expected || d.applied() {
            return Err("conformance failure / falha de conformidade");
        }
        results.push(format!("{name}\t{}\t{}", d.label(), d.reasons));
    }
    if results.is_empty() { return Err("no vectors / sem vetores"); }
    Ok(results)
}
fn protocol_vectors()->Result<Vec<String>, &'static str>{
    let mut rows=Vec::new();let mut names=std::collections::BTreeSet::new();
    for line in include_str!("../../conformance/protocol.tsv").lines().filter(|s|!s.is_empty()&&!s.starts_with('#')){
        if rows.len()>=128{return Err("vector limit / limite de vetores");}
        let (name,expected)=line.split_once('\t').ok_or("invalid vector / vetor invalido")?;
        if !names.insert(name){return Err("duplicate vector / vetor duplicado");}
        let result=match uim_core::protocol::scenario(name){Ok(v)=>v,Err(e)=>e.label()};
        if result!=expected{return Err("protocol mismatch / divergencia de protocolo");}
        rows.push(format!("{name}\t{result}"));
    }
    if rows.len()!=22{return Err("incomplete vectors / vetores incompletos");}Ok(rows)
}
fn show_protocol()->Result<(), &'static str>{
    let rows=protocol_vectors()?;for row in &rows{println!("{row}");}
    println!("ODP DAL/DEE/DRR: {}/{}; lab only / somente laboratorio",rows.len(),rows.len());Ok(())
}

fn status() -> String {
    format!("UIM / SID {VERSION}\nInteroperability / Interoperabilidade\nRust governance + ODP lab + read-only evidence aggregation\nMode / Modo: review-only / somente revisao\nOS enforcement / Bloqueio do SO: disabled / desativado\nPython agent / Agente Python: separate / separado\nGUI: not included / nao incluida\nQuestion. Verify. Protect. / Questionar. Verificar. Proteger.")
}
fn show_vectors() -> Result<(), &'static str> {
    let rows = conformance()?;
    for r in &rows { println!("{r}"); }
    println!("Conformance / Conformidade: {}/{}", rows.len(), rows.len());
    Ok(())
}
fn console() -> Result<(), &'static str> {
    use std::io::{self, IsTerminal, Write};
    println!("{}", status());
    if !io::stdin().is_terminal() || !io::stdout().is_terminal() {
        return Ok(());
    }
    // Fixed local menu; no arbitrary commands or actions.
    loop {
        println!("\n1 - Status / Estado\n2 - Conformance / Conformidade\n3 - Protocol lab / Laboratorio ODP\n4 - Native doctor / Diagnostico nativo\n5 - Observe 10 samples / Observar 10 amostras\n6 - Behavior lab / Laboratorio comportamental\n7 - Network baseline 12 samples / Linha de base de rede\n8 - Edge profile / Perfil de borda\n9 - Synthetic load / Carga sintetica\n10 - Evidence lab / Laboratorio de evidencias\n0 - Exit / Sair");
        print!("> ");
        io::stdout().flush().map_err(|_| "console output / saida do console")?;
        let mut choice = String::new();
        if io::stdin().read_line(&mut choice).map_err(|_| "console input / entrada do console")? == 0 {
            return Ok(());
        }
        match choice.trim() {
            "1" => println!("{}", status()),
            "2" => show_vectors()?,
            "3" => show_protocol()?,
            "4" => native_doctor()?,
            "5" => sensor::observe(10)?,
            "6" => show_behavior()?,
            "7" => behavior_cli::live_baseline(12)?,
            "8" => println!("{}",edge::snapshot()),
            "9" => edge::benchmark()?,
            "10" => evidence_cli::lab()?,
            "0" | "" => return Ok(()),
            _ => println!("Invalid option / Opcao invalida"),
        }
    }
}
fn show_behavior()->Result<(), &'static str>{
    let rows=behavior_cli::vectors()?;for r in &rows{println!("{r}");}
    println!("Behavior & Trust: {}/{}; review only / somente revisao",rows.len(),rows.len());Ok(())
}
fn native_doctor()->Result<(), &'static str>{
    let g=conformance()?.len();let p=protocol_vectors()?.len();let b=behavior_cli::vectors()?.len();
    println!("{{\"schema\":\"uim.native.doctor.v1\",\"governance_vectors\":{g},\"protocol_vectors\":{p},\"behavior_vectors\":{b},\"sample\":{}}}",sensor::sample().json(0));Ok(())
}
fn main() {
    let args: Vec<_> = std::env::args().skip(1).collect();
    let result = match args.as_slice() {
        [] => console(),
        [a] if a == "--version" => { println!("{VERSION}"); Ok(()) },
        [a] if a == "--status" => { println!("{}", status()); Ok(()) },
        [a] if a == "--help" || a == "-h" => {
            println!("Usage / Uso: uim-native [--version | --status | --conformance | --protocol-conformance | --doctor | --sample | --observe N | --behavior-conformance | --behavior-replay | --baseline N | --edge | --edge-benchmark | --evidence-replay | --evidence-lab | --help]");
            Ok(())
        },
        [a] if a == "--behavior-conformance" => behavior_cli::vectors().map(|rows|{for r in rows{println!("{r}");}}),
        [a] if a == "--behavior-replay" => behavior_cli::stdin_replay(),
        [a,n] if a == "--baseline" => behavior_cli::baseline_count(n).and_then(behavior_cli::live_baseline),
        [a] if a == "--edge" => {println!("{}",edge::snapshot());Ok(())},
        [a] if a == "--edge-benchmark" => edge::benchmark(),
        [a] if a == "--evidence-replay" => evidence_cli::run(),
        [a] if a == "--evidence-lab" => evidence_cli::lab(),
        [a] if a == "--doctor" => native_doctor(),
        [a] if a == "--sample" => { println!("{}",sensor::sample().json(0)); Ok(()) },
        [a,n] if a == "--observe" => sensor::count_arg(n).and_then(sensor::observe),
        [a] if a == "--protocol-conformance" => protocol_vectors().map(|rows| { for r in rows { println!("{r}"); } }),
        [a] if a == "--conformance" => conformance().map(|rows| {
            for r in rows { println!("{r}"); }
        }),
        _ => Err("Usage / Uso: uim-native [--version | --status | --conformance | --protocol-conformance | --doctor | --sample | --observe N | --behavior-conformance | --behavior-replay | --baseline N | --edge | --edge-benchmark | --evidence-replay | --evidence-lab | --help]"),
    };
    if let Err(e) = result {
        eprintln!("{e}");
        std::process::exit(2);
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn shared_vectors() { assert_eq!(conformance().unwrap().len(), 18); }
    #[test] fn status_is_explicit() {
        let s = status();
        assert!(s.contains(VERSION));
        assert!(s.contains("review-only"));
        assert!(s.contains("disabled"));
        assert!(s.contains("GUI: not included"));
    }
    #[test] fn protocol_shared_vectors() { assert_eq!(protocol_vectors().unwrap().len(),22); }
    #[test] fn strict_parser() {
        assert!(row("bad").is_err());
        assert!(flag("true").is_err());
        assert!(number("+1").is_err());
        assert!(number("01").is_err());
        assert!(number("65536").is_err());
    }
}
