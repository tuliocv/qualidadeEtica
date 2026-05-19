import json
from datetime import datetime

import pandas as pd
import streamlit as st
import gspread
from google.oauth2.service_account import Credentials
import google.generativeai as genai

# =========================
# CONFIGURAÇÕES INICIAIS
# =========================
st.set_page_config(
    page_title="Qualidade de Código & Ética Digital",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# IA opcional para feedback pedagógico
GEMINI_KEY = st.secrets.get("app", {}).get("gemini_api_key")
if GEMINI_KEY:
    genai.configure(api_key=GEMINI_KEY)
    model = genai.GenerativeModel("gemini-2.5-flash-lite")
else:
    model = None

TEACHER_PASS = st.secrets.get("app", {}).get("teacher_password")

STATUS_OPTS = ["✅ Respondi com segurança", "🟡 Fiquei em dúvida", "❌ Não entendi"]
DIF_OPTS = ["Muito fácil", "Fácil", "Médio", "Difícil"]

LEVEL_ORDER = [
    "Qualidade de Código",
    "Legibilidade",
    "Validação de Dados",
    "Modularização",
    "Organização",
    "Funções",
    "Ética e Dados",
    "Privacidade",
    "Viés Algorítmico",
    "Minimização de Dados",
    "Comunicação Responsável",
    "Revisão Humana",
    "Reutilização",
    "Transparência",
    "Síntese",
]

LEVEL_COLORS = {
    "Qualidade de Código": ("#E8F5E9", "#1B5E20"),
    "Legibilidade": ("#E3F2FD", "#0D47A1"),
    "Validação de Dados": ("#FFF8E1", "#E65100"),
    "Modularização": ("#F3E5F5", "#4A148C"),
    "Organização": ("#E0F2FE", "#075985"),
    "Funções": ("#FCE4EC", "#880E4F"),
    "Ética e Dados": ("#ECFDF5", "#065F46"),
    "Privacidade": ("#FEF2F2", "#991B1B"),
    "Viés Algorítmico": ("#F5F3FF", "#5B21B6"),
    "Minimização de Dados": ("#F0FDFA", "#115E59"),
    "Comunicação Responsável": ("#FFF1F2", "#9F1239"),
    "Revisão Humana": ("#F8FAFC", "#334155"),
    "Reutilização": ("#EFF6FF", "#1D4ED8"),
    "Transparência": ("#FFFBEB", "#92400E"),
    "Síntese": ("#F1F5F9", "#0F172A"),
}

# =========================
# BANCO DE QUESTÕES
# =========================
QUESTIONS = [
    {
        "id": "Q01",
        "level": "Qualidade de Código",
        "title": "Manutenção em sistema acadêmico",
        "stem": "A empresa EduTrack Analytics desenvolveu um pequeno sistema em Java para calcular a média final dos estudantes de uma disciplina. O programa funciona corretamente, mas todo o código está concentrado no método main, com diversas variáveis chamadas a, b, c, x e y. Além disso, há vários trechos repetidos para leitura de notas, cálculo de média e exibição dos resultados.\n\nDurante uma manutenção, a equipe precisou alterar o critério de aprovação de 6,0 para 7,0, mas encontrou dificuldade para localizar todos os pontos do código em que essa regra aparecia. Embora o programa continue funcionando, qualquer alteração exige muito tempo e aumenta o risco de erros.\n\nAssinale a alternativa que melhor descreve o principal problema de qualidade de código presente nesse cenário.",
        "options": [
            "O programa apresenta erro de sintaxe, pois nomes de variáveis curtos não são permitidos em Java.",
            "O código possui baixa legibilidade, pouca modularização e repetição de lógica, dificultando sua manutenção.",
            "O problema principal está no uso de variáveis numéricas, que deveriam ser substituídas obrigatoriamente por textos.",
            "A dificuldade ocorre porque programas educacionais não podem utilizar estruturas condicionais.",
            "O código está incorreto porque todo programa Java precisa obrigatoriamente usar matrizes."
        ],
        "answer": 1,
        "explanation": "O problema central é a combinação de nomes pouco descritivos, repetição e ausência de modularização, o que dificulta manutenção."
    },
    {
        "id": "Q02",
        "level": "Legibilidade",
        "title": "Nomes de variáveis",
        "stem": "Uma equipe de estudantes criou um programa para classificar alunos como “Aprovado” ou “Reprovado”. O código usa variáveis n1, n2, n3 e m para representar as notas e a média. O programa funciona, mas o professor solicitou melhorias relacionadas à qualidade do código.\n\nQual alteração contribui mais diretamente para melhorar a legibilidade do programa?",
        "options": [
            "Trocar todas as variáveis do tipo double por int.",
            "Substituir os nomes n1, n2, n3 e m por nomes mais descritivos, como notaA1, notaA2, notaA3 e mediaFinal.",
            "Remover a estrutura if, pois ela prejudica a clareza do código.",
            "Exibir apenas a mensagem “Fim do programa”, sem mostrar a situação do aluno.",
            "Transformar todas as notas em texto antes de calcular a média."
        ],
        "answer": 1,
        "explanation": "Nomes descritivos tornam o código mais compreensível para quem lê, revisa ou mantém o programa."
    },
    {
        "id": "Q03",
        "level": "Validação de Dados",
        "title": "Entradas inválidas",
        "stem": "A startup HealthData Jr. criou um programa para analisar dados simples de pacientes em uma campanha de saúde. O sistema recebe idade, peso e altura, realiza cálculos e exibe uma classificação de atenção. No entanto, o programa aceita qualquer valor informado pelo usuário, inclusive idade negativa, peso igual a zero e altura inválida.\n\nApós alguns testes, a equipe percebeu que o sistema gerava resultados absurdos quando os dados eram digitados incorretamente.\n\nAssinale a alternativa que apresenta a melhoria mais adequada para esse problema.",
        "options": [
            "Remover todas as entradas de dados para evitar erros dos usuários.",
            "Criar validações para impedir valores fora de intervalos aceitáveis antes de realizar os cálculos.",
            "Exibir sempre a mesma classificação, independentemente dos dados informados.",
            "Substituir todos os cálculos por mensagens fixas.",
            "Utilizar nomes de variáveis mais curtos para reduzir o tamanho do código."
        ],
        "answer": 1,
        "explanation": "Validar entradas evita cálculos incoerentes e aumenta a confiabilidade do sistema."
    },
    {
        "id": "Q04",
        "level": "Validação de Dados",
        "title": "Nota fora da faixa",
        "stem": "Um programa em Java solicita uma nota usando JOptionPane e classifica o aluno como aprovado ou reprovado. Embora funcione para valores válidos, ele não impede que o usuário digite uma nota como -5 ou 15.\n\nQual prática de qualidade de código deveria ser acrescentada?",
        "options": [
            "Validação de entrada, garantindo que a nota esteja entre 0 e 10.",
            "Remoção da estrutura condicional.",
            "Substituição de double por String, sem conversão numérica.",
            "Impressão do resultado diretamente no console.",
            "Criação de uma matriz, mesmo que exista apenas uma nota."
        ],
        "answer": 0,
        "explanation": "A nota deve ser validada antes do processamento para evitar decisões com dados inválidos."
    },
    {
        "id": "Q05",
        "level": "Modularização",
        "title": "Regra repetida",
        "stem": "A empresa LogiMax desenvolveu um sistema simples para calcular fretes. A mesma regra de negócio aparece em diferentes pontos do programa: quando a distância é maior que 100 km, uma taxa adicional é aplicada. Durante uma revisão, a equipe percebeu que essa repetição dificultava alterações futuras e aumentava o risco de inconsistência.\n\nQual conceito de qualidade de código está mais diretamente relacionado à solução desse problema?",
        "options": [
            "Aumentar a quantidade de comentários em todos os blocos repetidos.",
            "Evitar repetição de código, centralizando a regra em uma função.",
            "Substituir todas as estruturas condicionais por vetores.",
            "Apagar as regras de cálculo para simplificar o sistema.",
            "Utilizar apenas variáveis globais para facilitar o acesso aos dados."
        ],
        "answer": 1,
        "explanation": "Centralizar a regra em função evita duplicidade e facilita manutenção."
    },
    {
        "id": "Q06",
        "level": "Organização",
        "title": "Entrada, processamento e saída",
        "stem": "Uma equipe acadêmica criou um programa para calcular a média de uma turma. O código foi organizado em três partes: leitura das notas, cálculo da média e exibição do relatório final.\n\nEssa organização segue uma estrutura lógica bastante utilizada na construção de algoritmos.\n\nAssinale a alternativa que representa corretamente essa estrutura.",
        "options": [
            "Saída → Entrada → Repetição.",
            "Processamento → Entrada → Saída.",
            "Entrada → Processamento → Saída.",
            "Condição → Matriz → Texto.",
            "Função → Classe → Pacote."
        ],
        "answer": 2,
        "explanation": "A lógica clássica de um algoritmo é receber dados, processá-los e apresentar resultados."
    },
    {
        "id": "Q07",
        "level": "Modularização",
        "title": "Métodos muito grandes",
        "stem": "A empresa CodeSafe Consultoria foi contratada para revisar um sistema legado. O programa funciona, mas apresenta métodos muito grandes, com várias responsabilidades misturadas: leitura de dados, cálculo, validação, geração de mensagens e classificação dos resultados, tudo no mesmo bloco de código.\n\nA equipe recomendou dividir o programa em funções menores, cada uma com uma responsabilidade bem definida.\n\nQual é o principal benefício dessa recomendação?",
        "options": [
            "Aumentar o número de linhas do programa para torná-lo mais profissional.",
            "Tornar o código mais modular, legível, reutilizável e fácil de testar.",
            "Impedir o uso de estruturas condicionais.",
            "Eliminar a necessidade de declarar variáveis.",
            "Fazer com que o programa rode apenas em computadores mais modernos."
        ],
        "answer": 1,
        "explanation": "Funções menores reduzem complexidade, facilitam testes e tornam a manutenção mais simples."
    },
    {
        "id": "Q08",
        "level": "Funções",
        "title": "Função verificarSituacao",
        "stem": "Considere uma função chamada verificarSituacao(double media), que recebe uma média e retorna “Aprovado” quando a média é maior ou igual a 6, ou “Reprovado” caso contrário.\n\nEsse trecho contribui para a qualidade do código porque:",
        "options": [
            "concentra todo o programa dentro do método main.",
            "elimina a necessidade de entrada de dados.",
            "separa uma responsabilidade específica em uma função, facilitando reutilização e manutenção.",
            "impede que o programa utilize variáveis numéricas.",
            "substitui a lógica de decisão por uma matriz."
        ],
        "answer": 2,
        "explanation": "A função encapsula uma regra específica e pode ser reutilizada em diferentes partes do programa."
    },
    {
        "id": "Q09",
        "level": "Ética e Dados",
        "title": "Crédito e transparência",
        "stem": "A empresa FinPlus criou um sistema para analisar solicitações de crédito. O programa utiliza dados como renda, histórico de pagamento, idade, localização e tipo de emprego para classificar clientes como “baixo risco” ou “alto risco”. No entanto, os critérios utilizados pelo sistema não são explicados aos usuários, e não existe revisão humana para casos sensíveis.\n\nDo ponto de vista ético, qual é a principal fragilidade desse sistema?",
        "options": [
            "O sistema utiliza dados numéricos, o que não é permitido em programas de análise.",
            "O sistema não apresenta transparência suficiente e pode impactar pessoas sem explicar adequadamente os critérios utilizados.",
            "O sistema deveria usar apenas estruturas de repetição, sem condicionais.",
            "O problema principal é a ausência de cores na interface.",
            "A classificação de risco deveria ser feita exclusivamente por sorteio."
        ],
        "answer": 1,
        "explanation": "Sistemas que afetam pessoas precisam de transparência, justificativa e possibilidade de revisão."
    },
    {
        "id": "Q10",
        "level": "Privacidade",
        "title": "Exposição de estudantes",
        "stem": "Uma instituição de ensino criou um programa em Java para identificar estudantes em risco acadêmico. O sistema considera nota, frequência e quantidade de atividades entregues. Quando o estudante recebe a classificação “risco alto”, a informação é exibida publicamente em um painel acessível a todos os colegas.\n\nEmbora a intenção seja acompanhar os alunos, a forma de exposição gerou constrangimento e reclamações.\n\nQual princípio ético foi mais diretamente desrespeitado?",
        "options": [
            "Privacidade e cuidado no uso de dados pessoais.",
            "Uso obrigatório de matrizes em sistemas educacionais.",
            "Eliminação de estruturas condicionais.",
            "Aumento da quantidade de variáveis no código.",
            "Redução do número de funções do programa."
        ],
        "answer": 0,
        "explanation": "Informações acadêmicas individuais devem ser protegidas e usadas com finalidade pedagógica, sem exposição indevida."
    },
    {
        "id": "Q11",
        "level": "Viés Algorítmico",
        "title": "Seleção de candidatos",
        "stem": "A empresa PeopleRank desenvolveu um algoritmo para selecionar candidatos a vagas de estágio. O sistema utiliza dados históricos de contratações anteriores para priorizar perfis semelhantes aos que já foram aprovados no passado. Após algum tempo, a empresa percebeu que candidatos de determinados grupos eram sistematicamente menos selecionados.\n\nEsse cenário indica a possibilidade de:",
        "options": [
            "erro de compilação causado por variáveis mal declaradas.",
            "viés algorítmico, pois decisões anteriores podem estar sendo reproduzidas e ampliadas pelo sistema.",
            "excesso de comentários no código-fonte.",
            "uso inadequado de JOptionPane.",
            "ausência de operadores matemáticos no programa."
        ],
        "answer": 1,
        "explanation": "Dados históricos podem carregar padrões injustos, e o algoritmo pode reproduzi-los."
    },
    {
        "id": "Q12",
        "level": "Minimização de Dados",
        "title": "Dados excessivos",
        "stem": "Uma equipe criou um sistema para recomendar atividades de reforço a estudantes. Para isso, o programa solicita nome completo, CPF, endereço, renda familiar, religião, nota da disciplina, frequência e quantidade de atividades entregues.\n\nO objetivo do sistema é apenas indicar se o estudante precisa de reforço acadêmico.\n\nConsiderando o princípio da necessidade no uso de dados, qual alternativa apresenta a melhor análise?",
        "options": [
            "Todos os dados solicitados são necessários, pois quanto mais dados o sistema tiver, melhor será sempre a decisão.",
            "O sistema deveria coletar apenas os dados realmente necessários para sua finalidade, evitando informações excessivas ou sensíveis.",
            "O sistema não deveria coletar nenhuma informação, pois programas não podem usar dados.",
            "O sistema deveria pedir ainda mais dados pessoais para tornar a classificação mais detalhada.",
            "O sistema deveria ignorar nota e frequência, pois esses dados não têm relação com reforço acadêmico."
        ],
        "answer": 1,
        "explanation": "A coleta deve ser limitada aos dados necessários à finalidade do sistema."
    },
    {
        "id": "Q13",
        "level": "Funções",
        "title": "Calcular média com vetor",
        "stem": "Uma função chamada calcularMedia(double[] notas) percorre um vetor de notas, soma os valores e retorna a média. Ela não faz leitura de dados nem exibe mensagens; apenas calcula o resultado.\n\nEsse trecho é um bom exemplo de aplicação de qualidade de código porque:",
        "options": [
            "usa uma função com responsabilidade clara para calcular a média.",
            "impede a utilização de vetores.",
            "mistura entrada, processamento e saída no mesmo bloco.",
            "não pode ser reutilizado em outros programas.",
            "elimina completamente a necessidade de testes."
        ],
        "answer": 0,
        "explanation": "A função tem responsabilidade única: calcular a média."
    },
    {
        "id": "Q14",
        "level": "Modularização",
        "title": "Impacto ambiental repetido",
        "stem": "A empresa EcoRoute desenvolveu um programa para sugerir rotas mais sustentáveis para entregas urbanas. O sistema utiliza distância, tipo de veículo e consumo estimado para sugerir a opção com menor impacto ambiental. Porém, a equipe percebeu que o código está difícil de manter, pois o cálculo de impacto ambiental aparece repetido em várias partes do programa.\n\nQual melhoria está mais alinhada à qualidade de código?",
        "options": [
            "Criar uma função específica para calcular o impacto ambiental e reutilizá-la sempre que necessário.",
            "Remover o cálculo de impacto ambiental do sistema.",
            "Substituir todos os números por textos.",
            "Criar variáveis com nomes genéricos como a, b e c.",
            "Repetir o mesmo cálculo em mais partes do código para facilitar a visualização."
        ],
        "answer": 0,
        "explanation": "Uma função centraliza a regra e reduz repetição."
    },
    {
        "id": "Q15",
        "level": "Comunicação Responsável",
        "title": "Mensagem inadequada",
        "stem": "Um grupo de estudantes criou um sistema para classificar o desempenho de uma turma. O programa exibe a mensagem “Aluno fraco”. Durante a discussão em sala, o professor destacou que a mensagem poderia ser tecnicamente compreensível, mas socialmente inadequada.\n\nQual alternativa apresenta uma melhoria ética e comunicacional mais adequada?",
        "options": [
            "Manter a mensagem, pois o programa apenas mostra o resultado.",
            "Alterar a mensagem para algo mais respeitoso, como “Estudante em situação de atenção acadêmica”.",
            "Remover todas as mensagens do sistema.",
            "Exibir o nome do estudante em letras maiúsculas para chamar atenção.",
            "Mostrar a classificação publicamente para incentivar competição."
        ],
        "answer": 1,
        "explanation": "A linguagem do sistema também faz parte da responsabilidade ética e pedagógica."
    },
    {
        "id": "Q16",
        "level": "Revisão Humana",
        "title": "Painel de risco acadêmico",
        "stem": "A empresa DataSchool criou um painel que classifica estudantes em “baixo”, “médio” e “alto risco”. A coordenação deseja usar o painel para apoiar ações pedagógicas, mas alguns professores afirmam que o sistema deve decidir sozinho quais alunos devem ser encaminhados para atendimento.\n\nConsiderando ética e impacto social, qual é a melhor orientação?",
        "options": [
            "O sistema deve substituir completamente a análise humana, pois algoritmos nunca erram.",
            "O sistema pode apoiar a decisão, mas casos sensíveis devem permitir análise humana e contextualização.",
            "A classificação deve ser publicada para todos os alunos da turma.",
            "O sistema deve ignorar todos os dados acadêmicos.",
            "A decisão deve ser tomada aleatoriamente para evitar responsabilidade."
        ],
        "answer": 1,
        "explanation": "Algoritmos podem apoiar decisões, mas não devem eliminar avaliação humana em situações sensíveis."
    },
    {
        "id": "Q17",
        "level": "Reutilização",
        "title": "lerNotaValida",
        "stem": "Um aluno desenvolveu um programa para calcular a média de notas. O programa está correto, mas possui o mesmo trecho de leitura de nota repetido várias vezes usando JOptionPane. O professor sugeriu criar uma função chamada lerNotaValida() para concentrar a leitura e validação da nota.\n\nEssa sugestão está relacionada principalmente a qual prática?",
        "options": [
            "Duplicação intencional de código.",
            "Modularização e reutilização de código.",
            "Remoção da entrada de dados.",
            "Uso obrigatório de herança.",
            "Troca de Java por outra linguagem."
        ],
        "answer": 1,
        "explanation": "A função reduz repetição e pode ser usada sempre que uma nota válida for necessária."
    },
    {
        "id": "Q18",
        "level": "Transparência",
        "title": "Atendimentos sociais",
        "stem": "A organização CivicData desenvolveu um sistema para priorizar atendimentos sociais. O algoritmo considera renda, número de dependentes e situação de moradia. Porém, a população atendida não recebe explicação sobre os critérios usados, e não existe canal para contestar uma classificação incorreta.\n\nQual alternativa apresenta uma medida ética importante nesse contexto?",
        "options": [
            "Esconder os critérios para evitar questionamentos.",
            "Permitir transparência sobre os critérios e possibilidade de revisão dos casos.",
            "Remover qualquer tipo de análise humana.",
            "Exibir apenas códigos numéricos incompreensíveis aos usuários.",
            "Classificar todos os cidadãos da mesma forma, ignorando suas condições."
        ],
        "answer": 1,
        "explanation": "Transparência e contestação são importantes quando o sistema impacta direitos e acesso a serviços."
    },
    {
        "id": "Q19",
        "level": "Legibilidade",
        "title": "Comentários não resolvem tudo",
        "stem": "Uma equipe de programação está revisando um código que possui muitos comentários explicando trechos confusos, variáveis mal nomeadas e blocos longos sem organização. Um dos integrantes afirma: “Não precisamos melhorar o código, basta comentar tudo”.\n\nQual é a análise mais adequada sobre essa afirmação?",
        "options": [
            "Está correta, pois comentários resolvem todos os problemas de qualidade de código.",
            "Está incorreta, pois comentários ajudam, mas não substituem nomes claros, organização, modularização e lógica bem estruturada.",
            "Está correta, pois quanto mais comentários houver, menor será a necessidade de funções.",
            "Está incorreta apenas porque Java não permite comentários.",
            "Está correta apenas quando o programa usa JOptionPane."
        ],
        "answer": 1,
        "explanation": "Comentários podem ajudar, mas código claro depende de estrutura, nomes adequados e responsabilidades bem separadas."
    },
    {
        "id": "Q20",
        "level": "Síntese",
        "title": "SmartCity Lab",
        "stem": "A empresa SmartCity Lab desenvolveu um sistema para analisar dados urbanos e indicar regiões com maior necessidade de investimento público. O programa utiliza dados de transporte, iluminação, segurança e acesso a serviços. Apesar do potencial social positivo, a equipe decidiu revisar o código e os critérios do algoritmo antes da implantação.\n\nA revisão buscou garantir clareza do código, validação dos dados, explicação dos critérios utilizados e redução de possíveis vieses.\n\nAssinale a alternativa que melhor resume essa postura.",
        "options": [
            "A equipe está preocupada apenas com aparência visual do sistema.",
            "A equipe compreende que qualidade técnica e responsabilidade ética são dimensões complementares no desenvolvimento de software.",
            "A equipe está evitando que o programa funcione corretamente.",
            "A revisão é desnecessária, pois sistemas públicos não precisam de transparência.",
            "A equipe deveria focar apenas na velocidade de execução, ignorando os impactos sociais."
        ],
        "answer": 1,
        "explanation": "Qualidade técnica e responsabilidade ética caminham juntas em sistemas que afetam pessoas e comunidades."
    }
]

QUESTION_BY_ID = {q["id"]: q for q in QUESTIONS}
TOTAL_QUESTIONS = len(QUESTIONS)

# =========================
# ESTILO
# =========================
st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1120px;
    }
    .hero {
        border-radius: 24px;
        padding: 30px;
        color: white;
        margin-bottom: 1.5rem;
        background: linear-gradient(135deg, #111827 0%, #1f2937 45%, #0f766e 100%);
        box-shadow: 0 10px 24px rgba(15,23,42,0.22);
        text-align: center;
    }
    .hero h1 {
        margin: 0 0 10px 0;
        font-size: 2.35rem;
        font-weight: 850;
    }
    .hero p {
        margin: 0;
        opacity: 0.95;
        font-size: 1.1rem;
    }
    .question-card {
        border-radius: 18px;
        padding: 24px;
        margin-top: 1rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 8px 18px rgba(15, 23, 42, 0.08);
        background: #ffffff;
    }
    .question-title {
        font-weight: 850;
        font-size: 1.45rem;
        margin-bottom: 12px;
        color: #0f172a;
    }
    .chip {
        display: inline-block;
        padding: 6px 13px;
        margin-right: 8px;
        margin-bottom: 8px;
        border-radius: 999px;
        font-size: 0.85rem;
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        color: #334155;
        font-weight: 650;
    }
    .stem-box {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 18px;
        font-size: 1.03rem;
        color: #111827;
        line-height: 1.55;
        white-space: pre-wrap;
    }
    .feedback-ok {
        background-color: #ecfdf5;
        border-left: 7px solid #22c55e;
        padding: 16px;
        border-radius: 10px;
        color: #065f46;
        font-size: 1.02rem;
        margin-top: 12px;
    }
    .feedback-bad {
        background-color: #fff7ed;
        border-left: 7px solid #f97316;
        padding: 16px;
        border-radius: 10px;
        color: #7c2d12;
        font-size: 1.02rem;
        margin-top: 12px;
    }
    .ai-box {
        background-color: #eff6ff;
        border-left: 7px solid #3b82f6;
        padding: 16px;
        border-radius: 10px;
        color: #1e3a8a;
        font-size: 1.02rem;
        line-height: 1.5;
        margin-top: 12px;
    }
    .alert-box {
        background-color: #fee2e2;
        border-left: 6px solid #ef4444;
        color: #7f1d1d;
        padding: 16px;
        border-radius: 8px;
        margin-bottom: 12px;
        font-weight: 500;
    }
    .ok-box {
        background-color: #dcfce7;
        border-left: 6px solid #22c55e;
        color: #14532d;
        padding: 16px;
        border-radius: 8px;
        margin-bottom: 12px;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)

# =========================
# GOOGLE SHEETS
# =========================
@st.cache_resource(ttl=60)
def get_google_sheet():
    try:
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive",
        ]
        skey = dict(st.secrets["gcp_service_account"])
        credentials = Credentials.from_service_account_info(skey, scopes=scopes)
        client = gspread.authorize(credentials)
        return client.open_by_url(st.secrets["app"]["sheet_url"]).sheet1
    except Exception:
        return None

