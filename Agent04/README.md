
# Agente Integrativo de Gerenciamento de Tarefas no Trello

## Sobre o projeto

Este projeto foi desenvolvido como atividade prática da DIO, utilizando Python e Google ADK para criar um agente de inteligência artificial integrado ao Trello.

O agente recebe comandos em linguagem natural e executa operações de gerenciamento de tarefas em um quadro do Trello.

## Funcionalidades

O agente utiliza as seguintes ferramentas:

- **Adicionar tarefa:** cria cards no quadro do Trello.
- **Listar tarefas:** consulta os cards e permite identificar tarefas por status.
- **Mudar status:** movimenta tarefas entre as listas do quadro.
- **Gerenciar tarefas:** permite arquivar e excluir cards mediante solicitação.
- **Contexto temporal:** interpreta referências de data e horário para organizar tarefas.

## Tecnologias utilizadas

- Python
- Google ADK
- py-trello
- python-dotenv
- Trello API

## Configuração do ambiente

### 1. Pré-requisitos

- Python instalado.
- Conta no Trello.
- Chave de API e token de acesso do Trello.

### 2. Configuração das credenciais

Na raiz do projeto, copie o arquivo de exemplo:

```bash
cp .env.example .env
```

Preencha o arquivo `.env` com suas credenciais:

```env
TRELLO_API_KEY=sua_api_key
TRELLO_API_SECRET=seu_api_secret
TRELLO_TOKEN=seu_token
```

As credenciais devem ser obtidas na plataforma de desenvolvedores do Trello.

### 3. Instalação das dependências

Crie e ative um ambiente virtual:

```bash
python -m venv .venv
source .venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

### 4. Configuração do quadro Trello

O agente utiliza um quadro com o nome:

**Gerenciador de tarefas IA**

As listas utilizadas são:

- A FAZER
- EM ANDAMENTO
- CONCLUÍDO

### 5. Execução

Na raiz do projeto, execute:

```bash
adk web
```

A interface web do Google ADK permite interagir com o agente por meio de comandos em linguagem natural.

## Melhorias implementadas e testes

Foram implementados recursos para ampliar a capacidade de gerenciamento do agente, incluindo:

- Interpretação de datas e horários para criação de tarefas.
- Identificação e movimentação de tarefas conforme o status solicitado.
- Arquivamento de cards.
- Exclusão permanente de cards mediante solicitação.
- Interpretação de comandos em linguagem natural envolvendo múltiplas tarefas.

As funcionalidades foram testadas diretamente no Trello e por meio da interação com o agente, com resultados bem-sucedidos.

## Estrutura do projeto

```text
Agent04/
├── agenttaskmanager/
│   ├── __init__.py
│   └── agent.py
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Segurança

As credenciais de acesso ao Trello devem permanecer no arquivo `.env`, que não deve ser enviado ao GitHub.

O arquivo `.gitignore` está configurado para impedir o versionamento de credenciais, ambiente virtual, arquivos temporários e dados locais do agente.
