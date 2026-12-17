//! ODP v1: in-memory laboratory model, not network credentials or OS enforcement.
use crate::{evaluate, Outcome, Request, Target, Origin, MAX_TTL};
pub type Id = [u8;16];
pub type Digest = [u8;32];
pub const BUDGET:u8=2;
#[derive(Clone,Copy,Debug,Eq,PartialEq)]
pub enum Source { LocalLab, LegacyPeer }
#[derive(Clone,Copy,Debug,Eq,PartialEq)]
pub enum Error { Invalid, Stale, Peer, Ineligible, Busy, Mismatch, Clock, Budget, State }
impl Error {
    pub const fn label(self)->&'static str {match self{
        Self::Invalid=>"invalid",Self::Stale=>"stale",Self::Peer=>"peer_review_only",
        Self::Ineligible=>"ineligible",Self::Busy=>"busy",Self::Mismatch=>"mismatch",
        Self::Clock=>"clock_fault",Self::Budget=>"budget",Self::State=>"wrong_state"}}
}
#[derive(Clone,Copy,Debug,Eq,PartialEq)]
pub struct Dee {
    pub id:Id,pub issuer:Id,pub recipient:Id,pub resource:Id,pub digest:Digest,
    pub source:Source,pub issued:u64,pub expires:u64
}
impl Dee {
    // Metadata classification only; never verifies identity, content or signature.
    pub fn classify(self, recipient:Id, now:u64)->Result<Source,Error>{
        if self.id==[0;16] || self.issuer==[0;16] || self.recipient==[0;16] ||
            self.resource==[0;16] || self.digest==[0;32] || self.recipient!=recipient ||
            self.expires<=self.issued || self.expires-self.issued>600 {return Err(Error::Invalid);}
        if now<self.issued || now>=self.expires{return Err(Error::Stale);}
        match self.source{
            Source::LocalLab if self.issuer==recipient=>Ok(Source::LocalLab),
            Source::LegacyPeer if self.issuer!=recipient=>Ok(Source::LegacyPeer),
            _=>Err(Error::Invalid)
        }
    }
}
#[derive(Clone,Copy,Debug,Eq,PartialEq)]
pub struct Dal {
    pub session:Id,pub sequence:u64,pub authority:Id,pub resource:Id,
    pub evidence_id:Id,pub evidence_digest:Digest,pub policy:Digest,pub plan:Digest,
    pub duration:u16,pub proposed_at:u64,pub approval_expires:u64
}
#[derive(Clone,Copy,Debug,Eq,PartialEq)]
pub enum Reason { Manual, Expired, Revoked, ClockFault }
#[derive(Clone,Copy,Debug,Eq,PartialEq)]
pub enum Probe { Restored, NotRestored, Unknown }
#[derive(Clone,Copy,Debug,Eq,PartialEq)]
pub enum Recovery { Restored, Failed, Unknown }
impl Recovery {pub const fn label(self)->&'static str{match self{
    Self::Restored=>"restored",Self::Failed=>"failed",Self::Unknown=>"unknown"}}}
