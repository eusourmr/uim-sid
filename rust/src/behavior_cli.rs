use uim_core::{behavior::{self,Baseline,Behavior,Event,Kind,Admit},peer_limits};
use std::{io::{self,Read},time::{Instant,Duration}};
pub fn vectors()->Result<Vec<String>,&'static str>{
    let mut out=Vec::new();let mut names=std::collections::BTreeSet::new();
    for l in include_str!("../../conformance/behavior.tsv").lines().filter(|s|!s.is_empty()&&!s.starts_with('#')){
        let mut f=l.split('\t');let domain=f.next().ok_or("vector")?;let name=f.next().ok_or("vector")?;
        let expected=f.next().ok_or("vector")?;if f.next().is_some()||!names.insert((domain,name))||out.len()>=64{return Err("invalid behavior vector");}
        let actual=match domain{
            "behavior"=>behavior::scenario(name).ok_or("unknown scenario")?.to_string(),
            "peer"=>peer_limits::scenario(name).ok_or("unknown scenario")?.label().to_string(),
            _=>return Err("unknown domain")
        };
        if actual!=expected{return Err("behavior mismatch / divergencia comportamental");}
        out.push(format!("{domain}\t{name}\t{actual}"));
    }
    if out.len()!=17{return Err("incomplete behavior vectors");}Ok(out)
}
// Offline replay of operator-provided pseudonymous records, never proof of provenance.
fn integer(s:&str)->Result<u64,&'static str>{
    if s.is_empty()||s.len()>20||!s.bytes().all(|b|b.is_ascii_digit())||(s.len()>1&&s.starts_with('0')){return Err("invalid integer");}
    s.parse().map_err(|_|"invalid integer")
}
fn replay(raw:&str)->Result<String,&'static str>{
    if raw.len()>65536||!raw.is_ascii(){return Err("replay limit / limite de replay");}
    let mut b=Behavior::new(0);let mut count=0;let mut last=0;let mut seen_signals=0u8;
    for l in raw.lines().filter(|s|!s.is_empty()&&!s.starts_with('#')){
        count+=1;if count>1024{return Err("record limit");}
        let mut f=l.split('\t');let sequence=integer(f.next().ok_or("sequence")?)?;let at=integer(f.next().ok_or("time")?)?;
        let alias=u32::try_from(integer(f.next().ok_or("alias")?)?).map_err(|_|"alias")?;
        let kind=match f.next(){Some("failure")=>Kind::Failure,Some("success")=>Kind::Success,Some("change")=>Kind::Change,_=>return Err("kind")};
        if f.next().is_some(){return Err("extra fields");}
        match b.admit(Event{sequence,at,alias,kind}){Admit::Accepted|Admit::Full=>{},_=>return Err("invalid or old record / registro invalido ou antigo")}
        last=at;seen_signals|=b.summary(at).signals;
    }
    if count==0{return Err("empty replay");}
    let s=b.summary(last);
    Ok(format!("{{\"schema\":\"uim.behavior.replay.v1\",\"records\":{count},\"failures\":{},\"aliases\":{},\"changes\":{},\"signals\":{},\"signals_seen\":{seen_signals},\"provenance_verified\":false,\"action\":\"none\",\"applied\":false}}",s.failures,s.aliases,s.changes,s.signals))
}
pub fn stdin_replay()->Result<(),&'static str>{
    let mut raw=String::new();io::stdin().take(65537).read_to_string(&mut raw).map_err(|_|"input failure")?;
    println!("{}",replay(&raw)?);Ok(())
}
pub fn live_baseline(n:u16)->Result<(),&'static str>{
    if !(1..=120).contains(&n){return Err("samples 1..120");}
    let mut b=Baseline::new();let start=Instant::now();
    for i in 0..n{
        if i>0{std::thread::sleep(Duration::from_secs(1));}
        let m=crate::sensor::sample();let state=b.update(m.tcp_total());
        println!("{{\"schema\":\"uim.behavior.baseline.v1\",\"state\":\"{}\",\"sample\":{},\"action\":\"none\",\"applied\":false}}",state.label(),m.json(start.elapsed().as_millis().min(u128::from(u64::MAX)) as u64));
    }Ok(())
}
pub fn baseline_count(s:&str)->Result<u16,&'static str>{
    let n=integer(s)?;if (1..=120).contains(&n){Ok(n as u16)}else{Err("samples 1..120")}
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn shared(){assert_eq!(vectors().unwrap().len(),17);}
    #[test]fn replay_review(){let raw=(1..=12).map(|i|format!("{i}\t{i}\t{i}\tfailure\n")).collect::<Vec<_>>().join("");assert!(replay(&raw).unwrap().contains("\"signals\":2"));}
    #[test]fn replay_reject(){for raw in ["","1\t1\t0\tfailure","1\t1\t1\tpeer","1\t1\t1\tfailure\tx","1\t1\t1\tfailure\n1\t2\t2\tfailure"]{assert!(replay(raw).is_err());}}
    #[test]fn baseline_bound(){assert_eq!(baseline_count("120"),Ok(120));assert!(baseline_count("121").is_err());assert!(baseline_count("01").is_err());}
}
