// Confere a conta: os números do GDD, todas as bancadas (a posição inicial não passa, a solução passa) e o projeto final.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import { MODELOS, cumpre, inicial, kwh, corrente, contaLuz } from '../js/jogo/contas.js';
const perto = (a, b, m, tol = 0.0051) => assert.ok(Math.abs(a - b) < tol, `${m || ''}: ${a} ≠ ${b}`);
perto(kwh(5500, 0.5, 30), 82.5, 'chuveiro'); perto(corrente(5500, 220), 25, 'corrente');
perto(contaLuz({ kwh: 200, te: .35, tusd: .4, bandeira: 0, tributos: 25, cosip: 15, minimo: 30 }).total, 215, 'conta');
const C = JSON.parse(fs.readFileSync(new URL('../conteudo/jogo.json', import.meta.url)));
const labs = [];
for (const m of Object.values(C.missoes)) for (const e of [...m.etapas, m.transf]) if (e.tipo === 'lab') labs.push([m.id, e]);
for (const c of C.projeto?.comunidades || []) for (const d of c.decisoes) if (d.lab?.tipo === 'lab') labs.push([`projeto ${c.id || ''} · ${d.tema.pt}`, d.lab]);
let falhas = 0;
for (const [id, e] of labs) {
  const passa = v => { const o = MODELOS[e.modelo](e.cenario, v); return e.metas.filter(m => !cumpre(m.c, o)); };
  const ini = inicial(e.cenario), f0 = passa(ini), f1 = passa({ ...ini, ...e.solucao });
  if (!f0.length) { falhas++; console.error(`${id}: a posição inicial já passa`); }
  if (f1.length) { falhas++; console.error(`${id}: a solução não cumpre ${JSON.stringify(f1.map(m => m.c))}`, JSON.stringify(MODELOS[e.modelo](e.cenario, { ...ini, ...e.solucao }), (k, x) => (Array.isArray(x) && x.length > 8 ? '…' : typeof x === 'number' ? Math.round(x * 100) / 100 : x)).slice(0, 900)); }
  if (process.argv.includes('--ver')) console.log(id, JSON.stringify(MODELOS[e.modelo](e.cenario, { ...ini, ...e.solucao }), (k, x) => (Array.isArray(x) && x.length > 8 ? undefined : typeof x === 'number' ? Math.round(x * 100) / 100 : x)).slice(0, 700));
}
// a missão de referência do GDD: 300 kWh usados, 360 gerados, 108 na hora, 192 compensados, R$ 36,00 de Fio B
const ref = C.missoes.m06b?.etapas.find(e => e.tipo === 'lab');
if (ref) { const o = MODELOS.dia(ref.cenario, inicial(ref.cenario)); perto(o.mConsumo, 300, 'consumo', .6); perto(o.mGeracao, 360, 'geração', .6); perto(o.mDireto, 108, 'direto', .6); perto(o.compensada, 192, 'compensada', .6); perto(o.vFioB, 36, 'Fio B', .1); }
if (falhas) process.exit(1);
console.log(`contas ok: números do GDD e ${labs.length} bancadas.`);
