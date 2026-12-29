// Eel.grid: o único módulo de conta do jogo (GDD, seção 8). Missões, bancada, oficina livre e testes usam estas funções.
// Balanço de energia por hora (kW durante 1 h = kWh) e, no mundo 08, um modelo didático de frequência. Nada aqui dimensiona obra de verdade.
export const arred = (v, casas = 2) => { const f = 10 ** casas; return Math.round((v + Number.EPSILON * Math.sign(v)) * f) / f; };
export const kwh = (w, h, dias = 30) => w * h * dias / 1000;                 // potência × tempo
export const corrente = (w, volts) => w / volts;                             // A = W ÷ V
const soma = a => a.reduce((s, x) => s + x, 0);

// conta de luz em parcelas. O tributo é "por dentro": faz parte do valor sobre o qual é calculado, por isso divide por (1 − alíquota)
export function contaLuz({ kwh: k, te, tusd, bandeira = 0, tributos = 0, cosip = 0, minimo = 0 }) {
  const faturado = Math.max(k, minimo), energia = faturado * te, rede = faturado * tusd, vBandeira = faturado / 100 * bandeira, base = energia + rede + vBandeira;
  const vTributos = base / (1 - tributos / 100) - base;
  return { faturado, energia, rede, vBandeira, vTributos, cosip, total: base + vTributos + cosip };
}
// geração distribuída no mês: o que foi usado na hora não passa pelo medidor; o resto vai, volta e paga parte do Fio B
export function trocas({ consumo, geracao, direto, fioB = 0, pct = 0 }) {
  const injetada = geracao - direto, buscada = consumo - direto, compensada = Math.min(injetada, buscada);
  return { injetada, buscada, compensada, credito: injetada - compensada, pagaCheia: buscada - compensada, vFioB: compensada * fioB * pct / 100 };
}
// forma do sol num dia sem nuvem: zero à noite, topo ao meio-dia; a soma das 24 horas vale 1
const FORMA = (() => { const f = Array.from({ length: 24 }, (_, h) => (h >= 6 && h < 18 ? Math.sin(Math.PI * (h + .5 - 6) / 12) ** 1.4 : 0)), t = soma(f); return f.map(x => x / t); })();
export const solDoDia = total => FORMA.map(x => x * total);
const naJanela = (h, de, ate) => (de == null || ate == null ? true : de <= ate ? h >= de && h < ate : h >= de || h < ate);

