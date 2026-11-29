// SPDX-License-Identifier: GPL-3.0-only
// The manual's pictures (tools/manual/make_manual.py): Christmas mode's screen in the browser build, at each thing the
// manual explains.   node tools/manual/shots.mjs build/emu/felucca.wasm OUT_DIR [SONG]   ->  OUT_DIR/NAME.ppm
// (SONG: the title the pictures show, as the screen writes it; STILLE NACHT, or SILENT NIGHT in English)
import fs from "fs";

const [wasmPath, out, theSong = "STILLE NACHT"] = process.argv.slice(2);
const B = { SCL: 1, ARP: 8, SEQ: 9, PLAY: 10 }, EN = { SELECT: 0, ALGO: 1, K1: 3 };
const { instance } = await WebAssembly.instantiate(fs.readFileSync(wasmPath), {});
const ex = instance.exports, mem = ex.memory;
ex._initialize(); ex.web_nor_erase(); ex.web_boot(); ex.web_master(1023);
const render = (ms) => { for (let k = 0, n = Math.round(ms * 44.1); k < n; k += 128) ex.web_render(Math.min(128, n - k)); };
const shot = (name) => {
  const fb = new Uint16Array(mem.buffer, ex.web_screen(), 240 * 240), b = Buffer.alloc(240 * 240 * 3);
  for (let i = 0; i < fb.length; i++) {
    const v = ((fb[i] & 255) << 8) | (fb[i] >> 8);
    b[i * 3] = (v >> 11) << 3; b[i * 3 + 1] = ((v >> 5) & 63) << 2; b[i * 3 + 2] = (v & 31) << 3;
  }
  fs.writeFileSync(`${out}/${name}.ppm`, Buffer.concat([Buffer.from("P6 240 240 255\n"), b]));
};
const tap = (b) => { ex.web_buttons(1 << b); render(60); ex.web_buttons(0); render(250); };
const turn = (e, n) => { for (let i = 0; i < Math.abs(n); i++) { ex.web_enc(e, Math.sign(n)); render(250); } };
const song = () => ex.web_kid_song() & 255, pos = () => ex.web_kid_song() >>> 16;
const titleOf = (s) => { let t = ""; for (let i = 0, c; (c = ex.web_kid_title(s, i)); i++) t += String.fromCharCode(c); return t; };
const toSong = (title) => {                                // (by its title)
  for (let i = 0; i < 64; i++) { if (titleOf(song()) === title) return; turn(EN.SELECT, 1); }
  throw new Error(`shots: no song ${title}`);
};
const keyOf = (i) => ex.web_kid_song_key(song(), i);

render(1500);
toSong(theSong);
shot("start");
ex.web_keys(1 << keyOf(0)); render(120); ex.web_keys(0); render(200);
ex.web_keys(1 << keyOf(1)); render(120); ex.web_keys(0); render(200);
ex.web_keys(1 << keyOf(2)); render(250); shot("hold"); ex.web_keys(0); render(300);
turn(EN.SELECT, 1); turn(EN.SELECT, -1);                   // (the song from its start again)
for (let lv = 2; lv <= 4; lv++) { turn(EN.ALGO, 1); render(300); shot(`level${lv}`); }
turn(EN.ALGO, -3);
tap(B.SCL); render(300); shot("sheet");
for (let lv = 2; lv <= 4; lv++) turn(EN.ALGO, 1);
render(300); shot("sheet_level4");
turn(EN.ALGO, -3); tap(B.SCL);
turn(EN.K1, -6); render(200); shot("tempo"); render(2500); turn(EN.K1, 6); render(2500);
tap(B.PLAY); render(1800); shot("listen"); tap(B.PLAY);
tap(B.ARP); render(400); shot("blink"); tap(B.ARP);
for (let i = 0; keyOf(i) !== 99; i++) { ex.web_keys(1 << keyOf(i)); render(100); ex.web_keys(0); render(120); }
render(100); shot("done");
void pos;
