/* Código compartido por todas las páginas de Cielo Verde:
   idioma, aviso de cookies y Google Analytics 4 (solo con permiso). */
(function () {
  // ===================== CONFIGURACIÓN =====================
  // ID de medición de Google Analytics 4 (empieza con "G-").
  // Mientras esté vacío, NO se carga Analytics y NO aparece el aviso de cookies,
  // porque el sitio no usa cookies.
  var GA_ID = "";
  // =========================================================

  // Forzar HTTPS si alguien entra por http:// (excepto pruebas locales)
  if (location.protocol === "http:" && !/^(localhost|127\.|192\.168\.)/.test(location.hostname)) {
    location.replace("https:" + location.href.slice(5));
  }

  function guardar(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function leer(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }

  // ---------- Idioma ----------
  function ponerIdioma(lang) {
    document.documentElement.className = lang;
    document.documentElement.lang = lang;
    document.querySelectorAll(".idioma button").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.lang === lang));
    });
    guardar("idioma", lang);
    document.dispatchEvent(new CustomEvent("idioma", { detail: lang }));
  }
  window.cvIdioma = function () { return document.documentElement.lang === "en" ? "en" : "es"; };
  document.querySelectorAll(".idioma button").forEach(function (b) {
    b.addEventListener("click", function () { ponerIdioma(b.dataset.lang); });
  });
  var inicial = leer("idioma") || ((navigator.language || "es").indexOf("es") === 0 ? "es" : "en");
  ponerIdioma(inicial);

  // ---------- Google Analytics 4 ----------
  function cargarGA() {
    if (!GA_ID || window.gtag) return;
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(GA_ID);
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", GA_ID, { anonymize_ip: true });
  }
  // Registrar clics importantes (solo si Analytics está activo)
  window.cvEvento = function (nombre, datos) {
    if (window.gtag) window.gtag("event", nombre, datos || {});
  };
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a");
    if (!a) return;
    if (a.href.indexOf("wa.me/c/") > -1) window.cvEvento("ver_catalogo");
    else if (a.href.indexOf("wa.me/") > -1) window.cvEvento("clic_whatsapp", { ubicacion: a.dataset.ubicacion || "" });
    else if (a.href.indexOf("maps.google") > -1) window.cvEvento("como_llegar");
    else if (a.href.indexOf("tel:") === 0) window.cvEvento("llamar");
  });

  // ---------- Aviso de cookies ----------
  function mostrarAviso() {
    if (document.getElementById("aviso-cookies")) return;
    var d = document.createElement("div");
    d.id = "aviso-cookies";
    d.setAttribute("role", "dialog");
    d.setAttribute("aria-live", "polite");
    d.setAttribute("aria-label", "Cookies");
    d.innerHTML =
      '<p><span lang="es">Usamos cookies de Google Analytics para saber cuántas personas visitan la página. ' +
      'Solo se activan si usted acepta. <a href="privacidad.html">Más información</a></span>' +
      '<span lang="en">We use Google Analytics cookies to count visits to this page. ' +
      'They are only turned on if you accept. <a href="privacidad.html">Learn more</a></span></p>' +
      '<div><button type="button" data-c="si"><span lang="es">Aceptar</span><span lang="en">Accept</span></button>' +
      '<button type="button" data-c="no"><span lang="es">Rechazar</span><span lang="en">Decline</span></button></div>';
    document.body.appendChild(d);
    d.querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () {
        guardar("cookies", b.dataset.c);
        d.remove();
        if (b.dataset.c === "si") cargarGA();
      });
    });
  }
  // Enlace "Preferencias de cookies" del pie de página
  document.querySelectorAll(".js-cookies").forEach(function (a) {
    if (!GA_ID) { a.hidden = true; return; }
    a.addEventListener("click", function (e) { e.preventDefault(); mostrarAviso(); });
  });

  if (GA_ID) {
    var c = leer("cookies");
    if (c === "si") cargarGA();
    else if (c !== "no") mostrarAviso();
  }
})();
