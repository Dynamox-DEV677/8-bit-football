// Rooms for playing together. One player hosts, the others connect straight to them (WebRTC).
// The PeerJS server is only used to find each other; the driving itself goes from browser to browser.
const PRE = 'golden-coast-race-1-', LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZ';
export const cleanCode = t => String(t || '').toUpperCase().replace(/[^A-Z]/g, '').slice(0, 5);
export const newCode = () => Array.from(crypto.getRandomValues(new Uint32Array(5)), n => LETTERS[n % LETTERS.length]).join('');
export const newKey = () => Array.from(crypto.getRandomValues(new Uint32Array(3)), n => n.toString(36)).join('');
let lib; const load = () => lib ??= new Promise((ok, no) => { const s = document.createElement('script'); s.src = './peerjs.min.js'; s.onload = ok; s.onerror = () => { lib = null; s.remove(); no(new Error('peerjs')); }; document.head.append(s); });
const QUIET = 14000;                                        // this long without a word means the connection is gone

export class Room {
  constructor(on) { this.on = on; this.links = new Map(); this.dead = false; this.timer = setInterval(() => this.check(), 2000); }
  cfg(o) { return { debug: 0, ...o, ...(location.hash === '#test' ? window.__peer : null) }; }
  // host: keep one address on the server for as long as the room is open
  async host(code, token, again) {
    this.code = code; this.isHost = true; try { await load(); } catch { this.on.fail('offline'); return; } if (this.dead) return; let tries = 0;
    const open = () => { if (this.dead) return; const p = this.peer = new window.Peer(PRE + code, this.cfg({ token }));
      p.on('open', () => { tries = 0; this.up = true; this.on.open(); }); p.on('connection', c => this.link(c));
      p.on('error', e => { if (this.dead || p !== this.peer) return; if (e.type === 'unavailable-id') { p.destroy(); if (again || this.up) { if (++tries < 20) setTimeout(open, 1500); else this.on.fail('offline'); } else this.on.fail('taken'); } else if (!this.up && ++tries > 3) this.on.fail('offline'); else if (p.destroyed) setTimeout(open, 2500); }); };
    this.reopen = open; open();
  }
  link(c) {
    const id = c.connectionId; c.on('open', () => { if (this.dead) return; this.links.set(id, { c, heard: performance.now() }); this.on.join?.(id); });
    c.on('data', m => { const l = this.links.get(id); if (!l) return; l.heard = performance.now(); if (m && typeof m === 'object' && m.t !== 'ping') this.on.data(id, m); });
    const gone = () => { if (this.links.delete(id) && !this.dead) this.on.gone(id); }; c.on('close', gone); c.on('error', gone);
  }
  // guest: keep looking for the host; a phone that is showing another app takes a while to answer
  async join(code) {
    this.code = code; this.isHost = false; const run = this.run = {}; const t0 = performance.now(); let met = false, found = false; try { await load(); } catch { this.on.fail('offline'); return; }
    const over = () => this.dead || this.run !== run, again = ms => setTimeout(tryIt, ms);
    const tryIt = () => { if (over()) return; if (performance.now() - t0 > 80000) { this.on.fail(found ? 'blocked' : met ? 'missing' : 'offline'); return; }
      this.peer?.destroy(); const p = this.peer = new window.Peer(this.cfg({})); let done = false; const next = ms => { if (!done) { done = true; clearTimeout(limit); again(ms); } }, limit = setTimeout(() => next(0), 13000);
      p.on('open', () => { if (over()) return; met = true; const c = p.connect(PRE + code, { reliable: true, serialization: 'json' }); this.link(c); c.on('open', () => { if (done || over()) return; done = true; clearTimeout(limit); this.on.open(); }); setTimeout(() => { if (!done && c.peerConnection?.remoteDescription) found = true; }, 6000); });
      p.on('error', e => { if (!over() && p === this.peer) next(e.type === 'peer-unavailable' ? 2500 : 3000); }); };
    tryIt();
  }
  send(m, id) { for (const [k, { c }] of this.links) if ((id === undefined || k === id) && c.open && !(m.t === 'S' || m.t === 's') || (id === undefined || k === id) && c.open && (c.dataChannel?.bufferedAmount || 0) < 40000) c.send(m); }
  drop(id) { const l = this.links.get(id); if (l) { this.links.delete(id); setTimeout(() => l.c.close(), 300); } }
  check() {
    const now = performance.now(), slept = now - (this.last || now) > 9000; this.last = now; if (slept) for (const l of this.links.values()) l.heard = now;       // we were the ones asleep, so give everyone a moment
    for (const [id, l] of this.links) if (now - l.heard > QUIET) { this.links.delete(id); try { l.c.close(); } catch {} this.on.gone(id); } this.send({ t: 'ping' });
    if (this.isHost && this.up && this.peer && !this.dead) { if (this.peer.destroyed) this.reopen(); else if (this.peer.disconnected) try { this.peer.reconnect(); } catch {} }
  }
  wake() { if (this.isHost && this.up && this.peer && !this.peer.destroyed && !this.dead) { if (!this.peer.disconnected) this.peer.disconnect(); setTimeout(() => { if (!this.dead && this.peer.disconnected && !this.peer.destroyed) this.peer.reconnect(); }, 200); } }      // after the phone was away, the line to the server is usually dead
  close() { this.dead = true; this.run = null; clearInterval(this.timer); const p = this.peer; setTimeout(() => p?.destroy(), 250); }
}
