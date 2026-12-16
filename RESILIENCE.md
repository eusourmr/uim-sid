# UIM/SID 0.6.5 — Resilient Immunity
[English](RESILIENCE.en.md)

Central redesenhada, seletor PT-BR/EN, duração de 120 a 3600 s, filtro de linha temporal, política padrão somente leitura, memória do próprio painel, estados e motivos separados. Escudo vetorial simplificado no Tk. Observador iniciado pelo painel recebe canal privado de stdin; EOF solicita encerramento cooperativo, inclusive ao fechar painel ou perder o processo pai. Não é comando de rede. Não encerra Broker nem outro observador. A janela aguarda o filho terminar; leitura nativa bloqueada pode atrasar a parada. Sem encerramento forçado automático.

Relato recente não comprova processo ativo. Relatos antigos, futuros, encerrados e sem amostra aparecem distintos. Lacuna de cobertura não equivale a ataque. O leitor rejeita campos JSON duplicados e estados contraditórios de cobertura ou normalidade. Histórico ainda não é inviolável. Política mostrada é a padrão do repositório, não necessariamente a política de sessões externas. Nenhuma edição de política, bloqueio, serviço persistente ou elevação.

Homologação: 149 testes esperados (134 + 15). Execute doctor completo e abra windows/control.cmd. Teste os dois idiomas, início e encerramento antes do prazo, histórico e memória do painel. Assinatura de releases, watchdog de serviço, recuperação real, fila persistente e qualificação prolongada permanecem pendentes.
