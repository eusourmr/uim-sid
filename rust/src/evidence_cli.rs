use std::io::{self,Read};
use uim_core::{evidence::{Evidence,Admission},behavior::{Event,Kind}};
fn number(s:&str)->Result<u64,&'static str>{
    if s.is_empty()||s.len()>20||!s.bytes().all(|b|b.is_ascii_digit())||(s.len()>1&&s.starts_with('0')){return Err("invalid integer / inteiro invalido");}
    s.parse().map_err(|_|"invalid integer / inteiro invalido")
}
fn replay(raw:&str)->Result<String,&'static str>{
    if raw.len()>65536||!raw.is_ascii(){return Err("input limit / limite de entrada");}
    let mut b=None;let mut n=0u64;let mut last=0;let mut total=0u64;let mut peak_changes=0;let mut peak_failures=0;let mut gap=false;let mut persist=false;let mut distributed=false;
    for l in raw.lines(){
        if l.is_empty(){continue;}
        n+=1;if n>1024{return Err("record limit / limite de registros");}
        let mut f=l.split('\t');
        let seq=number(f.next().ok_or("sequence")?)?;let at=number(f.next().ok_or("time")?)?;
        let alias=u32::try_from(number(f.next().ok_or("alias")?)?).map_err(|_|"alias")?;
        let kind=match f.next(){Some("failure")=>Kind::Failure,Some("success")=>Kind::Success,Some("change")=>Kind::Change,_=>return Err("kind")};
        if f.next().is_some(){return Err("extra fields / campos extras");}
        let b=b.get_or_insert_with(||Evidence::new(at));
        match b.admit(Event{sequence:seq,at,alias,kind}){Admission::Counted=>{},Admission::Untracked=>total+=1,_=>return Err("invalid record / registro invalido")}
        last=at;let s=b.summary(at);peak_changes=peak_changes.max(s.changes);peak_failures=peak_failures.max(s.failures);
        gap|=s.gap;persist|=s.persistence;distributed|=s.distributed;
    }
    let s=b.ok_or("empty input / entrada vazia")?.summary(last);
    Ok(format!("{{\"schema\":\"uim.evidence.aggregate.v1\",\"records\":{n},\"failures\":{},\"changes\":{},\"successes\":{},\"aliases\":{},\"untracked_total\":{total},\"peak_window_failures\":{peak_failures},\"peak_window_changes\":{peak_changes},\"gap_seen\":{gap},\"persistence_seen\":{persist},\"distributed_seen\":{distributed},\"provenance_verified\":false,\"action\":\"none\",\"applied\":false}}",s.failures,s.changes,s.successes,s.aliases))
}
pub fn run()->Result<(),&'static str>{
    let mut s=String::new();io::stdin().take(65537).read_to_string(&mut s).map_err(|_|"input failure / falha de entrada")?;
    println!("{}",replay(&s)?);Ok(())
}
pub fn lab()->Result<(),&'static str>{
    let mut b=Evidence::new(0);
    for i in 1..=10000{b.admit(Event{sequence:i,at:1,alias:1,kind:Kind::Failure});}
    b.admit(Event{sequence:10001,at:1,alias:2,kind:Kind::Change});
    let s=b.summary(1);
    if s.failures!=10000||s.changes!=1||s.gap{return Err("aggregate regression / regressao agregada");}
    println!("{{\"schema\":\"uim.evidence.lab.v1\",\"synthetic\":true,\"failures\":{},\"changes\":{},\"state_bytes\":{},\"action\":\"none\",\"applied\":false}}",s.failures,s.changes,core::mem::size_of::<Evidence>());Ok(())
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn replay_counts(){assert!(replay("1\t1\t1\tfailure\n2\t1\t1\tchange\n").unwrap().contains("\"changes\":1"));}
    #[test]fn replay_invalid(){for s in ["","1\t1\t0\tfailure","1\t1\t1\tpeer","1\t1\t1\tfailure\n1\t1\t1\tchange"]{assert!(replay(s).is_err());}}
    #[test]fn peak_preserved(){assert!(replay("1\t1\t1\tchange\n2\t61\t1\tfailure").unwrap().contains("\"peak_window_changes\":1"));}
    #[test]fn lab_preserves(){assert!(lab().is_ok());}
}
