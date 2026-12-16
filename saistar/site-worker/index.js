// Site Worker for saistars.com. Static assets are served directly; this script
// only runs for /media/* (see run_worker_first) to answer HTTP Range requests,
// which Safari/iOS require before they will play <video>.
export default {
  async fetch(request, env) {
    const res = await env.ASSETS.fetch(request);
    const range = request.headers.get("Range");
    const m = range && /^bytes=(\d*)-(\d*)$/.exec(range.trim());
    if (res.status !== 200 || !m || (m[1] === "" && m[2] === "")) {
      const h = new Headers(res.headers);
      h.set("Accept-Ranges", "bytes");
      return new Response(res.body, { status: res.status, headers: h });
    }
    const buf = await res.arrayBuffer();
    const size = buf.byteLength;
    let start, end;
    if (m[1] === "") { start = Math.max(0, size - Number(m[2])); end = size - 1; }
    else { start = Number(m[1]); end = m[2] === "" ? size - 1 : Math.min(Number(m[2]), size - 1); }
    if (start >= size || start > end) {
      return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${size}` } });
    }
    const h = new Headers(res.headers);
    h.set("Accept-Ranges", "bytes");
    h.set("Content-Range", `bytes ${start}-${end}/${size}`);
    h.set("Content-Length", String(end - start + 1));
    return new Response(buf.slice(start, end + 1), { status: 206, headers: h });
  },
};
