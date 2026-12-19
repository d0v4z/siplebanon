/* Sip · site script: language, motion, menu, order ahead on WhatsApp. */
(function () {
  var D = window.D, $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var RM = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var esc = function (v) { return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };

  /* ---------- language ---------- */
  var L = (function () { try { return localStorage.getItem('sip-lang') || 'en'; } catch (e) { return 'en'; } })();
  function tx(o) { return o ? (o[L] || o.en || '') : ''; }
  function setLang(l) {
    L = l; try { localStorage.setItem('sip-lang', l); } catch (e) {}
    var h = document.documentElement; h.lang = l; h.dir = l === 'ar' ? 'rtl' : 'ltr';
    $$('[data-en]').forEach(function (el) { el.innerHTML = el.getAttribute('data-' + l) || el.getAttribute('data-en'); });
    $$('[data-ph-en]').forEach(function (el) { el.placeholder = el.getAttribute('data-ph-' + l) || el.getAttribute('data-ph-en'); });
    $$('.lang').forEach(function (b) { b.textContent = l === 'ar' ? 'English' : 'عربي'; });
    window.dispatchEvent(new Event('sip:lang'));
  }
  $$('.lang').forEach(function (b) { b.addEventListener('click', function () { document.body.classList.add('swap'); setTimeout(function () { setLang(L === 'ar' ? 'en' : 'ar'); document.body.classList.remove('swap'); }, RM ? 0 : 160); }); });

  /* ---------- helpers ---------- */
  function money(n) { return '$' + (+n % 1 ? (+n).toFixed(1) : +n); }
  function digits(p) { var d = String(p || '').replace(/\D/g, ''); return d.length <= 8 ? '961' + d.replace(/^0/, '') : d; }
  function branch(id) { return (D.info.branches || []).find(function (b) { return b.id === id; }) || D.info.branches[0]; }
  function waNum(id) { var b = branch(id); return digits((b && b.phone) || D.info.wa); }
  function waLink(msg, id) { return 'https://wa.me/' + waNum(id) + '?text=' + encodeURIComponent(msg); }
  function track(name, where) { (window.dataLayer = window.dataLayer || []).push({ event: name, where: where || '' }); }
  var MSG = { ask: { en: 'Hi Sip! I have a question: ', ar: 'مرحبا Sip! عندي سؤال: ' }, beans: { en: 'Hi Sip! Which specialty beans do you have today?', ar: 'مرحبا Sip! شو حبوب القهوة المختصّة يلّي عندكن اليوم؟' } };
  function wireWA() {
    $$('[data-wa]').forEach(function (a) { var k = a.getAttribute('data-wa') || 'ask'; a.href = waLink(tx(MSG[k] || MSG.ask), a.getAttribute('data-branch')); a.target = '_blank'; a.rel = 'noopener'; });
    $$('[data-tel]').forEach(function (a) { var b = branch(a.getAttribute('data-tel')); if (b && b.phone) { a.href = 'tel:+' + digits(b.phone); a.hidden = false; } else a.hidden = true; });
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a,button'); if (!a) return;
    if (a.matches('[data-wa]')) track('whatsapp_click', a.getAttribute('data-where'));
    else if (a.matches('[data-tel]')) track('call_click', a.getAttribute('data-tel'));
    else if (a.matches('[data-track]')) track(a.getAttribute('data-track'), a.getAttribute('data-where'));
  });
  function btnDone(b, label, ms) {
    if (!b) return; var html = b.innerHTML; b.classList.add('is-done'); b.innerHTML = '<svg viewBox="0 0 24 24" class="ck"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>' + label + '</span>';
    setTimeout(function () { b.classList.remove('is-done'); b.innerHTML = html; }, ms || 2000);
  }
  function btnLoad(b, label) { b.classList.add('is-loading'); b.dataset.html = b.innerHTML; b.innerHTML = '<i class="spin"></i><span>' + label + '</span>'; }
  function btnReset(b) { if (!b.dataset.html) return; b.classList.remove('is-loading'); b.innerHTML = b.dataset.html; }

  /* ---------- header, menu, reveal, page transitions ---------- */
  var hd = $('.hd'); function onScroll() { if (hd) hd.classList.toggle('sc', scrollY > 12); }
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  var burger = $('.burger');
  if (burger) burger.addEventListener('click', function () { var o = document.body.classList.toggle('menu-open'); burger.setAttribute('aria-expanded', o); });
  var mob = $('.mob'); if (mob) mob.addEventListener('click', function (e) { if (e.target.closest('a')) document.body.classList.remove('menu-open'); });
  function reveal() {
    var els = $$('.rv:not(.in)');
    if (RM || !('IntersectionObserver' in window)) { els.forEach(function (e) { e.classList.add('in'); }); return; }
    var io = new IntersectionObserver(function (es) { es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } }); }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    els.forEach(function (e) { io.observe(e); });
  }
  function stagger(root) { $$('.st', root).forEach(function (w) { [].slice.call(w.children).forEach(function (c, i) { c.style.setProperty('--i', i); c.classList.add('rv'); }); }); }
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href]'); if (!a || RM || e.metaKey || e.ctrlKey || a.target === '_blank') return;
    var h = a.getAttribute('href'); if (!/^[a-z]+\.html(\?[^#]*)?$/.test(h) || h === location.pathname.split('/').pop()) return;
    e.preventDefault(); document.body.classList.add('leave'); setTimeout(function () { location.href = h; }, 240);
  });
  addEventListener('pageshow', function () { document.body.classList.remove('leave'); });

  /* ---------- notices, hours, offers ---------- */
  function fh(x) { x = x % 24; return L === 'ar' ? (x % 12 || 12) + (x < 12 ? ' ص' : ' م') : (x % 12 || 12) + (x < 12 ? ' AM' : ' PM'); }
  function hoursOf(b, closed) {
    if (!b || typeof b.open !== 'number' || typeof b.close !== 'number' || b.open === b.close) return '';
    var h = new Date().getHours(), c = b.close <= b.open ? b.close + 24 : b.close, hh = h < b.open ? h + 24 : h, open = !closed && hh >= b.open && hh < c;
    return '<span class="hrs"><i class="' + (open ? 'on' : '') + '"></i>' + (open ? (L === 'ar' ? 'مفتوح هلّق' : 'Open now') : (L === 'ar' ? 'مسكّر هلّق' : 'Closed now')) + ' · ' + fh(b.open) + '–' + fh(b.close) + '</span>';
  }
  function notices() {
    var I = D.info, an = I.announce && I.announce.on && tx(I.announce), cl = I.closed && I.closed.on && (tx(I.closed) || (L === 'ar' ? 'مسكّرين اليوم' : 'We’re closed today'));
    $$('[data-annc]').forEach(function (el) { el.hidden = !(an || cl); el.innerHTML = esc(cl || an || ''); el.classList.toggle('closed', !!cl); });
    $$('[data-hours]').forEach(function (el) { var s = hoursOf(branch(el.getAttribute('data-hours')), cl); el.innerHTML = s; el.hidden = !s; });
    var box = $('[data-offers]');
    if (box) {
      var offs = (window.LIVE && LIVE.offers) || [];
      box.hidden = !offs.length;
      $('[data-offer-list]', box).innerHTML = offs.map(function (o) {
        var it = o.item && item(o.item);
        return '<article class="offer">' + (o.img ? '<img src="' + esc(o.img) + '" alt="" loading="lazy">' : '') + '<div><h3>' + esc(tx(o.title)) + '</h3>' + (tx(o.text) ? '<p>' + esc(tx(o.text)) + '</p>' : '') +
          '<div class="o-ft">' + (o.price != null && o.price !== '' ? '<b>' + money(o.price) + '</b>' : '') + (o.old ? ' <s>' + money(o.old) + '</s>' : '') +
          (it && !it.soldout ? '<button class="btn sm" data-add="' + esc(it.id) + '"><span>' + (L === 'ar' ? 'زيد عالطلب' : 'Add to order') + '</span></button>' : '<a class="btn sm" target="_blank" rel="noopener" href="' + waLink((L === 'ar' ? 'مرحبا Sip! بدّي العرض: ' : 'Hi Sip! I want the offer: ') + (o.title.en || '')) + '">' + (L === 'ar' ? 'بدّي العرض' : 'Get this offer') + '</a>') + '</div></div></article>';
      }).join('');
    }
  }

  /* ---------- cart ---------- */
  var CART = (function () { try { return JSON.parse(localStorage.getItem('sip-cart') || '[]'); } catch (e) { return []; } })();
  function saveCart() { try { localStorage.setItem('sip-cart', JSON.stringify(CART)); } catch (e) {} }
  function item(id) { return D.menu.find(function (x) { return x.id === id; }); }
  function lines() { return CART.filter(function (l) { var it = item(l.id); return it && it.price != null && it.price !== ''; }); }
  function count() { return lines().reduce(function (s, l) { return s + l.q; }, 0); }
  function total() { return lines().reduce(function (s, l) { return s + item(l.id).price * l.q; }, 0); }
  function paintCount(bump) {
    var n = count();
    $$('[data-count]').forEach(function (b) { b.textContent = n; var p = b.closest('.cartb'); if (p) p.classList.toggle('has', n > 0); if (bump) { b.classList.remove('bump'); void b.offsetWidth; b.classList.add('bump'); } });
    var t = $('.toastbar'); if (t) { t.classList.toggle('show', n > 0); $('[data-total]', t).textContent = money(total()); }
  }
  function add(id, btn) {
    var l = CART.find(function (x) { return x.id === id; }); if (l) l.q++; else CART.push({ id: id, q: 1 });
    saveCart(); paintCount(true); track('add_to_order', id);
    if (btn) btnDone(btn, L === 'ar' ? 'انزاد' : 'Added', 1400);
  }
  document.addEventListener('click', function (e) { var b = e.target.closest('[data-add]'); if (b) add(b.getAttribute('data-add'), b); });

  /* ---------- rows (home lists + menu) ---------- */
  function row(m, view) {
    var pr = m.price != null && m.price !== '' ? money(m.price) : '';
    return '<article class="row' + (m.soldout ? ' so' : '') + '"><div class="rt"><h3>' + esc(tx(m.name)) + '</h3>' + (tx(m.desc) ? '<p>' + esc(tx(m.desc)) + '</p>' : '') + (m.kcal ? '<small>' + m.kcal + ' kcal</small>' : '') + '</div>' +
      '<span class="dots" aria-hidden="true"></span><b class="pr">' + pr + '</b>' +
      (view ? '' : m.soldout ? '<span class="sold">' + (L === 'ar' ? 'خلص' : 'sold out') + '</span>' : pr ? '<button class="add" data-add="' + esc(m.id) + '" aria-label="Add ' + esc(m.name.en) + '"><span>+</span></button>' : '') + '</article>';
  }
  function homeLists() {
    $$('[data-list]').forEach(function (box) {
      var ids = box.getAttribute('data-list').split(',');
      box.innerHTML = ids.map(item).filter(Boolean).map(function (m) { return row(m); }).join('');
    });
    $$('[data-price]').forEach(function (el) { var it = item(el.getAttribute('data-price')); el.textContent = it && it.price ? money(it.price) : ''; });
  }
  function menuPage() {
    var box = $('#menu'); if (!box) return;
    var view = box.hasAttribute('data-view');
    function paint() {
      var cs = D.cats.filter(function (c) { return D.menu.some(function (m) { return m.cat === c.id; }); });
      $('#tabs').innerHTML = cs.map(function (c, i) { return '<a href="#c-' + c.id + '"' + (i ? '' : ' class="on"') + '>' + esc(tx(c)) + '</a>'; }).join('');
      box.innerHTML = cs.map(function (c) {
        return '<section class="mcat" id="c-' + c.id + '"><h2>' + esc(tx(c)) + '</h2><div class="rows">' + D.menu.filter(function (m) { return m.cat === c.id; }).map(function (m) { return row(m, view); }).join('') + '</div></section>';
      }).join('');
      $$('.mcat', box).forEach(function (s) { s.classList.add('rv'); }); reveal(); spy();
    }
    function spy() {
      var tabs = $$('#tabs a'); if (!('IntersectionObserver' in window)) return;
      var io = new IntersectionObserver(function (es) { es.forEach(function (en) { if (en.isIntersecting) tabs.forEach(function (t) { var on = t.getAttribute('href') === '#' + en.target.id; t.classList.toggle('on', on); if (on) t.scrollIntoView({ block: 'nearest', inline: 'center', behavior: RM ? 'auto' : 'smooth' }); }); }); }, { rootMargin: '-40% 0px -55% 0px' });
      $$('.mcat').forEach(function (s) { io.observe(s); });
    }
    window.addEventListener('sip:lang', paint); window.addEventListener('lv:data', paint);
    paint();
  }

  /* ---------- order page ---------- */
  function orderPage() {
    var f = $('#ord'); if (!f) return;
    var st = { br: (function () { try { return localStorage.getItem('sip-branch') || 'gemmayze'; } catch (e) { return 'gemmayze'; } })(), when: 0 };
    var q = new URLSearchParams(location.search); if (q.get('b') && branch(q.get('b')).id === q.get('b')) st.br = q.get('b');
    function paint() {
      var ls = lines();
      $('#olines').innerHTML = ls.length ? ls.map(function (l) {
        var it = item(l.id);
        return '<div class="oline"><div><b>' + esc(tx(it.name)) + '</b><small>' + money(it.price) + '</small></div><div class="qty"><button type="button" data-q="' + l.id + '|-1" aria-label="Less">−</button><span>' + l.q + '</span><button type="button" data-q="' + l.id + '|1" aria-label="More">+</button></div><b class="lt">' + money(it.price * l.q) + '</b></div>';
      }).join('') : '<div class="empty"><p>' + (L === 'ar' ? 'طلبك فاضي.' : 'Your order is empty.') + '</p><a class="btn" href="menu.html">' + (L === 'ar' ? 'شوف المنيو' : 'Open the menu') + '</a></div>';
      $('[data-ototal]').textContent = money(total());
      $('#osend').disabled = !ls.length;
      $('#obranches').innerHTML = D.info.branches.map(function (b) {
        var on = b.id === st.br;
        return '<button type="button" class="opt' + (on ? ' on' : '') + '" data-br="' + b.id + '" aria-pressed="' + on + '"><b>' + esc(tx(b.name)) + '</b><small>' + esc(tx(b.area)) + '</small></button>';
      }).join('');
      $$('[data-when]', f).forEach(function (b) { b.classList.toggle('on', +b.getAttribute('data-when') === st.when); });
    }
    f.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      if (b.dataset.q) { var p = b.dataset.q.split('|'), l = CART.find(function (x) { return x.id === p[0]; }); if (l) { l.q += +p[1]; if (l.q <= 0) CART = CART.filter(function (x) { return x !== l; }); saveCart(); paintCount(); } }
      else if (b.dataset.br) { st.br = b.dataset.br; try { localStorage.setItem('sip-branch', st.br); } catch (x) {} }
      else if (b.dataset.when) st.when = +b.dataset.when;
      else return;
      paint();
    });
    $('#osend').addEventListener('click', function () {
      var btn = this, name = $('#oname').value.trim(), ar = L === 'ar', br = branch(st.br);
      if (!name) { $('#oname').focus(); $('#oname').closest('.fld').classList.add('err'); return; }
      $('#oname').closest('.fld').classList.remove('err');
      var when = st.when === 0 ? (ar ? 'بأسرع وقت' : 'as soon as it’s ready') : (ar ? 'بعد ' + st.when + ' دقيقة' : 'in ' + st.when + ' min');
      var msg = (ar ? 'مرحبا Sip! طلب للاستلام من ' : 'Hi Sip! Pickup order at ') + tx(br.name) + ':\n' + lines().map(function (l) { var it = item(l.id); return '• ' + l.q + '× ' + tx(it.name) + ' (' + money(it.price * l.q) + ')'; }).join('\n') +
        '\n' + (ar ? 'المجموع: ' : 'Total: ') + money(total()) + '\n' + (ar ? 'الاستلام: ' : 'Pick up: ') + when + '\n' + (ar ? 'الاسم: ' : 'Name: ') + name + ($('#onote').value.trim() ? '\n' + (ar ? 'ملاحظة: ' : 'Note: ') + $('#onote').value.trim() : '');
      btnLoad(btn, ar ? 'عم نفتح واتساب…' : 'Opening WhatsApp…'); track('order_sent', st.br);
      setTimeout(function () { window.open(waLink(msg, st.br), '_blank', 'noopener'); btnReset(btn); btnDone(btn, ar ? 'انبعت! كمّل عالواتساب' : 'Sent! Finish on WhatsApp', 2400); setTimeout(function () { CART = []; saveCart(); paintCount(); paint(); }, 2500); }, 450);
    });
    window.addEventListener('sip:lang', paint); window.addEventListener('lv:data', paint);
    paint();
  }

  /* ---------- start ---------- */
  function start() {
    setLang(L); wireWA(); notices(); homeLists(); menuPage(); orderPage(); paintCount();
    stagger(document); reveal();
    window.addEventListener('sip:lang', function () { wireWA(); notices(); homeLists(); paintCount(); });
    window.addEventListener('lv:data', function () { wireWA(); notices(); homeLists(); paintCount(); });
    var fab = $('.fab'); if (fab) setTimeout(function () { fab.classList.add('show'); }, RM ? 0 : 900);
    document.body.classList.add('ready');
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
