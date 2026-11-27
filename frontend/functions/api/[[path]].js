export async function onRequest(context) {
  const { request } = context;
  const url = new URL(request.url);
  const target = "https://audiomapfix.preview.emergentagent.com" + url.pathname + url.search;

  const headers = new Headers(request.headers);
  headers.delete("host");
  headers.delete("origin");
  headers.set("origin", "https://audiomapfix.preview.emergentagent.com");

  const init = { method: request.method, headers: headers, redirect: "manual" };
  if (!["GET", "HEAD"].includes(request.method)) {
    init.body = request.body;
  }

  const res = await fetch(target, init);

  const out = new Headers(res.headers);
  out.set("access-control-allow-origin", "https://voicematrix.in");
  out.set("access-control-allow-credentials", "true");

  return new Response(res.body, { status: res.status, headers: out });
}