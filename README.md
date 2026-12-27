# MyFinance

Sistema fullstack de controle financeiro pessoal desenvolvido com **Python**, **Django 5**, **Gunicorn**, **WhiteNoise**, **HTML**, **CSS**, **Bootstrap 5**, **JavaScript**, **Chart.js**, **MinIO (S3)** e **Docker**.

Com o MyFinance é possível acompanhar toda a sua vida financeira em um só lugar: gerenciar **despesas**, **receitas**, **investimentos** e **categorias**, anexar **comprovantes** no MinIO com download autenticado, visualizar gráficos no **Dashboard**, acompanhar **atividades recentes** e exportar relatórios em **Excel (`.xlsx`)** de acordo com os filtros escolhidos.

---

## Pré-requisitos

- [Docker](https://www.docker.com/) e Docker Compose

## Clone

```bash
git clone https://github.com/lucas-ioliveira/my-finance.git
cd my-finance
```

## 🚀 Primeiros passos

1. Crie seu arquivo de ambiente a partir do exemplo e preencha suas credenciais:

```bash
cp envs/.env.example envs/.env
```

2. Crie a rede Docker `backend` (se ainda não existir) e suba o container (com `migrate`, `collectstatic` e `gunicorn` configurados automaticamente):

```bash
docker network create backend
docker compose -f docker-compose.yml up -d --build
```

3. Verifique se o container está em execução:

```bash
docker ps -a
```

A aplicação ficará disponível em `http://localhost:8005`.

---

## 📍 Telas do Sistema

As páginas internas são acessíveis apenas com usuário autenticado; Home, Login e Cadastro são públicas.

### Home

![Home](docs/img/new-home.png)

### Login

![Login](docs/img/new-login.png)

### Cadastre-se

![Cadastre-se](docs/img/new-register.png)

### Dashboard

Visão geral do mês com KPIs de **Receitas**, **Despesas**, **Investimentos** e **Saldo**, bloco de **alertas de vencimento e atrasos** (com atualização automática de despesas vencidas e baixa em 1 clique), sininho de notificações no topo, gráficos interativos por categoria e filtro por período.

![Dashboard](docs/img/dashboard.png)

### Despesas

Listagem com cards de resumo (Total filtrado, Pago, Pendente e Atrasado), navegação rápida por mês, chips de filtro por status, busca, **baixa em 1 clique** (marcando como pago automaticamente), modal de detalhes, anexos de comprovantes no MinIO, clonagem e exportação em Excel.

![Despesas - lista](docs/img/despesa_lista.png)

### Receitas

Controle de entradas com resumo financeiro, filtros combináveis, comprovantes e exportação em Excel.

![Receitas - lista](docs/img/receita_lista.png)

### Investimentos

Acompanhamento de aportes por método e categoria, com status de realização, comprovantes e relatórios.

![Investimentos - lista](docs/img/investimentos.png)

### Categorias

Gerenciamento de categorias personalizadas para classificar todas as movimentações.

![Categorias - lista](docs/img/categorias.png)

### Atividades Recentes

Auditoria organizada em abas de **Criações**, **Atualizações** e **Exclusões** registradas na conta.

![Atividades Recentes](docs/img/atividades_recentes.png)

### Perfil

Visualização e edição de informações de acesso, dados pessoais, alteração de senha e endereço com preenchimento automático via consulta de CEP.

![Perfil](docs/img/perfil.png)

---

## 📊 Relatórios em Excel

Cada módulo possui um modal dedicado para filtrar por status, categoria, período e forma de pagamento e baixar a planilha `.xlsx`:

![Exportar Despesas](docs/img/exportar_despesa.png)

---

## 🗄️ Modelagem e Arquitetura

### Modelagem do banco de dados

![Modelagem do banco](docs/img/modelagem.png)

### Schema

![Schema do banco](docs/img/schema.png)
