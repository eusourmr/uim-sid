//! Bounded review signals; input aliases are not verified identities.
pub const WINDOW:u64=60;
pub const CAPACITY:usize=64;
pub const PERSISTENCE:u8=1;
pub const DISTRIBUTED:u8=2;
pub const BURST:u8=4;
pub const CORRELATED:u8=8;
pub const SATURATED:u8=16;
pub const GAP:u8=32;
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub enum Kind{Failure,Success,Change}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Event{pub sequence:u64,pub at:u64,pub alias:u32,pub kind:Kind}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub enum Admit{Accepted,DuplicateOrOld,Invalid,Full,ClockFault}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Summary{pub failures:u8,pub aliases:u8,pub changes:u8,pub signals:u8}
pub struct Behavior{
    events:[Option<Event>;CAPACITY],last:u64,seq:u64,fault:bool,dropped_at:Option<u64>,gap:bool,
}
impl Behavior{
    pub const fn new(now:u64)->Self{Self{events:[None;CAPACITY],last:now,seq:0,fault:false,dropped_at:None,gap:false}}
    fn tick(&mut self,now:u64)->bool{
        if self.fault||now<self.last{self.fault=true;self.events=[None;CAPACITY];return false;}
        self.last=now;
        for e in &mut self.events{if let Some(v)=e{if now-v.at>=WINDOW{*e=None;}}}
        if self.dropped_at.is_some_and(|t|now-t>=WINDOW){self.dropped_at=None;}
        true
    }
    // Explicit sensor coverage gap. New instance needed to resume clean coverage.
    pub fn coverage_gap(&mut self){self.gap=true;}
    pub fn admit(&mut self,e:Event)->Admit{
        if !self.tick(e.at){return Admit::ClockFault;}
        if e.alias==0||e.sequence==0{return Admit::Invalid;}
        if e.sequence<=self.seq{return Admit::DuplicateOrOld;}
        self.seq=e.sequence;
        if let Some(slot)=self.events.iter_mut().find(|s|s.is_none()){
            *slot=Some(e);Admit::Accepted
        }else{self.dropped_at=Some(e.at);Admit::Full}
    }
    pub fn summary(&mut self,now:u64)->Summary{
        if !self.tick(now){return Summary{failures:0,aliases:0,changes:0,signals:GAP};}
        let mut aliases=[0u32;CAPACITY];let mut counts=[0u8;CAPACITY];
        let(mut used,mut failures,mut changes,mut burst)=(0usize,0u8,0u8,0u8);
        for e in self.events.iter().flatten(){
            match e.kind{
                Kind::Failure=>{
                    failures+=1;if now-e.at<5{burst+=1;}
                    if let Some(i)=aliases[..used].iter().position(|a|*a==e.alias){counts[i]+=1;}
                    else{aliases[used]=e.alias;counts[used]=1;used+=1;}
                }
                Kind::Change=>changes+=1,Kind::Success=>{}
            }
        }
        let mut signals=0;
        if counts[..used].iter().any(|n|*n>=5){signals|=PERSISTENCE;}
        if failures>=12&&used>=6{signals|=DISTRIBUTED;}
        if burst>=8{signals|=BURST;}
        if failures>=5&&changes>0{signals|=CORRELATED;}
        if self.dropped_at.is_some(){signals|=SATURATED;}
        if self.gap{signals|=GAP;}
        Summary{failures,aliases:used as u8,changes,signals}
    }
}
// Fixed eight-sample moving baseline; large deviations do not train the baseline.
#[derive(Clone,Copy,Debug,Eq,PartialEq)]
pub enum Deviation{Missing,Warming,Normal,Review}
impl Deviation{pub const fn label(self)->&'static str{match self{Self::Missing=>"missing",Self::Warming=>"warming",Self::Normal=>"normal",Self::Review=>"review"}}}
pub struct Baseline{values:[u64;8],used:usize,next:usize}
impl Baseline{
    pub const fn new()->Self{Self{values:[0;8],used:0,next:0}}
    pub fn update(&mut self,value:Option<u64>)->Deviation{
        let Some(v)=value else{*self=Self::new();return Deviation::Missing;};
        if self.used==8{
            let mean=self.values.iter().map(|v|u128::from(*v)).sum::<u128>()/8;
            // At least 8 additional connections and >= 2x baseline (strictly above mean).
            if u128::from(v)>=mean+8 && u128::from(v)>=mean*2{return Deviation::Review;}
        }
        self.values[self.next]=v;self.next=(self.next+1)%8;
        if self.used<8{self.used+=1;return Deviation::Warming;}
        Deviation::Normal
    }
}
pub fn scenario(name:&str)->Option<u8>{
    let mut b=Behavior::new(0);
    match name{
        "quiet"=>{},
        "persistent"=>for i in 1..=5{b.admit(Event{sequence:i,at:i,alias:1,kind:Kind::Failure});},
        "distributed"=>for i in 1..=12{b.admit(Event{sequence:i,at:i,alias:i as u32,kind:Kind::Failure});},
        "burst"=>for i in 1..=8{b.admit(Event{sequence:i,at:1,alias:i as u32,kind:Kind::Failure});},
        "correlated"=>{for i in 1..=5{b.admit(Event{sequence:i,at:i,alias:1,kind:Kind::Failure});}b.admit(Event{sequence:6,at:6,alias:1,kind:Kind::Change});},
        "saturated"=>for i in 1..=65{b.admit(Event{sequence:i,at:1,alias:1,kind:Kind::Success});},
        "gap"=>b.coverage_gap(),
        "clock"=>{b.admit(Event{sequence:1,at:1,alias:1,kind:Kind::Failure});b.summary(0);},
        "expired"=>{b.admit(Event{sequence:1,at:1,alias:1,kind:Kind::Failure});return Some(b.summary(61).signals);},
        _=>return None
    }
    Some(b.summary(b.last).signals)
}
#[cfg(test)]
mod tests{
    use super::*;
    fn e(seq:u64,at:u64,alias:u32)->Event{Event{sequence:seq,at,alias,kind:Kind::Failure}}
    #[test]fn bounded(){let mut b=Behavior::new(0);for i in 1..=64{assert_eq!(b.admit(e(i,1,1)),Admit::Accepted);}assert_eq!(b.admit(e(65,1,2)),Admit::Full);assert_ne!(b.summary(1).signals&SATURATED,0);}
    #[test]fn replay(){let mut b=Behavior::new(0);b.admit(e(1,1,1));assert_eq!(b.admit(e(1,2,2)),Admit::DuplicateOrOld);assert_eq!(b.summary(2).failures,1);}
    #[test]fn invalid_alias(){let mut b=Behavior::new(0);assert_eq!(b.admit(e(1,1,0)),Admit::Invalid);}
    #[test]fn exact_expiry(){let mut b=Behavior::new(0);b.admit(e(1,1,1));assert_eq!(b.summary(60).failures,1);assert_eq!(b.summary(61).failures,0);}
    #[test]fn clock_latched(){let mut b=Behavior::new(5);assert_eq!(b.admit(e(1,4,1)),Admit::ClockFault);assert_eq!(b.admit(e(2,6,1)),Admit::ClockFault);}
    #[test]fn distribution(){assert_eq!(scenario("distributed"),Some(DISTRIBUTED));}
    #[test]fn persistence(){assert_eq!(scenario("persistent"),Some(PERSISTENCE));}
    #[test]fn gap_latched(){let mut b=Behavior::new(0);b.coverage_gap();assert_eq!(b.summary(100).signals,GAP);}
    #[test]fn saturation_expires(){let mut b=Behavior::new(0);for i in 1..=65{b.admit(e(i,1,1));}assert_eq!(b.summary(61).signals,0);}
    #[test]fn baseline_warmup(){let mut b=Baseline::new();for _ in 0..8{assert_eq!(b.update(Some(2)),Deviation::Warming);}assert_eq!(b.update(Some(2)),Deviation::Normal);}
    #[test]fn baseline_freeze(){let mut b=Baseline::new();for _ in 0..8{b.update(Some(2));}for _ in 0..20{assert_eq!(b.update(Some(10)),Deviation::Review);}}
    #[test]fn baseline_missing(){let mut b=Baseline::new();for _ in 0..8{b.update(Some(2));}assert_eq!(b.update(None),Deviation::Missing);assert_eq!(b.update(Some(100)),Deviation::Warming);}
    #[test]fn baseline_overflow(){let mut b=Baseline::new();for _ in 0..8{b.update(Some(u64::MAX));}assert_eq!(b.update(Some(u64::MAX)),Deviation::Normal);}
}
