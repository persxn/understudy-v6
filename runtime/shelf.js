/* The library: the loading screen opens into the graph of books and chapters. Plain JS, offline. */
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const books = JSON.parse($("#us-shelf").textContent);
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const prog = book => { try { return JSON.parse(localStorage.getItem("us:" + book)) || {}; } catch (e) { return {}; } };

  function state(P, s) {
    const q = P.q || {}, solved = s.q.filter(id => q[id] && q[id].solved).length, tried = s.q.filter(id => q[id] && q[id].tries).length;
    if (s.q.length && solved === s.q.length) return "on";
    if (tried || (P.seen || {})[s.id]) return "half";
    return "";
  }
  books.sort((x, y) => y.chapters.length - x.chapters.length);
  function render() {
    const any = books.some(b => Object.keys((prog(b.book).q) || {}).length);
    const k = $(".lib-hero .kicker"); if (k) k.textContent = any ? "Welcome back" : "Welcome";
    $("#lib-graph").innerHTML = books.map(b => {
      const P = prog(b.book), all = b.chapters.flatMap(c => c.sections), done = all.filter(s => state(P, s) === "on").length;
      const mins = all.reduce((a, s) => a + s.time, 0);
      return `<section class="lib-book" aria-label="${esc(b.title)}">
        <a class="lib-bookcard" href="${b.book}/index.html">
          <span class="lb-k">Book</span><span class="lb-t">${esc(b.title)}</span>
          <span class="lb-p">${esc(b.promise)}</span>
          <span class="lb-m">${b.chapters.length} chapter${b.chapters.length === 1 ? "" : "s"} written · ${b.planned.length} planned · ${Math.round(mins / 60)} h · ${done}/${all.length} sections solid</span>
          <span class="lb-go">Open the map →</span></a>
        <ol class="lib-chain">${b.chapters.map(c => {
          const st = c.sections.map(s => state(P, s)), solid = st.filter(x => x === "on").length;
          return `<li><a class="lib-ch" href="${b.book}/${c.slug}.html" style="--chc:${c.colour}">
            <span class="lc-n">CH ${c.num}</span><span class="lc-t">${esc(c.title)}</span>
            <span class="lc-q" aria-label="${solid} of ${c.sections.length} sections solid">${st.map(x => `<i class="${x}"></i>`).join("")}</span>
            <span class="lc-m">${c.sections.length} sections · ${c.sections.reduce((a, s) => a + s.time, 0)} min</span></a></li>`;
        }).join("")}${b.planned.length ? `<li><details class="lib-ch planned"><summary><span class="lc-n">+${b.planned.length}</span> <span class="lc-t">more chapter${b.planned.length === 1 ? "" : "s"} planned</span></summary><ol class="lib-planned">${b.planned.map(([n, t]) => `<li><span class="lc-n">CH ${n}</span> ${esc(t)}</li>`).join("")}</ol></details></li>` : ""}</ol>
      </section>`;
    }).join("");
  }
  render();

  const boot = $("#boot");
  const open = () => { if (!boot || boot.classList.contains("gone")) return; boot.classList.add("opening"); setTimeout(() => boot.classList.add("gone"), reduced ? 0 : 520); try { sessionStorage.setItem("us:booted", "1"); } catch (e) { } };
  let seen = false; try { seen = sessionStorage.getItem("us:booted") === "1"; } catch (e) { }
  if (seen || reduced) { boot.classList.add("gone"); }
  else { boot.classList.add("run"); setTimeout(open, 1500); }
  $(".boot-skip").addEventListener("click", open);
  boot.addEventListener("click", e => { if (e.target === boot) open(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" || e.key === "Enter") open(); });
})();
