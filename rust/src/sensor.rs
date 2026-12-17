//! Read-only native metrics, not intrusion detection.
use std::time::{Duration,Instant};
#[cfg(any(target_os="linux",test))]
mod procfs;
#[cfg(windows)]
#[allow(unsafe_code)]
mod windows;
#[derive(Default,Debug)]
pub struct Metrics{
    pub resident:Option<u64>,pub peak:Option<u64>,pub cpu_ms:Option<u64>,pub cpu_ticks:Option<u64>,
    pub total_memory:Option<u64>,pub available_memory:Option<u64>,pub tcp4:Option<u64>,pub tcp6:Option<u64>,
    pub wsl_hint:Option<bool>,
}
fn opt(n:Option<u64>)->String{n.map_or_else(||"null".into(),|v|v.to_string())}
impl Metrics{
    pub fn tcp_total(&self)->Option<u64>{self.tcp4?.checked_add(self.tcp6?)}
    pub fn coverage(&self)->&'static str{
        if [self.resident,self.peak,self.cpu_ms,self.cpu_ticks,self.total_memory,self.available_memory,self.tcp4,self.tcp6].iter().any(Option::is_some){"partial"}else{"unavailable"}
    }
    pub fn json(&self,elapsed:u64)->String{
        format!(concat!("{{\"schema\":\"uim.native.sample.v1\",\"version\":\"{}\",",
          "\"os\":\"{}\",\"arch\":\"{}\",\"elapsed_ms\":{},\"coverage\":\"{}\",",
          "\"security_events\":\"not_implemented\",\"wsl_hint\":{},\"network_scope\":\"{}\",",
          "\"resident_bytes\":{},\"peak_resident_bytes\":{},\"cpu_ms\":{},\"cpu_ticks\":{},",
          "\"total_memory_bytes\":{},\"available_memory_bytes\":{},",
          "\"established_tcp4\":{},\"established_tcp6\":{},\"established_tcp_total\":{},",
          "\"action\":\"none\",\"applied\":false,\"os_enforcement\":false}}"),
          uim_core::VERSION,std::env::consts::OS,std::env::consts::ARCH,elapsed,self.coverage(),
          self.wsl_hint.map_or("null",|v|if v{"true"}else{"false"}),
          if cfg!(target_os="linux"){"network_namespace"}else if cfg!(windows){"windows_tcp_table"}else{"not_implemented"},
          opt(self.resident),opt(self.peak),opt(self.cpu_ms),opt(self.cpu_ticks),opt(self.total_memory),
          opt(self.available_memory),opt(self.tcp4),opt(self.tcp6),opt(self.tcp_total()))
    }
}
pub fn sample()->Metrics{
    #[cfg(target_os="linux")]
    {procfs::sample()}
    #[cfg(windows)]
    {windows::sample()}
    #[cfg(not(any(windows,target_os="linux")))]
    {Metrics::default()}
}
pub fn count_arg(s:&str)->Result<u16,&'static str>{
    if s.is_empty()||s.len()>2||!s.bytes().all(|b|b.is_ascii_digit())||s.starts_with('0'){return Err("samples 1..30 / amostras 1..30");}
    match s.parse::<u16>(){Ok(n @ 1..=30)=>Ok(n),_=>Err("samples 1..30 / amostras 1..30")}
}
pub fn observe(n:u16)->Result<(),&'static str>{
    if !(1..=30).contains(&n){return Err("sample limit / limite de amostras");}
    let start=Instant::now();
    for i in 0..n{
        if i>0{std::thread::sleep(Duration::from_secs(1));}
        let m=sample();
        println!("{}",m.json(start.elapsed().as_millis().min(u128::from(u64::MAX)) as u64));
    }Ok(())
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn absent(){let m=Metrics::default();assert_eq!(m.tcp_total(),None);assert_eq!(m.coverage(),"unavailable");assert!(m.json(0).contains("\"resident_bytes\":null"));}
    #[test]fn partial(){let m=Metrics{tcp4:Some(0),..Metrics::default()};assert_eq!(m.tcp_total(),None);assert_eq!(m.coverage(),"partial");}
    #[test]fn zero(){let m=Metrics{tcp4:Some(0),tcp6:Some(0),..Metrics::default()};assert_eq!(m.tcp_total(),Some(0));}
    #[test]fn overflow(){let m=Metrics{tcp4:Some(u64::MAX),tcp6:Some(1),..Metrics::default()};assert_eq!(m.tcp_total(),None);}
    #[test]fn bounds(){for s in ["","0","01","31","-1","1.5","999"," 1"]{assert!(count_arg(s).is_err());}assert_eq!(count_arg("1"),Ok(1));assert_eq!(count_arg("30"),Ok(30));}
    #[test]fn no_enforcement(){let s=sample().json(0);assert!(s.contains("\"security_events\":\"not_implemented\""));assert!(s.contains("\"applied\":false"));}
    #[test]fn real_adapter(){let m=sample();if cfg!(any(windows,target_os="linux")){assert!(m.resident.unwrap_or(0)>0);assert_eq!(m.coverage(),"partial");}else{assert_eq!(m.coverage(),"unavailable");}}
}