def append_submission(row: dict):
    sheet = get_google_sheet()
    if sheet:
        linha = [
            row["timestamp"], row["ra_1"], row["nome_1"], row["ra_2"], row["nome_2"],
            row["questao"], row["tema"], row["resposta"], row["correta"], row["status"],
            row["dificuldade"], row["comentarios"], row["gabarito"], row["explicacao"]
        ]
        sheet.append_row(linha)
    else:
        # Fallback em sessão local quando Sheets não estiver configurado.
        st.session_state.setdefault("submissoes_locais", [])
        st.session_state["submissoes_locais"].append(row)

def load_data():
    sheet = get_google_sheet()
    if sheet:
        try:
            records = sheet.get_all_records()
            df = pd.DataFrame(records)
        except Exception:
            df = pd.DataFrame()
    else:
        df = pd.DataFrame(st.session_state.get("submissoes_locais", []))

    if not df.empty:
        df.columns = [str(c).lower().strip().replace(" ", "_") for c in df.columns]
    return df

# =========================
# IA
# =========================
def tutor_ia(question, selected_text, is_correct):
    if not model:
        return "⚠️ IA não configurada. O feedback automático do gabarito já está disponível acima."

    prompt = f"""
    Você é um tutor de uma aula introdutória de Algoritmos e Programação.
    Tema: qualidade de código, ética, dados e impacto social.
    Questão: {question['stem']}
    Alternativa marcada pelo estudante: {selected_text}
    Resposta correta: {question['options'][question['answer']]}
    O estudante acertou? {is_correct}

    Gere um feedback breve, didático e respeitoso em até 2 parágrafos.
    Não invente novas regras e não cite assuntos fora do tema da aula.
    """
    try:
        return model.generate_content(prompt).text
    except Exception as e:
        return f"Erro ao consultar IA: {e}"