#[derive(Clone,Copy,Debug,Eq,PartialEq)]
pub struct Drr {
    pub session:Id,pub sequence:u64,pub resource:Id,pub plan:Digest,pub reason:Reason,
    pub rollback_reported:bool,pub probe:Probe,pub result:Recovery
}
#[derive(Clone,Copy,Debug,Eq,PartialEq)]
enum State { Idle, Pending(Dal,Dee), Active(Dal,u64), RecoveryRequired(Dal,Reason), Closed(Drr) }
pub struct Lab {
    session:Id,authority:Id,resource:Id,policy:Digest,plan:Digest,
    last:u64,sequence:u64,used:u8,fault:bool,state:State
}
impl Lab {
    pub fn new(session:Id,authority:Id,resource:Id,policy:Digest,plan:Digest,now:u64)->Result<Self,Error>{
        if session==[0;16] || authority==[0;16] || resource==[0;16] || policy==[0;32] || plan==[0;32] {
            return Err(Error::Invalid);
        }
        Ok(Self{session,authority,resource,policy,plan,last:now,sequence:0,used:0,fault:false,state:State::Idle})
    }
    fn release(&mut self, reason:Reason){
        self.state=match self.state{
            State::Active(d,_)=>State::RecoveryRequired(d,reason),
            State::Pending(..)=>State::Idle,other=>other
        };
    }
    pub fn tick(&mut self,now:u64)->Result<(),Error>{
        if self.fault || now<self.last{
            self.fault=true;self.release(Reason::ClockFault);return Err(Error::Clock);
        }
        self.last=now;
        match self.state{
            State::Pending(d,_) if now>=d.approval_expires=>self.state=State::Idle,
            State::Active(_,deadline) if now>=deadline=>self.release(Reason::Expired),
            _=>{}
        }
        Ok(())
    }
    pub fn propose(&mut self,r:Request,e:Dee,now:u64)->Result<Dal,Error>{
        self.tick(now)?;
        match self.state{State::Idle|State::Closed(Drr{result:Recovery::Restored,..})=>{},_=>return Err(Error::Busy)}
        if self.used>=BUDGET{return Err(Error::Budget);}
        if e.classify(self.authority,now)?!=Source::LocalLab{return Err(Error::Peer);}
        if e.resource!=self.resource{return Err(Error::Mismatch);}
        if evaluate(r).outcome!=Outcome::ReviewEligible || r.origin!=Origin::Local || r.target!=Target::LabWorkload{
            return Err(Error::Ineligible);
        }
        let end=now.checked_add(10).ok_or(Error::Clock)?;
        self.sequence=self.sequence.checked_add(1).ok_or(Error::Clock)?;
        let d=Dal{session:self.session,sequence:self.sequence,authority:self.authority,resource:self.resource,
            evidence_id:e.id,evidence_digest:e.digest,policy:self.policy,plan:self.plan,duration:r.ttl_seconds,
            proposed_at:now,approval_expires:core::cmp::min(end,e.expires)};
        self.state=State::Pending(d,e);Ok(d)
    }
    // Synthetic in-process confirmation only; not an authentication API.
    pub fn approve(&mut self,d:Dal,confirmed:bool,current:Request,now:u64)->Result<(),Error>{
        self.tick(now)?;
        let (pending,e)=match self.state{State::Pending(p,e)=>(p,e),_=>return Err(Error::State)};
        if pending!=d || !confirmed{return Err(Error::Mismatch);}
        if current.ttl_seconds!=d.duration || evaluate(current).outcome!=Outcome::ReviewEligible{
            return Err(Error::Ineligible);
        }
        if e.classify(self.authority,now)?!=Source::LocalLab{return Err(Error::Peer);}
        let deadline=now.checked_add(u64::from(d.duration)).ok_or(Error::Clock)?;
        if d.duration==0 || d.duration>MAX_TTL || deadline>e.expires{return Err(Error::Stale);}
        if self.used>=BUDGET{return Err(Error::Budget);}
        self.used+=1;self.state=State::Active(d,deadline);Ok(())
    }
    pub fn restricted(&mut self,target:Target,now:u64)->bool{
        if self.tick(now).is_err(){return false;}
        target==Target::LabWorkload && matches!(self.state,State::Active(..))
    }
    pub fn rollback(&mut self,now:u64){let _=self.tick(now);self.release(Reason::Manual);}
    pub fn revoke(&mut self,now:u64){let _=self.tick(now);self.release(Reason::Revoked);}
    // Probe is caller-reported; no independent observation or OS recovery claim.
    pub fn receipt(&mut self,d:Dal,rollback_reported:bool,probe:Probe)->Result<Drr,Error>{
        let (pending,reason)=match self.state{State::RecoveryRequired(p,r)=>(p,r),_=>return Err(Error::State)};
        if pending!=d{return Err(Error::Mismatch);}
        let result=match (rollback_reported,probe){
            (true,Probe::Restored)=>Recovery::Restored,(_,Probe::NotRestored)=>Recovery::Failed,_=>Recovery::Unknown
        };
        let receipt=Drr{session:d.session,sequence:d.sequence,resource:d.resource,plan:d.plan,
            reason,rollback_reported,probe,result};
        self.state=State::Closed(receipt);Ok(receipt)
    }
}
pub const SAMPLE:Request=Request{target:Target::LabWorkload,origin:Origin::Local,
    coverage:true,evidence:true,authorization:true,recovery:true,proportional:true,
    critical:false,budget_available:true,ttl_seconds:5};
