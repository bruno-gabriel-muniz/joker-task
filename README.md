
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Top Language](https://img.shields.io/github/languages/top/bruno-gabriel-muniz/joker-task)
![Build](https://github.com/bruno-gabriel-muniz/joker-task/actions/workflows/ci.yaml/badge.svg)
[![codecov](https://codecov.io/gh/bruno-gabriel-muniz/joker-task/branch/main/graph/badge.svg)](https://codecov.io/gh/bruno-gabriel-muniz/joker-task)

<img src="https://i.ibb.co/wZb6qrnZ/Joker-Task-Editado.png" alt="Joker-Task-Editado" border="0">

## Sobre o projeto

O **JokerTask** é uma API de gerenciamento de tarefas em desenvolvimento que busca ser apenas o *espaço em branco* entre você e a conclusão das suas tarefas.

A ideia central é oferecer um sistema de organização **flexível**, **simples de manter** e **agnóstico a metodologias** específicas de produtividade.

Em vez de impor regras, o sistema fornece estruturas mínimas que podem ser combinadas livremente.

---

## Conceitos principais

O domínio do sistema é organizado em três conceitos centrais, além dos usuários:

- **Tasks:** um único tipo de tarefa, capaz de representar lembretes, quadros Kanban, trackers ou tarefas simples.
- **Workbenches:** zonas de trabalho que facilitam a visualização recorrente de determinado conjunto de tarefas.
- **Views:** filtros reutilizáveis que coletam tarefas com base em critérios específicos.

> A ideia é que qualquer técnica de organização surja da **combinação desses elementos**, e não de tipos rígidos de tarefas.

---

## Status atual

O JokerTask está em desenvolvimento ativo e conta com:

- **Autenticação e autorização:** gerenciamento de usuários e autenticação baseada em JWT.
- **Gerenciamento de tarefas:** CRUD, prioridades, estados, lembretes e associações com tags e workbenches.
- **Ocorrências de tarefas:** rastreamento da execução de tarefas em diferentes datas.
- **Recorrências:** geração automática de ocorrências com frequências e modos de repetição configuráveis.
- **Organização flexível:** workbenches e views com filtros reutilizáveis.
- **Arquitetura modular:** separação entre routers, serviços, interfaces, modelos ORM e schemas públicos.
- **Persistência:** SQLAlchemy assíncrono e migrações com Alembic.
- **Qualidade e automação:** testes automatizados, análise estática, Docker e integração contínua.
- **Desenvolvimento assistido por IA:** contratos arquiteturais e comportamentais documentados nas interfaces e orientações em `AGENTS.md`.

O projeto prioriza a qualidade do código, a testabilidade, a clareza arquitetural e a evolução incremental de suas funcionalidades.

---

## Novidades

### Dezembro de 2026 — Recorrências e evolução arquitetural

- Implementação da geração automática de ocorrências, com frequências diárias, semanais, quinzenais e dias personalizados.
- Escolha entre recorrência baseada na data agendada ou na data de conclusão.
- Processamento de recorrências em lote na camada de serviços.
- Separação das interfaces por responsabilidade e documentação de seus contratos comportamentais.
- Otimização do ambiente de testes com PostgreSQL em memória temporária.
- Ampliação das orientações arquiteturais para agentes de IA.

Consulte o [histórico de commits](https://github.com/bruno-gabriel-muniz/joker-task/commits/main/) para acompanhar a evolução do projeto.

---

## Sumário

- [Uso de IA no Desenvolvimento](#uso-de-ia-no-desenvolvimento)
- [Esquema do Banco de Dados](#esquema-do-banco-de-dados)
- [Arquitetura](#arquitetura)
- [Tecnologias Utilizadas](#tecnologias-utilizadas)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Como Começar?](#como-começar)
- [Próximos Passos](#próximos-passos)

---

## Uso de IA no Desenvolvimento

O uso de ferramentas de IA neste projeto tem o objetivo de explorar soluções mais eficientes, aumentar a confiabilidade do uso de IA no desenvolvimento de software e adquirir experiência prática com essas ferramentas.

As sugestões geradas são avaliadas de acordo com as interfaces e convenções do projeto e verificadas com testes e ferramentas de formatação.

A IA auxilia o desenvolvimento, mas não substitui a revisão das mudanças nem a validação do código.

### Configuração do `AGENTS.md`

O `AGENTS.md` estabelece um fluxo de desenvolvimento orientado por contratos arquiteturais e comportamentais, definidos pelas assinaturas e docstrings das interfaces.

Suas principais diretrizes são:

- Preservar os contratos das interfaces, solicitando aprovação antes de alterá-los.
- Manter os routers focados no tratamento HTTP e na orquestração dos serviços.
- Delegar regras de negócio, cálculos e preparação de dados aos serviços.
- Manter a meta de 100% de cobertura de código por meio de testes unitários e de integração.
- Criar commits e realizar pushes somente mediante solicitação explícita do usuário.
- Seguir Conventional Commits e Semantic Versioning.
- Manter a documentação e a referência arquitetural atualizadas.

Essa abordagem busca permitir que o desenvolvedor mantenha o controle sobre a arquitetura e os contratos do sistema, enquanto delega parte da implementação aos agentes.

---

## Esquema do Banco de Dados

```mermaid
erDiagram
    USERS {
        string email
        string username
        string password
        datetime updated_at
        datetime created_at
    }

    TASKS {
        int id_task
        string user_email
        string title
        string description
        boolean done
        datetime reminder
        string repetition
        string recurrence_mode
        string state
        int priority
        datetime updated_at
        datetime created_at
    }

    TASK_OCCURRENCES {
        int id_task_occurrence
        int id_task
        date occurrence_date
        boolean done
        datetime updated_at
        datetime created_at
    }

    TAGS {
        int id_tag
        string name
        string color_hex
        string user_email
        datetime updated_at
        datetime created_at
    }

    WORKBENCHS {
        int id_workbench
        string user_email
        string name
        json columns
        datetime updated_at
        datetime created_at
    }

    VIEWS {
        int id_view
        string user_email
        string name
        datetime updated_at
        datetime created_at
    }

    FILTERS {
        int id_filter
        int id_view
        string title
        string description
        boolean done
        json tags
        json reminder
        string repetition
        json state
        json priority
        int offset
        int limit
        datetime updated_at
        datetime created_at
    }

    TASK_TAG {
        int id_task
        int id_tag
    }

    TASK_WORKBENCH {
        int id_task
        int id_workbench
    }

    USERS ||--o{ TASKS : owns
    USERS ||--o{ TAGS : owns
    USERS ||--o{ WORKBENCHS : owns
    USERS ||--o{ VIEWS : owns

    TASKS ||--o{ TASK_OCCURRENCES : has

    TASKS ||--o{ TASK_TAG : has
    TAGS ||--o{ TASK_TAG : tagged

    TASKS ||--o{ TASK_WORKBENCH : has
    WORKBENCHS ||--o{ TASK_WORKBENCH : contains

    VIEWS ||--o{ FILTERS : has
```

---

## Arquitetura

O projeto adota uma arquitetura modular baseada na separação de responsabilidades e na definição explícita de contratos entre componentes.

```mermaid
flowchart TD

    subgraph Router["Camada HTTP"]
        AuthRouter[auth]
        TaskRouter[tasks]
        TagRouter[tags]
        WorkbenchRouter[workbenches]
        ViewRouter[views]
    end

    subgraph Services["Serviços da aplicação"]
        Security[security]
        TaskCollector[task_collector]
        TaskService[task_service]
        TagService[tags_service]
        WorkbenchService[workbench_service]
        ViewService[view_service]
        OccurrenceService[occurrence_service]
        RecurrenceService[recurrence_service]
    end

    subgraph Strategies["Estratégias"]
        FilterFactory[make_filters]
        RecurrenceStrategies[Recurrence strategies]
    end

    subgraph Persistence["Persistência"]
        ORM[SQLAlchemy ORM]
        Models[Database models]
        Database[(Database)]
    end

    subgraph Mapping["Mapeamento"]
        Mapper[mapper]
        Schemas[Pydantic schemas]
    end

    AuthRouter --> Security

    TaskRouter --> TaskCollector
    TaskRouter --> TaskService
    TaskRouter --> TagService
    TaskRouter --> WorkbenchService
    TaskRouter --> OccurrenceService
    TaskRouter --> RecurrenceService

    TagRouter --> TagService
    WorkbenchRouter --> WorkbenchService
    ViewRouter --> ViewService

    TaskCollector --> FilterFactory

    RecurrenceService --> RecurrenceStrategies
    RecurrenceService --> OccurrenceService

    Services --> ORM
    ORM --> Models
    ORM --> Database

    Router --> Mapper
    Models --> Mapper
    Mapper --> Schemas
```

### Contratos e interfaces

As interfaces são organizadas por responsabilidade no diretório `joker_task/interfaces`.

Suas assinaturas e docstrings definem as operações disponíveis, os comportamentos esperados e os limites de responsabilidade entre componentes.

Esses contratos orientam as implementações, os testes e o desenvolvimento assistido por IA.

### Fluxo de Requisição

```mermaid
flowchart TD
    User[Usuário] -->|1| Request[Requisição]
    Request -->|2| Router[Roteador]
    Router -->|3| Services[Serviços]
    Services -->|4| ORM[ORM]
    ORM -->|5| Services
    Services -->|6| Router
    Router -->|7| Mapper[Mapeador]
    Mapper -->|8| Router
    Router -->|9| Response[Resposta]
    Response -->|10| User
```

Os routers coordenam as operações necessárias para atender às requisições, enquanto os serviços concentram as regras de negócio.

Os mapeadores convertem os resultados em representações públicas, evitando a exposição direta dos modelos internos de persistência.

### Principais módulos

- **auth:** autenticação e autorização.
- **security:** tokens, hashing e validações de segurança.
- **tasks (router):** entrada HTTP e orquestração das operações de tarefas.
- **occurrence_service:** validação e persistência das ocorrências de tarefas.
- **recurrence_service:** seleção de estratégias, cálculo de datas e geração de ocorrências em lote.
- **task_collector:** busca de tarefas e aplicação de filtros dinâmicos.
- **make_filters:** tradução de filtros para expressões SQL, utilizando os padrões *Factory* e *Strategy*.
- **task_service:** operações básicas de criação e atualização de tarefas.
- **tags_service:** gerenciamento de tags e suas associações.
- **workbench_service:** gerenciamento de workbenches e suas associações.
- **view_service:** gerenciamento de views e seus filtros reutilizáveis.
- **mapper:** conversão de modelos ORM em schemas públicos.
- **interfaces:** contratos de serviços, estratégias e mapeadores.
- **dependencies:** configuração das dependências utilizadas pelos componentes da aplicação.

### Recorrência de tarefas

A geração de recorrências utiliza o padrão *Strategy* e é acionada pela criação ou conclusão de ocorrências, sem depender de um scheduler.

```mermaid
flowchart TD
    Event[Criação ou conclusão de ocorrências]
    Event --> Service[RecurrenceService]
    Service --> Mode[Seleção das datas de referência]
    Mode --> Registry[Strategies Dictionary]
    Registry --> Interval[IntervalStrategy]
    Registry --> Weekday[WeekdayStrategy]
    Interval --> Dates[Próximas datas]
    Weekday --> Dates
    Dates --> Occurrence[OccurrenceService]
```

O `RecurrenceService` calcula datas ordenadas e sem duplicatas, delegando a criação das ocorrências ausentes ao `OccurrenceService`.

O processamento suporta múltiplas referências e quantidades na camada de serviços. Atualmente, a API gera uma próxima data por referência.

---

## Tecnologias Utilizadas

| Categoria | Tecnologias |
| --- | --- |
| Linguagem | Python |
| API e validação | FastAPI e Pydantic |
| Persistência | SQLAlchemy (async), PostgreSQL e Alembic |
| Autenticação | PyJWT e pwdlib |
| Testes | Pytest, pytest-cov, Testcontainers e Freezegun |
| Dependências e automação | Poetry e Poe the Poet |
| Qualidade de código | Ruff |
| Logs | Loguru |
| Infraestrutura | Docker e Docker Compose |
| Integração contínua | GitHub Actions e Codecov |

---

## Estrutura do Projeto

```text
.
├── joker_task
│   ├── db
│   │   ├── database.py
│   │   └── models.py
│   ├── interfaces
│   │   ├── make_filters.py
│   │   ├── mapper.py
│   │   ├── occurrence_service.py
│   │   ├── recurrence.py
│   │   ├── tags_service.py
│   │   ├── task_collector.py
│   │   ├── task_service.py
│   │   ├── view_service.py
│   │   └── workbench_service.py
│   ├── router
│   │   ├── auth.py
│   │   ├── tags.py
│   │   ├── tasks.py
│   │   ├── views.py
│   │   └── workbenches.py
│   ├── service
│   │   ├── dependencies.py
│   │   ├── make_filters.py
│   │   ├── mapper.py
│   │   ├── occurrence_service.py
│   │   ├── recurrence_service.py
│   │   ├── security.py
│   │   ├── tags_service.py
│   │   ├── task_collector.py
│   │   ├── task_service.py
│   │   ├── view_service.py
│   │   └── workbench_service.py
│   ├── __init__.py
│   ├── app.py
│   ├── schemas.py
│   └── settings.py
├── migrations
│   └── ...
├── tests
│   ├── conftest.py
│   ├── test_recurrence.py
│   └── ...
├── AGENTS.md
├── poetry.lock
├── pyproject.toml
├── docker-compose.yml
├── LICENSE
└── README.md
```

---

## Como Começar?

**Requisitos:** Python 3.13 ou superior (anterior à versão 4.0) e Poetry.

O Docker Compose é opcional para executar a API, mas os testes de integração requerem Docker em funcionamento.

### Como baixar o projeto?

```bash
git clone https://github.com/bruno-gabriel-muniz/joker-task
cd joker-task
```

### Como instalar as dependências?

```bash
poetry install
poetry self add 'poethepoet[poetry_plugin]'
```

### Como configurar as variáveis de ambiente?

```bash
cp joker_task/.env.example joker_task/.env
```

Antes de iniciar a API, substitua `SECRET_KEY='YourSecretKey'` por uma chave secreta própria e configure a conexão com o banco de dados.

### Como rodar o projeto?

```bash
poetry run alembic upgrade head
poetry app
```

A documentação interativa da API fica disponível em `http://localhost:8000/docs`.

### Como rodar os testes?

```bash
poetry test
```

Os testes de integração utilizam PostgreSQL 16 via Testcontainers, com armazenamento temporário em memória (`tmpfs`) e credenciais JWT isoladas.

Para executar novamente os testes que falharam na última execução:

```bash
poetry test-lf
```

### Como formatar e executar os linters?

```bash
poetry format
poetry lint
```

### Rodando com Docker

```bash
docker compose up --build -d
docker compose exec api alembic upgrade head
```

### Configurando tarefas recorrentes

Informe o código de repetição, o modo de recorrência e uma ou mais ocorrências iniciais em `POST /tasks/`.

```json
{
  "title": "Revisar pendências",
  "repetition": "0111110",
  "recurrence_mode": "scheduled",
  "occurrences": {"2026-01-09": false}
}
```

| Código | Frequência |
| --- | --- |
| `daily` | Diária |
| `weekly` | Semanal |
| `biweekly` | Quinzenal |
| `0111110` | Segunda a sexta-feira |

As máscaras semanais possuem sete posições, de domingo a sábado, nas quais `1` representa um dia ativo.

| Modo | Data de referência |
| --- | --- |
| `scheduled` (padrão) | Data agendada |
| `completion` | Data de conclusão, quando disponível |

Por exemplo, uma tarefa diária prevista para segunda-feira e concluída na quinta-feira gera uma ocorrência na terça-feira em `scheduled` ou na sexta-feira em `completion`.

Para ocorrências pendentes, ambos os modos utilizam a data agendada.

Utilize `PATCH /tasks/{id}` para adicionar ocorrências por `occurrences_add`, alterar a configuração ou interromper a geração enviando `"repetition": ""`.

Códigos desconhecidos, vazios ou sem dias ativos não geram novas ocorrências. Ocorrências existentes são preservadas.

---

## Próximos Passos

### Funcionalidades e melhorias implementadas

- [x] Sistema de login
- [x] Sistema de logs
- [x] CRUD de Tasks
- [x] Router Tags
- [x] Integração com Workbenches
- [x] Filtros avançados e views reutilizáveis
- [x] Evolução do domínio de Tags
- [x] Dockerização do backend
- [x] Rastreamento de ocorrências de tarefas
- [x] Desenvolvimento assistido por agentes de IA
- [x] Sistema de recorrência de tarefas
- [x] Separação das interfaces por responsabilidade
- [x] Otimização do ambiente de testes

### Melhorias planejadas

- [ ] Melhorar a documentação de decisões arquiteturais
- [ ] Refatorações e melhorias arquiteturais contínuas