def relatorio_ia_professor(df):
    if not model:
        return "API do Gemini não configurada."

    if df.empty:
        return "Ainda não há dados suficientes para análise."

    dados = df.tail(40).to_string()
    prompt = f"""
    Você é um coordenador pedagógico analisando uma atividade de múltipla escolha.
    Tema da aula: qualidade de código, ética, dados e impacto social.
    Dados recentes:
    {dados}

    Gere um relatório executivo em 3 partes:
    1. Principais dificuldades conceituais.
    2. Questões/temas que merecem retomada.
    3. Sugestão prática para iniciar a próxima aula.
    Seja objetivo.
    """
    try:
        return model.generate_content(prompt).text
    except Exception as e:
        return f"Erro ao gerar resumo: {e}"

# =========================
# FUNÇÕES DE UI
# =========================
def answer_label(index, text):
    letters = ["A", "B", "C", "D", "E"]
    return f"{letters[index]}) {text}"

def get_question_options(question):
    return [answer_label(i, opt) for i, opt in enumerate(question["options"])]

def selected_index_from_label(label):
    return ["A", "B", "C", "D", "E"].index(label[0])

def main():
    with st.sidebar:
        st.title("🧭 Navegação")
        page = st.radio("Acesse:", ["📚 Área do Aluno", "📊 Painel do Professor"])
        st.markdown("---")
        st.caption("Atividade: Qualidade de Código, Ética, Dados e Impacto Social.")

    if page == "📚 Área do Aluno":
        render_student_area()
    else:
        render_teacher_area()