// um dia de 24 horas: cargas, sol, bateria, rede e regras
export function simular(c, v) {
  const N = 24, ess = Array.from({ length: N }, (_, h) => (c.essencial?.[h] || 0) * (c.escala || 1)), conf = Array.from({ length: N }, (_, h) => (c.base?.[h] || 0) * (c.escala || 1));
  for (const m of c.moveis || []) {
    if (v[`i_${m.id}`] === false) continue;
    const ini = v[`m_${m.id}`] ?? m.ini; for (let k = 0; k < m.dur; k++) (m.essencial ? ess : conf)[(ini + k) % N] += m.kw;
  }
  const corte = v.corte || 0; // % que se consegue economizar do conforto nas horas de pico, com troca de aparelho ou aviso
  if (corte) for (const h of c.horasPico || []) conf[h] *= 1 - corte / 100;
  const sol = solDoDia((v.kwp ?? c.kwp ?? 0) * (c.hsp ?? 5) * (c.pr ?? .78) * (v.clima ?? c.clima ?? 1));
  const cap = v.bat ?? c.bat ?? 0, pot = v.pot ?? c.pot ?? cap / 2, ef = c.ef ?? .9, res = (v.reserva ?? c.reserva ?? 10) / 100 * cap, fundo = (c.fundo ?? 10) / 100 * cap;
  const queda = new Set((v.semRede ?? c.semRede) ? Array.from({ length: N }, (_, h) => h) : c.queda || []), de = v.usaDe ?? c.usaDe, ate = v.usaAte ?? c.usaAte;
  const o = { carga: [], ess, conf, sol, direto: [], importa: [], exporta: [], guarda: [], usa: [], soc: [], falta: [], faltaEss: [], perdido: [] };
  let soc = (c.soc0 ?? 10) / 100 * cap;
  // a primeira volta só deixa a bateria no nível de rotina. Se a queda atravessa a meia-noite, ela é seguida de verdade: a noite de um dia emenda na madrugada do outro, sem sol no meio
  const vira = queda.size < N && queda.has(23) && queda.has(0) && !c.umDiaSo; let q0 = N; if (vira) { q0 = 23; while (queda.has(q0 - 1)) q0--; }
  for (let volta = c.umDiaSo ? 1 : 0; volta < (vira ? 3 : 2); volta++) for (let h = 0; h < N; h++) {
    if (vira && volta === 2 && h >= q0) break;
    const ilha = queda.has(h) && (vira ? volta === 2 || (volta === 1 && h >= q0) : volta === 1), conforto = ilha && v.cortar ? 0 : conf[h], carga = ess[h] + conforto, direto = Math.min(carga, sol[h]);
    let sobra = sol[h] - direto, falta = carga - direto, guarda = 0, usa = 0, importa = 0;
    if (sobra > 0) { guarda = Math.max(0, Math.min(sobra, pot, (cap - soc) / ef)); soc += guarda * ef; sobra -= guarda; }
    else if (ilha || naJanela(h, de, ate)) { const piso = ilha ? fundo : res; usa = Math.max(0, Math.min(falta - (ilha ? 0 : v.limite ?? 0), pot, soc - piso)); soc -= usa; falta -= usa; }
    if (!ilha && v.carrega > 0 && h < 5) { const x = Math.max(0, Math.min(pot - guarda, (v.carrega / 100 * cap - soc) / ef)); soc += x * ef; importa += x; guarda += x; }
    let faltou = 0; if (ilha) faltou = falta; else importa += falta;
    if (volta && (!vira || volta === 2 || h >= q0)) {
      o.carga[h] = carga; o.direto[h] = direto; o.importa[h] = importa; o.exporta[h] = ilha ? 0 : sobra; o.perdido[h] = ilha ? sobra : 0; o.guarda[h] = guarda; o.usa[h] = usa; o.soc[h] = soc;
      o.falta[h] = faltou; o.faltaEss[h] = carga > 0 ? faltou * ess[h] / carga : 0; // sem separar as cargas, a falta atinge todo mundo na mesma proporção
    }
  }
  Object.assign(o, { cap, pot, queda, kCarga: soma(o.carga), kSol: soma(sol), kDireto: soma(o.direto), kImporta: soma(o.importa), kExporta: soma(o.exporta), kUsa: soma(o.usa), kFalta: soma(o.falta), kFaltaEss: soma(o.faltaEss), kPerdido: soma(o.perdido) });
  o.pico = Math.max(...o.importa); o.hPico = o.importa.indexOf(o.pico); o.picoNoite = Math.max(...o.importa.slice(17, 23)); o.auto = o.kSol ? o.kDireto / o.kSol * 100 : 0; o.horasEssFalta = o.faltaEss.filter(x => x > 1e-6).length;
  o.socMin = cap ? Math.min(...o.soc) / cap * 100 : 0; o.socFim = cap ? o.soc[23] / cap * 100 : 0;
  const t = c.tarifa; o.custo = t == null ? 0 : typeof t === 'number' ? o.kImporta * t : soma(o.importa.map((x, h) => x * (t.horas.includes(h) ? t.ponta : t.fora)));
  if (c.fioB) { const m = trocas({ consumo: o.kCarga * 30, geracao: o.kSol * 30, direto: (o.kDireto + o.kUsa) * 30, fioB: c.fioB, pct: v.pctFioB ?? c.pctFioB }); Object.assign(o, m, { mConsumo: o.kCarga * 30, mGeracao: o.kSol * 30, mDireto: o.kDireto * 30 }); }
  return o;
}

