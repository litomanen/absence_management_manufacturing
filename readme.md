# Dashboard de Absentismo Industrial | Mão de Obra Direta (Streamlit)

[English](README.md) | [Português](README.pt.md)

![Python](https://img.shields.io/badge/Python-3.10+-blue) ![Streamlit](https://img.shields.io/badge/App-Streamlit-red) ![Plotly](https://img.shields.io/badge/Gr%C3%A1ficos-Plotly-purple)

Dashboard interativo em Streamlit que transforma três anos de registos de assiduidade de uma unidade de produção alimentar numa imagem clara do absentismo da mão de obra direta: quanto se perde, porquê, quando e quão concentrado está.

**[Abrir o dashboard online](https://absencemanagementmanufacturing-kyxhy7nqphmag9v6gon2n6.streamlit.app/)**

> **Nota sobre os dados:** registos reais de assiduidade (jan/2024 a set/2026, 51 colaboradores de mão de obra direta), tratados e anonimizados. Os nomes de colaboradores que aparecem na aplicação são fictícios. Os colaboradores que saíram da empresa não constam dos registos de origem, por isso os anos anteriores estão incompletos.

![Visão geral do dashboard](images/dashboard_overview.png)

## Principais resultados

| Métrica | Valor |
|---|---|
| Horas planeadas | 197.992 h |
| Horas de ausência | 16.739 h |
| **Taxa de absentismo** | **8,45%** |

- **A baixa médica domina:** 80,5% das horas de ausência. As faltas injustificadas e as outras justificadas somam apenas cerca de 0,9% das horas planeadas, por isso a alavanca principal são as baixas longas, e não as faltas discricionárias.
- **Efeito de sexta-feira:** o absentismo é de 10,4% às sextas, contra 8,0% de segunda a quinta.
- **Concentração:** 16 dos 51 colaboradores (31%) somam 80% das horas de ausência e os 10 maiores somam 67%. É menos concentrado do que a regra 80/20. Três baixas longas valem 44,5% das horas de baixa médica.
- **Diferença entre departamentos:** Produção 9,2% contra Higienização 1,2%.
- **Tendência nos registos disponíveis:** 7,43% (2024), 8,39% (2025) e 9,35% (2026, jan–set). Como faltam os colaboradores que saíram, esta subida pode estar exagerada.

![Tendência](images/absenteeism_trend.png)

| Por causa | Por dia da semana |
|---|---|
| ![Ausências por causa](images/absenteeism_by_category.png) | ![Ausências por dia da semana](images/absenteeism_weekday.png) |

![Pareto](images/absenteeism_pareto.png)

## O que a aplicação faz

- **Filtros em cascata** por ano e mês.
- **KPIs executivos:** horas planeadas, horas de ausência e taxa de absentismo, com a variação em pontos percentuais face ao ano anterior.
- **Ausências por tipo** (baixa médica, justificadas, licença de amamentação, família, injustificadas).
- **Ranking de colaboradores e curva de Pareto** para ver o grau de concentração (os nomes são fictícios).

## Preparação dos dados

- Conversão de valores de hora mal formatados (por exemplo `1900-01-01 08:00`) em horas decimais (`float64`).
- Normalização de texto e remoção de acentos; agrupamento dos motivos de ausência num conjunto consistente de categorias.
- Tratamento de registos em falta para manter as taxas consistentes.
- Exclusão dos registos de Back Office da Produção, para focar apenas na mão de obra direta.

## Tecnologias

Python, Pandas, Streamlit e Plotly.

## Limitações

- Uma só unidade e um grupo pequeno (51 colaboradores), por isso as taxas por departamento ou mês podem ser instáveis.
- Os colaboradores que saíram não estão nos registos de origem, o que subestima os anos anteriores e torna a tendência incerta.
- A análise é descritiva: mostra onde estão as horas de ausência, e não porque acontecem.

## Estrutura do repositório

```
absence_management_manufacturing
├── base_dados/                     Dados de assiduidade anonimizados (Excel)
├── absentismo_app.py               Script principal do Streamlit
├── fabrica_logo.png                Logótipo usado na aplicação
├── images/                         Figuras usadas neste README
├── requirements.txt                Dependências
├── README.md                       Documentação em inglês
└── README.pt.md                    Documentação em português
```

## Como executar

```bash
git clone https://github.com/litomanen/absence_management_manufacturing.git
cd absence_management_manufacturing
pip install -r requirements.txt
streamlit run absentismo_app.py
```

---

Parte do meu [portefólio de análise de dados](https://github.com/litomanen).
