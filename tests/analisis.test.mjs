import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const page = readFileSync(new URL('../index.html', import.meta.url), 'utf8');
const code = page.split('<script>')[1].split('// WAV de 24')[0];
const wavCode = page.match(/function wav\([\s\S]*?\n}\n/)[0];
const { noID3, rateOf, analyze, verdict, wav } =
  new Function(code + wavCode + 'return { noID3, rateOf, analyze, verdict, wav };')();

// señal con contenido parejo desde 100 Hz hasta `top`
function tone(rate, top) {
  const x = new Float32Array(rate / 2);
  for (let f = 100, k = 0; f <= top; f += 20, k++) {
    const w = 2 * Math.PI * f / rate, phase = k * k; // fases dispersas para no saturar
    for (let i = 0; i < x.length; i++) x[i] += 0.002 * Math.sin(w * i + phase);
  }
  return x;
}

const check = (rate, top, icon) => {
  const { cutoff } = analyze(tone(rate, top), rate);
  assert.ok(Math.abs(cutoff - top) < 300, `corte ${cutoff}, esperado ${top}`);
  assert.ok(verdict(cutoff, rate).startsWith(icon), `${top} Hz a ${rate}: ${verdict(cutoff, rate)}`);
};
check(44100, 16000, '🔴');
check(44100, 20200, '🟡');
check(44100, 21900, '🟢');
check(96000, 22000, '🟡'); // CD inflado
check(96000, 40000, '🟢');
assert.equal(analyze(new Float32Array(44100), 44100).cutoff, 0);

const file = wav([new Float32Array([0, 0.5, -1])], 96000);
assert.equal(rateOf(file), 96000);
assert.equal(file.byteLength, 44 + 9 + 1);

const tagged = new Uint8Array([0x49, 0x44, 0x33, 4, 0, 0, 0, 0, 0, 2, 0, 0, 0x66, 0x4c, 0x61, 0x43, 0, 0]);
assert.equal(new Uint8Array(noID3(tagged.buffer))[0], 0x66);

console.log('OK');