def render_student_area():
    st.markdown(
        """<div class="hero">
        <h1>Qualidade de Código & Ética Digital 🧭</h1>
        <p>Responda às questões, reflita sobre o impacto das soluções e acompanhe seu desempenho.</p>
        </div>""",
        unsafe_allow_html=True,
    )

    tab_quiz, tab_rank, tab_review = st.tabs([
        "📝 Responder Questões",
        "🏆 Desempenho",
        "📌 Revisão Rápida"
    ])

    with tab_quiz:
        col_filter, col_question = st.columns([1, 2])

        with col_filter:
            temas = ["Todas"] + sorted(set(q["level"] for q in QUESTIONS))
            tema_sel = st.selectbox("Filtrar por tema:", temas)

        filtered = QUESTIONS if tema_sel == "Todas" else [q for q in QUESTIONS if q["level"] == tema_sel]

        with col_question:
            sel_txt = st.selectbox(
                "Escolha a questão:",
                [f"{q['id']} - {q['title']}" for q in filtered]
            )
            qid = sel_txt.split(" - ")[0]
            question = QUESTION_BY_ID[qid]

        bg_color, text_color = LEVEL_COLORS.get(question["level"], ("#FFFFFF", "#000000"))
        st.markdown(
            f"""
            <div class="question-card" style="border-left: 8px solid {text_color};">
                <span class="chip" style="background: {bg_color}; color: {text_color}; border-color: {text_color};">{question['level']}</span>
                <span class="chip">📌 {question['id']}</span>
                <div class="question-title">{question['title']}</div>
                <div class="stem-box">{question['stem']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.container(border=True):
            st.markdown("### ✍️ Identificação")
            c1, c2 = st.columns(2)
            ra1 = c1.text_input("Seu RA *", placeholder="Ex: 123456")
            nome1 = c2.text_input("Seu Nome *", placeholder="Ex: João Silva")

            with st.expander("🤝 Fez em dupla?"):
                c3, c4 = st.columns(2)
                ra2 = c3.text_input("RA do colega", placeholder="Opcional")
                nome2 = c4.text_input("Nome do colega", placeholder="Opcional")

            st.markdown("### ✅ Alternativas")
            selected = st.radio(
                "Assinale uma alternativa:",
                get_question_options(question),
                key=f"radio_{qid}"
            )

            status = st.radio("Como você se sentiu nessa questão?", STATUS_OPTS, horizontal=True)
            dif = st.select_slider("Nível de dificuldade percebido:", DIF_OPTS, value="Médio")
            comentarios = st.text_input("Comentário ou dúvida para o professor:", placeholder="Opcional")

            b1, b2 = st.columns(2)

            if b1.button("🔎 Verificar resposta", use_container_width=True):
                idx = selected_index_from_label(selected)
                is_correct = idx == question["answer"]

                if is_correct:
                    st.markdown(
                        f'<div class="feedback-ok"><strong>✅ Correto!</strong><br>{question["explanation"]}</div>',
                        unsafe_allow_html=True,
                    )
                    st.balloons()
                else:
                    correct = answer_label(question["answer"], question["options"][question["answer"]])
                    st.markdown(
                        f'<div class="feedback-bad"><strong>🟡 Atenção.</strong><br>A alternativa correta é <strong>{correct}</strong>.<br>{question["explanation"]}</div>',
                        unsafe_allow_html=True,
                    )

            if b2.button("💾 Enviar resposta", type="primary", use_container_width=True):
                if not (ra1 and nome1):
                    st.error("⚠️ Preencha seu RA e seu nome antes de enviar.")
                else:
                    idx = selected_index_from_label(selected)
                    is_correct = idx == question["answer"]
                    append_submission({
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "ra_1": ra1.strip(),
                        "nome_1": nome1.strip().title(),
                        "ra_2": ra2.strip(),
                        "nome_2": nome2.strip().title(),
                        "questao": question["id"],
                        "tema": question["level"],
                        "resposta": selected,
                        "correta": "Sim" if is_correct else "Não",
                        "status": status,
                        "dificuldade": dif,
                        "comentarios": comentarios.strip(),
                        "gabarito": answer_label(question["answer"], question["options"][question["answer"]]),
                        "explicacao": question["explanation"],
                    })
                    if is_correct:
                        st.success("Resposta registrada com sucesso. Você acertou a questão! ✅")
                    else:
                        st.warning("Resposta registrada. Revise o feedback e tente consolidar o conceito. 🟡")

            if st.button("🤖 Pedir explicação ao Tutor IA", use_container_width=True):
                idx = selected_index_from_label(selected)
                is_correct = idx == question["answer"]
                with st.spinner("Gerando explicação..."):
                    feedback = tutor_ia(question, selected, is_correct)
                    st.markdown(f'<div class="ai-box"><strong>Tutor IA:</strong><br>{feedback}</div>', unsafe_allow_html=True)

    with tab_rank:
        df = load_data()
        if df.empty:
            st.info("O desempenho aparecerá assim que houver respostas enviadas.")
            return

        st.subheader("🌎 Desempenho geral")
        total = len(df)
        acertos = len(df[df["correta"].astype(str).str.lower().eq("sim")]) if "correta" in df.columns else 0
        taxa = (acertos / total) * 100 if total else 0

        c1, c2, c3 = st.columns(3)
        c1.metric("Respostas enviadas", total)
        c2.metric("Acertos", acertos)
        c3.metric("Taxa de acerto", f"{taxa:.1f}%")

        if "nome_1" in df.columns and "correta" in df.columns:
            st.markdown("### 🏆 Ranking por estudante")
            df_rank = df.copy()
            df_rank["acerto"] = df_rank["correta"].astype(str).str.lower().eq("sim").astype(int)
            ranking = (
                df_rank.groupby("nome_1")
                .agg(questoes_respondidas=("questao", "nunique"), acertos=("acerto", "sum"))
                .reset_index()
            )
            ranking["taxa_acerto_%"] = (ranking["acertos"] / ranking["questoes_respondidas"] * 100).round(1)
            ranking = ranking.sort_values(["acertos", "taxa_acerto_%"], ascending=False)
            st.dataframe(ranking, use_container_width=True, hide_index=True)

        st.markdown("### 📊 Acertos por tema")
        if "tema" in df.columns and "correta" in df.columns:
            tema_stats = df.copy()
            tema_stats["acerto"] = tema_stats["correta"].astype(str).str.lower().eq("sim").astype(int)
            graf = tema_stats.groupby("tema")["acerto"].mean().mul(100).round(1).reset_index()
            graf = graf.rename(columns={"acerto": "% de acerto"})
            st.bar_chart(graf, x="tema", y="% de acerto")

    with tab_review:
        st.subheader("📌 Revisão rápida da aula")
        st.markdown("""
        **Qualidade de código** envolve escrever programas que sejam claros, organizados, reutilizáveis e fáceis de manter.

        **Boas práticas trabalhadas:**
        - usar nomes de variáveis que expliquem sua finalidade;
        - separar entrada, processamento e saída;
        - evitar repetição de código;
        - criar funções com responsabilidade clara;
        - validar dados antes de processá-los.

        **Ética, dados e impacto social** envolvem pensar nas pessoas afetadas pelo sistema.

        **Cuidados importantes:**
        - coletar apenas dados necessários;
        - proteger informações pessoais;
        - explicar critérios usados por algoritmos;
        - evitar vieses;
        - manter revisão humana em decisões sensíveis.
        """)

def render_teacher_area():
    st.title("📊 Painel do Professor — Qualidade de Código & Ética Digital")

    if not TEACHER_PASS:
        st.error("⚠️ Senha do professor não configurada nos Secrets.")
        st.info("Configure app.teacher_password no Streamlit Secrets.")
        return

    pwd = st.text_input("Senha de acesso", type="password")
    if pwd != TEACHER_PASS:
        if pwd:
            st.error("Senha incorreta.")
        return

    col_t, col_btn = st.columns([4, 1])
    with col_btn:
        if st.button("🔄 Atualizar", use_container_width=True):
            st.cache_resource.clear()
            st.rerun()

    df = load_data()
    if df.empty:
        st.info("Ainda não há respostas registradas.")
        return

    t1, t2, t3, t4 = st.tabs(["📈 Visão Geral", "🚨 Pontos de Atenção", "🧠 Assistente IA", "📋 Base"])

    with t1:
        st.subheader("Termômetro da atividade")
        total = len(df)
        acertos = len(df[df["correta"].astype(str).str.lower().eq("sim")]) if "correta" in df.columns else 0
        taxa = (acertos / total) * 100 if total else 0

        c1, c2, c3 = st.columns(3)
        c1.metric("Respostas totais", total)
        c2.metric("Acertos", acertos)
        c3.metric("Taxa de acerto", f"{taxa:.1f}%")

        st.markdown("### Desempenho por questão")
        if "questao" in df.columns and "correta" in df.columns:
            tmp = df.copy()
            tmp["acerto"] = tmp["correta"].astype(str).str.lower().eq("sim").astype(int)
            por_q = tmp.groupby("questao").agg(
                respostas=("questao", "count"),
                taxa_acerto=("acerto", "mean")
            ).reset_index()
            por_q["taxa_acerto"] = (por_q["taxa_acerto"] * 100).round(1)
            st.dataframe(por_q, use_container_width=True, hide_index=True)
            st.bar_chart(por_q, x="questao", y="taxa_acerto")

        st.markdown("### Dificuldade percebida")
        if "dificuldade" in df.columns:
            st.bar_chart(df["dificuldade"].value_counts())

    with t2:
        st.subheader("⚠️ Questões e alunos que precisam de atenção")

        erros = df[df["correta"].astype(str).str.lower().eq("não")] if "correta" in df.columns else pd.DataFrame()
        duvidas = df[
            df["status"].astype(str).str.contains("dúvida|Não entendi|❌|🟡", case=False, na=False)
        ] if "status" in df.columns else pd.DataFrame()

        if erros.empty and duvidas.empty:
            st.markdown('<div class="ok-box">Nenhum ponto crítico registrado até o momento.</div>', unsafe_allow_html=True)
        else:
            if not erros.empty:
                st.markdown("#### Questões com mais erros")
                q_erros = erros.groupby(["questao", "tema"]).size().reset_index(name="erros").sort_values("erros", ascending=False)
                st.dataframe(q_erros, use_container_width=True, hide_index=True)

            st.markdown("#### Registros individuais de atenção")
            alerta_df = pd.concat([erros, duvidas]).drop_duplicates()
            for _, r in alerta_df.tail(20).iterrows():
                st.markdown(
                    f"""
                    <div class="alert-box">
                    <strong>{r.get('nome_1', '')}</strong> — {r.get('questao', '')} / {r.get('tema', '')}<br>
                    <small>Status: {r.get('status', '')} | Dificuldade: {r.get('dificuldade', '')}</small><br>
                    <small>Comentário: {r.get('comentarios', '')}</small>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with t3:
        st.subheader("🤖 Diagnóstico automatizado")
        st.write("Gere um resumo pedagógico das respostas e dificuldades registradas.")
        if st.button("🧠 Gerar análise com IA", type="primary"):
            with st.spinner("Analisando padrões da turma..."):
                relatorio = relatorio_ia_professor(df)
                st.markdown(f'<div class="ai-box">{relatorio}</div>', unsafe_allow_html=True)

    with t4:
        st.subheader("Base de respostas")
        st.dataframe(df, use_container_width=True)
        csv_data = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 Baixar CSV",
            data=csv_data,
            file_name="respostas_qualidade_codigo_etica.csv",
            mime="text/csv"
        )

if __name__ == "__main__":
    main()
