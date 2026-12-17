//! Quotas for pre-classified peer metadata. No authentication or intervention.
pub const PEERS:usize=8;
pub const REPORTS:usize=16;
pub const PER_PEER:usize=4;
pub const RATE_WINDOW:u64=60;
pub const PEER_RATE:u8=8;
pub const GLOBAL_RATE:u8=32;
#[derive(Clone,Copy,Debug,Eq,PartialEq)]
pub struct Report{pub peer:u32,pub id:[u8;16],pub issued:u64,pub expires:u64}
#[derive(Clone,Copy,Debug,Eq,PartialEq)]
pub enum Admission{ReviewOnly,Unknown,Revoked,Duplicate,Invalid,PeerLimit,GlobalLimit,PeerRate,GlobalRate,ClockFault}
impl Admission{pub const fn label(self)->&'static str{match self{
    Self::ReviewOnly=>"review_only",Self::Unknown=>"unknown_peer",Self::Revoked=>"revoked",
    Self::Duplicate=>"duplicate",Self::Invalid=>"invalid",Self::PeerLimit=>"peer_limit",
    Self::GlobalLimit=>"global_limit",Self::PeerRate=>"peer_rate",Self::GlobalRate=>"global_rate",Self::ClockFault=>"clock_fault"}}}
pub struct PeerLimits{
    peers:[u32;PEERS],revoked:[bool;PEERS],reports:[Option<Report>;REPORTS],last:u64,fault:bool,
    rate_epoch:u64,rate:[u8;PEERS],global_rate:u8
}
impl PeerLimits{
    pub fn new(peers:[u32;PEERS],now:u64)->Option<Self>{
        for (i,p) in peers.iter().enumerate(){if *p!=0&&peers[..i].contains(p){return None;}}
        Some(Self{peers,revoked:[false;PEERS],reports:[None;REPORTS],last:now,fault:false,rate_epoch:now,rate:[0;PEERS],global_rate:0})
    }
    fn tick(&mut self,now:u64)->bool{
        if self.fault||now<self.last{self.fault=true;self.reports=[None;REPORTS];return false;}
        self.last=now;
        if now-self.rate_epoch>=RATE_WINDOW{self.rate_epoch=now;self.rate=[0;PEERS];self.global_rate=0;}
        for r in &mut self.reports{if r.is_some_and(|r|now>=r.expires){*r=None;}}
        true
    }
    fn index(&self,p:u32)->Option<usize>{if p==0{None}else{self.peers.iter().position(|v|*v==p)}}
    pub fn revoke(&mut self,peer:u32)->bool{
        let Some(i)=self.index(peer)else{return false;};
        self.revoked[i]=true;
        for r in &mut self.reports{if r.is_some_and(|v|v.peer==peer){*r=None;}}
        true
    }
    pub fn admit(&mut self,r:Report,now:u64)->Admission{
        if !self.tick(now){return Admission::ClockFault;}
        let Some(i)=self.index(r.peer)else{return Admission::Unknown;};
        if self.revoked[i]{return Admission::Revoked;}
        // Charge attempts by provisioned peers before validation; exhausted peers cannot drain the global quota.
        if self.rate[i]>=PEER_RATE{return Admission::PeerRate;}
        if self.global_rate>=GLOBAL_RATE{return Admission::GlobalRate;}
        self.rate[i]+=1;self.global_rate+=1;
        if r.id==[0;16]||r.expires<=r.issued||r.expires-r.issued>600||now<r.issued||now>=r.expires{return Admission::Invalid;}
        if self.reports.iter().flatten().any(|v|v.peer==r.peer&&v.id==r.id){return Admission::Duplicate;}
        if self.reports.iter().flatten().filter(|v|v.peer==r.peer).count()>=PER_PEER{return Admission::PeerLimit;}
        if let Some(slot)=self.reports.iter_mut().find(|s|s.is_none()){*slot=Some(r);Admission::ReviewOnly}
        else{Admission::GlobalLimit}
    }
    pub fn count(&mut self,now:u64)->Option<usize>{
        if !self.tick(now){None}else{Some(self.reports.iter().flatten().count())}
    }
}
fn fixture()->PeerLimits{PeerLimits::new([1,2,3,4,5,6,7,8],0).expect("fixture")}
fn report(peer:u32,id:u8)->Report{Report{peer,id:[id;16],issued:0,expires:60}}
pub fn scenario(name:&str)->Option<Admission>{
    let mut p=fixture();
    Some(match name{
        "accepted"=>p.admit(report(1,1),0),
        "unknown"=>p.admit(report(9,1),0),
        "duplicate"=>{p.admit(report(1,1),0);p.admit(report(1,1),1)},
        "revoked"=>{p.revoke(1);p.admit(report(1,1),0)},
        "peer_limit"=>{for id in 1..=4{p.admit(report(1,id),0);}p.admit(report(1,5),0)},
        "global_limit"=>{for peer in 1..=4{for id in 1..=4{p.admit(report(peer,id),0);}}p.admit(report(5,1),0)},
        "peer_rate"=>{for _ in 0..8{p.admit(report(1,0),0);}p.admit(report(1,1),0)},
        "global_rate"=>{for peer in 1..=4{for _ in 0..8{p.admit(report(peer,0),0);}}p.admit(report(5,1),0)},
        "rate_reset"=>{for _ in 0..8{p.admit(report(1,0),0);}let mut r=report(1,1);r.expires=120;p.admit(r,60)},
        "expired"=>p.admit(report(1,1),60),
        "clock"=>{p.count(5);p.admit(report(1,1),4)},
        _=>return None
    })
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn duplicate_config(){assert!(PeerLimits::new([1,1,0,0,0,0,0,0],0).is_none());}
    #[test]fn peer_limit(){assert_eq!(scenario("peer_limit"),Some(Admission::PeerLimit));}
    #[test]fn global_limit(){assert_eq!(scenario("global_limit"),Some(Admission::GlobalLimit));}
    #[test]fn duplicate(){assert_eq!(scenario("duplicate"),Some(Admission::Duplicate));}
    #[test]fn revoke_clears(){let mut p=fixture();p.admit(report(1,1),0);p.admit(report(2,1),0);assert!(p.revoke(1));assert_eq!(p.count(0),Some(1));assert_eq!(p.admit(report(1,2),0),Admission::Revoked);}
    #[test]fn expiry(){let mut p=fixture();p.admit(report(1,1),0);assert_eq!(p.count(59),Some(1));assert_eq!(p.count(60),Some(0));}
    #[test]fn unknown(){assert_eq!(scenario("unknown"),Some(Admission::Unknown));}
    #[test]fn clock(){let mut p=fixture();p.count(2);assert_eq!(p.count(1),None);assert_eq!(p.count(3),None);}
    #[test]fn invalid(){let mut p=fixture();assert_eq!(p.admit(report(1,0),0),Admission::Invalid);let mut r=report(1,1);r.expires=601;assert_eq!(p.admit(r,0),Admission::Invalid);}
    #[test]fn rate_charges_invalid(){assert_eq!(scenario("peer_rate"),Some(Admission::PeerRate));}
    #[test]fn global_rate(){assert_eq!(scenario("global_rate"),Some(Admission::GlobalRate));}
    #[test]fn rate_reset(){assert_eq!(scenario("rate_reset"),Some(Admission::ReviewOnly));}
    #[test]fn blocked_peer_cannot_drain_others(){let mut p=fixture();for _ in 0..100{p.admit(report(1,0),0);}assert_eq!(p.admit(report(2,1),0),Admission::ReviewOnly);}
    #[test]fn unknown_does_not_charge(){let mut p=fixture();for _ in 0..100{p.admit(report(9,1),0);}assert_eq!(p.admit(report(1,1),0),Admission::ReviewOnly);}
    #[test]fn no_authority(){assert_eq!(scenario("accepted"),Some(Admission::ReviewOnly));}
}
