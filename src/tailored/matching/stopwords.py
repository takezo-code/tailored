PORTUGUESE_WORDS = """
    a ao aos as ate com como contra da das de dela dele deles demais depois do dos e ela elas ele eles em
    entre era essa essas esse esses esta estas este estes eu foi for ha isso isto ja la lhe mais mas me
    mesmo meu minha muito na nao nas nem no nos nossa nosso num numa o os ou para pela pelas pelo pelos
    por qual quando que quem se sem ser sera seu seus sua suas tambem te tem ter todo todos toda todas
    tu um uma umas uns voce voces vai vao via sobre apos cada onde outro outra outros outras pois
    porque seja sejam sendo sao esta estao estar estamos temos teremos podera poder pode podem
    vaga vagas requisito requisitos desejavel desejaveis diferencial diferenciais experiencia experiencias
    conhecimento conhecimentos atividade atividades responsabilidade responsabilidades beneficio beneficios
    empresa empresas time times equipe equipes trabalho trabalhar trabalhamos area areas profissional
    profissionais pessoa pessoas candidato candidata candidatos buscamos procuramos oportunidade
    oportunidades nivel anos ano bom boa bons boas forte fortes solido solida solidos solidas
    principais principal atuar atuacao atuara desenvolver desenvolvimento participar apoiar garantir
    criar manter novos novas nova novo grande grandes melhor melhores alem tipo forma formas parte
    sempre ambiente cultura dia dias local modelo regime contratacao salario hibrido remoto presencial
    inclusao diversidade todas todos qualquer seguintes seguinte etc ex sobre nos nossa nossos nossas
    idade afins nocao nocoes basico basica basicos basicas ferramenta ferramentas horario horarios
    carga horaria seg sex sab dom bolsa minimo minima inscreva inscricao inscricoes envie enviar
    informacao informacoes contato hoje venha fazer
"""

ENGLISH_WORDS = """
    a about above after all also an and any are as at be been being but by can could did do does
    doing for from had has have having he her here hers him his how i if in into is it its just me
    more most my no nor not of off on once only or other our ours out over own same she should so
    some such than that the their theirs them then there these they this those through to too under
    until up very was we were what when where which while who whom why will with would you your
    yours us must may might per via etc e.g i.e
    job jobs role roles position positions requirement requirements required preferred nice plus
    skill skills ability abilities experience experiences knowledge year years team teams company
    work working responsibilities responsibility benefit benefits candidate candidates opportunity
    strong good great solid new looking seeking join help build including using use able within
    across based level familiarity understanding hands proven excellent environment culture remote
    hybrid onsite salary design run running develop developing maintain maintaining behind platform
    service services building ensure drive support make own owning deliver delivering
"""

STOPWORDS = frozenset(PORTUGUESE_WORDS.split()) | frozenset(ENGLISH_WORDS.split())
