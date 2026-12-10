/* Widgets for the Spring Boot guide. Each computes exactly what the book's Java programs compute. */
(function () {
  const { widget, esc, el } = US;
  const enc = new TextEncoder();
  const hex = b => b.toString(16).toUpperCase().padStart(2, "0");

  /* 1.1 which program gets a connection on this port? */
  widget("ports", (w, cfg) => {
    const map = new Map(cfg.listening);
    w.innerHTML = `<h4><span class="tag tag-why">Try it</span> Which program gets port…</h4>
      <label for="pw">Port number</label><input id="pw" type="text" inputmode="numeric" value="8080" autocomplete="off">
      <div class="out" aria-live="polite"></div>
      <p class="small">Waiting on this computer: ${cfg.listening.map(([p, n]) => `<code>${p}</code> ${esc(n)}`).join(" · ")}</p>`;
    const inp = w.querySelector("input"), out = w.querySelector(".out");
    const run = () => {
      const v = inp.value.trim();
      if (!/^\d+$/.test(v)) { out.innerHTML = "<p>Type a whole number.</p>"; return; }
      const p = Number(v);
      if (p > 65535) out.innerHTML = `<p class="big-num">Not a port</p><p>Ports are 16-bit numbers: 0 to 65535. ${p} does not fit in 16 bits.</p>`;
      else if (map.has(p)) out.innerHTML = `<p class="big-num">→ ${esc(map.get(p))}</p><p>The operating system hands the connection to the program waiting at ${p}.</p>`;
      else out.innerHTML = `<p class="big-num">→ nobody</p><p>No program is waiting at ${p}. The client gets <b>connection refused</b> (curl: "Could not connect to server").</p>`;
    };
    inp.addEventListener("input", run); run();
  });

  /* 1.2 build a request, see how a server splits it */
  widget("request", w => {
    w.innerHTML = `<h4><span class="tag tag-why">Try it</span> Build a request</h4>
      <label for="rq-m">Method</label><select id="rq-m">${["GET", "POST", "PUT", "DELETE", "HEAD"].map(m => `<option>${m}</option>`).join("")}</select>
      <label for="rq-p">Path</label><input id="rq-p" type="text" value="/menu" autocapitalize="off" spellcheck="false">
      <label for="rq-h">Headers, one per line</label><textarea id="rq-h" rows="3" autocapitalize="off" spellcheck="false">Host: localhost:8080\nAccept: */*</textarea>
      <label style="display:flex;gap:10px;align-items:center;min-height:44px;font-weight:700"><input id="rq-e" type="checkbox" checked style="width:22px;height:22px"> end with an empty line</label>
      <div class="out" aria-live="polite"></div>`;
    const q = s => w.querySelector(s), out = q(".out");
    const run = () => {
      const line = `${q("#rq-m").value} ${q("#rq-p").value} HTTP/1.1`;
      const hs = q("#rq-h").value.split("\n").filter(x => x.length);
      const raw = [line, ...hs].map(l => esc(l) + '<span style="color:var(--term-dim)">␍␊</span>').join("\n") + (q("#rq-e").checked ? '\n<span style="color:var(--term-dim)">␍␊   ← the empty line</span>' : "");
      const parts = line.split(" "), notes = [];
      if (parts.length !== 3) notes.push(`<b>Problem:</b> <code>split(" ")</code> gives ${parts.length} parts, not 3. A space in the path, or two spaces, breaks the request line. Strict servers answer <b>400 Bad Request</b>.`);
      if (!q("#rq-p").value.startsWith("/")) notes.push(`<b>Problem:</b> a path starts with <code>/</code>.`);
      hs.forEach(h => { if (!/^[^:\s]+:/.test(h)) notes.push(`<b>Problem:</b> <code>${esc(h)}</code> is not <code>Name: value</code>.`); });
      if (!hs.some(h => /^host:/i.test(h))) notes.push(`<b>Problem:</b> HTTP/1.1 requires a <code>Host</code> header.`);
      const ok = notes.length === 0;
      out.innerHTML = `<figure class="term"><figcaption>What travels (${enc.encode([line, ...hs].join("\r\n") + "\r\n" + (q("#rq-e").checked ? "\r\n" : "")).length} bytes)</figcaption><pre>${raw}</pre></figure>
        <p><b>How piece 2 reads it:</b> request line → method <code>${esc(parts[0] || "")}</code>, path <code>${esc(parts[1] || "?")}</code>, version <code>${esc(parts.slice(2).join(" ") || "?")}</code>; ${hs.length} header${hs.length === 1 ? "" : "s"}.</p>
        ${q("#rq-e").checked ? "<p>The empty line arrives, so the server stops reading and can answer.</p>" : "<p><b>No empty line:</b> the server's loop never sees <code>isEmpty()</code>, so it keeps waiting for more headers, and the client keeps waiting for an answer. Both wait.</p>"}
        ${notes.map(n => `<p>${n}</p>`).join("")}${ok && q("#rq-e").checked ? '<p style="color:var(--ok);font-weight:800">A well-formed request ✓</p>' : ""}`;
    };
    w.addEventListener("input", run); w.addEventListener("change", run); run();
  });

  /* 1.3 classify a status code, known or not */
  widget("status", w => {
    const known = { 100: "Continue", 101: "Switching Protocols", 200: "OK", 201: "Created", 204: "No Content", 301: "Moved Permanently", 302: "Found", 304: "Not Modified", 400: "Bad Request", 401: "Unauthorized", 403: "Forbidden", 404: "Not Found", 405: "Method Not Allowed", 409: "Conflict", 429: "Too Many Requests", 500: "Internal Server Error", 502: "Bad Gateway", 503: "Service Unavailable", 504: "Gateway Timeout" };
    const cls = { 1: ["information", "still in progress"], 2: ["success", "it worked"], 3: ["redirection", "look somewhere else"], 4: ["client error", "the request was at fault"], 5: ["server error", "the server failed"] };
    w.innerHTML = `<h4><span class="tag tag-why">Try it</span> Read any status code</h4><label for="sc">Status code</label><input id="sc" type="text" inputmode="numeric" value="404"><div class="out" aria-live="polite"></div>`;
    const inp = w.querySelector("input"), out = w.querySelector(".out");
    const run = () => {
      const v = inp.value.trim();
      if (!/^\d{3}$/.test(v) || !cls[v[0]]) { out.innerHTML = "<p>A status code is three digits, first digit 1 to 5.</p>"; return; }
      const [c, m] = cls[v[0]];
      out.innerHTML = `<p class="big-num">${v[0]}xx · ${c}</p><p>Meaning of the class: <b>${m}</b>.</p>` +
        (known[v] ? `<p>${v} is a known code: <b>${known[v]}</b>.</p>` : `<p>${v} is not one this widget knows. A client that has never heard of it must treat it as <b>${v[0]}00 ${known[v[0] + "00"] || ""}</b>, the first code of its class.</p>`);
    };
    inp.addEventListener("input", run); run();
  });

  /* 1.4 characters vs bytes, and what a client sees with each Content-Length */
  widget("bytes", (w, cfg) => {
    w.innerHTML = `<h4><span class="tag tag-build">Try it</span> Characters and their bytes (UTF-8)</h4>
      <label for="bt">Text (a new line counts as <code>\\n</code>)</label><textarea id="bt" rows="2" spellcheck="false"></textarea>
      <div class="switch" role="group" aria-label="Content-Length counts"><button class="btn ghost small" type="button" data-m="bytes" aria-pressed="true">Content-Length = bytes (fix)</button><button class="btn ghost small" type="button" data-m="chars" aria-pressed="false">= length() (the bug)</button></div>
      <div class="out" aria-live="polite"></div>`;
    const ta = w.querySelector("textarea"), out = w.querySelector(".out"); let mode = "bytes";
    ta.value = cfg.text || "Idli ₹30";
    w.querySelectorAll("[data-m]").forEach(b => b.onclick = () => { mode = b.dataset.m; w.querySelectorAll("[data-m]").forEach(x => x.setAttribute("aria-pressed", x === b)); run(); });
    const run = () => {
      const s = ta.value, chars = [...s], bytes = enc.encode(s);
      const tiles = chars.map(ch => { const b = enc.encode(ch), cp = ch.codePointAt(0); return `<div class="byte-ch ${b.length > 1 ? "multi" : ""}"><b>${ch === "\n" ? "\\n" : ch === " " ? "␣" : esc(ch)}</b><span>${[...b].map(hex).join(" ")}</span><span>#${cp}</span></div>`; }).join("");
      const len = mode === "bytes" ? bytes.length : s.length;
      const got = new TextDecoder("utf-8").decode(bytes.slice(0, len));
      out.innerHTML = `<div class="bytes">${tiles}</div>
        <p><b>${chars.length}</b> characters · Java <code>length()</code> = <b>${s.length}</b> · UTF-8 bytes = <b>${bytes.length}</b></p>
        <figure class="term"><figcaption>curl, told Content-Length: ${len}</figcaption><pre>${esc(got)}${len < bytes.length ? `\n<span style="color:#ff8787">(stopped after ${len} bytes; ${bytes.length - len} never read)</span>` : ""}</pre></figure>`;
    };
    ta.addEventListener("input", run); run();
  });

  /* 1.6 the same routing chain as piece 6 */
  widget("router", w => {
    const MENU = "Idli ₹30\nDosa ₹40\nVada ₹25\n";
    w.innerHTML = `<h4><span class="tag tag-why">Try it</span> Piece 6's routes</h4><label for="rl">Request line</label><input id="rl" type="text" value="GET /menu HTTP/1.1" autocapitalize="off" spellcheck="false"><div class="out" aria-live="polite"></div>`;
    const inp = w.querySelector("input"), out = w.querySelector(".out");
    const run = () => {
      const parts = inp.value.split(" ");
      if (parts.length < 2) { out.innerHTML = `<p><b>Piece 6 would crash:</b> <code>parts[1]</code> does not exist (ArrayIndexOutOfBoundsException). Section 1.5's trap.</p>`; return; }
      const [method, path] = parts, trace = []; let status, body;
      trace.push(`<code>!method.equals("GET")</code> → ${method !== "GET"}`);
      if (method !== "GET") { status = "405 Method Not Allowed"; body = "Only GET works here.\n"; }
      else { trace.push(`<code>path.equals("/")</code> → ${path === "/"}`);
        if (path === "/") { status = "200 OK"; body = "Welcome to Lunchbox! Try /menu\n"; }
        else { trace.push(`<code>path.equals("/menu")</code> → ${path === "/menu"}`);
          if (path === "/menu") { status = "200 OK"; body = MENU; }
          else { trace.push("<code>else</code>"); status = "404 Not Found"; body = "Nothing at " + path + "\n"; } } }
      out.innerHTML = `<ol>${trace.map(t => `<li>${t}</li>`).join("")}</ol><figure class="term"><figcaption>The reply</figcaption><pre>HTTP/1.1 ${esc(status)}\nContent-Type: text/plain; charset=UTF-8\nContent-Length: ${enc.encode(body).length}\n\n${esc(body)}</pre></figure>`;
    };
    inp.addEventListener("input", run); run();
  });

  /* 2.4 what piece 9 (Spring) answers: same mappings, Spring's real reply shapes */
  widget("springroute", w => {
    const maps = { "/": ["GET", "Welcome to Lunchbox! Try /menu\n"], "/menu": ["GET", "Idli ₹30\nDosa ₹40\nVada ₹25\n"] };
    w.innerHTML = `<h4><span class="tag tag-why">Try it</span> Piece 9's mappings: GET / and GET /menu</h4>
      <label for="sr-m">Method</label><select id="sr-m">${["GET", "POST", "PUT", "DELETE"].map(m => `<option>${m}</option>`).join("")}</select>
      <label for="sr-p">Path</label><input id="sr-p" type="text" value="/menu" autocapitalize="off" spellcheck="false"><div class="out" aria-live="polite"></div>`;
    const q = s => w.querySelector(s), out = q(".out");
    const run = () => {
      const m = q("#sr-m").value, p = q("#sr-p").value, hit = maps[p];
      let head, body, why;
      if (hit && hit[0] === m) { body = hit[1]; head = `HTTP/1.1 200 \nContent-Type: text/plain;charset=UTF-8\nContent-Length: ${enc.encode(body).length}`; why = "Path and method both match a mapping: Spring calls the handler method."; }
      else if (hit) { body = `{"timestamp":"…","status":405,"error":"Method Not Allowed","path":"${p}"}`; head = "HTTP/1.1 405 \nAllow: GET\nContent-Type: application/json\nTransfer-Encoding: chunked"; why = "The path is mapped, but not for " + m + ": 405, and Allow lists what would work."; }
      else { body = `{"timestamp":"…","status":404,"error":"Not Found","path":"${p}"}`; head = "HTTP/1.1 404 \nContent-Type: application/json\nTransfer-Encoding: chunked"; why = "No mapping has this path, for any method: 404."; }
      out.innerHTML = `<p>${esc(why)}</p><figure class="term"><figcaption>Spring's reply</figcaption><pre>${esc(head)}\n\n${esc(body)}</pre></figure>`;
    };
    w.addEventListener("input", run); w.addEventListener("change", run); run();
  });

  /* 3.5 the wiring rules Spring applies to MenuService(PriceList prices) */
  widget("wiring", w => {
    w.innerHTML = `<h4><span class="tag tag-change">Try it</span> Wire MenuService(PriceList prices)</h4>
      <div class="switch" style="flex-direction:column;align-items:stretch">
      ${[["n", "NormalPrices is a @Component", true], ["e", "ExamWeekPrices is a @Component", false], ["np", "@Primary on NormalPrices", false], ["ep", "@Primary on ExamWeekPrices", false], ["cy", "MenuService also needs OrderService, which needs MenuService", false]]
        .map(([k, t, on]) => `<label style="display:flex;gap:10px;align-items:center;min-height:44px;font-weight:700;margin:0"><input type="checkbox" data-k="${k}" ${on ? "checked" : ""} style="width:22px;height:22px;flex:none"> ${t}</label>`).join("")}</div>
      <label for="wq">@Qualifier on the parameter</label><select id="wq"><option value="">(none)</option><option>normalPrices</option><option>examWeekPrices</option></select>
      <div class="out" aria-live="polite"></div>`;
    const q = s => w.querySelector(s), on = k => q(`[data-k="${k}"]`).checked, out = q(".out");
    const prices = { normalPrices: [30, 40, 25], examWeekPrices: [25, 35, 20] };
    const fail = (desc, action) => `<p class="big-num" style="color:var(--bad)">APPLICATION FAILED TO START</p><figure class="term"><figcaption>Description · Action</figcaption><pre>${esc(desc)}\n\nAction:\n${esc(action)}</pre></figure>`;
    const ok = bean => { const [a, b, c] = prices[bean]; return `<p class="big-num" style="color:var(--ok)">Started ✓ → ${bean}</p><figure class="term"><figcaption>curl http://localhost:8080/menu</figcaption><pre>[{"name":"Idli","price":${a}},{"name":"Dosa","price":${b}},{"name":"Vada","price":${c}}]</pre></figure>`; };
    const run = () => {
      const cands = [];
      if (on("n")) cands.push("normalPrices"); if (on("e")) cands.push("examWeekPrices");
      const qual = q("#wq").value;
      if (on("cy")) { out.innerHTML = fail("The dependencies of some of the beans in the application context form a cycle:\n   menuController\n┌─────┐\n|  menuService\n↑     ↓\n|  orderService\n└─────┘", "Remove the dependency cycle between beans."); return; }
      if (qual) { out.innerHTML = cands.includes(qual) ? ok(qual) : fail(`Parameter 0 of constructor in MenuService required a bean of type 'PriceList' that could not be found.\n(The injection point has @Qualifier("${qual}"), and no such bean exists.)`, "Consider defining a bean of type 'PriceList' in your configuration."); return; }
      if (cands.length === 0) { out.innerHTML = fail("Parameter 0 of constructor in MenuService required a bean of type 'PriceList' that could not be found.", "Consider defining a bean of type 'PriceList' in your configuration."); return; }
      if (cands.length === 1) { out.innerHTML = ok(cands[0]); return; }
      const prim = cands.filter(c => (c === "normalPrices" && on("np")) || (c === "examWeekPrices" && on("ep")));
      if (prim.length === 1) { out.innerHTML = ok(prim[0]); return; }
      if (prim.length > 1) { out.innerHTML = fail("more than one 'primary' bean found among candidates: [examWeekPrices, normalPrices]", "Keep @Primary on one bean only."); return; }
      out.innerHTML = fail("Parameter 0 of constructor in MenuService required a single bean, but 2 were found:\n\t- examWeekPrices\n\t- normalPrices", "Consider marking one of the beans as @Primary, updating the consumer to accept multiple beans, or using @Qualifier to identify the bean that should be consumed");
    };
    w.addEventListener("input", run); w.addEventListener("change", run); run();
  });
})();
