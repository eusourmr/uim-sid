# UIM/SID 0.6.7 — Trusted Distribution
[English](PROVENANCE.en.md)

Manifesto de publicação assinado com Ed25519, domínio separado do protocolo de evidências, SHA-256 por arquivo, inventário fixo de 75 arquivos, incluindo código, testes, documentação e identidade visual. CRLF é normalizado para LF apenas em arquivos de texto conhecidos; binários são comparados byte a byte. Verificação exige impressão digital pública confirmada por canal independente e versão mínima indicada pelo operador. Arquivos ausentes, alterados ou vinculados são recusados. Não verifica arquivos adicionais, ambiente Python, dependências, diretórios ancestrais, alterações concorrentes ou permissões de instalação; não é uma atestação do sistema.

## Homologação
```powershell
cd "$HOME\Desktop\UIM-SID"
py -3 -B core/doctor.py --self-test --require-trust
```
177 testes previstos. O laboratório usa chave temporária e arquivos sintéticos, sem assinatura oficial.

## Publicação pelo mantenedor
Em ambiente confiável e isolado, após revisar a versão, gere uma chave exclusiva de publicação em pasta privada fora do repositório. Não reutilize chaves de equipamentos, não envie senha/chave privada por chat, não versione a chave. Use um verificador obtido independentemente e previamente autenticado; executar o verificador do próprio pacote suspeito não constitui verificação de procedência.
```powershell
py -3 -B core/provenance.py keygen --directory PASTA_PRIVADA_NOVA
py -3 -B core/provenance.py sign --root RAIZ_REVISADA --version 0.6.7 --private CHAVE_PRIVADA --out MANIFESTO_NOVO
py -3 -B core/provenance.py verify --root RAIZ_A_VERIFICAR --manifest MANIFESTO --public CHAVE_PUBLICA --expected IMPRESSAO_CONFIRMADA --minimum 0.6.7
```
Substitua marcadores. Publique apenas manifesto assinado e chave pública; divulgue impressão digital por canal independente. A versão mínima é uma escolha local, não proteção persistente contra rollback. Não há chave oficial cadastrada, release oficial assinada, instalador, atualização automática ou elevação autorizada pela assinatura. Verifique dependências e instalação protegida separadamente. CI anterior falhou no checkout do commit; não chegou a executar testes. Matriz agora não cancela os demais jobs quando um falha.
