// node music_render.mjs in.mid out.wav soundfont.sf2
import * as S from 'spessasynth_core'; import fs from 'fs';
const [mid, out, sf] = process.argv.slice(2), sr = 48000;
const ab = f => { const b = fs.readFileSync(f); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); };
const midi = S.BasicMIDI.fromArrayBuffer(ab(mid)), synth = new S.SpessaSynthProcessor(sr, { enableEventSystem: false });
synth.soundBankManager.addSoundBank(S.SoundBankLoader.fromArrayBuffer(ab(sf)), 'main'); await synth.processorInitialized;
const seq = new S.SpessaSynthSequencer(synth); seq.loadNewSongList([midi]); seq.loopCount = 0; seq.play();
const n = Math.ceil(sr * (midi.duration + 1.5)), L = new Float32Array(n), R = new Float32Array(n);
for (let i = 0; i < n; i += 128) { seq.processTick(); synth.process(L, R, i, Math.min(128, n - i)); }
fs.writeFileSync(out, new Uint8Array(S.audioToWav([L, R], sr)));
