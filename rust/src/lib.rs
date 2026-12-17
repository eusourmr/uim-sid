#![no_std]
#![forbid(unsafe_code)]
//! Pure defensive governance / Governanca defensiva pura.
//! Eligibility for local review is not authorization or enforcement.

pub mod protocol;
pub mod behavior;
pub mod peer_limits;
pub mod evidence;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");
pub const MAX_TTL: u16 = 30;
pub const COVERAGE: u16 = 1;
pub const EVIDENCE: u16 = 2;
pub const AUTHORIZATION: u16 = 4;
pub const RECOVERY: u16 = 8;
pub const PROPORTIONALITY: u16 = 16;
pub const SCOPE: u16 = 32;
pub const REMOTE_ORIGIN: u16 = 64;
pub const DURATION: u16 = 128;
pub const CRITICAL_ASSET: u16 = 256;
pub const BUDGET: u16 = 512;

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Target { LabWorkload, Essential, External }
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Origin { Local, Peer }
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Request {
    pub target: Target,
    pub origin: Origin,
    pub coverage: bool,
    pub evidence: bool,
    pub authorization: bool,
    pub recovery: bool,
    pub proportional: bool,
    pub critical: bool,
    pub budget_available: bool,
    pub ttl_seconds: u16,
}
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Outcome { Reject, ReviewEligible }
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Decision {
    pub outcome: Outcome,
    pub reasons: u16,
}
impl Decision {
    pub const fn label(self) -> &'static str {
        match self.outcome {
            Outcome::Reject => "reject",
            Outcome::ReviewEligible => "review_eligible",
        }
    }
    // No action can be issued by this core / Este nucleo nao emite acoes.
    pub const fn applied(self) -> bool { false }
}
pub const fn evaluate(r: Request) -> Decision {
    let mut m = 0;
    if !r.coverage { m |= COVERAGE; }
    if !r.evidence { m |= EVIDENCE; }
    if !r.authorization { m |= AUTHORIZATION; }
    if !r.recovery { m |= RECOVERY; }
    if !r.proportional { m |= PROPORTIONALITY; }
    if !matches!(r.target, Target::LabWorkload) { m |= SCOPE; }
    if !matches!(r.origin, Origin::Local) { m |= REMOTE_ORIGIN; }
    if r.ttl_seconds == 0 || r.ttl_seconds > MAX_TTL { m |= DURATION; }
    if r.critical { m |= CRITICAL_ASSET; }
    if !r.budget_available { m |= BUDGET; }
    Decision { outcome: if m == 0 { Outcome::ReviewEligible } else { Outcome::Reject }, reasons: m }
}

#[cfg(test)]
mod tests {
    use super::*;
    const OK: Request = Request { target: Target::LabWorkload, origin: Origin::Local,
        coverage: true, evidence: true, authorization: true, recovery: true,
        proportional: true, critical: false, budget_available: true, ttl_seconds: 5 };
    #[test] fn eligible_is_not_enforcement() {
        let d = evaluate(OK);
        assert_eq!(d.outcome, Outcome::ReviewEligible);
        assert_eq!(d.reasons, 0);
        assert!(!d.applied());
    }
    #[test] fn critical_is_never_eligible() {
        assert_eq!(evaluate(Request { critical: true, ..OK }).reasons, CRITICAL_ASSET);
    }
    #[test] fn essential_is_never_eligible() {
        assert_eq!(evaluate(Request { target: Target::Essential, ..OK }).reasons, SCOPE);
    }
    #[test] fn remote_is_never_eligible() {
        assert_eq!(evaluate(Request { origin: Origin::Peer, ..OK }).reasons, REMOTE_ORIGIN);
    }
    #[test] fn duration_bounds() {
        for ttl in [0,31,u16::MAX] {
            assert_eq!(evaluate(Request { ttl_seconds: ttl, ..OK }).reasons, DURATION);
        }
        for ttl in [1,30] { assert_eq!(evaluate(Request { ttl_seconds: ttl, ..OK }).reasons, 0); }
    }
    #[test] fn all_failures_are_preserved() {
        let d = evaluate(Request { target: Target::External, origin: Origin::Peer,
            coverage: false, evidence: false, authorization: false, recovery: false,
            proportional: false, critical: true, budget_available: false, ttl_seconds: 0 });
        assert_eq!(d.reasons, 1023);
        assert_eq!(d.outcome, Outcome::Reject);
    }
}