pub fn fixture()->(Lab,Dee){
    (Lab::new([1;16],[2;16],[3;16],[4;32],[5;32],100).expect("fixture"),
     Dee{id:[6;16],issuer:[2;16],recipient:[2;16],resource:[3;16],digest:[7;32],
         source:Source::LocalLab,issued:100,expires:130})
}
fn activate(l:&mut Lab,e:Dee)->Result<Dal,Error>{
    let d=l.propose(SAMPLE,e,100)?;l.approve(d,true,SAMPLE,101)?;Ok(d)
}
pub fn scenario(name:&str)->Result<&'static str,Error>{
    let (mut l,mut e)=fixture();let r=SAMPLE;
    match name{
        "local"=>Ok(if e.classify([2;16],100)?==Source::LocalLab{"local_lab"}else{"unexpected"}),
        "peer"=>{e.source=Source::LegacyPeer;e.issuer=[8;16];l.propose(r,e,100)?;Ok("unexpected")},
        "wrong_recipient"=>{e.recipient=[8;16];e.classify([2;16],100)?;Ok("unexpected")},
        "stale"=>{e.classify([2;16],130)?;Ok("unexpected")},
        "critical"=>{l.propose(Request{critical:true,..r},e,100)?;Ok("unexpected")},
        "essential"=>{l.propose(Request{target:Target::Essential,..r},e,100)?;Ok("unexpected")},
        "resource"=>{e.resource=[9;16];l.propose(r,e,100)?;Ok("unexpected")},
        "tamper"=>{let mut d=l.propose(r,e,100)?;d.policy=[9;32];l.approve(d,true,r,101)?;Ok("unexpected")},
        "unconfirmed"=>{let d=l.propose(r,e,100)?;l.approve(d,false,r,101)?;Ok("unexpected")},
        "approval_expired"=>{let d=l.propose(r,e,100)?;l.approve(d,true,r,110)?;Ok("unexpected")},
        "replay"=>{let d=activate(&mut l,e)?;l.approve(d,true,r,102)?;Ok("unexpected")},
        "coverage_lost"=>{let d=l.propose(r,e,100)?;l.approve(d,true,Request{coverage:false,..r},101)?;Ok("unexpected")},
        "preserve"=>{activate(&mut l,e)?;Ok(if l.restricted(Target::LabWorkload,102)&&!l.restricted(Target::Essential,102){"preserved"}else{"unexpected"})},
        "expiry"=>{let d=activate(&mut l,e)?;Ok(if !l.restricted(Target::LabWorkload,106)&&l.receipt(d,true,Probe::Restored)?.reason==Reason::Expired{"released"}else{"unexpected"})},
        "clock"=>{activate(&mut l,e)?;Ok(if !l.restricted(Target::LabWorkload,99)&&l.tick(200)==Err(Error::Clock){"released"}else{"unexpected"})},
        "manual"=>{let d=activate(&mut l,e)?;l.rollback(102);Ok(l.receipt(d,true,Probe::Restored)?.result.label())},
        "unknown"=>{let d=activate(&mut l,e)?;l.rollback(102);Ok(l.receipt(d,true,Probe::Unknown)?.result.label())},
        "failed"=>{let d=activate(&mut l,e)?;l.revoke(102);Ok(l.receipt(d,true,Probe::NotRestored)?.result.label())},
        "premature"=>{let d=activate(&mut l,e)?;l.receipt(d,true,Probe::Restored)?;Ok("unexpected")},
        "wrong_receipt"=>{let mut d=activate(&mut l,e)?;l.rollback(102);d.sequence+=1;l.receipt(d,true,Probe::Restored)?;Ok("unexpected")},
        "unknown_blocks"=>{let d=activate(&mut l,e)?;l.rollback(102);l.receipt(d,true,Probe::Unknown)?;l.propose(r,e,103)?;Ok("unexpected")},
        "budget"=>{let d=activate(&mut l,e)?;l.rollback(102);l.receipt(d,true,Probe::Restored)?;
            let d=l.propose(r,e,103)?;l.approve(d,true,r,104)?;l.rollback(105);l.receipt(d,true,Probe::Restored)?;
            l.propose(r,e,106)?;Ok("unexpected")},
        _=>Err(Error::Invalid)
    }
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn zero_digest(){let(_,mut e)=fixture();e.digest=[0;32];assert_eq!(e.classify([2;16],100),Err(Error::Invalid));}
    #[test]fn lifetime_bound(){let(_,mut e)=fixture();e.expires=701;assert_eq!(e.classify([2;16],100),Err(Error::Invalid));}
    #[test]fn future(){let(_,e)=fixture();assert_eq!(e.classify([2;16],99),Err(Error::Stale));}
    #[test]fn outlive(){let(mut l,mut e)=fixture();e.expires=104;let d=l.propose(SAMPLE,e,100).unwrap();assert_eq!(l.approve(d,true,SAMPLE,101),Err(Error::Stale));}
    #[test]fn parallel(){let(mut l,e)=fixture();activate(&mut l,e).unwrap();assert_eq!(l.propose(SAMPLE,e,102),Err(Error::Busy));}
    #[test]fn tamper(){assert_eq!(scenario("tamper"),Err(Error::Mismatch));}
    #[test]fn essential(){assert_eq!(scenario("preserve"),Ok("preserved"));}
    #[test]fn clock(){assert_eq!(scenario("clock"),Ok("released"));}
    #[test]fn expiry(){assert_eq!(scenario("expiry"),Ok("released"));}
    #[test]fn command_not_recovery(){assert_eq!(scenario("unknown"),Ok("unknown"));}
    #[test]fn no_rollback(){let(mut l,e)=fixture();let d=activate(&mut l,e).unwrap();l.rollback(102);assert_eq!(l.receipt(d,false,Probe::Restored).unwrap().result,Recovery::Unknown);}
    #[test]fn receipt_single_use(){let(mut l,e)=fixture();let d=activate(&mut l,e).unwrap();l.rollback(102);l.receipt(d,true,Probe::Restored).unwrap();assert_eq!(l.receipt(d,true,Probe::Restored),Err(Error::State));}
    #[test]fn new_sequence(){let(mut l,e)=fixture();let d=activate(&mut l,e).unwrap();l.rollback(102);l.receipt(d,true,Probe::Restored).unwrap();let n=l.propose(SAMPLE,e,103).unwrap();assert_ne!(d.sequence,n.sequence);assert_eq!(l.approve(d,true,SAMPLE,104),Err(Error::Mismatch));}
    #[test]fn budget(){assert_eq!(scenario("budget"),Err(Error::Budget));}
}

