//! Narrow Win32 FFI boundary: process counters and aggregate TCP state.
use super::Metrics;
use core::ffi::c_void;
#[repr(C)]
#[derive(Default)]
struct FileTime{low:u32,high:u32}
impl FileTime{fn value(&self)->u64{(u64::from(self.high)<<32)|u64::from(self.low)}}
#[repr(C)]
#[derive(Default)]
struct Counters{
    cb:u32,page_fault_count:u32,peak_working_set_size:usize,working_set_size:usize,
    quota_peak_paged_pool_usage:usize,quota_paged_pool_usage:usize,
    quota_peak_non_paged_pool_usage:usize,quota_non_paged_pool_usage:usize,
    pagefile_usage:usize,peak_pagefile_usage:usize
}
#[link(name="kernel32")]
extern "system"{
    fn GetCurrentProcess()->*mut c_void;
    fn GetProcessTimes(process:*mut c_void,creation:*mut FileTime,exit:*mut FileTime,kernel:*mut FileTime,user:*mut FileTime)->i32;
}
#[link(name="psapi")]
extern "system"{
    fn GetProcessMemoryInfo(process:*mut c_void,counters:*mut Counters,size:u32)->i32;
}
#[link(name="iphlpapi")]
extern "system"{
    fn GetExtendedTcpTable(table:*mut c_void,size:*mut u32,order:i32,af:u32,class:u32,reserved:u32)->u32;
}
const TCP_LIMIT:u32=256*1024;
fn count_rows(words:&[u32],bytes:usize,width:usize,state:usize)->Option<u64>{
    if bytes<4 || bytes>words.len().checked_mul(4)? || width==0 || state>=width{return None;}
    let n=*words.first()? as usize;
    let end=1usize.checked_add(n.checked_mul(width)?)?;
    if end.checked_mul(4)?>bytes{return None;}
    Some(words[1..end].chunks_exact(width).filter(|row|row[state]==5).count() as u64)
}
fn tcp(af:u32)->Option<u64>{
    let (width,state)=match af{2=>(6,0),23=>(14,12),_=>return None};
    let mut size=0u32;
    // SAFETY: documented size query; null table, writable DWORD.
    let code=unsafe{GetExtendedTcpTable(core::ptr::null_mut(),&mut size,0,af,5,0)};
    if code!=122{return None;}
    for _ in 0..2{
        if !(4..=TCP_LIMIT).contains(&size){return None;}
        let mut words=vec![0u32;((size as usize)+3)/4];
        let mut actual=(words.len()*4) as u32;
        // SAFETY: aligned initialized buffer, exact capacity in bytes, valid family/class.
        // OWNER_PID_ALL rows contain only DWORD-aligned fields; parse state only.
        let code=unsafe{GetExtendedTcpTable(words.as_mut_ptr().cast(),&mut actual,0,af,5,0)};
        if code==0{return count_rows(&words,actual as usize,width,state);}
        if code!=122{return None;}
        size=actual;
    }
    None
}
pub fn sample()->Metrics{
    let mut m=Metrics::default();let size=core::mem::size_of::<Counters>() as u32;
    let mut c=Counters{cb:size,..Default::default()};
    let (mut creation,mut exit,mut kernel,mut user)=(FileTime::default(),FileTime::default(),FileTime::default(),FileTime::default());
    // SAFETY: repr(C) ABI, initialized writable buffers, correctly sized.
    // Current-process pseudo-handle does not require close; no external process access.
    unsafe{
        let p=GetCurrentProcess();
        if GetProcessMemoryInfo(p,&mut c,size)!=0{m.resident=Some(c.working_set_size as u64);m.peak=Some(c.peak_working_set_size as u64);}
        if GetProcessTimes(p,&mut creation,&mut exit,&mut kernel,&mut user)!=0{m.cpu_ms=kernel.value().checked_add(user.value()).map(|n|n/10_000);}
    }
    m.tcp4=tcp(2);m.tcp6=tcp(23);m
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn ipv4_rows(){let mut a=[0u32;13];a[0]=2;a[1]=5;a[7]=2;assert_eq!(count_rows(&a,52,6,0),Some(1));}
    #[test]fn ipv6_rows(){let mut a=[0u32;15];a[0]=1;a[13]=5;assert_eq!(count_rows(&a,60,14,12),Some(1));}
    #[test]fn truncated(){assert_eq!(count_rows(&[2,5],8,6,0),None);assert_eq!(count_rows(&[0],8,6,0),None);}
    #[test]fn real_tcp(){let _=tcp(2);let _=tcp(23);}
}

