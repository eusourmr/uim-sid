#![forbid(unsafe_code)]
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
fn main() {
    let args: Vec<_> = std::env::args().skip(1).collect();
    match args.as_slice() {
        [a] if a == "--version" => println!("{VERSION}"),
        [a] if a == "--conformance" => match conformance() {
            Ok(rows) => for r in rows { println!("{r}"); },
            Err(e) => { eprintln!("{e}"); std::process::exit(2); }
        },
        _ => {
            eprintln!("Usage / Uso: uim-native --version | --conformance");
            std::process::exit(2);
        }
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn shared_vectors() { assert_eq!(conformance().unwrap().len(), 18); }
    #[test] fn strict_parser() {
        assert!(row("bad").is_err());
        assert!(flag("true").is_err());
        assert!(number("+1").is_err());
        assert!(number("01").is_err());
        assert!(number("65536").is_err());
    }
}
