/* Cozinha dos Ancestrais — medição da página de vendas e do blog.
   Lê window.RASTREIO (assets/rastreamento-config.js), carrega só as ferramentas com ID e envia
   os mesmos eventos para todas: dataLayer (GTM), GA4, Google Ads, Meta, TikTok, Pinterest e Clarity.

   Eventos (nomes do GA4; Meta/TikTok recebem o equivalente):
     page_view ............ automático
     view_item_list ....... a página de vendas abriu (lista dos livros)
     view_item ............ o botão de compra de um livro apareceu na tela        (Meta: ViewContent)
     begin_checkout ....... clique para a Hotmart                                 (Meta: InitiateCheckout)
     cta_clique ........... clique nos botões que levam ao catálogo/oferta
     secao_vista .......... cada seção da página que apareceu na tela
     rolagem .............. 25, 50, 75 e 90% da página
     tempo_engajado ....... 30 s, 60 s, 120 s e 300 s com a aba aberta e visível
     faq_aberta ........... pergunta do FAQ aberta
     contato_email ........ clique no e-mail
     receita_lida ......... (blog) chegou ao cartão da receita
     imprimir_receita ..... (blog) clicou em imprimir
   A compra (purchase) acontece no checkout da Hotmart: configure o pixel na própria Hotmart.

   Origem da venda: a 1ª e a última origem (utm_*, gclid, fbclid, ttclid, site de onde veio) ficam
   guardadas no navegador e são enviadas para a Hotmart nos parâmetros src e sck de cada link de compra.
   Na Hotmart: Relatórios de vendas > filtros "Origem (SRC)" e "SCK". */
