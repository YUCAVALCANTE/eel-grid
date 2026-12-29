"""Projeto final: A vila acesa. Quatro comunidades, cada uma com os próprios números; nove passos e 100 pontos.
Rubrica (GDD): cálculos 30, segurança e essencial 30, três dias 25, explicação 15. Passa com 75 E sem falha nos passos essenciais.
Todas as contas são conferidas em testes/contas.mjs."""
from conteudo import *
from ato2 import LADOS
from ato3 import VILA
def op(t, p, porque): return {"texto": t, "pontos": p, "porque": porque}
def girar(k, ops):
    m = max(ops, key=lambda o: o["pontos"]); r = [o for o in ops if o is not m]; a = k % len(ops)
    return r[:a] + [m] + r[a:]
SEM = [L("Siga as metas.", "Follow the goals.")] * 2
def prova(tema, dim, pts, x, ok, nao, ess=False):
    return {"tema": tema, "dimensao": dim, "essencial": ess, "pontos": pts, "enunciado": x["enunciado"], "lab": x, "porque_ok": ok, "porque_nao": nao}
def decide(k, tema, dim, enun, ops, ess=False):
    return {"tema": tema, "dimensao": dim, "essencial": ess, "enunciado": enun, "opcoes": girar(k, ops)}
br = lambda x, c=0: f"{x:,.{c}f}".replace(",", "_").replace(".", ",").replace("_", ".")
us = lambda x, c=0: f"{x:,.{c}f}"

