# Relatório de evolução — Quanto custa contratar?

Site estático independente para avaliação das melhorias propostas ao guia. Não é uma publicação oficial.

- Original fixado em `784463932d29e6be5b2a99865e975cac3dd2457f`.
- Proposta fixada em `d64f9bdd3a99b5e6e24c0c426583459478184124`.
- Dez intervenções em código, com explicações editoriais e referências aos commits.
- O relatório não altera os repositórios comparados.

## Publicação
Habilite Settings → Pages → Source: GitHub Actions e execute o workflow Publish evolution report. A ação gera capturas de Chromium a partir das revisões reais do guia, sem depender de capturas manuais. As capturas são evidências do build local, não do endereço público atual. Se uma captura falhar, o relatório mostra a indisponibilidade. 

## Estrutura
- `site/`: HTML, CSS e JS do relatório
- `scripts/capture.py` e `scripts/captures.json`: geração das comparações visuais
- `revisions.json`: revisões fixadas

Os links externos conduzem às versões públicas atuais e podem mudar. Para reproduzir localmente, instale MkDocs, pymdown-extensions e Playwright em Python 3.12; execute `python -m playwright install chromium`, depois `python scripts/capture.py` e sirva `site/` com um servidor HTTP.
