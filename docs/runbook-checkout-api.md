# Runbook - checkout-api high error rate

## Sintoma

Aumento de erro HTTP 500 no serviço `checkout-api`.

## Impacto

Pode afetar disponibilidade da API demo e consumir o error budget do SLO.

## Validação rápida

Executar dentro da EC2:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/orders
curl -X POST http://localhost:8000/payment
curl http://localhost:8000/error
```

## Verificar container

Executar dentro da EC2:

```bash
cd /opt/sre-lab
docker compose ps
docker compose logs --tail=100 app
```

## Verificar Datadog Agent

Executar dentro da EC2:

```bash
sudo systemctl status datadog-agent
sudo datadog-agent status
```

Validar:

- API key valida
- OTLP enabled
- Trace Agent ativo
- Logs Agent ativo
- Endpoint correto: us5.datadoghq.com

## Verificar no Datadog

APM:

```text
APM -> Services -> checkout-api
```

Traces:

```text
APM -> Traces
service:checkout-api env:lab
```

Monitor:

```text
Monitoring -> Monitors
[LAB][P1] checkout-api high error rate
```

SLO:

```text
Service Management -> SLOs
checkout-api availability 99%
```

## Mitigacao

1. Confirmar endpoint afetado no Datadog APM.
2. Verificar traces recentes.
3. Conferir logs da aplicacao.
4. Validar estado do container.
5. Reiniciar app se necessario.
6. Validar se houve deploy recente.

## Automacao Ansible

Redeploy completo:

```bash
cd /root/sre-lab/ansible
ansible-playbook -i inventory/lab.yml playbooks/site.yml
```

## Reiniciar app manualmente

Executar dentro da EC2:

```bash
cd /opt/sre-lab
docker compose restart app
curl http://localhost:8000/health
```