// Canonical unsigned laboratory encodings, not authenticated network credentials.
// Explicit tags and big-endian integer fields; no implicit struct layout.
pub const DEE_WIRE_LEN:usize=118;
pub const DAL_WIRE_LEN:usize=191;
pub const DRR_WIRE_LEN:usize=81;
fn append(out:&mut [u8],pos:&mut usize,bytes:&[u8]){
    out[*pos..*pos+bytes.len()].copy_from_slice(bytes);
    *pos+=bytes.len();
}
impl Dee{
    pub fn canonical_bytes(self)->[u8;DEE_WIRE_LEN]{
        let mut out=[0;DEE_WIRE_LEN];let mut pos=0;
        for field in [&b"UIMD\x01"[..],&self.id[..],&self.issuer[..],&self.recipient[..],&self.resource[..],&self.digest[..]]{append(&mut out,&mut pos,field);}
        append(&mut out,&mut pos,&[match self.source{Source::LocalLab=>1,Source::LegacyPeer=>2}]);
        append(&mut out,&mut pos,&self.issued.to_be_bytes());append(&mut out,&mut pos,&self.expires.to_be_bytes());out
    }
}
impl Dal{
    pub fn canonical_bytes(self)->[u8;DAL_WIRE_LEN]{
        let mut out=[0;DAL_WIRE_LEN];let mut pos=0;
        append(&mut out,&mut pos,b"UIML\x01");append(&mut out,&mut pos,&self.session);
        append(&mut out,&mut pos,&self.sequence.to_be_bytes());
        for field in [&self.authority[..],&self.resource[..],&self.evidence_id[..],&self.evidence_digest[..],&self.policy[..],&self.plan[..]]{append(&mut out,&mut pos,field);}
        append(&mut out,&mut pos,&self.duration.to_be_bytes());append(&mut out,&mut pos,&self.proposed_at.to_be_bytes());append(&mut out,&mut pos,&self.approval_expires.to_be_bytes());out
    }
}
impl Drr{
    pub fn canonical_bytes(self)->[u8;DRR_WIRE_LEN]{
        let mut out=[0;DRR_WIRE_LEN];let mut pos=0;
        append(&mut out,&mut pos,b"UIMR\x01");append(&mut out,&mut pos,&self.session);
        append(&mut out,&mut pos,&self.sequence.to_be_bytes());append(&mut out,&mut pos,&self.resource);append(&mut out,&mut pos,&self.plan);
        append(&mut out,&mut pos,&[
            match self.reason{Reason::Manual=>1,Reason::Expired=>2,Reason::Revoked=>3,Reason::ClockFault=>4},
            u8::from(self.rollback_reported),
            match self.probe{Probe::Restored=>1,Probe::NotRestored=>2,Probe::Unknown=>3},
            match self.result{Recovery::Restored=>1,Recovery::Failed=>2,Recovery::Unknown=>3}
        ]);out
    }
}
#[cfg(test)]
mod wire_tests{
    use super::*;
    #[test]fn dee_layout(){
        let d=Dee{id:[1;16],issuer:[2;16],recipient:[3;16],resource:[4;16],digest:[5;32],source:Source::LegacyPeer,issued:1,expires:257};
        let b=d.canonical_bytes();assert_eq!(&b[..5],b"UIMD\x01");assert_eq!(&b[5..21],&[1;16]);assert_eq!(b[101],2);assert_eq!(&b[110..],&257u64.to_be_bytes());
        assert_ne!(b,Dee{source:Source::LocalLab,..d}.canonical_bytes());
    }
    #[test]fn dal_layout(){
        let d=Dal{session:[1;16],sequence:7,authority:[2;16],resource:[3;16],evidence_id:[4;16],evidence_digest:[5;32],policy:[6;32],plan:[7;32],duration:30,proposed_at:1,approval_expires:10};
        let b=d.canonical_bytes();assert_eq!(&b[..5],b"UIML\x01");assert_eq!(&b[21..29],&7u64.to_be_bytes());assert_eq!(&b[173..175],&30u16.to_be_bytes());assert_eq!(&b[183..],&10u64.to_be_bytes());
        assert_ne!(b,Dal{duration:29,..d}.canonical_bytes());
    }
    #[test]fn drr_layout(){
        let d=Drr{session:[1;16],sequence:7,resource:[2;16],plan:[3;32],reason:Reason::Expired,rollback_reported:true,probe:Probe::Unknown,result:Recovery::Unknown};
        let b=d.canonical_bytes();assert_eq!(&b[..5],b"UIMR\x01");assert_eq!(&b[77..],&[2,1,3,3]);assert_ne!(b,Drr{rollback_reported:false,..d}.canonical_bytes());
    }
}
