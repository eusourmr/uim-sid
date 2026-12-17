# 0.7.5 — Edge Immunity
[English](EDGE.en.md)

Perfil experimental de borda somente leitura, sem instalação de serviço, alteração de firewall, descoberta ativa, elevação automática ou tráfego de rede gerado pelo UIM. O núcleo Rust continua no_std, sem dependências Cargo externas. Não é um firmware OpenWrt ou um pacote instalável; nenhum roteador físico homologado.

## Entregas e limites
- Linux: --edge lê /proc/self/net/dev (até 32 KiB, até 64 interfaces incluindo loopback) e /etc/os-release (até 4 KiB). Somar RX/TX bytes, erros e descartes, excluir lo, não emitir nomes de interfaces. Contadores cumulativos do namespace; pontes e interfaces virtuais podem contabilizar o mesmo tráfego mais de uma vez. Não equivalem a tráfego WAN, encaminhamento de pacotes ou identificação de ataque. Erro, duplicidade de nome, overflow ou formato inválido retorna null. ID=openwrt é indício, não atestação, e o arquivo nunca é executado.
- Windows: GetExtendedTcpTable, OWNER_PID_ALL, AF_INET e AF_INET6. Buffer alinhado e limitado a 256 KiB por família; até duas tentativas de preenchimento após consulta de tamanho. Contar exclusivamente estado ESTABLISHED (5); não emitir IP, porta ou PID. Erro ou tamanho excedido retorna null. As duas famílias não são instantâneo atômico; total exige ambas. Linha de base existente pode agora usar TCP Windows. FFI limitada ao adaptador; biblioteca continua forbid(unsafe_code).
- --edge informa tamanho em bytes das estruturas Behavior e PeerLimits via size_of, não flash/RAM total, stack máxima, memória do processo ou tamanho do firmware.
- --edge-benchmark executa 10.000 admissões e resumos de comportamento e 10.000 tentativas de relatos sintéticos, registra aceitos/descartados/limitados, tempo de execução e amostra de processo ao final. Não envia tráfego e não é teste de ataque real, benchmark de equivalência nem teste de várias horas.
- Corrigida compilação condicional das funções de leitura procfs nos testes não Linux; parsers continuam testados nas demais plataformas.

## Limites cooperativos
Mantidos 8 pares, 16 relatos ativos e 4 por par. Acrescentada janela fixa de 60 s a partir do início/reset da instância, 8 tentativas por par e 32 globais. Tentativas de aliases provisionados não revogados são debitadas antes de validar conteúdo, inclusive inválidas e duplicadas, até atingir quota. Par já limitado não consome quota global adicional; desconhecidos e revogados não consomem quota. Na fronteira de janela pode ocorrer rajada; não é limitador de pacotes ou autenticação, não controla custo anterior à admissão. Quatro pares podem esgotar quota global. Nenhum relato concede autoridade; limites e revogação ainda em memória. Não usar alias como identidade autenticada. Autenticação Ed25519, integração no broker, proteção Sybil, persistência, justiça entre pares e avaliação adversarial permanecem gates.

## Qualificação
0.7.4: 65/65 testes em Windows e Ubuntu WSL 2; 57 vetores em cada ambiente. Picos observados: 3932160 bytes Windows (10 amostras), 2527232 bytes WSL (30 amostras). Não são cargas idênticas. 0.7.5: 78 testes Rust previstos Linux/macOS; 82 Windows (4 específicos FFI/parser), 60 vetores totais (18 governança +22 ODP +20 comportamento/confiança), 205 Python preservados. Build e testes atuais pendentes; nenhuma auditoria externa.

## Portabilidade OpenWrt
CI inclui cargo check aarch64-unknown-linux-musl, aarch64-unknown-linux-gnu e lib thumbv7em-none-eabi. Check não produz executável implantável. A escolha do SDK oficial depende de release, target/subtarget, arquitetura e ABI do roteador; não presumir compatibilidade de binário Linux glibc com OpenWrt musl. Antes de instalar qualquer coisa, confirmar em dispositivo próprio autorizado: uname -m, cat /etc/os-release, cat /proc/meminfo. Não publicar logs com segredos. Usar SDK/toolchain correspondente e verificar assinatura/procedência dos downloads oficiais. Primeiro executar em laboratório isolado sem alterar firewall ou serviço; medir tamanho, RSS, CPU e disponibilidade. Não há script de flash ou instalação automática. MIPS/RISC-V em avaliação. WSL não comprova funcionamento em roteador.

Referências: https://openwrt.org/docs/guide-developer/toolchain/using_the_sdk ; https://learn.microsoft.com/en-us/windows/win32/api/iphlpapi/nf-iphlpapi-getextendedtcptable

## Execução
```bash
cd ~/UIM-SID
git pull --ff-only origin main
cargo test --locked --offline --manifest-path rust/Cargo.toml
cargo build --release --locked --offline --manifest-path rust/Cargo.toml
./rust/target/release/uim-native --doctor
./rust/target/release/uim-native --edge
./rust/target/release/uim-native --edge-benchmark
```
No Windows, usar PowerShell no clone existente e .\rust\target\release\uim-native.exe com os mesmos argumentos. Menu 8 perfil, 9 carga sintética. Próximos gates: eventos reais de segurança, recuperação independente, integração autenticada, interoperabilidade e teste físico. [Roadmap](ROADMAP.md).
