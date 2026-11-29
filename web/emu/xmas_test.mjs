// SPDX-License-Identifier: GPL-3.0-only
// Christmas mode (firmware/src/kid.c, KID_XMAS; CHRISTMAS.md) in the browser build, in Node.
//   node web/emu/xmas_test.mjs build/emu/felucca.wasm [OUT_DIR]
// Checks: it starts in FOLLOW on its own screen (no friend, no sky), the next note's key is lit on the screen's keys in
// its colour, a wrong key changes nothing, SELECT turns to the next and the song before, ALGORITHM sets the level (1 to
// 4, no further), and every song plays through to its end with each key lit in turn, then a cheer. With OUT_DIR, a
// screenshot of each step (.ppm).
import fs from "fs";

const wasmPath = process.argv[2] || "build/emu/felucca.wasm", outDir = process.argv[3];
const EN = { SELECT: 0, ALGO: 1 };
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
while (nsongs < 64 && sk(nsongs, 0) !== 99 && (nsongs === 0 || sk(nsongs, 0) !== sk(0, 0) || sk(nsongs, 1) !== sk(0, 1))) nsongs++;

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
    if (!((ex.web_lit_keys() >> k) & 1) || px(keyX(k), keyY(k)) === BG) lit = false;
    press(k);
  }
  render(50);
  const cheer = ex.web_kid_cheer() !== 0;
  if (s === 0) shot("done");
  check(`song ${s}: ${n} notes, each key lit in turn, a cheer at the end`, song() === s && lit && cheer);
  render(3500);
}
if (fails) { console.log(`xmas: ${fails} FAILED`); process.exit(1); }
console.log("xmas: all ok");
