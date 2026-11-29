// SPDX-License-Identifier: GPL-3.0-only
// Christmas mode (firmware/src/kid.c, KID_XMAS; DEVELOPING.md) in the browser build, in Node.
//   node web/emu/xmas_test.mjs build/emu/felucca.wasm [OUT_DIR]
// Checks: it starts in FOLLOW on its own screen (no friend, no sky), the next note's key is lit on the screen's keys in
// its colour, a wrong key changes nothing, SELECT turns to the next and the song before, ALGORITHM sets the level (1 to
// 4, no further), and every song plays through to its end with each key lit in turn, then a cheer. With OUT_DIR, a
// screenshot of each step (.ppm).
import fs from "fs";

const wasmPath = process.argv[2] || "build/emu/felucca.wasm", outDir = process.argv[3];
const EN = { SELECT: 0, ALGO: 1, PRESETS: 2 };
let fails = 0;
const check = (what, ok) => { console.log(`xmas: ${what.padEnd(76)} ${ok ? "ok" : "FAIL"}`); if (!ok) fails++; };

const { instance } = await WebAssembly.instantiate(fs.readFileSync(wasmPath), {});
const ex = instance.exports, mem = ex.memory;
ex._initialize();
ex.web_nor_erase();
ex.web_boot();
ex.web_master(1023);
const render = (ms) => { for (let k = 0, n = Math.round(ms * 44.1); k < n; k += 128) ex.web_render(Math.min(128, n - k)); };
const px = (x, y) => { const v = new Uint16Array(mem.buffer, ex.web_screen(), 240 * 240)[y * 240 + x]; return ((v & 255) << 8) | (v >> 8); };
const shot = (name) => {
  if (!outDir) return;
  const fb = new Uint16Array(mem.buffer, ex.web_screen(), 240 * 240), b = Buffer.alloc(240 * 240 * 3);
  for (let i = 0; i < fb.length; i++) {
    const v = ((fb[i] & 255) << 8) | (fb[i] >> 8);
    b[i * 3] = (v >> 11) << 3; b[i * 3 + 1] = ((v >> 5) & 63) << 2; b[i * 3 + 2] = (v & 31) << 3;
  }
  fs.writeFileSync(`${outDir}/xmas_${name}.ppm`, Buffer.concat([Buffer.from("P6 240 240 255\n"), b]));
};
const rgb = (r, g, b) => ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3);
const BG = rgb(14, 22, 46);
const WHITE = [0, 2, 4, 6, 7, 9, 11, 12, 14, 16, 18, 19, 21, 23, 24, 26];
const keyX = (k) => { const w = WHITE.indexOf(k); return w >= 0 ? w * 15 + 7 : WHITE.indexOf(k - 1) * 15 + 15; };
const keyY = (k) => (WHITE.includes(k) ? 220 : 170);
const song = () => ex.web_kid_song() & 255, level = () => (ex.web_kid_song() >> 8) & 255, pos = () => ex.web_kid_song() >>> 16;
const sk = (s, i) => ex.web_kid_song_key(s, i);
const press = (k) => { ex.web_keys(1 << k); render(140); ex.web_keys(0); render(160); };
let nsongs = 0;
nsongs = ex.web_kid_nsongs();

render(1500);
shot("start");
check("power-up: FOLLOW at once (no hello, no 1 FRIEND)", ex.web_kid_mode() === 5);
check("its own screen: the night blue at the corners, no sky", px(2, 2) === BG && px(237, 140) === BG);
const k0 = sk(0, 0), lit0 = px(keyX(k0), keyY(k0));
check(`the first note's key (${k0}) lit on the screen's keys, in a colour`, ((ex.web_lit_keys() >> k0) & 1) === 1 &&
  lit0 !== rgb(244, 244, 238) && lit0 !== rgb(28, 28, 34) && lit0 !== BG);
