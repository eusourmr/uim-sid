//! Bounded aggregate evidence; no identity proof or authorization.
use crate::behavior::{Event,Kind};
#[derive(Clone,Copy,Debug,Eq,PartialEq)]
pub enum Admission{Counted,Untracked,Invalid,Old,Clock}
#[derive(Clone,Copy,Debug,Default,Eq,PartialEq)]
pub struct Summary{pub failures:u64,pub successes:u64,pub changes:u64,pub untracked:u64,pub aliases:u8,pub persistence:bool,pub distributed:bool,pub gap:bool}
pub struct Evidence{
    aliases:[u32;32],counts:[u64;32],epoch:u64,last:u64,seq:u64,
    failures:u64,successes:u64,changes:u64,untracked:u64,fault:bool,gap:bool
}
impl Evidence{
    pub const fn new(now:u64)->Self{Self{aliases:[0;32],counts:[0;32],epoch:now,last:now,seq:0,failures:0,successes:0,changes:0,untracked:0,fault:false,gap:false}}
    fn tick(&mut self,now:u64)->bool{
        if self.fault||now<self.last{self.fault=true;return false;}
        self.last=now;
        if now-self.epoch>=60{
            self.epoch=now;self.aliases=[0;32];self.counts=[0;32];
            self.failures=0;self.successes=0;self.changes=0;self.untracked=0;
        }true
    }
    pub fn mark_gap(&mut self){self.gap=true;}
    pub fn admit(&mut self,e:Event)->Admission{
        if !self.tick(e.at){return Admission::Clock;}
        if e.sequence==0||e.alias==0{return Admission::Invalid;}
        if e.sequence<=self.seq{return Admission::Old;}
        self.seq=e.sequence;
        match e.kind{
            Kind::Success=>self.successes=self.successes.saturating_add(1),
            Kind::Change=>self.changes=self.changes.saturating_add(1),
            Kind::Failure=>{
                self.failures=self.failures.saturating_add(1);
                let i=self.aliases.iter().position(|a|*a==e.alias).or_else(||self.aliases.iter().position(|a|*a==0));
                if let Some(i)=i{self.aliases[i]=e.alias;self.counts[i]=self.counts[i].saturating_add(1);}
                else{self.untracked=self.untracked.saturating_add(1);return Admission::Untracked;}
            }
        }Admission::Counted
    }
    pub fn summary(&mut self,now:u64)->Summary{
        if !self.tick(now){return Summary{gap:true,..Summary::default()};}
        let aliases=self.aliases.iter().filter(|a|**a!=0).count() as u8;
        Summary{failures:self.failures,successes:self.successes,changes:self.changes,untracked:self.untracked,aliases,
            persistence:self.counts.iter().any(|c|*c>=5),distributed:self.failures>=12&&aliases>=6,
            gap:self.gap||self.untracked>0}
    }
}
#[cfg(test)]
mod tests{
    use super::*;
    fn e(i:u64,at:u64,alias:u32,kind:Kind)->Event{Event{sequence:i,at,alias,kind}}
    #[test]fn flood_preserves_change(){let mut b=Evidence::new(0);for i in 1..=10000{assert_eq!(b.admit(e(i,1,1,Kind::Failure)),Admission::Counted);}b.admit(e(10001,1,2,Kind::Change));let s=b.summary(1);assert_eq!(s.failures,10000);assert_eq!(s.changes,1);assert!(s.persistence);assert!(!s.gap);}
    #[test]fn aliases_bounded(){let mut b=Evidence::new(0);for i in 1..=33{b.admit(e(i,1,i as u32,Kind::Failure));}let s=b.summary(1);assert_eq!(s.failures,33);assert_eq!(s.aliases,32);assert_eq!(s.untracked,1);assert!(s.gap);}
    #[test]fn priority_independent(){let mut b=Evidence::new(0);for i in 1..=100{b.admit(e(i,1,i as u32,Kind::Failure));}assert_eq!(b.admit(e(101,1,99,Kind::Change)),Admission::Counted);assert_eq!(b.summary(1).changes,1);}
    #[test]fn expiry(){let mut b=Evidence::new(0);b.admit(e(1,1,1,Kind::Failure));assert_eq!(b.summary(59).failures,1);assert_eq!(b.summary(60).failures,0);assert_eq!(b.admit(e(1,60,1,Kind::Failure)),Admission::Old);}
    #[test]fn clock(){let mut b=Evidence::new(4);assert_eq!(b.admit(e(1,3,1,Kind::Failure)),Admission::Clock);assert!(b.summary(5).gap);}
    #[test]fn invalid(){let mut b=Evidence::new(0);assert_eq!(b.admit(e(1,0,0,Kind::Failure)),Admission::Invalid);assert_eq!(b.summary(0).failures,0);}
    #[test]fn duplicate(){let mut b=Evidence::new(0);b.admit(e(1,1,1,Kind::Success));assert_eq!(b.admit(e(1,1,1,Kind::Success)),Admission::Old);assert_eq!(b.summary(1).successes,1);}
    #[test]fn explicit_gap(){let mut b=Evidence::new(0);b.mark_gap();assert!(b.summary(120).gap);}
    #[test]fn distinct(){let mut b=Evidence::new(0);for i in 1..=12{b.admit(e(i,1,i as u32,Kind::Failure));}assert!(b.summary(1).distributed);}
}
