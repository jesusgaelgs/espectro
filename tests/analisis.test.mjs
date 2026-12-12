import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const page = readFileSync(new URL('../index.html', import.meta.url), 'utf8');
const code = page.split('<script>')[1].split('// WAV de 24')[0];
const wavCode = page.match(/function wav\([\s\S]*?\n}\n/)[0];
const { noID3, rateOf, analyze, verdict, padded, wav } =
  new Function(code + wavCode + 'return { noID3, rateOf, analyze, verdict, padded, wav };')();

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

// un corte de MP3 tapado con ruido por encima sigue siendo un corte
let seed = 1;
const noisy = tone(44100, 16000).map(v => v + 0.001 * ((seed = seed * 16807 % 2147483647) / 2147483647 - 0.5));
const hidden = analyze(noisy, 44100);
assert.ok(hidden.cutoff > 21000, 'el ruido llega arriba');
assert.ok(verdict(hidden.cutoff, 44100, hidden.cliff).startsWith('🔴'), `acantilado ${hidden.cliff}`);

// CD subido a 48 kHz: acantilado en 22 kHz
const up = analyze(tone(48000, 21900), 48000);
assert.ok(verdict(up.cutoff, 48000, up.cliff).includes('CD inflada'), `${up.cliff}`);
assert.ok(verdict(analyze(tone(48000, 23900), 48000).cutoff, 48000).startsWith('🟢'));

// 24 bits que en realidad son 16
assert.equal(padded([new Float32Array([0, 100 / 32768, -1])], 24), true);
assert.equal(padded([new Float32Array([0, 100 / 8388608])], 24), false);
assert.equal(padded([new Float32Array([0, 0.5])], 16), false);
assert.equal(padded([new Float32Array(4)], 24), false);

console.log('OK');