def comunidade(k, id, nome, desc, itens, fica, sai, kwhmax, noite, tel, prio, quadro, reparo, plano, explica, rejeita):
    kw, hs = noite; e = round(kw * hs, 2)
    d = []
    # 1. o essencial
    d.append(prova(L("O que não pode faltar", "What can't fail"), "calculos", 10,
      lab(L(f"Deixe só o **essencial** e feche o mês em **{br(kwhmax)} kWh ou menos**", f"Keep only **essentials** and close the month at **{us(kwhmax)} kWh or less**"), "casa",
        {"titulo": nome, "nota": L("Marque o que continua ligado quando a linha cai.", "Tick what stays on when the line fails."), "itens": itens, "campos": [liga("i_" + i["id"], i["nome"], True) for i in itens]},
        [meta(L("O consumo essencial cabe no limite", "Essential use fits the limit"), ["kwh", "<=", kwhmax])] + [meta(L(f"{i['nome']['pt']}: continua", f"{i['nome']['en']}: stays on"), ["i_" + i["id"], "sim"]) for i in itens if i["id"] in fica],
        {"i_" + s: False for s in sai}, L("Só o essencial.", "Essentials only."), SEM),
      L("A lista essencial ficou curta e defensável.", "The essentials list is short and defensible."), L("Volte ao mundo 07: o essencial é o que machuca alguém se parar.", "Go back to world 07: essential is what hurts someone if it stops.")))
    # 2. a noite
    d.append(prova(L("A energia de uma falta", "The energy for one outage"), "calculos", 10,
      numero(L(f"O essencial puxa **{br(kw, 1)} kW** e a linha fica caída por **{hs} horas**. A bateria perde 10% ao entregar. Quantos kWh **guardados** são precisos?", f"Essentials draw **{us(kw, 1)} kW** and the line is down for **{hs} hours**. The battery loses 10% when delivering. How many **stored** kWh are needed?"), round(e / 0.9, 2),
        L(f"{br(kw, 1)} × {hs} ÷ 0,9 = {br(e / 0.9, 1)} kWh.", f"{us(kw, 1)} × {hs} ÷ 0.9 = {us(e / 0.9, 1)} kWh."), SEM, unidade="kWh", tolerancia=max(0.1, e * 0.015)),
      L(f"{br(kw, 1)} × {hs} = {br(e, 1)} kWh entregues, {br(e / 0.9, 1)} guardados.", f"{us(kw, 1)} × {hs} = {us(e, 1)} kWh delivered, {us(e / 0.9, 1)} stored."),
      L(f"Eram {br(e, 1)} kWh para entregar. Com 10% de perda, é preciso guardar mais: {br(e, 1)} ÷ 0,9 = {br(e / 0.9, 1)}.", f"It was {us(e, 1)} kWh to deliver. With a 10% loss you must store more: {us(e, 1)} ÷ 0.9 = {us(e / 0.9, 1)}.")))
    # 3. o telhado
    alvo, area, lado, n = tel; nl = {"leste": L("leste", "east"), "norte": L("norte", "north"), "oeste": L("oeste", "west")}[lado]
    d.append(prova(L("O telhado, com faixa", "The roof, with a range"), "calculos", 10,
      lab(L(f"Escolha o lado e as placas: **{br(alvo)} kWh ou mais no mês ruim**, em até **{area} m²**", f"Choose side and panels: **{us(alvo)} kWh or more in the poor month**, within **{area} m²**"), "telhado",
        {"titulo": L("O telhado disponível", "The available roof"), "n": 6, "wp": 550, "m2": 2.6, "lados": LADOS, "lado": "sul", "sombra": 0, "pr": 0.78, "hsp": {"bom": 5.5, "ruim": 4.0}, "margem": 0.1,
         "campos": [opc("lado", L("Lado do telhado", "Side of the roof"), "sul", [("sul", L("Sul (74%)", "South (74%)")), (lado, L(f"{nl['pt'].capitalize()} ({round(LADOS[lado] * 100)}%)", f"{nl['en'].capitalize()} ({round(LADOS[lado] * 100)}%)"))]), qtd("n", L("Placas", "Panels"), 6, 1, min=1, max=90, un=L("de 550 W", "of 550 W"))]},
        [meta(L(f"O mês ruim gera **{br(alvo)} kWh** ou mais", f"The poor month produces **{us(alvo)} kWh** or more"), ["ruim", ">=", alvo]), meta(L(f"Cabe em **{area} m²**", f"It fits in **{area} m²**"), ["area", "<=", area])],
        {"lado": lado, "n": n}, L("Dimensionado pelo mês ruim.", "Sized for the poor month."), SEM),
      L(f"{n} placas no lado {nl['pt']} atendem o mês ruim dentro da área.", f"{n} panels on the {nl['en']} side serve the poor month within the area."), L("Volte ao mundo 05: dimensione pelo mês ruim, no lado que recebe mais.", "Go back to world 05: size for the poor month, on the side that gets more sun.")))
    # 4. a fila
    d.append(prova(L("Quem fica, quem espera, quem sai", "Who stays, who waits, who goes"), "seguranca", 10,
      classificar(L("A linha caiu e pode demorar. O que acontece com cada carga?", "The line is down and may take a while. What happens to each load?"), [("f", L("Fica sempre", "Always stays")), ("e", L("Pode esperar", "Can wait")), ("s", L("Desliga já", "Off now"))], prio, L("Saúde e comunicação ficam; o que tem reserva própria espera; o conforto sai. Quem depende de um aparelho para viver nunca conta só com a bateria do prédio.", "Health and communication stay; what has its own reserve waits; comfort goes. Anyone who depends on a device to live should never rely on the building's battery alone."), SEM),
      L("Saúde e comunicação ficam, o que guarda frio ou água espera, o conforto sai.", "Health and communication stay, what stores cold or water waits, comfort goes."), L("Volte ao mundo 11: pergunte o que machuca alguém e o que tem reserva própria.", "Go back to world 11: ask what hurts someone and what has its own reserve.")))
    # 5. o quadro
    apa, sol = quadro; circ = [("a", L("Circuito A", "Circuit A"), 36, 32), ("b", L("Circuito B", "Circuit B"), 21, 20), ("c", L("Circuito C", "Circuit C"), 21, 16)]
    d.append(prova(L("Circuitos sem perigo", "Circuits without danger"), "seguranca", 10,
      lab(L("Na simulação, divida as cargas: **nada desarma**, sobra folga e **nenhum disjuntor maior que o fio**", "In the simulation, split the loads: **nothing trips**, there is spare room and **no breaker is larger than its wire**"), "quadro",
        {"titulo": L("O quadro que o profissional vai revisar", "The panel the professional will review"), "nota": L("Esta divisão é um pedido. Fio, disjuntor, DR e aterramento quem define e assina é o profissional habilitado.", "This split is a request. The qualified professional defines and signs off wire, breaker, RCD and earthing."),
         "circuitos": [{"id": i, "nome": r, "fio": f, "disj": dj} for i, r, f, dj in circ], "aparelhos": [{"id": i, "nome": r, "w": w, "v": 220, "c": "b"} for i, r, w in apa],
         "campos": [opc("d_b", L("Disjuntor do circuito B", "Circuit B breaker"), 20, [(20, "20 A"), (40, "40 A")])] + [opc("c_" + i, L(f"{r['pt']} ({br(w)} W)", f"{r['en']} ({us(w)} W)"), "b", [(c, cn) for c, cn, _, _ in circ]) for i, r, w in apa]},
        [meta(L("Nenhum circuito desarma", "No circuit trips"), ["desarmes", "=", 0]), meta(L("Nenhum disjuntor maior do que o fio aguenta", "No breaker larger than its wire can take"), ["perigo", "nao"]), meta(L("Folga: o circuito mais cheio usa **85%** ou menos", "Spare room: the fullest circuit uses **85%** or less"), ["uso", "<=", 85])],
        sol, L("Cargas divididas.", "Loads split."), SEM),
      L("Cargas pesadas separadas e disjuntores do tamanho do fio.", "Heavy loads apart and breakers sized to the wire."), L("Volte aos mundos 03 e 04: some W ÷ V por circuito e nunca aumente o disjuntor.", "Go back to worlds 03 and 04: add W ÷ V per circuit and never fit a larger breaker."), True))
    # 6. a linha em reparo
    d.append(decide(k, L("Gente no poste", "People up the pole"), "seguranca", reparo[0], reparo[1], True))
    # 7. três dias
    c, custo, solp = plano
    d.append(prova(L("Três dias de teste", "Three test days"), "dias", 25,
      lab(L(f"Prove o plano no dia comum, no nublado e com a linha caída, com até **R$ {br(custo / 1000)} mil**", f"Prove the plan on the ordinary day, the cloudy one and with the line down, for up to **R$ {us(custo)}**"), "plano",
        {"titulo": L("O sistema da comunidade", "The community's system"), "nota": L("Preços fictícios: R$ 4.000 por kWp e R$ 2.500 por kWh de bateria. Na queda, vale o pior horário de começo. O sistema tem inversor feito para funcionar sem a rede e chave que o separa da rua: placas comuns desligam.", "Made-up prices: R$ 4,000 per kWp and R$ 2,500 per kWh of battery. In the outage, the worst starting time counts. The system has an inverter made to run without the grid and a switch separating it from the street: ordinary panels shut down."), "hsp": 5, "pr": 0.78, "precoKwp": 4000, "precoBat": 2500, "usaDe": 17, "usaAte": 23, "hora": 19, **c,
         "campos": [qtd("kwp", L("Placas", "Panels"), 6, 2, min=0, max=60, un="kWp"), qtd("bat", L("Bateria", "Battery"), 0, 2, min=0, max=60, un="kWh"), qtd("reserva", L("Reserva para falha", "Reserve for outages"), 10, 10, min=10, max=90, un="%"), liga("cortar", L("Na queda, desligar o que não é essencial", "In an outage, turn off what isn't essential"))]},
        [meta(L("Nenhuma falta no essencial, nos três dias", "Nothing essential missing on all three days"), ["faltaEss", "<=", 0.005]), meta(L(f"Custo de até **R$ {br(custo / 1000)} mil**", f"Cost up to **R$ {us(custo)}**"), ["custo", "<=", custo])], solp, L("O essencial atravessa os três dias.", "Essentials get through all three days."), SEM),
      L("O essencial atravessa os três dias dentro da verba.", "Essentials get through all three days within budget."), L("Volte aos mundos 11 e 12: corte o que não é essencial, guarde reserva e veja se sobra sol para encher a bateria.", "Go back to worlds 11 and 12: cut what isn't essential, keep a reserve and check there's surplus sun to fill the battery."), True))
    d.append(decide(k + 1, L("Explicar aos moradores", "Explaining to residents"), "explicacao", *explica))
    d.append(decide(k + 2, L("O que ficou de fora", "What was left out"), "explicacao", *rejeita))
    return {"id": id, "nome": nome, "desc": desc, "decisoes": d}

