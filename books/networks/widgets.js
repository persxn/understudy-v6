/* Widgets for the networks guide. The bar computes with the same definitions as chapter 4's worked examples
   (and Python's ipaddress, which the book's real runs use): 32-bit unsigned arithmetic, no approximations. */
(function () {
  const { widget, esc } = US;
  const toInt = s => { const p = s.trim().split("."); if (p.length !== 4 || p.some(x => !/^\d{1,3}$/.test(x) || +x > 255)) return null; return p.reduce((a, x) => a * 256 + +x, 0); };
  const toStr = n => [24, 16, 8, 0].map(s => Math.floor(n / 2 ** s) % 256).join(".");
  const grp = n => n >= 10000 ? n.toLocaleString("en-US") : String(n);

  widget("bar", (w, cfg) => {
    w.innerHTML = `<h4><span class="tag tag-watch">Try it</span> The bar: N | S | H</h4>
      <div class="own-inputs">
        <label>Address<input id="b-a" type="text" inputmode="decimal" value="${esc(cfg.address || "192.168.10.37")}" spellcheck="false"></label>
        <label>Prefix N (/p)<input id="b-p" type="text" inputmode="numeric" value="${cfg.prefix ?? 24}"></label>
        <label>Borrowed S<input id="b-s" type="text" inputmode="numeric" value="${cfg.borrow ?? 0}"></label>
      </div>
      <div class="bar32" aria-hidden="true"></div>
      <div class="bar-legend small"><span class="zN">N network</span> <span class="zS">S subnet</span> <span class="zH">H host</span></div>
      <div class="out" aria-live="polite"></div>`;
    const q = s => w.querySelector(s), bar = q(".bar32"), out = q(".out");
    const run = () => {
      const a = toInt(q("#b-a").value), p = +q("#b-p").value, s = +q("#b-s").value;
      if (a === null) { out.innerHTML = "<p>Type an address as four numbers 0–255 with dots.</p>"; return; }
      if (!Number.isInteger(p) || p < 0 || p > 32 || !Number.isInteger(s) || s < 0 || p + s > 32) { out.innerHTML = "<p>N and S must be whole numbers with N + S ≤ 32.</p>"; return; }
      const n = p + s, H = 32 - n;
      let bits = ""; for (let i = 31; i >= 0; i--) bits += Math.floor(a / 2 ** i) % 2;
      bar.innerHTML = [...bits].map((b, i) => `<span class="${i < p ? "zN" : i < n ? "zS" : "zH"}${i % 8 === 7 && i < 31 ? " oct" : ""}">${b}</span>`).join("");
      const size = 2 ** H, net = a - (a % size), bc = net + size - 1;
      const maskOct = [0, 1, 2, 3].map(k => 256 - 2 ** (8 - Math.min(8, Math.max(0, n - 8 * k))));
      const hosts = H >= 2 ? size - 2 : (H === 1 ? 2 : 1);
      out.innerHTML = `<table><tbody>
        <tr><td>Mask /${n}</td><td><code>${maskOct.join(".")}</code></td></tr>
        <tr><td>Host bits H</td><td>32 − ${p} − ${s} = <b>${H}</b></td></tr>
        <tr><td>Subnets (2ˢ)</td><td><b>${grp(2 ** s)}</b></td></tr>
        <tr><td>Addresses (2ᴴ)</td><td><b>${grp(size)}</b></td></tr>
        <tr><td>Hosts (2ᴴ − 2)</td><td><b>${grp(hosts)}</b>${H < 2 ? " (/31 and /32 are special cases)" : ""}</td></tr>
        <tr><td>Network</td><td><code>${toStr(net)}/${n}</code></td></tr>
        <tr><td>Hosts</td><td><code>${H >= 2 ? toStr(net + 1) + " – " + toStr(bc - 1) : "–"}</code></td></tr>
        <tr><td>Broadcast</td><td><code>${toStr(bc)}</code></td></tr></tbody></table>`;
      out.querySelectorAll("table").forEach(t => { if (!t.parentElement.classList.contains("tablewrap")) { const d = document.createElement("div"); d.className = "tablewrap"; t.before(d); d.append(t); } });
    };
    w.addEventListener("input", run); run();
  });
})();