// ---------- modelos da bancada: (cenario, valores) -> saídas ----------
export const MODELOS = {
  // casa: itens {id, w, h, dias?}; campos h_<id> (horas), w_<id> (potência, ao trocar o aparelho), i_<id> (está na conta?)
  casa(c, v) {
    const o = { ...v, kwh: 0, linhas: [] };
    for (const it of c.itens) {
      const liga = v[`i_${it.id}`] !== false, w = v[`w_${it.id}`] ?? it.w, h = v[`h_${it.id}`] ?? it.h, k = liga ? kwh(w * (it.fator ?? 1), h, it.dias ?? 30) : 0;
      o[`k_${it.id}`] = k; o.kwh += k; o.linhas.push({ ...it, w, h, k });
    }
    o.reais = o.kwh * (c.tarifa || 0); o.trocas = (c.campos || []).filter(k => k.tipo === 'opc' && v[k.id] !== k.ini).length; o.maior = o.linhas.reduce((m, l) => (l.k > m.k ? l : m)).id; return o;
  },
  conta(c, v) { const p = { ...c.base, ...v }, o = contaLuz(p); return { ...p, ...o, dif: c.antes ? o.total - contaLuz({ ...c.base, ...c.antes }).total : 0, erro: c.papel ? Math.abs(o.total - c.papel) : 0 }; },
  // proteção: para cada acidente simulado, quem interrompe? O disjuntor só protege o fio se for do tamanho dele
  protecao(c, v) {
    const o = { ...v, cobertos: 0, perigo: false }, fio = c.fio ?? 20, disj = v.disjA ?? c.disjA ?? 20, ligado = k => (v[`i_${k}`] ?? c[k]) === true;
    o.perigo = ligado('disj') && disj > fio;
    o.casos = c.acidentes.map(a => {
      const quem = a.id === 'curto' ? (ligado('disj') ? 'disj' : null) : a.id === 'sobrecarga' ? (ligado('disj') && a.amp > disj ? 'disj' : null) : a.id === 'surto' ? (ligado('dps') && ligado('terra') ? 'dps' : null)
        : a.id === 'toque' ? (ligado('dr') ? 'dr' : null) : a.id === 'carcaca' ? (ligado('dr') ? 'dr' : null) : null;
      // carcaça energizada: com terra, a corrente de fuga já existe antes de alguém encostar e o DR age sozinho; sem terra, só quando alguém encosta
      const cedo = a.id === 'carcaca' && quem === 'dr' && ligado('terra'); if (quem) o.cobertos++; if (a.id === 'carcaca') o.semToque = cedo;
      o[`q_${a.id}`] = quem || 'ninguem'; return { ...a, quem, cedo };
    });
    o.pecas = ['disj', 'dr', 'dps', 'terra'].filter(ligado).length; return o;
  },
  // quadro: aparelhos {id, w, v}; c_<id> = circuito; d_<circuito> = disjuntor (A); fio = o que o fio aguenta (A)
  quadro(c, v) {
    const o = { ...v, desarmes: 0, perigo: false, uso: 0, soltos: 0 };
    o.circ = c.circuitos.map(k => {
      const apa = c.aparelhos.filter(a => v[`i_${a.id}`] !== false && (v[`c_${a.id}`] ?? a.c) === k.id), a = soma(apa.map(x => corrente(x.w, x.v))), d = v[`d_${k.id}`] ?? k.disj;
      const estado = d > k.fio ? 'perigo' : a > d ? 'desarma' : 'ok'; if (estado === 'desarma') o.desarmes++; if (estado === 'perigo') o.perigo = true;
      o[`a_${k.id}`] = a; o[`n_${k.id}`] = apa.length; o.uso = Math.max(o.uso, a / d * 100); return { ...k, disj: d, a, apa, estado };
    });
    o.soltos = c.aparelhos.filter(a => (v[`c_${a.id}`] ?? a.c) === '').length; return o;
  },
  // telhado: placas × potência × sol do mês × perdas. A resposta é uma faixa (± margem), nunca um número só
  telhado(c, v) {
    const o = { ...v }, n = v.n ?? c.n, lado = v.lado ?? c.lado, sombra = v.sombra ?? c.sombra ?? 0, m = c.margem ?? .1;
    o.kwp = n * c.wp / 1000; o.area = n * c.m2; o.fator = c.lados[lado] * (1 - sombra / 100) * c.pr;
    const mes = hsp => o.kwp * hsp * o.fator * 30; o.bom = mes(c.hsp.bom); o.ruim = mes(c.hsp.ruim); o.diaBom = o.bom / 30; o.diaRuim = o.ruim / 30;
    o.min = o.ruim * (1 - m); o.max = o.bom * (1 + m); if (c.consumo) o.cobre = o.min / c.consumo * 100; return o;
  },
  dia(c, v) { const o = simular(c, v); return { ...v, ...o, dBat: v.bat ?? 0 }; },
  // plano: o mesmo sistema em vários dias (comum, nublado, linha caída); o pior caso decide
  plano(c, v) {
    const o = { ...v }; // d.inicios + d.dur: ninguém escolhe a hora da queda, então o plano é testado em cada começo possível e fica o pior
    const roda = d => { const r = q => simular({ ...c, ...d, ...(q == null ? {} : { queda: Array.from({ length: d.dur }, (_, k) => (q + k) % 24) }) }, v); if (!d.inicios) return { ...d, r: r() }; return d.inicios.map(q => ({ ...d, ini: q, r: r(q) })).reduce((a, b) => (b.r.kFaltaEss > a.r.kFaltaEss + 1e-6 ? b : a)); };
    o.dias = c.dias.map(roda);
    o.faltaEss = Math.max(...o.dias.map(d => d.r.kFaltaEss)); o.falta = Math.max(...o.dias.map(d => d.r.kFalta)); o.pico = Math.max(...o.dias.map(d => d.r.pico)); o.picoNoite = Math.max(...o.dias.map(d => d.r.picoNoite));
    o.daRede = o.dias[0].r.kImporta / o.dias[0].r.kCarga * 100; o.custo = (v.kwp ?? c.kwp ?? 0) * (c.precoKwp || 0) + (v.bat ?? c.bat ?? 0) * (c.precoBat || 0); return o;
  },
  // bateria: energia (kWh) e potência (kW) são duas contas separadas
  bateria(c, v) {
    const o = { ...v }, ligadas = c.cargas.filter(k => v[`i_${k.id}`] !== false);
    o.precisa = soma(ligadas.map(k => k.w * k.h / 1000)); o.pico = soma(ligadas.map(k => k.partida ?? k.w)) / 1000; o.media = c.horas ? o.precisa / c.horas : 0;
    o.util = v.kwh * (v.prof ?? c.prof) / 100 * (c.ef ?? .95); o.folga = (o.util / o.precisa - 1) * 100; o.dura = o.media ? o.util / o.media : 0; o.potOk = v.kw >= o.pico - 1e-9;
    if (c.ciclos) { o.ciclos = c.ciclos[v.prof] ?? null; o.anos = o.ciclos ? o.ciclos / 365 : null; } return o;
  },
  // equilíbrio: 60 segundos depois que a nuvem cobre os painéis. A frequência cai enquanto falta potência; a inércia só compra tempo
  equilibrio(c, v) {
    const dt = .1, S = c.carga, H = v.inercia ?? c.inercia ?? 4, perda = c.perda, bat = v.bat ?? 0, dem = v.dem ?? 0, desp = v.desp ?? 0, lim = c.limite ?? 58.5, f0 = 60; let f = f0, g = 0, b = 0, d = 0;
    const o = { ...v, f: [f0], tm: [0], fmin: f0, limite: lim, caiu: null };
    for (let i = 1; i <= 600; i++) {
      const tt = i * dt, cai = perda * Math.min(1, Math.max(0, tt - 2) / (c.rampa ?? 10)), pede = Math.max(0, cai + (f0 - f) * S * .06);
      b = Math.min(bat, Math.max(0, pede - g - d)); if (f < 59.8 && d < dem) d = Math.min(dem, d + dem * dt / 2); // bateria responde na hora; quem combinou desligar leva 2 s
      g = Math.max(0, Math.min(desp, g + Math.max(-1, Math.min((c.rampaDesp ?? 1.2) * dt, pede - g - d)))); // gerador sobe devagar e vai devolvendo a bateria
      f += f0 * (g + b + d - cai) / (2 * H * S) * dt; o.fmin = Math.min(o.fmin, f); if (i % 5 === 0) { o.f.push(f); o.tm.push(tt); }
      if (f < lim) { o.caiu = tt; o.f.push(f); o.tm.push(tt); break; } // abaixo do limite, a proteção desliga parte da vila: a simulação para aqui
    }
    o.ffim = f; o.g = g; o.b = b; o.d = d; o.resposta = bat + dem + desp; o.seguro = o.caiu == null && Math.abs(o.ffim - 60) < .12; return o;
  },
  // previsão: cada método tenta adivinhar os dias que já aconteceram; o erro médio diz qual merece confiança
  previsao(c, v) {
    const o = { ...v }, s = c.serie, ini = s.length - c.teste, prev = { ontem: i => s[i - 1], media: i => soma(s.slice(i - 7, i)) / 7, semana: i => s[i - 7] };
    const erro = k => soma(Array.from({ length: c.teste }, (_, j) => Math.abs(prev[k](ini + j) - s[ini + j]))) / c.teste;
    for (const k of ['ontem', 'media', 'semana']) o[`e_${k}`] = erro(k);
    o.metodo = v.metodo; o.dias = Array.from({ length: c.teste }, (_, j) => ({ i: ini + j, real: s[ini + j], prev: v.metodo ? prev[v.metodo](ini + j) : NaN }));
    o.erro = v.metodo ? o[`e_${v.metodo}`] : Infinity; o.melhor = ['ontem', 'media', 'semana'].reduce((a, k) => (o[`e_${k}`] < o[`e_${a}`] ? k : a)); return o;
  },
};
const EPS = 1e-6;
// meta = [saída, operador, valor]
export function cumpre(m, o) {
  const [k, op, a, b] = m, x = o[k];
  if (typeof x === 'number' && !Number.isFinite(x)) return false;
  const v = typeof x === 'number' ? arred(x, 2) : x;
  return op === '>=' ? v >= a - EPS : op === '<=' ? v <= a + EPS : op === '=' ? v === a : op === 'entre' ? v >= a - EPS && v <= b + EPS : op === 'sim' ? !!x : op === 'nao' ? !x : false;
}
export const inicial = c => Object.fromEntries(c.campos.map(k => [k.id, k.ini]));
