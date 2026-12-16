"""Single command self-test / Autoteste em um comando."""
import argparse
import os
import sys
import unittest
import observer as o
import windows_native as n
import session_pair as p
import emergency
import cooperative
import correlation
import shield_lab

def main():
    cli=argparse.ArgumentParser(description="UIM doctor / Diagnostico UIM")
    cli.add_argument("--self-test",action="store_true")
    cli.add_argument("--require-trust",action="store_true",help="Require optional crypto / Exigir criptografia opcional")
    a=cli.parse_args()
    def report(code,en,pt,**fields):
        o.emit(o.output(code,en,pt,**fields),True)
    if os.name!="nt":
        cli.error("Windows only / Somente Windows")
    if n.elevated():
        cli.error("Use ordinary PowerShell / Use PowerShell comum")
    check=o.integrity()
    report("integrity","Local comparison only.","Somente comparacao local.",integrity=check)
    if check["status"]!="match":
        return 2
    try:
        ready=n.Sensor(n.EventLog()).poll()
        report("channels","Read-only preflight.","Preflight somente leitura.",channels=ready)
        key=b"\x01"*32
        pair_ok=p.dpapi(p.dpapi(key,True),False)==key
        report("pair_preflight","DPAPI round trip; no session created.","Teste DPAPI; nenhuma sessao criada.",passed=pair_ok,existing_offer=p.path().exists())
        if not pair_ok:
            return 2
        report("tcp","Native TCP sample.","Amostra TCP nativa.",count=n.tcp_count(),working_set_bytes=n.working_set())
    except (OSError,ValueError):
        report("doctor_failed","Native preflight failed.","Preflight nativo falhou.")
        return 2
    lab=shield_lab.Lab()
    lab.approve("192.0.2.10",10,"alert",True)
    report("shield_lab","Synthetic rollback.","Reversao sintetica.",result=lab.rollback("192.0.2.10"))
    import governance
    report("governance_lab","Python reference policy; Rust qualification separate.","Politica de referencia Python; homologacao Rust separada.",result=governance.demo())
    import selective
    report("selective_lab","Actual application refusal on owned loopback; no OS enforcement.","Recusa real em aplicacao loopback propria; sem bloqueio do SO.",result=selective.demo())
    report("emergency_lab","Coverage gap is not proof of attack.","Lacuna nao comprova ataque.",result=emergency.evaluate([],coverage=False))
    report("cooperative_lab","Offline authenticated evidence demo; no enforcement.","Demonstracao de evidencia autenticada offline; sem intervencao.",result=cooperative.demo())
    report("correlation_lab","Local and peer overlap is not independent proof.","Coincidencia local e remota nao comprova independencia.",result=correlation.demo())
    import history
    report("history_lab","Bounded history and session closure; synthetic only.","Historico limitado e encerramento; somente sintetico.",result=history.demo())
    import resilience
    report("resilience_lab","Managed stop and stale reports; synthetic only.","Parada gerenciada e relatos antigos; somente sintetico.",result=resilience.demo())
    import trust
    if trust.AVAILABLE:
        report("trust_lab","Signed evidence and explicit trust; synthetic only.","Evidencia assinada e confianca explicita; somente sintetico.",result=trust.demo())
        report("trust_resources","Diagnostic after crypto load; not continuous core.","Diagnostico apos carga criptografica; nao e nucleo continuo.",working_set_bytes=n.working_set())
        if a.require_trust:
            import provenance
            report("provenance_lab","Temporary release signature; not official provenance.","Assinatura temporaria; nao comprova procedencia oficial.",result=provenance.demo())
            import outbox
            report("outbox_lab","Persistent queue and retry reservation; synthetic only.","Fila persistente e reserva de tentativa; somente sintetico.",result=outbox.demo())
            import transport
            report("transport_lab","Real mutual TLS on loopback; synthetic report.","TLS mutuo real em loopback; relato sintetico.",result=transport.demo())
            report("transport_resources","Diagnostic after TLS lab.","Diagnostico apos laboratorio TLS.",working_set_bytes=n.working_set())
    else:
        report("trust_unavailable","Optional crypto absent; signed tests skipped.","Criptografia opcional ausente; testes assinados ignorados.")
        if a.require_trust:
            return 2
    if a.self_test:
        suite=unittest.defaultTestLoader.discover(str(o.ROOT/"core"))
        result=unittest.TextTestRunner(verbosity=1).run(suite)
        report("self_test","Synthetic test results.","Resultados de testes sinteticos.",tests=result.testsRun,skipped=len(result.skipped),passed_without_skips=result.wasSuccessful() and not result.skipped,passed=result.wasSuccessful())
        return 0 if result.wasSuccessful() and (not a.require_trust or not result.skipped) else 2
    return 0
if __name__=="__main__":
    sys.exit(main())
