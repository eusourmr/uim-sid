//! Bounded procfs reads; no raw data retained or emitted.
#[cfg(target_os="linux")]
use super::Metrics;
#[cfg(target_os="linux")]
use std::{fs::File,io::{self,Read}};
#[cfg(target_os="linux")]
const SMALL:usize=32*1024;
#[cfg(target_os="linux")]
const TCP:usize=256*1024;
#[cfg(target_os="linux")]
fn bounded(path:&str,limit:usize)->io::Result<String>{
    let mut data=Vec::new();File::open(path)?.take((limit+1) as u64).read_to_end(&mut data)?;
    if data.len()>limit{return Err(io::Error::new(io::ErrorKind::InvalidData,"limit"));}
    String::from_utf8(data).map_err(|_|io::Error::new(io::ErrorKind::InvalidData,"encoding"))
}
fn kb(s:&str,key:&str)->Option<u64>{
    let mut lines=s.lines().filter_map(|l|l.split_once(':')).filter(|(k,_)|*k==key);
    let (_,v)=lines.next()?;if lines.next().is_some(){return None;}
    let mut fields=v.split_ascii_whitespace();let n=fields.next()?.parse::<u64>().ok()?;
    if fields.next()!=Some("kB")||fields.next().is_some(){return None;}n.checked_mul(1024)
}
fn cpu(s:&str)->Option<u64>{
    let (prefix,rest)=s.rsplit_once(')')?;if !prefix.contains('('){return None;}
    let mut fields=rest.split_ascii_whitespace();let u=fields.nth(11)?.parse::<u64>().ok()?;
    u.checked_add(fields.next()?.parse::<u64>().ok()?)
}
fn tcp(s:&str)->Option<u64>{
    let mut lines=s.lines();let mut h=lines.next()?.split_ascii_whitespace();
    if h.next()!=Some("sl")||h.next()!=Some("local_address")||h.next().is_none()||h.next()!=Some("st"){return None;}
    let mut n=0u64;
    for l in lines{
        if l.trim().is_empty(){continue;}
        let mut f=l.split_ascii_whitespace();if !f.next()?.ends_with(':'){return None;}
        f.next()?;f.next()?;let state=f.next()?;
        if state.len()!=2||!state.bytes().all(|b|b.is_ascii_hexdigit()){return None;}
        if state=="01"{n=n.checked_add(1)?;}
    }Some(n)
}
fn wsl(s:&str)->bool{s.to_ascii_lowercase().contains("microsoft")}
#[cfg(target_os="linux")]
pub fn sample()->Metrics{
    let status=bounded("/proc/self/status",SMALL).ok();
    let stat=bounded("/proc/self/stat",SMALL).ok();
    let mem=bounded("/proc/meminfo",SMALL).ok();
    Metrics{
        resident:status.as_deref().and_then(|s|kb(s,"VmRSS")),
        peak:status.as_deref().and_then(|s|kb(s,"VmHWM")),
        cpu_ticks:stat.as_deref().and_then(cpu),
        total_memory:mem.as_deref().and_then(|s|kb(s,"MemTotal")),
        available_memory:mem.as_deref().and_then(|s|kb(s,"MemAvailable")),
        tcp4:bounded("/proc/self/net/tcp",TCP).ok().as_deref().and_then(tcp),
        tcp6:bounded("/proc/self/net/tcp6",TCP).ok().as_deref().and_then(tcp),
        wsl_hint:bounded("/proc/sys/kernel/osrelease",4096).ok().as_deref().map(wsl),
        ..Metrics::default()
    }
}
#[cfg(test)]
mod tests{
    use super::*;
    const HEADER:&str="sl local_address rem_address st\n";
    #[test]fn units(){assert_eq!(kb("VmRSS: 42 kB\n","VmRSS"),Some(43008));assert_eq!(kb("VmRSS: 42 MB","VmRSS"),None);}
    #[test]fn duplicate(){assert_eq!(kb("VmRSS: 1 kB\nVmRSS: 2 kB","VmRSS"),None);}
    #[test]fn invalid(){assert_eq!(kb("VmRSS: -1 kB","VmRSS"),None);assert_eq!(kb("VmRSS: 18446744073709551615 kB","VmRSS"),None);}
    #[test]fn stat_comm(){let s="8 (name ) with space) S 0 0 0 0 0 0 0 0 0 0 12 3";assert_eq!(cpu(s),Some(15));assert_eq!(cpu("broken"),None);}
    #[test]fn tcp_states(){assert_eq!(tcp(&format!("{HEADER}0: a b 01\n1: c d 0A\n2: e f 01\n")),Some(2));assert_eq!(tcp(HEADER),Some(0));}
    #[test]fn tcp_invalid(){assert_eq!(tcp("bad"),None);assert_eq!(tcp(&format!("{HEADER}0: a b ZZ\n")),None);assert_eq!(tcp(&format!("{HEADER}0: a\n")),None);}
    #[test]fn wsl_hint(){assert!(wsl("6.6.87.2-microsoft-standard-WSL2"));assert!(!wsl("6.12.1-generic"));}
}
