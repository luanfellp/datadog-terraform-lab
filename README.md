# SRE Observability Lab

Laboratório prático de observabilidade e práticas SRE usando AWS, OpenTofu, Ansible, Docker, OpenTelemetry e Datadog.

O objetivo do projeto é demonstrar um fluxo completo de provisionamento, configuração, deploy, instrumentação, monitoramento, SLO, dashboard operacional e resposta a incidente.

### Dashboard SRE

![Datadog Dashboard](images/datadog-dashboard.png)

## Stack

- AWS EC2
- OpenTofu / Terraform HCL
- Ansible
- Docker Compose
- Python FastAPI
- OpenTelemetry
- Datadog Agent
- Datadog APM
- Datadog Monitors
- Datadog SLOs
- Datadog Dashboards

## Arquitetura

O OpenTofu provisiona a infraestrutura na AWS:

- Instância EC2 Ubuntu
- Security Group
- Key Pair
- Regras de acesso restritas ao IP público do operador

O Ansible configura a instância:

- Instala pacotes base
- Instala Docker Engine e Docker Compose Plugin
- Instala e configura o Datadog Agent
- Habilita APM e OTLP
- Copia a aplicação
- Sobe a stack com Docker Compose

A aplicação FastAPI é instrumentada com OpenTelemetry e envia traces para o Datadog Agent via OTLP.

## Serviço demo

Serviço: `checkout-api`

Endpoints disponíveis:

- `GET /health`
- `GET /orders`
- `POST /payment`
- `GET /slow`
- `GET /error`
- `GET /external`

Alguns endpoints simulam erro e latência para validar APM, monitores, SLO e dashboard.

## Estrutura do projeto

```text
.
├── app/
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── ansible/
│   ├── ansible.cfg
│   ├── inventory/
│   │   └── lab.yml.example
│   ├── playbooks/
│   │   └── site.yml
│   └── roles/
├── docs/
│   └── runbook-checkout-api.md
├── incidents/
│   └── postmortem-001.md
├── terraform/
│   ├── main.tf
│   ├── outputs.tf
│   ├── terraform.tfvars.example
│   └── variables.tf
├── docker-compose.yml
└── README.md
```

## Provisionamento com OpenTofu

Criar o arquivo de variáveis:

```bash
cp terraform/terraform.tfvars.example terraform/terraform.tfvars
```

Editar `terraform/terraform.tfvars` com o IP público atual:

```bash
curl ifconfig.me
```

Executar o provisionamento:

```bash
cd terraform
tofu init
tofu validate
tofu plan
tofu apply
```

Obter o IP público da EC2:

```bash
tofu output -raw public_ip
```

## Inventário Ansible

Gerar o inventário com o IP público da instância:

```bash
EC2_IP=$(tofu -chdir=/root/sre-lab/terraform output -raw public_ip)

cat > /root/sre-lab/ansible/inventory/lab.yml <<EOF_INVENTORY
all:
  children:
    observability:
      hosts:
        datadog-lab:
          ansible_host: ${EC2_IP}
          ansible_user: ubuntu
          ansible_ssh_private_key_file: /root/sre-lab/.ssh/sre-lab
          ansible_ssh_common_args: "-o IdentitiesOnly=yes"
EOF_INVENTORY
```

## Configuração com Ansible

Exportar a API key do Datadog no terminal:

```bash
export DD_API_KEY="sua_api_key"
```

Executar o playbook:

```bash
cd ansible
ansible-playbook -i inventory/lab.yml playbooks/site.yml
```

## Validação

Testar conectividade Ansible:

```bash
ansible -i ansible/inventory/lab.yml observability -m ping
```

Validar a aplicação e o Datadog Agent remotamente:

```bash
EC2_IP=$(tofu -chdir=/root/sre-lab/terraform output -raw public_ip)

ssh -i /root/sre-lab/.ssh/sre-lab ubuntu@$EC2_IP '
cd /opt/sre-lab &&
docker compose ps &&
curl -s http://localhost:8000/health &&
echo &&
sudo datadog-agent status | grep -E "API Key valid|OTLP|Collector status|Trace Agent|Logs Agent" -A3
'
```

## Geração de tráfego

Executar dentro da EC2 ou via SSH remoto:

```bash
for i in {1..300}; do
  curl -s http://localhost:8000/health > /dev/null
  curl -s http://localhost:8000/orders > /dev/null
  curl -s -X POST http://localhost:8000/payment > /dev/null
  curl -s http://localhost:8000/slow > /dev/null
  curl -s http://localhost:8000/error > /dev/null
  sleep 0.3
done
```

Esse tráfego gera:

- requests normais
- erros HTTP 500
- latência artificial
- traces
- logs
- consumo de error budget

## Datadog

Foram configurados e validados:

- Datadog Agent
- APM
- OTLP
- logs da aplicação
- monitor de taxa de erro
- SLO de disponibilidade
- dashboard SRE

## Dashboard SRE

Foi criada uma dashboard no Datadog chamada:

`[LAB] SRE Overview - checkout-api`

A dashboard contém:

- Availability SLO
- Error Rate %
- P95 Latency
- P95 Latency by Endpoint
- Request Rate by Endpoint
- Top Erroring Endpoints
- CPU Usage
- Memory Available
- Monitor Summary
- Recent Error Logs
- Runbook operacional

A dashboard permite acompanhar disponibilidade, erro, latência, tráfego, saturação, monitores ativos e ações de resposta.

## Monitor

Monitor principal:

`[LAB][P1] checkout-api high error rate`

Condição:

```text
error rate > 10%
```

A taxa de erro é calculada com base em:

```text
errors / hits * 100
```

## SLO

SLO criado:

`checkout-api availability 99%`

O SLO foi usado para demonstrar consumo de error budget durante a simulação de falhas.

## Runbook

Arquivo:

```text
docs/runbook-checkout-api.md
```

Contém:

- sintomas
- impacto
- validação rápida
- comandos Docker
- validação do Datadog Agent
- caminhos no Datadog
- ações de mitigação

## Postmortem

Arquivo:

```text
incidents/postmortem-001.md
```

Contém:

- resumo
- impacto
- timeline
- detecção
- causa raiz
- ações corretivas
- melhorias futuras

## Troubleshooting

### Chave SSH com passphrase

Se o Ansible falhar com `Permission denied (publickey)`, carregar a chave no `ssh-agent`:

```bash
eval "$(ssh-agent -s)"
ssh-add /root/sre-lab/.ssh/sre-lab
```

### Datadog Agent falhando em instância pequena

Em instâncias `t3.micro`, a instalação do Agent pode falhar por falta de memória. Criar swap temporário:

```bash
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo "/swapfile none swap sw 0 0" | sudo tee -a /etc/fstab
```

### Aplicação não responde

```bash
cd /opt/sre-lab
docker compose ps
docker compose logs --tail=100 app
docker compose restart app
```

## Remoção da infraestrutura

Para destruir os recursos criados na AWS:

```bash
cd terraform
tofu destroy
```

## Próximas melhorias

- Automatizar monitores com provider Datadog
- Automatizar SLOs com provider Datadog
- Criar pipeline CI/CD
- Adicionar rollback automatizado
- Publicar imagens da dashboard no README
- Adicionar testes de infraestrutura
