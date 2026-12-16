//! Narrow Win32 FFI boundary: read current process counters only.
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
    }m
}