(function () {
  "use strict";
  var C = window.RASTREIO || {};
  var w = window, d = document;
  var BLOG = location.pathname === "/" || /^\/receitas\//.test(location.pathname);   // a inicial é a lista de receitas
  var PAGINA = BLOG ? "blog" : (location.pathname === "/livros/" ? "vendas" : "vendas_" + location.pathname.replace(/\W+/g, "_").replace(/^_|_$/g, ""));

  // ---------- catálogo (código do produto na Hotmart) ----------
  var LIVROS = {
    I108119934E: { id: "coracao", nome: "Coração Forte & Artérias Limpas", preco: 9.9 },
    V108124073N: { id: "mente", nome: "Mente Jovem & Cérebro Ativo", preco: 9.9 },
    I108124178K: { id: "figado", nome: "Fígado Leve & Desintoxicação", preco: 9.9 },
    Q108124234X: { id: "estomago", nome: "Estômago Calmo & Intestino Vivo", preco: 9.9 },
    Q108124349V: { id: "vitalidade", nome: "Vitalidade & Imunidade de Ferro", preco: 9.9 },
    T108124391Y: { id: "colecao_ouro", nome: "Coleção Ouro (5 livros + 2 bônus)", preco: 39.9 }
  };
  function livroDoLink(a) {
    var m = /pay\.hotmart\.com\/([A-Z0-9]+)/i.exec(a.href || "");
    return m && LIVROS[m[1]] ? Object.assign({ codigo: m[1] }, LIVROS[m[1]]) : null;
  }
  function item(l) {
    return { item_id: l.id, item_name: l.nome, item_brand: "Cozinha dos Ancestrais", item_category: "E-book", price: l.preco, quantity: 1 };
  }

  // ---------- consentimento ----------
  var CHAVE = "cda_consentimento";
  function consentimento() {
    var v = null;
    try { v = localStorage.getItem(CHAVE); } catch (e) {}
    if (v === "concedido" || v === "negado") return v;
    return C.consentimento_padrao === "negado" ? "negado" : "concedido";
  }
  var permitido = consentimento() === "concedido";

  // ---------- dataLayer + Consent Mode v2 ----------
  w.dataLayer = w.dataLayer || [];
  function gtag() { w.dataLayer.push(arguments); }
  w.gtag = w.gtag || gtag;
  var estado = permitido ? "granted" : "denied";
  w.gtag("consent", "default", {
    ad_storage: estado, ad_user_data: estado, ad_personalization: estado,
    analytics_storage: estado, functionality_storage: "granted", security_storage: "granted",
    wait_for_update: 500
  });
  w.dataLayer.push({ tipo_pagina: PAGINA });

  function script(src) {
    var s = d.createElement("script"); s.async = true; s.src = src;
    d.head.appendChild(s); return s;
  }

  // ---------- carregamento das ferramentas ----------
  if (C.gtm) {
    w.dataLayer.push({ "gtm.start": Date.now(), event: "gtm.js" });
    script("https://www.googletagmanager.com/gtm.js?id=" + encodeURIComponent(C.gtm));
  }
  if (C.ga4 || C.google_ads) {
    script("https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(C.ga4 || C.google_ads));
    w.gtag("js", new Date());
    if (C.ga4) w.gtag("config", C.ga4, { tipo_pagina: PAGINA });
    if (C.google_ads) w.gtag("config", C.google_ads);
  }
  if (C.meta_pixel && permitido) {
    !function (f, b, e, v, n, t, s) {
      if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); };
      if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = "2.0"; n.queue = []; t = b.createElement(e); t.async = !0;
      t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s);
    }(w, d, "script", "https://connect.facebook.net/en_US/fbevents.js");
    w.fbq("init", C.meta_pixel);
    w.fbq("track", "PageView");
  }
  if (C.tiktok_pixel && permitido) {
    !function (w, d, t) {
      w.TiktokAnalyticsObject = t; var ttq = w[t] = w[t] || [];
      ttq.methods = ["page", "track", "identify", "instances", "debug", "on", "off", "once", "ready", "alias", "group", "enableCookie", "disableCookie", "holdConsent", "revokeConsent", "grantConsent"];
      ttq.setAndDefer = function (t, e) { t[e] = function () { t.push([e].concat(Array.prototype.slice.call(arguments, 0))); }; };
      for (var i = 0; i < ttq.methods.length; i++) ttq.setAndDefer(ttq, ttq.methods[i]);
      ttq.load = function (e, n) {
        var r = "https://analytics.tiktok.com/i18n/pixel/events.js"; ttq._i = ttq._i || {}; ttq._i[e] = []; ttq._i[e]._u = r;
        ttq._t = ttq._t || {}; ttq._t[e] = +new Date(); ttq._o = ttq._o || {}; ttq._o[e] = n || {};
        var s = d.createElement("script"); s.type = "text/javascript"; s.async = !0; s.src = r + "?sdkid=" + e + "&lib=" + t;
        var a = d.getElementsByTagName("script")[0]; a.parentNode.insertBefore(s, a);
      };
      ttq.load(C.tiktok_pixel); ttq.page();
    }(w, d, "ttq");
  }
  if (C.pinterest_tag && permitido) {
    !function (e) {
      if (!w.pintrk) {
        w.pintrk = function () { w.pintrk.queue.push(Array.prototype.slice.call(arguments)); };
        var n = w.pintrk; n.queue = []; n.version = "3.0";
        var t = d.createElement("script"); t.async = !0; t.src = e;
        var r = d.getElementsByTagName("script")[0]; r.parentNode.insertBefore(t, r);
      }
    }("https://s.pinimg.com/ct/core.js");
    w.pintrk("load", C.pinterest_tag); w.pintrk("page");
  }
  if (C.clarity) {
    (function (c, l, a, r, i, t, y) {
      c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments); };
      t = l.createElement(r); t.async = 1; t.src = "https://www.clarity.ms/tag/" + i;
      y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y);
    })(w, d, "clarity", "script", C.clarity);
    w.clarity("consent", permitido);
    w.clarity("set", "tipo_pagina", PAGINA);
  }

  // ---------- envio de eventos ----------
  var META = { view_item: "ViewContent", begin_checkout: "InitiateCheckout", view_item_list: null };
  var TIKTOK = { view_item: "ViewContent", begin_checkout: "InitiateCheckout" };
  var PINTEREST = { view_item: "pagevisit", begin_checkout: "checkout" };

  function evento(nome, params) {
    params = params || {};
    params.tipo_pagina = PAGINA;
    w.dataLayer.push(Object.assign({ event: nome }, params));      // GTM
    if (C.ga4) w.gtag("event", nome, params);                      // GA4 direto
    var itens = params.items || [];
    if (w.fbq && META[nome]) {
      w.fbq("track", META[nome], {
        content_ids: itens.map(function (i) { return i.item_id; }), content_name: itens.map(function (i) { return i.item_name; }).join(", "),
        content_type: "product", value: params.value, currency: "BRL"
      });
    } else if (w.fbq && !(nome in META)) {
      w.fbq("trackCustom", nome, params.rotulo ? { rotulo: params.rotulo } : {});
    }
    if (w.ttq && TIKTOK[nome]) {
      w.ttq.track(TIKTOK[nome], {
        contents: itens.map(function (i) { return { content_id: i.item_id, content_name: i.item_name, price: i.price, quantity: 1 }; }),
        content_type: "product", value: params.value, currency: "BRL"
      });
    }
    if (w.pintrk && PINTEREST[nome]) w.pintrk("track", PINTEREST[nome], { value: params.value, currency: "BRL", order_quantity: 1 });
    if (w.clarity) w.clarity("event", nome);
  }
  w.cdaEvento = evento;

  // ---------- origem do visitante ----------
  var ORIGEM = "cda_origem";
  function lerOrigens() { try { return JSON.parse(localStorage.getItem(ORIGEM)) || {}; } catch (e) { return {}; } }
  function salvarOrigens(o) { try { localStorage.setItem(ORIGEM, JSON.stringify(o)); } catch (e) {} }
  (function registrarOrigem() {
    var q = new URLSearchParams(location.search), atual = {};
    ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "gclid", "fbclid", "ttclid"].forEach(function (k) {
      if (q.get(k)) atual[k] = q.get(k).slice(0, 80);
    });
    var ref = "";
    try { ref = d.referrer ? new URL(d.referrer).hostname.replace(/^www\./, "") : ""; } catch (e) {}
    if (!atual.utm_source) {
      if (atual.gclid) { atual.utm_source = "google"; atual.utm_medium = "cpc"; }
      else if (atual.fbclid) { atual.utm_source = "facebook"; atual.utm_medium = "social"; }
      else if (atual.ttclid) { atual.utm_source = "tiktok"; atual.utm_medium = "social"; }
      else if (ref && ref !== location.hostname.replace(/^www\./, "")) { atual.utm_source = ref; atual.utm_medium = "referencia"; }
    }
    var o = lerOrigens();
    if (atual.utm_source) {
      atual.quando = new Date().toISOString().slice(0, 10);
      if (!o.primeira) o.primeira = atual;
      o.ultima = atual;
    }
    if (BLOG) {
      var slug = location.pathname.split("/")[2] || "inicio";
      o.blog = slug;   // a página de vendas sabe que a pessoa passou pelo blog
    }
    salvarOrigens(o);
    if (w.clarity && o.ultima) w.clarity("set", "origem", o.ultima.utm_source);
  })();

  function limpa(s) { return String(s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9.-]+/g, "-").replace(/^-|-$/g, "").slice(0, 40); }
  function parametrosHotmart() {
    var o = lerOrigens(), u = o.ultima || {}, p = o.primeira || {};
    var src = BLOG ? "blog" : (u.utm_source ? limpa(u.utm_source) : (o.blog ? "blog" : "direto"));
    var sck = [
      BLOG ? "blog-" + limpa(location.pathname.split("/")[2] || "inicio") : PAGINA,
      limpa(u.utm_medium), limpa(u.utm_campaign), limpa(u.utm_content),
      p.utm_source && p.utm_source !== u.utm_source ? "1a-" + limpa(p.utm_source) : ""
    ].filter(Boolean).join("_");
    var r = { src: src, sck: sck.slice(0, 120) };
    ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"].forEach(function (k) { if (u[k]) r[k] = u[k]; });
    return r;
  }
  function prepararLinks() {
    var ps = parametrosHotmart();
    d.querySelectorAll('a[href*="pay.hotmart.com"]').forEach(function (a) {
      try {
        var url = new URL(a.href);
        Object.keys(ps).forEach(function (k) { url.searchParams.set(k, ps[k]); });
        a.href = url.toString();
      } catch (e) {}
    });
  }

  // ---------- comportamento na página ----------
  function quandoVisivel(el, fn, limiar) {
    if (!("IntersectionObserver" in w)) return;
    var obs = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (en) { if (en.isIntersecting) { obs.unobserve(en.target); fn(en.target); } });
    }, { threshold: limiar || 0.5 });
    obs.observe(el);
  }
  function nomeSecao(s, i) {
    if (s.id) return s.id;
    var h = s.querySelector("h1, h2, h3");
    return h ? limpa(h.textContent).slice(0, 30) : "secao-" + (i + 1);
  }

  function iniciar() {
    prepararLinks();
    var links = Array.prototype.slice.call(d.querySelectorAll('a[href*="pay.hotmart.com"]'));
    var vistos = {};

    if (!BLOG && links.length) {
      var lista = []; links.forEach(function (a) { var l = livroDoLink(a); if (l && !vistos["l" + l.id]) { vistos["l" + l.id] = 1; lista.push(item(l)); } });
      evento("view_item_list", { item_list_id: PAGINA, item_list_name: "Catálogo de e-books", items: lista });
    }
    links.forEach(function (a) {
      var l = livroDoLink(a); if (!l) return;
      quandoVisivel(a, function () {
        if (vistos["v" + l.id]) return; vistos["v" + l.id] = 1;
        evento("view_item", { currency: "BRL", value: l.preco, items: [item(l)] });
      }, 0.6);
    });

    d.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a, button");
      if (!a) return;
      if (a.href && /pay\.hotmart\.com/.test(a.href)) {
        prepararLinks();
        var l = livroDoLink(a);
        if (l) {
          evento("begin_checkout", { currency: "BRL", value: l.preco, items: [item(l)], rotulo: l.id });
          if (C.google_ads && C.google_ads_rotulo_checkout) {
            w.gtag("event", "conversion", { send_to: C.google_ads + "/" + C.google_ads_rotulo_checkout, value: l.preco, currency: "BRL" });
          }
        }
      } else if (a.getAttribute("href") && a.getAttribute("href").charAt(0) === "#") {
        evento("cta_clique", { rotulo: limpa(a.textContent).slice(0, 40) || a.getAttribute("href"), destino: a.getAttribute("href") });
      } else if (a.href && /^mailto:/.test(a.href)) {
        evento("contato_email", {});
      } else if (/window\.print/.test(a.getAttribute("onclick") || "")) {
        evento("imprimir_receita", {});
      } else if (/toggleFaq/.test(a.getAttribute("onclick") || "")) {
        evento("faq_aberta", { rotulo: a.textContent.replace(/\s+/g, " ").replace(/\s*[+−-]\s*$/, "").trim().slice(0, 80) });
      }
    }, true);
    d.querySelectorAll(".faq details").forEach(function (det) {
      det.addEventListener("toggle", function () { if (det.open) evento("faq_aberta", { rotulo: det.querySelector("summary").textContent.trim().slice(0, 80) }); });
    });

    d.querySelectorAll("main section, body > section, footer").forEach(function (s, i) {
      quandoVisivel(s, function () { evento("secao_vista", { rotulo: s.tagName === "FOOTER" ? "rodape" : nomeSecao(s, i) }); }, 0.3);
    });
    var receita = d.getElementById("receita");
    if (receita) quandoVisivel(receita, function () { evento("receita_lida", { rotulo: location.pathname.split("/")[2] }); }, 0.2);

    var marcas = [25, 50, 75, 90], feitas = {};
    w.addEventListener("scroll", function () {
      var total = d.documentElement.scrollHeight - w.innerHeight;
      if (total <= 0) return;
      var pct = (w.scrollY / total) * 100;
      marcas.forEach(function (m) { if (pct >= m && !feitas[m]) { feitas[m] = 1; evento("rolagem", { percentual: m, rotulo: m + "%" }); } });
    }, { passive: true });

    var segundos = 0, tempos = [30, 60, 120, 300];
    setInterval(function () {
      if (d.visibilityState !== "visible") return;
      segundos += 5;
      if (tempos.indexOf(segundos) >= 0) evento("tempo_engajado", { segundos: segundos, rotulo: segundos + "s" });
    }, 5000);

    avisoCookies();
  }

  // ---------- aviso de cookies (LGPD) ----------
  function avisoCookies() {
    try { if (localStorage.getItem(CHAVE)) return; } catch (e) { return; }
    var neg = C.consentimento_padrao === "negado";
    var box = d.createElement("div");
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-label", "Aviso de cookies");
    box.style.cssText = "position:fixed;left:12px;right:12px;bottom:12px;max-width:560px;margin:0 auto;background:#17271C;color:#FBF7F0;" +
      "padding:14px 16px;border-radius:14px;box-shadow:0 10px 40px rgba(0,0,0,.35);font:14px/1.5 'Plus Jakarta Sans',system-ui,sans-serif;z-index:9999";
    box.innerHTML = 'Usamos cookies para medir as visitas e mostrar anúncios. Veja a nossa <a href="/politica-de-privacidade/" style="color:#D4A346">Política de Privacidade</a>.' +
      '<div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap">' +
      '<button data-c="concedido" style="background:#C03E1B;color:#fff;border:0;border-radius:10px;padding:8px 16px;font-weight:700;cursor:pointer">' + (neg ? "Aceitar" : "Ok, entendi") + '</button>' +
      '<button data-c="negado" style="background:transparent;color:#FBF7F0;border:1px solid #EBDCCE;border-radius:10px;padding:8px 16px;cursor:pointer">Recusar</button></div>';
    box.addEventListener("click", function (e) {
      var v = e.target.getAttribute && e.target.getAttribute("data-c");
      if (!v) return;
      try { localStorage.setItem(CHAVE, v); } catch (er) {}
      var g = v === "concedido" ? "granted" : "denied";
      w.gtag("consent", "update", { ad_storage: g, ad_user_data: g, ad_personalization: g, analytics_storage: g });
      if (w.clarity) w.clarity("consent", v === "concedido");
      if (w.fbq) w.fbq("consent", v === "concedido" ? "grant" : "revoke");
      box.remove();
      if (v === "concedido" && neg) location.reload();   // carrega os pixels que estavam bloqueados
    });
    d.body.appendChild(box);
  }

  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", iniciar); else iniciar();
})();