const wrong = [0, 1, 2, 3, 4].find((k) => k !== k0);
press(wrong);
check("a wrong key: still on the first note", pos() === 0);
press(k0);
check("the right key: the next note", pos() === 1);
ex.web_enc(EN.SELECT, 1); render(300);
check("SELECT right: the next song, from its first note", song() === 1 % nsongs && pos() === 0);
ex.web_enc(EN.SELECT, -1); render(300); ex.web_enc(EN.SELECT, -1); render(300);
check(`SELECT left twice: round to the last song (${nsongs - 1})`, song() === nsongs - 1);
ex.web_enc(EN.SELECT, 1); render(300);
for (let i = 0; i < 5; i++) { ex.web_enc(EN.ALGO, 1); render(200); }
shot("level4");
check("ALGORITHM right: LEVEL 4, no further", level() === 3);
for (let i = 0; i < 5; i++) { ex.web_enc(EN.ALGO, -1); render(200); }
check("ALGORITHM left: LEVEL 1, no further", level() === 0 && ex.web_kid_mode() === 5);
check(`${nsongs} songs (assets/songs/)`, nsongs >= 3);
{                                                                          // CHORDS with the band: it plays the tune
  while (song() !== 0) { ex.web_enc(EN.SELECT, 1); render(300); }
  for (let i = 0; i < 3; i++) { ex.web_enc(EN.ALGO, 1); render(200); }    // (LEVEL 4: CHORDS)
  ex.web_buttons(1 << 9); render(60); ex.web_buttons(0); render(100);      // (SEQ: the band on, strings)
  const m = ex.web_kid_step(0, 0) & 0x7FFFFFF;
  ex.web_keys(m); render(100);
  const notes = new Set(); let pad = 0;
  for (let t = 0; t < 2500; t += 50) { render(50); const b = ex.web_kid_band_note(); if (b & 255) notes.add(b & 255); pad |= b >> 8; }
  ex.web_keys(0); render(200);
  check(`CHORDS with SEQ's band: a chord played, the band plays the tune over it (notes ${[...notes].join(" ")}), no chord of its own`,
        notes.size >= 2 && pad === 0);
  for (let i = 0; i < 6; i++) { ex.web_buttons(1 << 9); render(60); ex.web_buttons(0); render(60); }   // (round to off)
  for (let i = 0; i < 3; i++) { ex.web_enc(EN.ALGO, -1); render(200); }
  render(2000);
}
{                                                                          // KNOB 2: the band softer or louder
  ex.web_buttons(1 << 9); render(60); ex.web_buttons(0); render(100);       // (SEQ: the band on, strings)
  const l0 = ex.web_trk_p(2, 0);
  ex.web_enc(4, 1); render(100); ex.web_enc(4, 1); render(100);
  const l1 = ex.web_trk_p(2, 0);
  ex.web_enc(4, -1); render(100); ex.web_enc(4, -1); render(100);
  for (let i = 0; i < 6; i++) { ex.web_buttons(1 << 9); render(60); ex.web_buttons(0); render(60); }   // (round to off)
  check(`KNOB 2: the band louder (${l0} -> ${l1}), and back`, l1 === l0 + 8 && ex.web_kid_p(0) > 0);
}
{                                                                          // ENV, LFO: the knobs to the instrument; FX
  const P = { ATK: 1, DEC: 2, SUS: 3, REL: 4, LRATE: 9, LD_PIT: 13, LD_AMP: 16, CHOR: 34, DLY: 35 };   // (core.h)
  const tap = (b) => { ex.web_buttons(1 << b); render(60); ex.web_buttons(0); render(100); };
  const a0 = ex.web_kid_p(P.ATK), v0 = ex.web_kid_p(P.LD_PIT) << 16 >> 16;
  tap(2);
  for (let i = 0; i < 3; i++) { ex.web_enc(3, 1); render(60); }               // (KNOB 1: the attack)
  const a1 = ex.web_kid_p(P.ATK), envLit = ((ex.web_lit_buttons() >> 2) & 1) === 1;
  shot("env_page");
  tap(3);
  for (let i = 0; i < 3; i++) { ex.web_enc(4, 1); render(60); }               // (KNOB 2: the vibrato)
  const v1 = ex.web_kid_p(P.LD_PIT) << 16 >> 16, lfoLit = ((ex.web_lit_buttons() >> 3) & 1) === 1 && ((ex.web_lit_buttons() >> 2) & 1) === 0;
  tap(3);
  const t0 = ex.web_kid_song() & 255;
  ex.web_enc(4, 1); render(100);                                             // (the page shut: KNOB 2 the blink again)
  check(`ENV: KNOB 1 the attack (${a0} -> ${a1}), ENV lit; LFO: KNOB 2 the vibrato (${v0} -> ${v1}), LFO lit; LFO again: shut`,
        a1 === a0 + 12 && envLit && v1 === v0 + 12 && lfoLit && ex.web_kid_p(P.LD_PIT) << 16 >> 16 === v1);
  ex.web_enc(4, -1); render(100);
  void t0;
  const d0 = ex.web_kid_p(P.DLY), c0 = ex.web_kid_p(P.CHOR);
  tap(0); const d1 = ex.web_kid_p(P.DLY);
  tap(0); const c2 = ex.web_kid_p(P.CHOR), d2 = ex.web_kid_p(P.DLY);
  tap(0); tap(0);
  check(`FX: echo (delay ${d0} -> ${d1}), then chorus (${c0} -> ${c2}, the echo off: ${d2}), both, off again`,
        d1 >= 70 && c2 === 96 && d2 === d0 && ex.web_kid_p(P.DLY) === d0 && ex.web_kid_p(P.CHOR) === c0);
  ex.web_enc(EN.PRESETS, 1); render(200); ex.web_enc(EN.PRESETS, -1); render(200);   // (a new instrument: its own again)
}
{                                                                          // ENV: the metronome; OCT: the instrument's octave
  const env = () => { ex.web_buttons(1 << 5); render(60); ex.web_buttons(0); render(40); };   // (GLO)
  env();
  const n0 = ex.web_kid_click() & 0xFFFFFF;
  render(3000);
  const beats = (ex.web_kid_click() & 0xFFFFFF) - n0, want = 3000 / ex.web_kid_step_ms(song(), 0) * (ex.web_kid_note_ms(song(), 0) ? 1 : 1);
  const lit = ((ex.web_lit_buttons() >> 5) & 1) === 1;
  env();
  check(`GLO: the metronome clicks on (${beats} beats in 3 s), ENV lit; again: off`, beats >= 3 && lit &&
        ((ex.web_lit_buttons() >> 5) & 1) === 0);
  void want;
  const oct = () => (ex.web_kid_click() >> 24) << 24 >> 24;
  ex.web_buttons(1 << 13); render(60); ex.web_buttons(0); render(100);
  ex.web_buttons(1 << 13); render(60); ex.web_buttons(0); render(100);
  ex.web_buttons(1 << 13); render(60); ex.web_buttons(0); render(100);
  const up = oct();
  for (let i = 0; i < 5; i++) { ex.web_buttons(1 << 12); render(60); ex.web_buttons(0); render(60); }
  const down = oct();
  ex.web_buttons(1 << 13); render(60); ex.web_buttons(0); render(60); ex.web_buttons(1 << 13); render(60); ex.web_buttons(0); render(60);
  check(`OCT+ three times: two octaves up at most (${up}); OCT- five: two down (${down}); back to 0 (${oct()})`,
        up === 2 && down === -2 && oct() === 0);
  ex.web_buttons(1 << 7); render(60); ex.web_buttons(0); render(300);
  check("SAVE: no WRITE, the Christmas screen still there", ex.web_kid_mode() === 5 && px(2, 2) === BG);
  ex.web_buttons(1 << 7); render(60); ex.web_buttons(0); render(100);
}
{                                                                          // KNOB 3: hall; KNOB 4: release
  const rev = () => ex.web_kid_fx_p() & 255, rel = () => ex.web_kid_fx_p() >> 8;
  const r0 = rev(), l0 = rel();
  for (let i = 0; i < 4; i++) { ex.web_enc(5, 1); render(80); }
  for (let i = 0; i < 4; i++) { ex.web_enc(6, 1); render(80); }
  shot("hall_release");
  const r1 = rev(), l1 = rel();
  ex.web_enc(EN.PRESETS, 1); render(200);
  const kept = rev() > 24 && rel() > 0;
  ex.web_enc(EN.PRESETS, -1); render(200);
  for (let i = 0; i < 12; i++) { ex.web_enc(5, -1); ex.web_enc(6, -1); render(40); }
  check(`KNOB 3: more hall (${r0} -> ${r1}), KNOB 4: a longer release (${l0} -> ${l1}), kept on a new instrument; back down`,
        r1 > r0 && l1 > l0 && kept && rev() === r0 && rel() === l0);
}
{                                                                          // PRESETS: about twenty instruments
  const peakOf = (k) => { ex.web_keys(1 << k); let p = 0; for (let i = 0; i < 100; i++) { ex.web_render(128);
    const l = new Float32Array(mem.buffer, ex.web_out_l(), 128); for (let j = 0; j < 128; j++) p = Math.max(p, Math.abs(l[j])); }
    ex.web_keys(0); render(700); return p; };
  const icon = () => { const c = []; for (let y = 74; y < 110; y += 3) for (let x = 14; x < 50; x += 3) c.push(px(x, y)); return c.join(","); };   // (its shape and colour)
  const seen = new Set(), icons = new Set(), quiet = [];
  let n = 0;
  do {
    const p = peakOf(7);
    if (p < 0.02) quiet.push(`${ex.web_kid_inst()}:${p.toFixed(3)}`);
    seen.add(ex.web_kid_inst()); icons.add(icon());
    if (n === 6) shot("instrument");
    ex.web_enc(EN.PRESETS, 1); render(300); n++;
  } while (ex.web_kid_inst() !== 0 && n < 40);
  check(`PRESETS: ${seen.size} instruments round and back to the first, each its own symbol or colour (${icons.size})`,
        seen.size >= 18 && icons.size === seen.size);
  check(`..each one sounds (too quiet: ${quiet.join(" ") || "none"})`, quiet.length === 0);
  ex.web_enc(EN.PRESETS, -1); render(300);
  check("PRESETS left: the one before (the last)", ex.web_kid_inst() === seen.size - 1);
  ex.web_enc(EN.PRESETS, 1); render(300);
}
{                                                                          // FX: practise on and on, no cheer
  const fx = () => { ex.web_buttons(1 << 4); render(60); ex.web_buttons(0); render(100); };   // (EDIT)
  while (song() !== 0) { ex.web_enc(EN.SELECT, 1); render(300); }
  ex.web_enc(EN.SELECT, 1); render(300); ex.web_enc(EN.SELECT, -1); render(300);
  fx();
  const lit = ((ex.web_lit_buttons() >> 4) & 1) === 1;
  for (let n = 0; sk(0, n) !== 99; n++) {
    const k = sk(0, n);
    for (let w = 0; w < 4000 && !((ex.web_lit_keys() >> k) & 1); w += 20) render(20);
    ex.web_keys(1 << k); render(100); ex.web_keys(0); render(120);
  }
  render(50);
  check("EDIT: on and on (EDIT lit): at the end no cheer, straight back to the first note", lit && ex.web_kid_cheer() === 0 &&
        pos() === 0 && ((ex.web_lit_keys() >> sk(0, 0)) & 1) === 1);
  fx();
  check("EDIT again: off, EDIT dark", ((ex.web_lit_buttons() >> 4) & 1) === 0);
}
{                                                                          // a rest: its time runs, then the next note
  let s1 = -1, i1 = -1;
  for (let s = 0; s < nsongs && s1 < 0; s++)
    for (let i = 0; ex.web_kid_step(s, i + 1); i++) if (ex.web_kid_step_ms(s, i) > ex.web_kid_note_ms(s, i) + 150) { s1 = s; i1 = i; break; }
  while (song() !== s1) { ex.web_enc(EN.SELECT, 1); render(300); }
  for (let i = 0; i <= i1; i++) {
    const k = sk(s1, i);
    for (let w = 0; w < 4000 && !((ex.web_lit_keys() >> k) & 1); w += 20) render(20);
    ex.web_keys(1 << k); render(i === i1 ? 60 : 100); ex.web_keys(0); render(i === i1 ? 20 : 120);
  }
  render(60);
  shot("rest");
  const dark = (ex.web_lit_keys() & 0x7FFFFFF) === 0 && pos() === i1;
  let t = 0;
  for (; t < 4000 && pos() === i1; t += 20) render(20);
  check(`a rest (song ${s1}, after note ${i1}): no key lit while it runs (${t} ms), then the next`, dark && t > 100 &&
        pos() === i1 + 1);
  ex.web_enc(EN.SELECT, 1); render(300);
  while (song() !== 0) { ex.web_enc(EN.SELECT, 1); render(300); }
}
{                                                                          // REC: the show, round and round
  const rec = () => { ex.web_buttons(1 << 11); render(60); ex.web_buttons(0); render(60); };
  while (song() !== 0) { ex.web_enc(EN.SELECT, 1); render(300); }
  ex.web_enc(EN.SELECT, 1); render(300); ex.web_enc(EN.SELECT, -1); render(300);
  rec();
  const lit = ((ex.web_lit_buttons() >> 11) & 1) === 1;
  render(200);
  shot("show_countin");
  check("REC: the show, a bar counted in (still on the first note), REC lit", pos() === 0 && lit);
  let moved = 0, most = 0, back = false, last = pos();
  for (let t = 0; t < 120000 && !back; t += 50) {
    render(50);
    if (pos() > last) moved++;
    if (pos() < last && moved > 3) back = true;
    last = pos();
    most = Math.max(most, ex.web_voices(2));
  }
  shot("show");
  check(`..it plays on with no key pressed (${moved} notes), the band with it (${most} voices)`, moved > 10 && most >= 3);
  check("..and at its end it starts again from the top", back);
  rec(); render(1500);
  check("REC again: the end, silence, REC dark", ex.web_voices(2) === 0 && ex.web_voices(1) === 0 && pos() === 0 &&
        ((ex.web_lit_buttons() >> 11) & 1) === 0);
}
{                                                                          // SEQ: the band with each right note
  const seq = () => { ex.web_buttons(1 << 9); render(60); ex.web_buttons(0); render(200); };
  ex.web_enc(EN.SELECT, 1); render(300); ex.web_enc(EN.SELECT, -1); render(300);   // (the song from its start)
  check("the band off: nothing on its tracks, SEQ dark", ex.web_voices(2) === 0 && ex.web_voices(1) === 0 &&
        ((ex.web_lit_buttons() >> 9) & 1) === 0);
  seq();
  shot("band");
  let k = sk(song(), pos());
  ex.web_keys(1 << k); render(200); ex.web_keys(0); render(200);
  const strings = ex.web_voices(2), bass = ex.web_voices(1);
  check(`SEQ, then a right note: the strings play its chord (${strings} voices) and the bass (${bass})`,
        strings >= 3 && bass >= 1);
  check("..and SEQ's light is on", ((ex.web_lit_buttons() >> 9) & 1) === 1);
  const levels = [ex.web_trk_p(2, 0) << 16 >> 16];                       // (P_LEVEL of track 3, a sound each)
  for (const name of ["a choir", "an organ", "bells", "a piano", "its own sound"]) {                            // SEQ again: the next sound, at the next note
    seq();
    levels.push(ex.web_trk_p(2, 0) << 16 >> 16);
    k = sk(song(), pos());
    ex.web_keys(1 << k); render(200); ex.web_keys(0); render(200);
    check(`SEQ again: ${name}, its chord at the next right note (${ex.web_voices(2)} voices)`, ex.web_voices(2) >= 3);
  }
  check(`the held sounds (strings, choir, organ) 14 dB under the bells and the piano (${levels.join(" ")})`,
        levels[0] === levels[3] - 28 && levels[1] === levels[3] - 28 && levels[2] === levels[3] - 28 && levels[4] === levels[3]);
  seq(); render(1500);
  check("SEQ a seventh time: the band stops, and SEQ's light goes off", ex.web_voices(2) === 0 && ex.web_voices(1) === 0 &&
        ((ex.web_lit_buttons() >> 9) & 1) === 0);
  ex.web_enc(EN.SELECT, 1); render(300); ex.web_enc(EN.SELECT, -1); render(300);
}
{                                                                          // the same note again: its key dark a moment
  let s1 = 0, i1 = -1;
  for (let s = 0; s < nsongs && i1 < 0; s++)
    for (let i = 1; sk(s, i) !== 99; i++)                               // (no rest between them: in any language's order)
      if (sk(s, i) === sk(s, i - 1) && ex.web_kid_step_ms(s, i - 1) === ex.web_kid_note_ms(s, i - 1)) { s1 = s; i1 = i; break; }
  while (song() !== s1) { ex.web_enc(EN.SELECT, 1); render(300); }
  for (let i = 0; i < i1; i++) {                                          // (each key once it is lit: an earlier
    for (let t = 0; t < 1000 && !((ex.web_lit_keys() >> sk(s1, i)) & 1); t += 20) render(20);   // same key waits dark)
    ex.web_keys(1 << sk(s1, i)); render(120); ex.web_keys(0); render(40);
  }
  const k = sk(s1, i1), lit = () => (ex.web_lit_keys() >> k) & 1;
  const dark = lit() === 0;
  render(300);
  check(`the same key again (song ${s1}, note ${i1}): dark a moment, then lit`, dark && lit() === 1);
  ex.web_enc(EN.SELECT, 1); render(300);
  while (song() !== 0) { ex.web_enc(EN.SELECT, 1); render(300); }
}
{                                                                          // PLAY: the song plays itself to listen to
  const seq = () => { ex.web_buttons(1 << 10); render(60); ex.web_buttons(0); render(100); };
  const p0 = pos();
  seq();
  render(300);
  const sounding = ex.web_voices(0) > 0;
  let moved = 0, t = 0;
  for (; t < 60000 && (pos() !== 0 || moved < 3); t += 100) { const p = pos(); render(100); if (pos() > p) moved++; }
  shot("listen");
  check(`PLAY: the song plays by itself, a voice sounding, each step in turn (${moved} steps moved on)`, sounding && moved >= 3);
  check("..and at its end it stops, back at the start", pos() === 0 && t < 60000);
  seq(); render(1000);
  const p1 = pos();
  seq(); render(500);
  check("PLAY during it: stops, back at the start", pos() === 0 && p1 > 0 && p0 === 0);
}
{                                                                          // PLAY in time: 33 ms frames, no drift
  render(500);                                                           // (the last PLAY's stop settled)
  ex.web_buttons(1 << 10); render(33); ex.web_buttons(0);
  const starts = [0]; let t = 0, last = pos();
  while (t < 60000) { render(33); t += 33; const p = pos(); if (p !== last) { starts.push(t); last = p; if (p === 0) break; } }
  let want = 0, worst = 0;                                               // (the song's own lengths at its tempo)
  for (let i = 1; i < starts.length; i++) { want += ex.web_kid_step_ms(song(), i - 1); worst = Math.max(worst, Math.abs(starts[i] - want)); }
  check(`PLAY: each note starts on time, a frame off at most (worst ${worst} ms over ${starts.length - 1} notes)`, worst <= 40);
}
{                                                                          // SCL: the sheet of music, and back
  const scl = () => { ex.web_buttons(1 << 1); render(60); ex.web_buttons(0); render(300); };
  const lines = () => { let n = 0; for (let y = 70; y < 136; y++) n += px(200, y) === rgb(110, 126, 170); return n; };
  check("letters: no staff lines", lines() === 0);
  scl();
  shot("sheet");
  check(`SCL: the sheet, five lines (${lines()})`, lines() === 5);
  let clear = true;                                                      // (over the lines: the night and its snow only)
  for (let y = 54; y < 70; y++) for (let x = 60; x < 200; x++) if (px(x, y) !== BG && px(x, y) !== rgb(200, 210, 236)) clear = false;
  check("..and no big letter over it", clear);
  scl();
  check("SCL again: the letters, no lines", lines() === 0);
}
{                                                                          // KNOB 1: the speed; the held bar runs slower
  const k = sk(song(), pos()), p0 = pos();
  const holdTime = () => { ex.web_keys(1 << k); let t = 0; for (; t < 8000 && pos() === p0; t += 20) render(20); ex.web_keys(0); render(200);
                           ex.web_enc(EN.SELECT, 1); render(300); ex.web_enc(EN.SELECT, -1); render(300); return t; };
  const t100 = holdTime();
  for (let i = 0; i < 10; i++) { ex.web_enc(3, -1); render(60); }                // (KNOB 1: EN 3) 10 detents: 50 %
  shot("tempo");
  const t50 = holdTime();
  check(`KNOB 1 left 10 detents: half the speed, a held note twice as long (${t100} -> ${t50} ms)`,
        t50 > t100 * 1.8 && t50 < t100 * 2.2);
  for (let i = 0; i < 10; i++) { ex.web_enc(3, 1); render(60); }
}
{                                                                          // held: the bar runs down, then the next note
  const k = sk(song(), pos()), p0 = pos();
  const barRight = () => { let n = 0; for (let x = 86; x < 154; x++) n += px(x, 114) !== BG; return n; };   // (its coloured px)
  ex.web_keys(1 << k); render(80);
  const full = barRight();
  check("the right key held: still on that note while its bar runs", pos() === p0);
  render(Math.min(250, ex.web_kid_note_ms(song(), p0) / 2));             // (half a short note: a song's order, any language)
  shot("hold");
  const later = barRight();
  check(`..its bar shorter as it is held (${full} -> ${later} px)`, later < full);
  for (let t = 0; t < 4000 && pos() === p0; t += 50) render(50);
  check("..and at its end the next note, the key still down", pos() === p0 + 1);
  ex.web_keys(0); render(200);
  check("..letting go then: no extra step", pos() === p0 + 1);
  ex.web_enc(EN.SELECT, 1); render(300); ex.web_enc(EN.SELECT, -1); render(300);
}
{                                                                          // the blink (KNOB 2): on, off
  const save = () => { ex.web_buttons(1 << 7); render(60); ex.web_buttons(0); render(40); };   // (SAVE: the blink)
  const k = sk(song(), pos()), litNow = () => (ex.web_lit_keys() >> k) & 1;
  const seen = (ms) => { const s = new Set(); for (let t = 0; t < ms; t += 40) { render(40); s.add(litNow()); } return s; };
  check("the blink off: the next key lit all the time", seen(1500).size === 1 && litNow() === 1);
  save();
  const on = seen(3000);
  shot("blink");
  check("SAVE: the next key blinks (lit, then dark, then lit), SAVE lit", on.has(0) && on.has(1) && ((ex.web_lit_buttons() >> 7) & 1) === 1);
  save();
  check("SAVE again: lit all the time once more", seen(1500).size === 1 && litNow() === 1);
}
{                                                                          // ARP: every key its chord, in the song's key
  const arp = () => { ex.web_buttons(1 << 8); render(60); ex.web_buttons(0); render(100); };
  const voicesOf = (k) => { ex.web_keys(1 << k); render(120); const v = ex.web_voices(0); ex.web_keys(0); render(600); return v; };
  const one = voicesOf(4);
  arp();
  const three = voicesOf(4), lit = ((ex.web_lit_buttons() >> 8) & 1) === 1;
  arp();
  check(`ARP: a key plays its chord (${one} voice -> ${three}), ARP lit; again: one note`, one === 1 && three >= 3 && lit &&
        voicesOf(4) === 1);
}
{                                                                          // a MIDI keyboard (USB, TRS)
  const s0 = song(), want = sk(s0, pos()) + 53, other = want >= 60 ? want - 24 : want + 24;
  const midi = (n, v) => { ex.web_midi(v ? 0x90 : 0x80, n, v); render(160); };
  const p0 = pos();
  midi(want + 1, 100); midi(want + 1, 0);                                  // (a half step off: never the same note)
  check("MIDI: a wrong note changes nothing", pos() === p0);
  midi(other, 100);
  midi(other, 0);
  check(`MIDI: the note two octaves away (${other} for ${want}) counts as the right one`, pos() === p0 + 1);
  ex.web_enc(EN.SELECT, 1); render(300); ex.web_enc(EN.SELECT, -1); render(300);   // (back to the song's start)
}
for (let s = 0; s < nsongs; s++) {
  if (song() !== s) { ex.web_enc(EN.SELECT, 1); render(300); }
  let lit = true, n = 0;
  for (; sk(s, n) !== 99; n++) {
    const k = sk(s, n);
    for (let w = 0; w < 4000 && !((ex.web_lit_keys() >> k) & 1); w += 20) render(20);   // (a rest, or the same key: wait)
    if (!((ex.web_lit_keys() >> k) & 1) || px(keyX(k), keyY(k)) === BG) lit = false;
    press(k);
  }
  render(50);
  const cheer = ex.web_kid_cheer() !== 0;
  if (s === 0) shot("done");
  check(`song ${s}: ${n} notes, each key lit in turn, a cheer at the end`, song() === s && lit && cheer);
  render(3500);
}
{                                                                          // PLAY at LEVEL 3: the tune and its chord sound
  ex.web_enc(EN.ALGO, 1); render(200); ex.web_enc(EN.ALGO, 1); render(200);
  while (song() !== 0) { ex.web_enc(EN.SELECT, 1); render(300); }
  while (ex.web_kid_inst() !== 4) { ex.web_enc(EN.PRESETS, 1); render(200); }   // (the strings: they hold, a piano fades)
  ex.web_buttons(1 << 10); render(60); ex.web_buttons(0);
  let most = 0;
  for (let t = 0; t < 3000; t += 50) { render(50); most = Math.max(most, ex.web_voices(0)); }
  ex.web_buttons(1 << 10); render(60); ex.web_buttons(0); render(3000);   // (the strings fade out)
  check(`PLAY at LEVEL 3: the chord sounds with the tune (${most} voices at once)`, most >= 3);
  check("..and stopped: every note let go", ex.web_voices(0) === 0);
  ex.web_enc(EN.ALGO, -1); render(200); ex.web_enc(EN.ALGO, -1); render(200);
  while (ex.web_kid_inst() !== 0) { ex.web_enc(EN.PRESETS, 1); render(200); }
}
// LEVEL 2 .. 4 (ALGORITHM): every song to its end with each step's keys held together; LEVEL 2: two keys, LEVEL 4: a
// chord (three keys or more), LEVEL 3: the tune with its chord at the start
const keysOf = (m) => { let n = 0; for (let k = 0; k < 27; k++) n += (m >>> k) & 1; return n; };
for (let lv = 1; lv < 4; lv++) {
  ex.web_enc(EN.ALGO, 1); render(300);
  for (let s = 0; s < nsongs; s++) {
    if (song() !== s) { ex.web_enc(EN.SELECT, 1); render(300); }
    if (s === 0) {                                                       // (song 0: a chord from its first note)
      if (lv === 1) check("LEVEL 2: two keys a step (the tune and its chord's root)", keysOf(ex.web_kid_step(0, 0)) === 2);
      if (lv === 2) check("LEVEL 3: the first step, the tune with its chord (2 keys or more)", keysOf(ex.web_kid_step(0, 0)) >= 2);
      if (lv === 3) { check("LEVEL 4: a chord a step (3 keys or more)", keysOf(ex.web_kid_step(0, 0)) >= 3); shot("level4_chord"); }
    }
    let n = 0, ok = true;
    for (; ex.web_kid_step(s, n); n++) {
      const m = ex.web_kid_step(s, n) & 0x7FFFFFF;
      for (let w = 0; w < 4000 && (ex.web_lit_keys() & m) === 0; w += 20) render(20);   // (a rest: its key lights after it)
      if (pos() !== n) ok = false;
      ex.web_keys(m); render(140); ex.web_keys(0); render(160);
    }
    render(50);
    check(`LEVEL ${lv + 1}, song ${s}: ${n} steps, each with its keys, a cheer at the end`, ok && ex.web_kid_cheer() !== 0);
    render(3500);
  }
  ex.web_enc(EN.SELECT, 1); render(300);
}
if (fails) { console.log(`xmas: ${fails} FAILED`); process.exit(1); }
console.log("xmas: all ok");
