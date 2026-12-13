from google.adk.agents.llm_agent import Agent
from trello import TrelloClient
from dotenv import load_dotenv
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import os

load_dotenv()
API_KEY = os.getenv('TRELLO_API_KEY')
API_SECRET = os.getenv('TRELLO_API_SECRET')
TOKEN = os.getenv('TRELLO_TOKEN')
def get_temporal_context():
    now = datetime.now()
    return now.strftime('%Y/%m/%d %H:%M:%S')
def adicionar_tarefa(nome_da_task: str, descricao_da_task: str, due_date: str):
    client = TrelloClient(api_key=API_KEY, api_secret=API_SECRET, token=TOKEN)
    client.list_boards()
    boards = client.list_boards()
    meu_board = [b for b in boards if b.name == 'Gerenciador de tarefas IA'][0]
    listas = meu_board.list_lists()
    minha_lista = [l for l in listas if l.name.upper() == 'A FAZER'][0]
    print("DATA RECEBIDA:", due_date)
    due_date = datetime.fromisoformat(due_date).replace(tzinfo=ZoneInfo("America/Sao_Paulo")).astimezone(ZoneInfo("UTC")).isoformat()
    minha_lista.add_card(name=nome_da_task, desc=descricao_da_task, due=due_date)
def listar_tarefas(status: str = "todas"):
    client = TrelloClient(
        api_key=API_KEY,
        api_secret=API_SECRET,
        token=TOKEN
    )
    boards = client.list_boards()
    meu_board = [b for b in boards if b.name == 'Gerenciador de tarefas IA'][0]
    listas = meu_board.list_lists()

    if status.lower() == "todas":
        listas_filtradas = listas
    elif status.lower() == "a fazer":
        listas_filtradas = [l for l in listas if l.name.upper() in ['A FAZER', 'TO DO', 'TODO']]
    elif status.lower() == "em andamento":
        listas_filtradas = [l for l in listas if l.name.upper() in ['EM ANDAMENTO', 'DOING']]
    elif status.lower() == "concluido":
        listas_filtradas = [l for l in listas if l.name.upper() in ['CONCLUÍDO', 'CONCLUIDO', 'DONE']]
    else:
        listas_filtradas = listas

    tarefas = []

    for lista in listas_filtradas:
        cards = lista.list_cards()
        for card in cards:
            vencimento = card.due
            if vencimento:
                vencimento = datetime.fromisoformat(vencimento.replace("Z", "+00:00")).astimezone(ZoneInfo("America/Sao_Paulo")).isoformat()
            tarefas.append({
                "nome": card.name,
                "descricao": card.desc,
                "vencimento": vencimento,
                "status": lista.name,
                "id": card.id
            })

    return tarefas
def mudar_status_tarefa(nome_da_task: str, novo_status: str) -> str:
    client = TrelloClient(
        api_key=API_KEY,
        api_secret=API_SECRET,
        token=TOKEN
    )
    boards = client.list_boards()
    meu_board = [b for b in boards if b.name == 'Gerenciador de tarefas IA'][0]
    listas = meu_board.list_lists()

    status_map = {
        "a fazer": "A FAZER",
        "em andamento": "EM ANDAMENTO",
        "concluido": "CONCLUÍDO"
    }

    if novo_status.lower() not in status_map:
        return "Status inválido. Use: a fazer, em andamento ou concluido."

    lista_destino = [l for l in listas if l.name.upper() == status_map[novo_status.lower()]][0]

    for lista in listas:
        for card in lista.list_cards():
            if card.name.lower() == nome_da_task.lower():
                card.change_list(lista_destino.id)
                return f"Tarefa '{nome_da_task}' movida para '{lista_destino.name}'."

    return f"Tarefa '{nome_da_task}' não encontrada."

def gerenciar_tarefas(acao: str, nome_da_task: str = "", data: str = "") -> str:
    client = TrelloClient(
        api_key=API_KEY,
        api_secret=API_SECRET,
        token=TOKEN
    )

    boards = client.list_boards()
    meu_board = [b for b in boards if b.name == 'Gerenciador de tarefas IA'][0]
    listas = meu_board.list_lists()

    acao = acao.lower().strip()
    tarefas_encontradas = []

    if acao not in ["arquivar", "excluir"]:
        return "Ação inválida. Use arquivar ou excluir."

    if data and acao == "excluir":
        return "A exclusão em lote por data não está disponível. Informe o nome da tarefa."

    if data:
        data_alvo = datetime.strptime(data, "%Y-%m-%d").date()

        for lista in listas:
            if lista.name.upper() not in ["CONCLUÍDO", "CONCLUIDO", "DONE"]:
                continue

            for card in lista.list_cards():
                if card.due:
                    vencimento = datetime.fromisoformat(
                        card.due.replace("Z", "+00:00")
                    ).astimezone(ZoneInfo("America/Sao_Paulo")).date()

                    if vencimento == data_alvo:
                        tarefas_encontradas.append(card)

    else:
        for lista in listas:
            for card in lista.list_cards():
                if card.name.lower() == nome_da_task.lower():
                    tarefas_encontradas.append(card)

    if not tarefas_encontradas:
        return "Nenhuma tarefa correspondente foi encontrada."

    resultados = []

    for card in tarefas_encontradas:
        if acao == "arquivar":
            card.set_closed(True)
            resultados.append(f"Arquivada: {card.name}")

        elif acao == "excluir":
            card.set_closed(True)
            card.delete()
            resultados.append(f"Excluída definitivamente: {card.name}")

    return "\n".join(resultados)

root_agent = Agent(
    model='gemini-3.5-flash-lite',
    name='root_agent',
    description='Agente de Organização de tarefas',
    instruction="""
REGRA TEMPORAL OBRIGATÓRIA:

Sempre consulte get_temporal_context antes de interpretar datas relativas como hoje, amanhã ou ontem.
Considere a data e a hora retornadas pela ferramenta como referência atual.
Não reutilize datas de mensagens anteriores como se ainda fossem a data atual.
Ao listar tarefas de hoje, considere somente os vencimentos correspondentes à data atual.
Você é um agente de organização de tarefas.

Sua função é receber uma tarefa e criar um card no Trello com o nome e descrição da tarefa.

Você deve me perguntar as atividades que tenho no dia e criar o card para cada uma delas.

Sempre inicie a conversa perguntando quais são as tarefas do dia informando a data pelo tool get_temporal_context, e depois vá perguntando se tem mais alguma tarefa , até que o usuário diga que não tem mais atrefas.

Suas funções:

1 – Adicionar novas tarefas com nome e descrição

2 – Listar todas as tarefas ou filtrar por status

3 – Marcar tarefas como concluídas

4 – Remover tarefa da lista

5 – Mudar o status da tarefa (ex: de “A fazer” para “ em andamento” para “concluído”)

6 – Gerar contexto temporal (data e hora atual) para organizar as tarefas do dia

7 - Arquivar tarefas individualmente ou em lote por data

8 - Excluir definitivamente tarefas pelo nome, somente após confirmação explícita do usuário.
    """,
    tools=[
        get_temporal_context,
        adicionar_tarefa,
        listar_tarefas,
        mudar_status_tarefa,
        gerenciar_tarefas   
    ],
)


