# Espiral de temperatura de São Paulo (1961–2026)

Scripts que completam a série diária do Mirante de Santana (INMET) e geram uma espiral animada com o desvio da temperatura média em relação a 1961–1990: página interativa e vídeos com fundo preto e branco.

![Espiral de temperatura de São Paulo, 1961–2026](imagens/espiral_sao_paulo_fundo_branco_4k.png)

## Como rodar

Requer Python 3 e Google Chrome. Fora do macOS, informe o caminho do Chrome na variável `CHROME`.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python 1_baixar_a701.py
.venv/bin/python 2_preparar_dados.py
.venv/bin/python 3_renderizar.py
```

Os resultados ficam em `saida/`: tabela completada (CSV), página HTML e dois MP4 (1080×1350, 30 s).

Para gerar a imagem em 4K do quadro final (3072×3840):

```bash
.venv/bin/python 3_renderizar.py 899 3840
```

## Arquivos

| Arquivo | Função |
|---|---|
| `1_baixar_a701.py` | Baixa a estação automática A701 dos ZIPs anuais do INMET |
| `2_preparar_dados.py` | Agrega por dia, completa as lacunas e calcula os desvios |
| `3_renderizar.py` | Gera a página e os vídeos |
| `modelo.html`, `exportar.js` | Desenho da espiral e exportação dos quadros |
| `extrair_tabela_inmet.js` | Extrai do site do INMET os dias ainda fora do ZIP anual |
| `imagens/` | Quadro final em 4K, fundo branco |
| `dados/` | Série convencional 83781 (BDMEP) e dias recentes da A701 |

## Método

- **Base:** temperatura média compensada diária da estação convencional 83781.
- **Lacunas desde 2006:** completadas com a A701, no mesmo local. O dia vai de 01 a 00 UTC, a janela que melhor reproduziu a convencional entre as testadas.
- **Ajuste:** a A701 mede em média 0,20 °C (até 2019) e 0,29 °C (desde 2020) a menos na média diária. A correção entra só na coluna usada no gráfico.
- **Média ausente com máxima e mínima presentes:** estimada por regressão mensal (32 dias).
- **Desvio:** média do mês menos a média do mesmo mês em 1961–1990, em médias móveis de 12 meses (mínimo de 9 meses válidos). Um mês precisa de ao menos 20 dias.

## Limitações

- Sem dados para dez/1980, jan/1981, abr/1981, fev/1982 e mar/1982.
- A série não foi homogeneizada: o aumento inclui o efeito da urbanização no entorno.
- Os dados da A701 são brutos e sujeitos a revisão. A série vai até 30/12/2026.

Fonte dos dados: [INMET](https://portal.inmet.gov.br/dadoshistoricos).
