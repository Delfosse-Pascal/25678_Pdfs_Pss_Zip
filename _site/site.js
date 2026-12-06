/* Partitions — salle de concert : menus, « ✦ Mes sites », thèmes, polices, visionneuse (+ ambilight),
   pellicules, curseur « note de musique » et explosions de notes. Sans dépendance. Socle : socle_ambien. */
(function () {
  "use strict";
  var D = document, H = D.documentElement;
  var R = H.getAttribute("data-racine") || "./";
  var BUREAU = H.getAttribute("data-bureau") || "../";
  var LECTEUR = H.hasAttribute("data-lecteur");
  var MOD = window.MODULES || {};
  var REDUIT = !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches);

  function lire(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function ecrire(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* bloqué en file:// */ } }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  var THEMES = [
    ["clair", "Papier à musique (clair)"], ["sombre", "Salle de concert (sombre)"], ["lavande", "Lavande de Provence"],
    ["nuit", "Nuit d’encre"], ["menthe", "Menthe glacée"], ["foret", "Forêt profonde"],
    ["coucher", "Coucher de soleil"], ["braise", "Braise"], ["lagon", "Lagon"], ["abysses", "Abysses"],
    ["journal", "Papier journal"], ["ardoise", "Ardoise"], ["barbe", "Barbe à papa"], ["neon", "Néon rétro"],
    ["sable", "Sable du désert"], ["chocolat", "Chocolat chaud"], ["citron", "Citron pressé"],
    ["terminal", "Terminal vert"], ["givre", "Givre nordique"], ["aurore", "Aurore boréale"],
    ["cerise", "Cerise"], ["vin", "Vin de Bourgogne"], ["minuit", "Minuit doré"]
  ];
  // Table des 9 polices posée par le script anti-flash du <head>
  var POLICES = window.POLICES || [["Calligraphie", "'Segoe Script','Brush Script MT',cursive"]];

  /* ---------- Thème ---------- */
  function themeActif() { return H.getAttribute("data-theme") || "clair"; }
  function appliquerTheme(id) {
    if (!THEMES.some(function (t) { return t[0] === id; })) return;
    H.setAttribute("data-theme", id);
    var bs = D.querySelectorAll("#panneau-themes .btn-theme");
    for (var i = 0; i < bs.length; i++) bs[i].setAttribute("aria-pressed", bs[i].getAttribute("data-theme-id") === id ? "true" : "false");
  }
  // Transition animée : fondu radial depuis le bouton cliqué (View Transitions), rien en mouvement réduit
  function changerTheme(id, x, y) {
    ecrire("theme", id);
    if (REDUIT || !D.startViewTransition || H.classList.contains("effets-reduits")) { appliquerTheme(id); return; }
    H.style.setProperty("--tx", x + "px"); H.style.setProperty("--ty", y + "px");
    try { D.startViewTransition(function () { appliquerTheme(id); }); } catch (e) { appliquerTheme(id); }
  }

  /* ---------- Police ---------- */
  function indicePolice() {
    var n = lire("police"), i;
    for (i = 0; i < POLICES.length; i++) if (POLICES[i][0] === n) return i;
    return 0;
  }
  function appliquerPolice(i) {
    var p = POLICES[i] || POLICES[0];
    H.style.setProperty("--police", p[1]);
    var b = D.getElementById("btn-police");
    if (b) b.textContent = "Aa " + p[0];
  }

  /* ---------- Réparation des menus (menu.js injecte nav.menu DANS notre header) + « ✦ Mes sites » ---------- */
  function entreeMesSites(menu) {
    var ul = menu.querySelector("ul");
    if (!ul) { ul = D.createElement("ul"); menu.appendChild(ul); }
    var li = ul.querySelector("li.li-mes-sites");
    if (!li) {
      li = D.createElement("li"); li.className = "li-mes-sites";
      li.innerHTML = '<a href="#galaxie" id="btn-mes-sites" role="button" aria-haspopup="dialog">✦ Mes sites</a>';
    }
    if (ul.lastElementChild !== li) ul.appendChild(li); // toujours la dernière entrée
  }
  function reparerMenus() {
    var b = D.body; if (!b) return;
    var soc = D.querySelector("nav.social-menu"), tb = D.querySelector("header.toolbar");
    var menus = D.querySelectorAll("nav.menu"), menu = null, i;
    for (i = 0; i < menus.length; i++) if (!menus[i].classList.contains("menu-local")) { menu = menus[i]; break; }
    for (i = 0; i < menus.length; i++) if (menus[i] !== menu && (menu || i > 0)) menus[i].parentNode.removeChild(menus[i]);
    if (!menu) menu = D.querySelector("nav.menu");
    if (LECTEUR) { if (menu) menu.parentNode.removeChild(menu); return; }
    if (!menu) { // hors-ligne : menu distant absent → notre menu local avec la seule entrée « ✦ Mes sites »
      menu = D.createElement("nav"); menu.className = "menu menu-local"; menu.setAttribute("aria-label", "Menu");
    }
    if (soc && b.firstElementChild !== soc) b.insertBefore(soc, b.firstChild);
    if (soc) { if (soc.nextElementSibling !== menu) soc.insertAdjacentElement("afterend", menu); }
    else if (b.firstElementChild !== menu) b.insertBefore(menu, b.firstChild);
    if (tb && menu.nextElementSibling !== tb) menu.insertAdjacentElement("afterend", tb);
    [soc, menu, tb].forEach(function (e) { if (e) e.removeAttribute("style"); });
    entreeMesSites(menu);
    appliquerPolice(indicePolice());
  }

  /* ---------- Panneau des thèmes ---------- */
  function panneau() { return D.getElementById("panneau-themes"); }
  function construirePanneau(p) {
    if (p.querySelector(".grille-themes")) return;
    var h = '<p class="panneau-titre">Choisissez votre ambiance (' + THEMES.length + ' thèmes)</p><div class="grille-themes">';
    THEMES.forEach(function (t) {
      h += '<button type="button" class="btn-theme apercu-' + t[0] + '" data-theme-id="' + t[0] + '" aria-pressed="false">' +
        '<span class="pastilles" aria-hidden="true"><i></i><i></i><i></i></span><span>' + t[1] + '</span></button>';
    });
    p.innerHTML = h + "</div>";
    appliquerTheme(themeActif());
  }
  function ouvrirPanneau() {
    var p = panneau(), b = D.getElementById("btn-themes");
    if (!p || !b) return;
    construirePanneau(p);
    p.hidden = false; b.setAttribute("aria-expanded", "true");
    var actif = p.querySelector('.btn-theme[aria-pressed="true"]') || p.querySelector(".btn-theme");
    if (actif) actif.focus();
  }
  function fermerPanneau(rendreFocus) {
    var p = panneau(), b = D.getElementById("btn-themes");
    if (!p || p.hidden) return;
    p.hidden = true; if (b) { b.setAttribute("aria-expanded", "false"); if (rendreFocus) b.focus(); }
  }

  /* ---------- Fenêtre lecteur ---------- */
  function message(txt) {
    var m = D.getElementById("message-popup");
    if (!m) { m = D.createElement("div"); m.id = "message-popup"; m.setAttribute("role", "alert"); D.body.appendChild(m); }
    m.textContent = txt; m.hidden = false;
    clearTimeout(message.t); message.t = setTimeout(function () { m.hidden = true; }, 7000);
  }
  function fenetre(idBouton, page, nom, dimensions) {
    var w = null;
    try { w = window.open("", nom, dimensions); } catch (e) { w = null; }
    if (!w) { message("Autorisez les fenêtres pop-up pour ce site afin d’ouvrir le lecteur de musique."); return; }
    var aCharger;
    // Fenêtre neuve = about:blank (même origine). Lecteur déjà ouvert en file:// = autre origine → exception → ne pas recharger.
    try { var h = w.location.href; aCharger = h === "about:blank" || h.indexOf(page) < 0; } catch (e) { aCharger = false; }
    if (aCharger) w.location.href = new URL(R + "_site/" + page, location.href).href;
    try { w.focus(); } catch (e) { /* rien */ }
    var b = D.getElementById(idBouton); if (b) b.setAttribute("data-ouvert", "1");
  }

  /* ---------- Module 1 : Galaxie des sites (« ✦ Mes sites ») ---------- */
  var gx = null, gxOrigine = null;
  function racineAbs() { return new URL(R, location.href).href; }
  function carteSite(s, ici) {
    var nouveau = s.date && (Date.now() - new Date(s.date + "T00:00:00").getTime()) < 7 * 864e5;
    var img = s.apercu ? '<img src="' + esc(BUREAU + s.apercu.split("/").map(encodeURIComponent).join("/")) + '" alt="" loading="lazy">' : '<span class="gx-vide" aria-hidden="true">✦</span>';
    return '<li><a class="gx-carte' + (ici ? " ici" : "") + '" href="' + esc(BUREAU + s.chemin.split("/").map(encodeURIComponent).join("/") + "/index.html") + '"' +
      (ici ? ' aria-current="page"' : "") + ">" + '<span class="gx-apercu">' + img + "</span>" +
      '<span class="gx-titre">' + esc(s.titre) + "</span>" +
      '<span class="gx-meta">' + (s.medias != null ? esc(s.medias) + " médias · " : "") + esc(s.date || "") + "</span>" +
      (nouveau ? '<span class="gx-badge">Nouveau</span>' : "") + (ici ? '<span class="gx-ici">Vous êtes ici</span>' : "") + "</a></li>";
  }
  function remplirGalaxie() {
    var reg = window.SITES_PASCAL, zone = gx.querySelector(".gx-liste"), info = gx.querySelector(".gx-info");
    if (!reg || !reg.sites) { zone.innerHTML = ""; info.textContent = "Registre des sites introuvable : lancez actualiser_sites.py"; return; }
    var q = gx.querySelector("#gx-recherche").value.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
    var tri = gx.querySelector("#gx-tri").value, ici = racineAbs();
    var l = reg.sites.filter(function (s) { return (s.titre + " " + s.chemin).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().indexOf(q) >= 0; });
    l.sort(tri === "nom" ? function (a, b) { return a.titre.localeCompare(b.titre, "fr"); } : function (a, b) { return (b.date || "").localeCompare(a.date || ""); });
    zone.innerHTML = l.map(function (s) { return carteSite(s, new URL(BUREAU + s.chemin + "/", location.href).href === ici); }).join("");
    info.textContent = l.length + " site" + (l.length > 1 ? "s" : "") + " sur " + reg.sites.length + (reg.maj ? " · registre du " + reg.maj.replace("T", " à ") : "");
  }
  function ouvrirGalaxie(depuis) {
    if (!gx) {
      gx = D.createElement("div"); gx.id = "galaxie"; gx.hidden = true;
      gx.setAttribute("role", "dialog"); gx.setAttribute("aria-modal", "true"); gx.setAttribute("aria-labelledby", "gx-titre");
      gx.innerHTML = '<div class="gx-boite"><button type="button" class="gx-fermer" aria-label="Fermer">×</button>' +
        '<h2 id="gx-titre">✦ Mes sites</h2><div class="gx-outils"><label>Rechercher <input id="gx-recherche" type="search" autocomplete="off"></label>' +
        '<label>Trier <select id="gx-tri"><option value="date">par date</option><option value="nom">par nom</option></select></label></div>' +
        '<p class="gx-info" aria-live="polite"></p><ul class="gx-liste"></ul></div>';
      D.body.appendChild(gx);
      gx.querySelector(".gx-fermer").addEventListener("click", fermerGalaxie);
      gx.addEventListener("click", function (e) { if (e.target === gx) fermerGalaxie(); });
      gx.querySelector("#gx-recherche").addEventListener("input", remplirGalaxie);
      gx.querySelector("#gx-tri").addEventListener("change", remplirGalaxie);
      gx.addEventListener("keydown", function (e) {
        var cartes = [].slice.call(gx.querySelectorAll(".gx-carte")), i = cartes.indexOf(D.activeElement);
        if (e.key === "Escape") { e.preventDefault(); fermerGalaxie(); }
        else if (i >= 0 && /^Arrow(Right|Down|Left|Up)$/.test(e.key)) {
          e.preventDefault();
          var pas = /Right|Down/.test(e.key) ? 1 : -1;
          cartes[(i + pas + cartes.length) % cartes.length].focus();
        }
      });
    }
    gxOrigine = depuis || null;
    if (depuis && depuis.getBoundingClientRect) {
      var r = depuis.getBoundingClientRect();
      gx.style.setProperty("--ox", (r.left + r.width / 2) + "px"); gx.style.setProperty("--oy", (r.top + r.height / 2) + "px");
    }
    remplirGalaxie();
    gx.hidden = false; gx.classList.remove("ouvre"); void gx.offsetWidth; gx.classList.add("ouvre");
    gx.querySelector("#gx-recherche").focus();
  }
  function fermerGalaxie() {
    if (!gx || gx.hidden) return;
    gx.hidden = true;
    var o = D.getElementById("btn-mes-sites") || gxOrigine; if (o) o.focus();
  }

  /* ---------- Clics (délégation : survit au innerHTML de menu.js) ---------- */
  function surClic(e) {
    var p = panneau(), cible = e.target.closest ? e.target.closest("button, a") : null;
    if (p && !p.hidden && !(e.target.closest && e.target.closest("#panneau-themes, #btn-themes"))) fermerPanneau(false);
    if (!cible) return;
    switch (cible.id) {
      case "btn-musique": fenetre("btn-musique", "musique.html", "lecteurPascal", "width=420,height=700"); return;
      case "btn-police": {
        var i = (indicePolice() + 1) % POLICES.length;
        ecrire("police", POLICES[i][0]); appliquerPolice(i); return;
      }
      case "btn-themes": if (p && !p.hidden) fermerPanneau(false); else ouvrirPanneau(); return;
      case "btn-mes-sites": e.preventDefault(); ouvrirGalaxie(cible); return;
    }
    if (cible.classList.contains("btn-theme")) {
      var r = cible.getBoundingClientRect();
      changerTheme(cible.getAttribute("data-theme-id"), r.left + r.width / 2, r.top + r.height / 2);
      fermerPanneau(true);
    }
  }

  /* ---------- Infos médias (dimensions, durée lues par le navigateur) ---------- */
  function mmss(s) { if (!isFinite(s)) return "?"; s = Math.round(s); return Math.floor(s / 60) + ":" + ("0" + (s % 60)).slice(-2); }
  function infosMedias() {
    D.querySelectorAll(".media img").forEach(function (img) {
      var art = img.closest(".media"), d = art && art.querySelector(".dims");
      if (!d || d.hasAttribute("data-fixe")) return;
      function f() { if (img.naturalWidth) d.textContent = img.naturalWidth + " × " + img.naturalHeight + " px"; }
      if (img.complete) f(); img.addEventListener("load", f);
    });
    D.querySelectorAll(".media audio").forEach(function (m) {
      var art = m.closest(".media");
      function f() { var du = art.querySelector(".duree"); if (du && isFinite(m.duration)) du.textContent = mmss(m.duration); }
      if (m.readyState >= 1) f(); m.addEventListener("loadedmetadata", f);
    });
  }
  function exclusiviteMedias() {
    D.addEventListener("play", function (e) {
      D.querySelectorAll("video, audio").forEach(function (m) { if (m !== e.target) m.pause(); });
      var a = e.target.closest && e.target.closest(".media"); if (a) a.classList.add("tourne");
    }, true);
    ["pause", "ended"].forEach(function (ev) {
      D.addEventListener(ev, function (e) { var a = e.target.closest && e.target.closest(".media"); if (a) a.classList.remove("tourne"); }, true);
    });
  }

  /* ---------- Visionneuse (+ module 4 : ambilight) ---------- */
  var lb = null, lbItems = [], lbIndex = 0, lbOrigine = null;
  function signaler(etat, img) {
    try { D.dispatchEvent(new CustomEvent("visionneuse", { detail: { etat: etat, el: lbItems[lbIndex] || null, img: img || null } })); } catch (e) { /* rien */ }
  }
  function lightbox() {
    lbItems = Array.prototype.slice.call(D.querySelectorAll("main [data-lb]"));
    if (!lbItems.length) return;
    lb = D.createElement("div");
    lb.id = "lightbox"; lb.hidden = true;
    lb.setAttribute("role", "dialog"); lb.setAttribute("aria-modal", "true"); lb.setAttribute("aria-label", "Visionneuse");
    lb.innerHTML = '<div class="lb-halo" aria-hidden="true"></div>' +
      '<button type="button" class="lb-fermer" aria-label="Fermer">×</button>' +
      '<button type="button" class="lb-prec" aria-label="Précédent">←</button>' +
      '<figure><div class="lb-media"></div><figcaption><span class="lb-compteur"></span> · <span class="lb-nom"></span> · <span class="lb-dims"></span>' +
      '<span class="lb-info"></span><a class="lb-original" target="_blank" rel="noopener" hidden>📄 Ouvrir le PDF</a></figcaption></figure>' +
      '<button type="button" class="lb-suiv" aria-label="Suivant">→</button>';
    D.body.appendChild(lb);
    lb.querySelector(".lb-fermer").addEventListener("click", fermerLb);
    lb.querySelector(".lb-prec").addEventListener("click", function () { montrerLb(lbIndex - 1); });
    lb.querySelector(".lb-suiv").addEventListener("click", function () { montrerLb(lbIndex + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb || e.target.tagName === "FIGURE") fermerLb(); });
    lbItems.forEach(function (el, i) {
      el.addEventListener("click", function (e) { e.preventDefault(); lbOrigine = el; ouvrirLb(i); });
    });
  }
  function ouvrirLb(i) {
    D.querySelectorAll("video, audio").forEach(function (m) { m.pause(); });
    lb.hidden = false; montrerLb(i, true); lb.querySelector(".lb-fermer").focus();
  }
  function montrerLb(i, premier) {
    var n = lbItems.length; lbIndex = (i + n) % n;
    var el = lbItems[lbIndex], src = el.getAttribute("data-lb"), nom = el.getAttribute("data-nom") || "";
    var zone = lb.querySelector(".lb-media"), dims = lb.querySelector(".lb-dims"), orig = lb.querySelector(".lb-original");
    zone.innerHTML = ""; dims.textContent = "…";
    lb.querySelector(".lb-compteur").textContent = (lbIndex + 1) + " / " + n;
    lb.querySelector(".lb-nom").textContent = nom;
    lb.querySelector(".lb-info").textContent = el.getAttribute("data-info") ? " · " + el.getAttribute("data-info") : "";
    if (el.getAttribute("data-original")) { orig.href = el.getAttribute("data-original"); orig.hidden = false; } else orig.hidden = true;
    var c = (el.getAttribute("data-couleurs") || "").split(","), halo = lb.querySelector(".lb-halo");
    if (MOD.ambilight && c[0]) {
      halo.style.setProperty("--c1", c[0]); halo.style.setProperty("--c2", c[1] || c[0]); halo.style.setProperty("--c3", c[2] || c[0]);
      halo.classList.add("actif");
    } else halo.classList.remove("actif");
    var m = D.createElement("img"); m.alt = nom;
    m.addEventListener("load", function () { dims.textContent = m.naturalWidth + " × " + m.naturalHeight + " px"; });
    m.src = src;
    zone.appendChild(m);
    signaler(premier ? "ouverte" : "change", m);
  }
  function fermerLb() {
    if (!lb || lb.hidden) return;
    lb.hidden = true; lb.querySelector(".lb-media").innerHTML = "";
    signaler("fermee", null);
    if (lbOrigine) lbOrigine.focus();
  }

  /* ---------- Clavier global ---------- */
  function surTouche(e) {
    if (lb && !lb.hidden) {
      if (e.key === "Escape") { e.preventDefault(); fermerLb(); }
      else if (e.key === "ArrowRight") { e.preventDefault(); montrerLb(lbIndex + 1); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); montrerLb(lbIndex - 1); }
      return;
    }
    var p = panneau();
    if (e.key === "Escape" && p && !p.hidden) { e.preventDefault(); fermerPanneau(true); }
  }

  /* ---------- Pellicule « Copeaux » : inclinaison, molette, flèches ---------- */
  function inclinaisons() {
    D.querySelectorAll(".carte-pellicule, .case").forEach(function (c) {
      c.style.setProperty("--r", (Math.random() * 4 - 2).toFixed(2) + "deg");
    });
  }
  function pellicules() {
    D.querySelectorAll(".pellicule").forEach(function (p) {
      p.addEventListener("wheel", function (e) {
        if (Math.abs(e.deltaY) > Math.abs(e.deltaX) && p.scrollWidth > p.clientWidth) { p.scrollLeft += e.deltaY; e.preventDefault(); }
      }, { passive: false });
      p.addEventListener("keydown", function (e) {
        if (e.target !== p) return;
        var pas = 290;
        if (e.key === "ArrowRight") { p.scrollBy({ left: pas }); e.preventDefault(); }
        if (e.key === "ArrowLeft") { p.scrollBy({ left: -pas }); e.preventDefault(); }
      });
    });
  }

  /* ---------- Pellicule défilante automatique (bas de chaque page) ---------- */
  function piedPellicule() {
    var data = window.DONNEES_PELLICULE, titre = window.DONNEES_PELLICULE_TITRE || "Défilé des images";
    if (LECTEUR || !data || !data.length || D.querySelector(".pied-pellicule")) return;
    function liste(copie) {
      var h = '<ul' + (copie ? ' aria-hidden="true"' : "") + ">";
      data.forEach(function (d) {
        h += '<li><a href="' + esc(R + d.l) + '"' + (copie ? ' tabindex="-1"' : "") + '><img src="' + esc(R + d.i) +
          '" alt="' + (copie ? "" : esc(d.n)) + '" loading="lazy" decoding="async" width="180" height="101"><span>' + esc(d.n) + "</span></a></li>";
      });
      return h + "</ul>";
    }
    var f = D.createElement("footer");
    f.className = "pied-pellicule";
    f.setAttribute("aria-label", titre);
    f.innerHTML = "<h2>" + esc(titre) + "</h2><p class=\"note\">Survolez pour mettre en pause · cliquez une miniature pour ouvrir la partition</p>" +
      '<div class="pied-fenetre"><div class="pied-piste">' + liste(false) + liste(true) + "</div></div>";
    D.body.appendChild(f);
  }

  /* ---------- Module 2 : curseur « note de musique » + module 12 : explosions de notes ---------- */
  var CURSEUR = null;
  function curseur() {
    if (!window.matchMedia || !matchMedia("(pointer: fine)").matches) return; // tactile / stylet : curseur système
    var SEL = "a, button, summary, input, select, textarea, label, audio, video, canvas.onde, [data-lb], [role=button]";
    H.classList.add("curseur-actif");
    var c = D.createElement("div"); c.id = "curseur"; c.setAttribute("aria-hidden", "true");
    c.innerHTML = '<div class="c-forme">' +
      '<svg class="c-note" viewBox="0 0 40 52" width="40" height="52"><ellipse cx="15" cy="40" rx="11" ry="7.5" transform="rotate(-20 15 40)"/><path d="M25 37V5"/></svg>' +
      '<svg class="c-cle" viewBox="0 0 40 64" width="40" height="64"><path d="M22 56c-6 2-12-2-11-8 1-5 7-7 10-3 2 3 0 7-3 6M20 60l-5-50c0-6 6-8 8-3 3 7-3 13-9 18-6 5-8 11-5 17 3 6 13 7 17 1 4-6-1-13-8-12-6 1-8 8-4 11"/></svg>' +
      '<span class="c-viseur"><i></i><i></i></span><span class="c-caret"></span></div>' +
      '<span class="c-centre"></span><span class="c-libelle"></span>';
    D.body.appendChild(c);
    var forme = c.querySelector(".c-forme"), libelle = c.querySelector(".c-libelle");
    var cv = null, ctx = null, points = [], parts = [], ondes = [];
    var encreSombre = true;
    function couleurs() {
      var s = getComputedStyle(H);
      var f = (s.getPropertyValue("--fond") || "#fff").trim();
      var m = /^#?([\da-f]{2})([\da-f]{2})([\da-f]{2})/i.exec(f);
      encreSombre = !m || (parseInt(m[1], 16) * 0.3 + parseInt(m[2], 16) * 0.59 + parseInt(m[3], 16) * 0.11) > 128;
      couleurs.acc = [(s.getPropertyValue("--accent1") || "#7a1430").trim(), (s.getPropertyValue("--accent2") || "#c9a23a").trim(), "#c9a23a"];
    }
    function taille() { var r = window.devicePixelRatio || 1; cv.width = innerWidth * r; cv.height = innerHeight * r; ctx.setTransform(r, 0, 0, r, 0, 0); }
    if (!REDUIT) {
      cv = D.createElement("canvas"); cv.id = "curseur-trainee"; cv.setAttribute("aria-hidden", "true");
      D.body.appendChild(cv); ctx = cv.getContext("2d"); taille(); addEventListener("resize", taille);
      couleurs();
      new MutationObserver(couleurs).observe(H, { attributes: true, attributeFilter: ["data-theme"] });
    }
    var mx = -100, my = -100, x = -100, y = -100, vx = 0, bouge = false, boucle = false, parcours = 0;
    var GLYPHES = ["♪", "♫", "♩", "♬"];
    function maxParts() { return H.classList.contains("effets-reduits") ? 60 : 160; }
    function lancer() { if (!boucle) { boucle = true; requestAnimationFrame(pas); } }
    function pas(t) {
      var f = REDUIT ? 1 : 0.32;
      var nx = x + (mx - x) * f; vx = nx - x; x = nx; y += (my - y) * f;
      c.style.transform = "translate3d(" + x.toFixed(1) + "px," + y.toFixed(1) + "px,0)";
      forme.style.transform = "rotate(" + Math.max(-25, Math.min(25, vx * 1.4)).toFixed(1) + "deg)"; // inclinaison selon la vitesse
      var vivant = Math.abs(mx - x) > 0.3 || Math.abs(my - y) > 0.3;
      if (ctx) {
        ctx.clearRect(0, 0, innerWidth, innerHeight);
        var maintenant = performance.now();
        while (points.length && maintenant - points[0].t > 450) points.shift();
        if (points.length > 2) { // ruban de portée : 5 lignes parallèles qui suivent le tracé
          var ink = encreSombre ? "31,24,19" : "230,192,98";
          for (var l = -2; l <= 2; l++) {
            ctx.beginPath();
            for (var k = 0; k < points.length; k++) {
              var p0 = points[Math.max(0, k - 1)], p1 = points[Math.min(points.length - 1, k + 1)];
              var dx = p1.x - p0.x, dy = p1.y - p0.y, n = Math.hypot(dx, dy) || 1;
              var px = points[k].x - dy / n * l * 3.2, py = points[k].y + dx / n * l * 3.2;
              if (k === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
            }
            ctx.strokeStyle = "rgba(" + ink + ",0.5)"; ctx.lineWidth = 1; ctx.stroke();
          }
          vivant = true;
        }
        for (var i = ondes.length - 1; i >= 0; i--) { // accord : ondes concentriques au clic
          var o = ondes[i]; o.r += 2.6; o.a -= 0.035;
          if (o.a <= 0) { ondes.splice(i, 1); continue; }
          if (o.r <= 0) continue; // ondes retardées (accord) : pas encore visibles
          ctx.beginPath(); ctx.arc(o.x, o.y, o.r, 0, 6.2832); ctx.strokeStyle = "rgba(201,162,58," + o.a.toFixed(2) + ")"; ctx.lineWidth = 2; ctx.stroke();
        }
        ctx.textAlign = "center"; ctx.textBaseline = "middle";
        for (var j = parts.length - 1; j >= 0; j--) {
          var q = parts[j];
          q.x += q.vx + Math.sin((t || 0) / 180 + q.ph) * q.sway; q.y += q.vy; q.vy += q.g; q.rot += q.vr; q.a -= q.da;
          if (q.a <= 0) { parts.splice(j, 1); continue; }
          ctx.save(); ctx.translate(q.x, q.y); ctx.rotate(q.rot); ctx.globalAlpha = q.a;
          ctx.font = q.s + "px Georgia,'Segoe UI Symbol',serif"; ctx.fillStyle = q.c;
          if (!H.classList.contains("effets-reduits")) { ctx.shadowBlur = 4; ctx.shadowColor = encreSombre ? "rgba(255,247,230,.9)" : "rgba(0,0,0,.8)"; }
          ctx.fillText(q.g0, 0, 0); ctx.restore();
        }
        if (parts.length || ondes.length) vivant = true;
      }
      if (vivant) requestAnimationFrame(pas);
      else { boucle = false; if (ctx) ctx.clearRect(0, 0, innerWidth, innerHeight); }
    }
    function note(px, py, explosion) {
      if (parts.length >= maxParts()) parts.shift();
      var ang = Math.random() * 6.2832, v = explosion ? 2 + Math.random() * 3.5 : 0;
      parts.push({ x: px, y: py, vx: explosion ? Math.cos(ang) * v : (Math.random() - 0.5) * 0.4, vy: explosion ? Math.sin(ang) * v - 1.5 : -0.7 - Math.random() * 0.5,
        g: explosion ? 0.09 : 0, sway: explosion ? 0 : 0.6, ph: Math.random() * 6, rot: (Math.random() - 0.5) * 0.6, vr: explosion ? (Math.random() - 0.5) * 0.2 : 0,
        a: 1, da: explosion ? 0.018 : 0.012, s: explosion ? 14 + Math.random() * 12 : 13 + Math.random() * 6,
        g0: GLYPHES[(Math.random() * 4) | 0], c: explosion ? couleurs.acc[(Math.random() * 3) | 0] : (encreSombre ? "#1f1813" : "#e6c062") });
    }
    D.addEventListener("mousemove", function (e) {
      if (!bouge || REDUIT) { x = e.clientX; y = e.clientY; }
      parcours += Math.hypot(e.clientX - mx, e.clientY - my);
      mx = e.clientX; my = e.clientY;
      bouge = true; c.classList.add("visible");
      if (ctx) {
        points.push({ x: mx, y: my, t: performance.now() }); if (points.length > 40) points.shift();
        if (parcours > 140) { parcours = 0; note(mx, my, false); }
      }
      lancer();
    }, { passive: true });
    D.addEventListener("mouseout", function (e) { if (!e.relatedTarget) c.classList.remove("visible"); });
    function libelleDe(el) {
      if (el.matches("input:not([type=range]):not([type=checkbox]):not([type=radio]), textarea")) return ["texte", ""];
      if (el.matches("[data-lb]")) return ["image", "Voir"];
      if (el.matches("audio, canvas.onde")) return ["lien", "Écouter"];
      if (el.matches("summary")) return ["lien", "Déplier"];
      if (el.matches("a")) {
        var h = (el.getAttribute("href") || "").toLowerCase();
        if (/\.pdf$|\.ly$|\.ps$/.test(h)) return ["lien", "Lire"];
        if (/\.midi?$|\.mp3$/.test(h)) return ["lien", "Écouter"];
        if (/\.zip$/.test(h) || el.hasAttribute("download")) return ["lien", "Télécharger"];
        return ["lien", "Ouvrir"];
      }
      return ["lien", ""];
    }
    D.addEventListener("mouseover", function (e) {
      var el = e.target.closest ? e.target.closest(SEL) : null;
      c.classList.remove("survol", "sur-image", "sur-texte");
      if (!el) { libelle.textContent = ""; return; }
      var l = libelleDe(el);
      c.classList.add(l[0] === "image" ? "sur-image" : l[0] === "texte" ? "sur-texte" : "survol");
      libelle.textContent = l[1];
    });
    D.addEventListener("mousedown", function (e) {
      c.classList.remove("clic"); void c.offsetWidth; c.classList.add("clic");
      if (!ctx || !MOD.explosions) return;
      if (e.target.closest && e.target.closest("input, textarea, select, [contenteditable]")) return; // jamais sur les champs
      ondes.push({ x: e.clientX, y: e.clientY, r: 6, a: 0.9 }, { x: e.clientX, y: e.clientY, r: -6, a: 0.9 }, { x: e.clientX, y: e.clientY, r: -18, a: 0.9 });
      var n = H.classList.contains("effets-reduits") ? 8 : 8 + ((Math.random() * 7) | 0);
      for (var k = 0; k < n; k++) note(e.clientX, e.clientY, true);
      lancer();
    });
    CURSEUR = { particules: function () { return parts.length; }, points: function () { return points.length; } };
  }

  /* ---------- Synchronisation entre pages et fenêtres ---------- */
  window.addEventListener("storage", function (e) {
    if (e.key === "theme" && e.newValue) appliquerTheme(e.newValue);
    if (e.key === "police") appliquerPolice(indicePolice());
  });

  window.SITE = {
    themes: THEMES, polices: POLICES, indicePolice: indicePolice,
    appliquerTheme: function (id) { ecrire("theme", id); appliquerTheme(id); },
    appliquerPolice: function (i) { if (POLICES[i]) { ecrire("police", POLICES[i][0]); appliquerPolice(i); } },
    ouvrirGalaxie: function () { ouvrirGalaxie(D.getElementById("btn-mes-sites")); },
    curseur: function () { return CURSEUR; }
  };

  function init() {
    reparerMenus();
    appliquerTheme(themeActif());
    D.addEventListener("click", surClic);
    D.addEventListener("keydown", surTouche);
    infosMedias(); exclusiviteMedias(); lightbox();
    inclinaisons(); pellicules(); piedPellicule(); curseur();
  }
  if (D.readyState === "loading") D.addEventListener("DOMContentLoaded", init); else init();
  D.addEventListener("DOMContentLoaded", reparerMenus); // après le DOMContentLoaded de menu.js (chargé avant nous)
  window.addEventListener("load", reparerMenus);
  setTimeout(reparerMenus, 800);
})();
