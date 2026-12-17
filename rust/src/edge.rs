//! Read-only edge profile, no router configuration or firewall changes.
#[cfg(any(target_os="linux",test))]
mod parse{
    #[derive(Clone,Copy,Debug,Default,PartialEq,Eq)]
    pub struct Counters{pub interfaces:u64,pub rx:u64,pub tx:u64,pub errors:u64,pub drops:u64}
    pub fn netdev(s:&str)->Option<Counters>{
        let mut lines=s.lines();
        if !lines.next()?.contains("Receive")||!lines.next()?.contains("bytes"){return None;}
        let mut out=Counters::default();
        let mut names=["";64];let mut used=0;
        for line in lines{
            if line.trim().is_empty(){continue;}
            let (name,rest)=line.split_once(':')?;let name=name.trim();
            if name.is_empty()||name.len()>64||used>=names.len()||names[..used].contains(&name){return None;}
            names[used]=name;used+=1;
            let mut a=[0u64;16];let mut fields=rest.split_ascii_whitespace();
            for n in &mut a{*n=fields.next()?.parse().ok()?;}
            if fields.next().is_some(){return None;}
            if name=="lo"{continue;}
            out.interfaces+=1;
            out.rx=out.rx.checked_add(a[0])?;out.tx=out.tx.checked_add(a[8])?;
            out.errors=out.errors.checked_add(a[2])?.checked_add(a[10])?;
            out.drops=out.drops.checked_add(a[3])?.checked_add(a[11])?;
        }
        Some(out)
    }
    pub fn openwrt(s:&str)->Option<bool>{
        let mut ids=s.lines().filter_map(|l|l.strip_prefix("ID="));
        let id=ids.next()?;if ids.next().is_some(){return None;}
        let id=if id.starts_with('"') {id.strip_prefix('"')?.strip_suffix('"')?}else{id};
        if id.is_empty()||!id.bytes().all(|b|b.is_ascii_alphanumeric()||b==b'_'||b==b'-'){return None;}
        Some(id=="openwrt")
    }
    #[cfg(test)]
    mod tests{
        use super::*;
        const H:&str="Inter-| Receive | Transmit\n face |bytes packets errs drop fifo frame compressed multicast|bytes packets errs drop fifo colls carrier compressed\n";
        const ROW:&str="eth0: 10 1 2 3 0 0 0 0 20 2 4 5 0 0 0 0\n";
        #[test]fn aggregate(){let s=format!("{H}{ROW}lo: 999 0 0 0 0 0 0 0 999 0 0 0 0 0 0 0\n");assert_eq!(netdev(&s),Some(Counters{interfaces:1,rx:10,tx:20,errors:6,drops:8}));}
        #[test]fn malformed(){assert_eq!(netdev(&format!("{H}eth0: 1\n")),None);}
        #[test]fn duplicate(){assert_eq!(netdev(&format!("{H}{ROW}{ROW}")),None);}
        #[test]fn overflow(){assert_eq!(netdev(&format!("{H}{ROW}eth1: {} 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0\n",u64::MAX)),None);}
        #[test]fn empty(){assert_eq!(netdev(H),Some(Counters::default()));}
        #[test]fn hints(){assert_eq!(openwrt("ID=openwrt\n"),Some(true));assert_eq!(openwrt("ID=\"ubuntu\"\n"),Some(false));assert_eq!(openwrt("ID=openwrt\nID=ubuntu"),None);assert_eq!(openwrt("ID=$(cmd)"),None);}
    }
}
#[cfg(target_os="linux")]
fn read(path:&str,max:usize)->Option<String>{
    use std::io::Read;
    let mut v=Vec::new();std::fs::File::open(path).ok()?.take((max+1) as u64).read_to_end(&mut v).ok()?;
    if v.len()>max{return None;}String::from_utf8(v).ok()
}
pub fn snapshot()->String{
    #[cfg(target_os="linux")]
    let (hint,metrics)={
        let hint=read("/etc/os-release",4096).as_deref().and_then(parse::openwrt);
        let metrics=read("/proc/self/net/dev",32768).as_deref().and_then(parse::netdev);
        (hint.map_or("null",|v|if v{"true"}else{"false"}),metrics.map_or_else(||"null".into(),|m|format!("{{\"interfaces\":{},\"rx_bytes\":{},\"tx_bytes\":{},\"errors\":{},\"drops\":{}}}",m.interfaces,m.rx,m.tx,m.errors,m.drops)))
    };
    #[cfg(not(target_os="linux"))]
    let (hint,metrics)=("null",String::from("null"));
    format!("{{\"schema\":\"uim.edge.v1\",\"os\":\"{}\",\"arch\":\"{}\",\"openwrt_hint\":{hint},\"non_loopback_counters\":{metrics},\"core_behavior_bytes\":{},\"core_peer_bytes\":{},\"security_events\":\"not_implemented\",\"action\":\"none\",\"applied\":false}}",
        std::env::consts::OS,std::env::consts::ARCH,core::mem::size_of::<uim_core::behavior::Behavior>(),core::mem::size_of::<uim_core::peer_limits::PeerLimits>())
}
pub fn benchmark()->Result<(),&'static str>{
    use uim_core::{behavior::{Behavior,Event,Kind,Admit},peer_limits::{PeerLimits,Report,Admission}};
    let start=std::time::Instant::now();
    let mut b=Behavior::new(0);let mut accepted=0u64;let mut dropped=0u64;let mut signals=0;
    for i in 1..=10000u64{
        let t=i/100;
        match b.admit(Event{sequence:i,at:t,alias:(i%16+1) as u32,kind:Kind::Failure}){
            Admit::Accepted=>accepted+=1,Admit::Full=>dropped+=1,_=>return Err("behavior regression")
        }
        signals|=b.summary(t).signals;
    }
    let mut p=PeerLimits::new([1,2,3,4,5,6,7,8],0).ok_or("peer fixture")?;
    let mut limited=0u64;let mut admitted=0u64;
    for i in 1..=10000u64{
        let t=i/100;let mut id=[0u8;16];id[..8].copy_from_slice(&i.to_le_bytes());
        match p.admit(Report{peer:1,id,issued:t,expires:t+60},t){
            Admission::ReviewOnly=>admitted+=1,Admission::PeerRate|Admission::PeerLimit=>limited+=1,_=>return Err("peer regression")
        }
    }
    if accepted+dropped!=10000||admitted+limited!=10000||dropped==0||limited==0{return Err("load accounting");}
    let micros=start.elapsed().as_micros();
    println!("{{\"schema\":\"uim.edge.benchmark.v1\",\"synthetic\":true,\"event_accepted\":{accepted},\"event_dropped\":{dropped},\"signals_seen\":{signals},\"peer_admitted\":{admitted},\"peer_limited\":{limited},\"elapsed_us\":{micros},\"process_sample\":{},\"action\":\"none\",\"applied\":false}}",crate::sensor::sample().json(0));
    Ok(())
}
#[cfg(test)]
mod tests{
    #[test]fn edge_contract(){let s=super::snapshot();assert!(s.contains("\"applied\":false"));assert!(s.contains("\"core_behavior_bytes\":"));}
    #[test]fn load_accounting(){assert!(super::benchmark().is_ok());}
}
