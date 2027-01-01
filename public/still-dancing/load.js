// Downloading that does not give up: it tries again, waits a little longer each time, and waits for the internet to come back.
const wait = ms => new Promise(r => setTimeout(r, ms));
export const steady = ({base, gate = async () => {}, got = () => {}, swap = (f, n) => f}) => async (f, use = b => b) => {
  for (let n = 0; ; n++) {
    await gate();
    try {
      const stop = new AbortController(), timer = setTimeout(() => stop.abort(), 90000);
      try {
        const r = await fetch(base + swap(f, n), {signal: stop.signal, cache: n ? 'reload' : 'default'});
        if (!r.ok || (r.headers.get('content-type') || '').includes('text/html')) throw Error(f + ' ' + r.status);
        const v = await use(await r.blob());
        got(f);
        return v;
      } finally { clearTimeout(timer); }
    } catch (e) {
      if (n > 5) throw e;
      if (navigator.onLine === false) await new Promise(r => { addEventListener('online', r, {once: true}); setTimeout(r, 15000); });
      else await wait(600 * 2 ** n);
    }
  }
};
export const picture = b => createImageBitmap(b, {premultiplyAlpha: 'none', colorSpaceConversion: 'none'});
