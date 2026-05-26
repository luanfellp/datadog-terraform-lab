# Postmortem 001 - checkout-api high error rate

## Resumo

No ambiente lab, o servico `checkout-api` apresentou aumento de HTTP 500 durante simulacao controlada no endpoint `/error`.

## Impacto

- Servico afetado: checkout-api
- Ambiente: lab
- Sintoma: aumento de HTTP 500
- SLO afetado: checkout-api availability 99%
- Usuario impactado: simulado

## Timeline

| Horario | Evento |
|---|---|
| 09:00 | Inicio da geracao de trafego |
| 09:05 | Simulacao de erro no endpoint `/error` |
| 09:10 | Datadog APM registra aumento de erro |
| 09:12 | Monitor high error rate entra em alerta |
| 09:15 | SLO passa a consumir error budget |
| 09:20 | Simulacao encerrada |
| 09:25 | Servico retorna ao estado normal |

## Deteccao

O incidente foi detectado por:

- Datadog APM
- Datadog Monitor
- Datadog SLO
- Traces do servico checkout-api

## Causa raiz

Erro simulado no endpoint `/error`.

## O que funcionou

- Datadog Agent instalado via Ansible.
- API key valida no site us5.datadoghq.com.
- OTLP ativo no Agent.
- Traces recebidos no Datadog APM.
- Servico `checkout-api` detectado automaticamente.
- Monitor de taxa de erro criado.
- SLO de disponibilidade criado.

## O que melhorar

- Automatizar criacao de monitors com provider Datadog.
- Automatizar criacao de SLOs com provider Datadog.
- Melhorar coleta de logs Docker.
- Criar pipeline CI/CD.
- Criar rollback automatizado.

## Acoes

| Acao | Dono | Prazo | Status |
|---|---|---|---|
| Criar monitor de taxa de erro | Luan | 2026-05-26 | Concluido |
| Criar SLO de disponibilidade | Luan | 2026-05-26 | Concluido |
| Criar runbook | Luan | 2026-05-26 | Concluido |
| Automatizar monitors via IaC | Luan | Futuro | Aberto |
| Automatizar SLOs via IaC | Luan | Futuro | Aberto |