def dias(queda, nome, nub=0.2):  # queda: lista de horas fixas, ou (duração, começos possíveis)
    return [{"id": "comum", "nome": L("Dia comum", "Ordinary day"), "clima": 1}, {"id": "nublado", "nome": L("Nublado", "Cloudy"), "clima": nub}, {"id": "queda", "nome": nome, "clima": 0.5, **({"dur": queda[0], "inicios": queda[1]} if isinstance(queda, tuple) else {"queda": queda})}]
esc = lambda e: [round(x * e, 2) for x in VILA]
I = lambda id, pt, en, w, h, des: {"id": id, "nome": L(pt, en), "w": w, "h": h, "des": des}

COM = [
 comunidade(0, "vila", L("A vila à beira do rio", "The riverside village"), L("Posto, bomba, mercado e 40 casas. A linha cai no começo da noite.", "Clinic, pump, market and 40 homes. The line fails in the early evening."),
  [I("vac", "Geladeira de vacinas", "Vaccine fridge", 150, 24, "vacina"), I("rad", "Rádio e telefone", "Radio and phone", 100, 24, "radio"), I("bom", "Bomba d'água", "Water pump", 750, 6, "bomba"), I("luz", "Luz do posto e da rua", "Clinic and street lights", 600, 10, "luz"), I("ar", "Ar da recepção", "Reception air conditioner", 1200, 8, "ar"), I("let", "Letreiro da praça", "Sign in the square", 300, 12, "letreiro")],
  ("vac", "rad", "bom", "luz"), ("ar", "let"), 500, (1.5, 6), (900, 60, "leste", 21),
  [(L("Geladeira de vacinas", "Vaccine fridge"), "f"), (L("Bomba, com a caixa cheia", "Pump, with a full tank"), "e"), (L("Letreiro da praça", "Sign in the square"), "s"), (L("Rádio e telefone", "Radio and phone"), "f"), (L("Ar-condicionado das lojas", "Shops' air conditioning"), "s")],
  ([("bom", L("Bomba d'água", "Water pump"), 2200), ("gel", L("Câmara fria do mercado", "Market cold room"), 3300), ("for", L("Forno da padaria", "Bakery oven"), 4400), ("luz", L("Luzes e tomadas", "Lights and sockets"), 700)], {"c_for": "a", "c_gel": "b", "c_bom": "c", "c_luz": "c"}),
  (L("Há equipe no poste e o mercado quer ligar o gerador **numa tomada**. Qual é a ordem para a vila?", "There's a crew up the pole and the market wants to plug a generator **into a socket**. What's the instruction for the village?"),
   [op(L("Ligar só se todos desligarem o disjuntor geral antes", "Only if everyone switches off their main breaker first"), 0, L("Depende de ninguém esquecer. Quem paga o esquecimento está no poste.", "It relies on nobody forgetting. The person up the pole pays for a slip.")),
    op(L("Proibido: só com chave de transferência aprovada", "Forbidden: only with an approved transfer switch"), 10, L("A chave torna o erro impossível. Até lá, o freezer liga direto no gerador, ao ar livre.", "The switch makes the mistake impossible. Until then, the freezer plugs straight into the generator, outdoors.")),
    op(L("Ligar com potência baixa, para não alcançar a rua", "Run it at low power so it doesn't reach the street"), 0, L("O transformador eleva a tensão mesmo com pouca potência.", "The transformer steps up the voltage even at low power."))]),
  ({"essencial": [1.5] * 24, "base": esc(1), "pot": 6, "dias": dias((6, [17, 18, 19, 20]), L("Linha caída por 6 h, à noite", "Line down for 6 h, evening"))}, 155000, {"kwp": 28, "bat": 14, "reserva": 80, "cortar": True}),
  (L("Qual frase abre a sua fala na praça?", "Which sentence opens your talk in the square?"),
   [op(L("“Posto e água seguem por 6 horas sem a linha.”", "“Clinic and water carry on for 6 hours without the line.”"), 8, L("Serviço, número e limite.", "Service, figure and limit.")),
    op(L("“A vila agora é independente e nunca mais apaga.”", "“The village is now independent and will never go dark.”"), 0, L("Falso: são 6 horas, só para o essencial.", "False: it's 6 hours, for essentials only.")),
    op(L("“Instalamos 28 kWp com bateria de 14 kWh úteis.”", "“We installed 28 kWp with a 14 kWh usable battery.”"), 3, L("São números, mas a praça não sabe o que mudam. E os 14 kWh não são todos úteis.", "They're figures, but the square can't tell what they change. And not all 14 kWh are usable."))]),
  (L("Como registrar a alternativa rejeitada, “tudo em placas, sem bateria”?", "How do you record the rejected alternative, “all panels, no battery”?"),
   [op(L("Não citar, para ninguém reabrir a discussão", "Don't mention it, so nobody reopens the debate"), 0, L("Sem registro, a dúvida volta sem resposta.", "With no record, the doubt returns unanswered.")),
    op(L("“Era pior.”", "“It was worse.”"), 2, L("Pior em quê? Falta o critério.", "Worse in what? The criterion is missing.")),
    op(L("“Mais energia no mês, mas às 18 h o posto apagava.”", "“More energy a month, but the clinic went dark at 6 pm.”"), 7, L("Diz a vantagem dela e em qual critério caiu.", "It states its advantage and which criterion it failed."))])),
 comunidade(1, "escola", L("A escola do campo", "The rural school"), L("Aulas de dia, merenda e computadores. A linha cai no horário das aulas.", "Daytime classes, school meals and computers. The line fails during class hours."),
  [I("fre", "Freezer da merenda", "School meals freezer", 200, 24, "gela"), I("luz", "Luz das salas", "Classroom lights", 400, 9, "luz"), I("net", "Internet e telefone", "Internet and phone", 50, 24, "radio"), I("bom", "Bomba d'água", "Water pump", 500, 3, "bomba"), I("ar", "Ar-condicionado", "Air conditioning", 2400, 6, "ar"), I("pro", "Projetores", "Projectors", 600, 5, "tv")],
  ("fre", "luz", "net", "bom"), ("ar", "pro"), 340, (1.0, 8), (450, 30, "norte", 9),
  [(L("Freezer da merenda, fechado", "Meals freezer, kept shut"), "e"), (L("Telefone da secretaria", "Office phone"), "f"), (L("Ar-condicionado", "Air conditioning"), "s"), (L("Luz da escada sem janela", "Light on the windowless stairs"), "f"), (L("Projetores", "Projectors"), "s")],
  ([("ar", L("Ar-condicionado", "Air conditioning"), 4400), ("cop", L("Fogão elétrico da merenda", "School kitchen cooker"), 3520), ("com", L("Sala de computadores", "Computer room"), 1760), ("luz", L("Luzes", "Lights"), 880)], {"c_ar": "a", "c_cop": "b", "c_com": "c", "c_luz": "c"}),
  (L("Durante o conserto da linha, os painéis da escola **pararam** em pleno sol. A diretora quer religar. O que você orienta?", "While the line is being repaired, the school's panels **stopped** in full sun. The head wants them back on. What do you advise?"),
   [op(L("Retirar a proteção do inversor até acabar a aula", "Remove the inverter's protection until class ends"), 0, L("Energizaria a linha com gente trabalhando nela.", "It would energise the line with people working on it.")),
    op(L("Deixar parado: ele protege quem conserta a linha", "Leave it off: it protects those repairing the line"), 10, L("É o anti-ilhamento funcionando. O essencial segue pela bateria, separada da rede.", "That's anti-islanding at work. Essentials run on the battery, separated from the grid.")),
    op(L("Ligar o inversor a uma tomada de outro circuito", "Connect the inverter to a socket on another circuit"), 0, L("O caminho até a rua é o mesmo.", "The path to the street is the same."))]),
  ({"essencial": [0.3] * 7 + [1.0] * 10 + [0.3] * 7, "base": esc(0.6), "pot": 4, "hora": 10, "dias": dias([8, 9, 10, 11, 12, 13, 14, 15], L("Linha caída a aula toda, 8 às 16 h", "Line down all school day, 8 am to 4 pm"))}, 45000, {"kwp": 8, "bat": 2, "reserva": 30, "cortar": True}),
  (L("O que escrever no bilhete para as famílias?", "What do you write in the note to families?"),
   [op(L("“Se faltar luz de manhã, a aula continua, sem o ar.”", "“If power fails in the morning, class goes on, without the air conditioning.”"), 8, L("O que continua e o que não continua.", "What carries on and what doesn't.")),
    op(L("“A escola tem o sistema de energia mais moderno do país.”", "“The school has the country's most modern energy system.”"), 0, L("Propaganda sem prova e sem utilidade para a família.", "Advertising with no proof and no use to families.")),
    op(L("“Informamos a instalação de geração distribuída de 8 kWp.”", "“We hereby announce an 8 kWp distributed generation system.”"), 3, L("Verdade, em língua de projeto.", "True, in engineers' language."))]),
  (L("Por que o plano ficou com **bateria pequena**?", "Why did the plan end up with a **small battery**?"),
   [op(L("“Porque bateria é uma tecnologia que não funciona.”", "“Because batteries are a technology that doesn't work.”"), 0, L("Funciona; só não era o que faltava aqui.", "They work; it just wasn't what was missing here.")),
    op(L("“A falta é de dia: o sol atende, e bateria maior sobra.”", "“Outages are by day: the sun serves, and a larger battery is idle.”"), 7, L("Liga a escolha ao relógio da escola.", "It ties the choice to the school's clock.")),
    op(L("“Porque a verba acabou antes de comprar a maior.”", "“Because the money ran out before buying the larger one.”"), 2, L("Verba conta, mas o motivo técnico é outro.", "Budget matters, but the technical reason is different."))])),
 comunidade(2, "sitio", L("O sítio no fim da linha", "The farm at the end of the line"), L("Criação de peixes, horta e uma casa. A linha cai à noite e demora a voltar.", "Fish farming, a vegetable garden and a house. The line fails at night and is slow to return."),
  [I("aer", "Aerador do tanque", "Pond aerator", 400, 24, "bomba"), I("gel", "Geladeira dos remédios", "Medicine fridge", 60, 24, "gela"), I("luz", "Luz e rádio", "Light and radio", 80, 8, "luz"), I("fer", "Ferramentas da oficina", "Workshop tools", 1500, 2, "ferro"), I("chu", "Chuveiro elétrico", "Electric shower", 5500, 0.5, "chuveiro")],
  ("aer", "gel", "luz"), ("fer", "chu"), 355, (0.6, 12), (550, 36, "oeste", 13),
  [(L("Aerador do tanque de peixes", "Fish pond aerator"), "f"), (L("Chuveiro elétrico", "Electric shower"), "s"), (L("Freezer cheio e fechado", "Full, closed freezer"), "e"), (L("Rádio", "Radio"), "f"), (L("Serra da oficina", "Workshop saw"), "s")],
  ([("chu", L("Chuveiro", "Shower"), 5500), ("bom", L("Bomba da horta", "Garden pump"), 2200), ("aer", L("Aeradores", "Aerators"), 700), ("ofi", L("Oficina", "Workshop"), 3300)], {"c_chu": "a", "c_ofi": "b", "c_bom": "c", "c_aer": "c", "d_b": 20}),
  (L("O fio da rua está **caído no pasto**, sem faísca, e o aerador parou. O que fazer primeiro?", "The street cable is **down in the pasture**, with no sparks, and the aerator has stopped. What comes first?"),
   [op(L("Tirar o fio com um galho seco e salvar os peixes", "Move the cable with a dry branch and save the fish"), 0, L("Fio quieto pode estar energizado. Um peixe não vale uma vida.", "A still cable may be live. A fish isn't worth a life.")),
    op(L("Afastar gente e animais e ligar para a distribuidora", "Keep people and animals away and call the distributor"), 10, L("Distância e telefone. O aerador segue pela bateria, longe dali.", "Distance and phone. The aerator runs on the battery, away from there.")),
    op(L("Ligar o gerador na tomada para testar se há energia", "Plug the generator into a socket to test for power"), 0, L("Energizaria o próprio fio caído.", "It would energise the fallen cable itself."))]),
  ({"essencial": [0.6] * 24, "base": esc(0.35), "pot": 3, "dias": dias((12, [17, 18, 19, 20]), L("Linha caída por 12 h, a noite toda", "Line down for 12 h, all night"))}, 80000, {"kwp": 12, "bat": 10, "reserva": 90, "cortar": True}),
  (L("Como explicar o plano a quem vai cuidar do sítio?", "How do you explain the plan to whoever will look after the farm?"),
   [op(L("“O aerador aguenta a noite; o chuveiro, não: não ligue.”", "“The aerator lasts the night; the shower doesn't: leave it off.”"), 8, L("Serviço, limite e ação numa frase.", "Service, limit and action in one sentence.")),
    op(L("“Está tudo automático, não precisa se preocupar.”", "“It's all automatic, there's no need to worry.”"), 0, L("Quem cuida precisa saber o limite.", "Whoever looks after it needs to know the limit.")),
    op(L("“A reserva é de 90% e a potência é de 3 kW.”", "“The reserve is 90% and the power is 3 kW.”"), 3, L("Certo, mas não diz o que fazer à noite.", "Correct, but it doesn't say what to do at night."))]),
  (L("O técnico sugeriu usar **toda a bateria** todas as noites para economizar. Como você registra a recusa?", "The technician suggested using **the whole battery** every night to save money. How do you record the refusal?"),
   [op(L("“Economizava, mas sem reserva os peixes morriam na queda.”", "“It saved money, but with no reserve the fish would die in an outage.”"), 7, L("Reconhece o ganho e mostra o critério que falhou.", "It admits the gain and shows the failed criterion.")),
    op(L("“Recusado, porque não confiamos no técnico da empresa.”", "“Refused, because we don't trust the company's technician.”"), 0, L("Ataca a pessoa, não a ideia.", "It attacks the person, not the idea.")),
    op(L("“Recusado, porque a bateria ia gastar mais depressa.”", "“Refused, because the battery would wear out faster.”"), 3, L("Também é verdade, mas o motivo decisivo é a reserva.", "Also true, but the deciding reason is the reserve."))])),
 comunidade(3, "condominio", L("O condomínio dos três blocos", "The three-block condominium"), L("120 famílias, elevador, bomba e uma moradora com aparelho de oxigênio.", "120 families, lifts, a pump and a resident on an oxygen machine."),
  [I("oxi", "Aparelho de oxigênio", "Oxygen machine", 350, 24, "vacina"), I("bom", "Bomba d'água", "Water pump", 1500, 5, "bomba"), I("luz", "Luz das escadas", "Stairway lights", 300, 12, "luz"), I("ele", "Um elevador de emergência", "One emergency lift", 4000, 2, "industria"), I("pis", "Aquecedor da piscina", "Pool heater", 6000, 5, "ar"), I("fac", "Fachada iluminada", "Façade lights", 800, 10, "letreiro")],
  ("oxi", "bom", "luz", "ele"), ("pis", "fac"), 840, (2.0, 4), (1500, 90, "norte", 30),
  [(L("Aparelho de oxigênio", "Oxygen machine"), "f"), (L("Bomba, com a caixa cheia", "Pump, with a full tank"), "e"), (L("Aquecedor da piscina", "Pool heater"), "s"), (L("Luz das escadas", "Stairway lights"), "f"), (L("Luzes da fachada", "Façade lights"), "s")],
  ([("bom", L("Bomba d'água", "Water pump"), 3300), ("por", L("Portões e câmeras", "Gates and cameras"), 700), ("aca", L("Academia", "Gym"), 4400), ("sal", L("Salão de festas", "Party room"), 2200)], {"c_aca": "a", "c_bom": "b", "c_sal": "c", "c_por": "c"}),
  (L("Faltou luz e há equipe na rua. Um morador quer alimentar o bloco pelo **carregador do carro**. O que decidir?", "The power is out and there's a crew in the street. A resident wants to feed the block through the **car charger**. What do you decide?"),
   [op(L("Autorizar por uma hora, com alguém vigiando a rua", "Allow it for one hour, with someone watching the street"), 0, L("Vigiar não impede a energia de subir ao poste.", "Watching doesn't stop power from going up the pole.")),
    op(L("Negar: sem chave de transferência, a rua energiza", "Refuse: with no transfer switch, the street goes live"), 10, L("Carro que alimenta prédio existe, com equipamento próprio, projeto e aprovação.", "Cars that feed buildings exist, with the right equipment, design and approval.")),
    op(L("Autorizar, porque o carro tem bateria e não gerador", "Allow it, because the car has a battery, not a generator"), 0, L("A fonte não importa: a linha energiza do mesmo jeito.", "The source doesn't matter: the line goes live all the same."))]),
  ({"essencial": [1] * 6 + [2] * 17 + [1], "base": esc(1.6), "pot": 8, "dias": dias((4, [17, 18, 19, 20]), L("Linha caída por 4 h, à noite", "Line down for 4 h, evening"))}, 200000, {"kwp": 40, "bat": 12, "reserva": 80, "cortar": True}),
  (L("O que diz o aviso do elevador?", "What does the notice in the lift say?"),
   [op(L("“Sem luz: um elevador, escadas e água por 4 horas.”", "“No power: one lift, stairs and water for 4 hours.”"), 8, L("O que funciona e até quando.", "What works and for how long.")),
    op(L("“Em caso de falta de luz, mantenha a calma e aguarde.”", "“In a power cut, keep calm and wait.”"), 3, L("Educado, mas não diz o que funciona.", "Polite, but it doesn't say what works.")),
    op(L("“Nosso prédio está protegido contra qualquer apagão.”", "“Our building is protected against any blackout.”"), 0, L("Qualquer, não: 4 horas, só o essencial.", "Not any: 4 hours, essentials only."))]),
  (L("Alguns queriam manter a **piscina aquecida** na falta. Como registrar?", "Some wanted to keep the **pool heated** during outages. How do you record it?"),
   [op(L("“Pedido negado pela administração do condomínio.”", "“Request denied by the condominium's management.”"), 2, L("Falta o porquê.", "The reason is missing.")),
    op(L("“6 kW de piscina acabariam com a bateria do oxigênio.”", "“6 kW of pool would drain the oxygen machine's battery.”"), 7, L("O número e quem pagaria por ele. E a moradora precisa também de reserva própria, como um cilindro, combinada com a equipe de saúde.", "The figure and who would pay for it. And the resident also needs their own backup, such as a cylinder, agreed with their health team.")),
    op(L("“Vamos estudar o assunto e avisar num outro momento.”", "“We'll look into it and let you know some other time.”"), 0, L("Já foi estudado: esconder a resposta gera desconfiança.", "It has been studied: hiding the answer breeds distrust."))])),
]
PROJETO = {"id": "projeto-final", "titulo": L("A vila acesa", "The village lit up"),
  "cenario": L("Uma comunidade pede um plano de energia: **proteger o essencial**, usar a geração local e atravessar o pico e uma falha da linha principal. Escolha a comunidade, faça as contas, teste em três dias e explique. O plano é seu.",
               "A community asks for an energy plan: **protect essentials**, use local generation and get through the peak and a main line failure. Choose the community, do the sums, test on three days and explain. The plan is yours."),
  "como": L("São **nove passos, sem dica**. Você passa com **75 de 100**, desde que nenhum passo **essencial** falhe: segurança não se compensa com outros acertos. No fim sai um relatório para baixar ou imprimir. É um estudo: instalação de verdade exige profissional habilitado.",
            "There are **nine steps, with no hints**. You pass with **75 out of 100**, as long as no **essential** step fails: safety isn't offset by other right answers. At the end you get a report to download or print. It's a study: a real installation needs a qualified professional."),
  "minimo": 75, "passos": 9, "comunidades": COM}
for c in COM:
    assert len(c["decisoes"]) == 9 and sum(d.get("pontos") or max(o["pontos"] for o in d["opcoes"]) for d in c["decisoes"]) == 100, c["id"]
