#!/usr/bin/env python3
"""Builds the Sip pages and js/data.js from shared parts. Run: python3 tools/build.py"""
import os, sys, json
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, 'tools'))
import sipmenu

URL = 'https://siplebanon.vercel.app'
MONOCLE = 'https://monocle.com/business/best-coffee-shops-in-the-world/'

def T(en, ar, tag='span', cls='', extra=''):
    c = f' class="{cls}"' if cls else ''
    return f'<{tag}{c} data-en="{en}" data-ar="{ar}"{extra}>{en}</{tag}>'

WA = '<svg class="ic" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.9s.7-2.1 1-2.4c.3-.3.6-.3.8-.3h.6c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .5l-.3.5-.4.5c-.1.1-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.1 1 2.1 1.3 2.4 1.5.3.1.5.1.6-.1l.9-1.1c.2-.3.4-.2.7-.1l2 1c.3.1.5.2.5.3.1.2.1.7-.1 1.3z"/></svg>'
ARROW = '<svg class="ic ar" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
BAG = '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 8h12l-1 12H7L6 8z"/><path d="M9 8a3 3 0 0 1 6 0"/></svg>'
CHEMEX = '<svg viewBox="0 0 64 96" aria-hidden="true"><path d="M14 6h36L36 44v6l18 38H10l18-38v-6L14 6z"/><path d="M26 44h12M18 70h28" /><path d="M15 76h34l5 12H10z" class="f"/></svg>'
PRESS = '<svg viewBox="0 0 64 96" aria-hidden="true"><path d="M14 22h32v66H14z"/><path d="M30 4h4v40M22 44h20M46 34h6a4 4 0 0 1 4 4v28a4 4 0 0 1-4 4h-6M10 88h44M24 4h16"/><path d="M14 58h32v30H14z" class="f"/></svg>'
V60 = '<svg viewBox="0 0 64 96" aria-hidden="true"><path d="M10 8h44L38 34H26L10 8z"/><path d="M16 40h32l4 48H12z"/><path d="M48 50c8 0 10 6 6 14M24 34v6M40 34v6"/><path d="M14 70h36l2 18H12z" class="f"/></svg>'

NAV = [('menu.html', 'Menu', 'المنيو'), ('order.html', 'Order ahead', 'اطلب سلف'), ('index.html#branches', 'Branches', 'الفروع'), ('index.html#story', 'Our story', 'قصّتنا')]
MAPS = {
    'gemmayze': 'https://www.google.com/maps/search/?api=1&query=Sip+Gemmayze+Beirut',
    'ramlet': 'https://www.google.com/maps/search/?api=1&query=Padelbay+Farid+Trad+Street+Ramlet+El+Baida+Beirut',
    'naccache': 'https://www.google.com/maps/search/?api=1&query=Sip+Naccache+Lebanon',
}

def head(title, desc, page, path=''):
    return f'''<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#F4F1EB">
<link rel="canonical" href="{URL}/{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{URL}/{path}">
<meta property="og:image" content="{URL}/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="img/icon.png">
<link rel="preload" href="fonts/archivo-latin-standard-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/site.css">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"CafeOrCoffeeShop","name":"Sip","foundingDate":"2017","servesCuisine":"Specialty coffee, breakfast, brunch","priceRange":"$$","address":{{"@type":"PostalAddress","streetAddress":"Building 341, Gemmayze","addressLocality":"Beirut","addressCountry":"LB"}},"sameAs":["https://www.instagram.com/siplebanon/"]}}</script>
<!-- Analytics: paste the Microsoft Clarity snippet here (free). WhatsApp, call and order clicks are already pushed to dataLayer. -->
</head>
<body class="p-{page}">
<a class="sr" href="#main">Skip to content</a>
'''

def header(page, plain=False):
    nav = '' if plain else '<nav class="nav">' + ''.join(f'<a href="{h}"{" class=on" if h == page + ".html" else ""} data-en="{en}" data-ar="{ar}">{en}</a>' for h, en, ar in NAV) + '</nav>'
    tools = '<button class="lang" type="button">عربي</button>'
    if not plain:
        tools += f'<a class="cartb" href="order.html" aria-label="Your order">{BAG}<b data-count>0</b></a><button class="burger" type="button" aria-label="Menu" aria-expanded="false"><i></i><i></i></button>'
    mob = '' if plain else '<nav class="mob">' + ''.join(f'<a href="{h}" data-en="{en}" data-ar="{ar}">{en}</a>' for h, en, ar in NAV) + '<a href="inhousemenu.html" data-en="Table menu" data-ar="منيو الطاولة">Table menu</a><p>Gemmayzeh · Ramlet el Bayda · Naccache · Cairo</p></nav>'
    home = 'inhousemenu.html' if plain else 'index.html'
    return f'''<div class="annc" data-annc hidden></div>
<header class="hd"><div class="wrap">
  <a class="logo" href="{home}" aria-label="Sip home">sip</a>
  {nav}
  <div class="tools">{tools}</div>
</div></header>
{mob}
'''

def footer(fab=True):
    f = f'''<footer class="foot"><div class="wrap">
  <div class="fbig"><span class="logo">sip</span>{T("Serving premium specialty coffee since 2017.", "منقدّم قهوة مختصّة فاخرة من ٢٠١٧.", "p")}</div>
  <div class="fcols">
    <div><h4 data-en="Lebanon" data-ar="لبنان">Lebanon</h4><a href="{MAPS['gemmayze']}" target="_blank" rel="noopener" data-en="Gemmayzeh" data-ar="الجمّيزة">Gemmayzeh</a><a href="{MAPS['ramlet']}" target="_blank" rel="noopener" data-en="Ramlet el Bayda" data-ar="الرملة البيضا">Ramlet el Bayda</a><a href="{MAPS['naccache']}" target="_blank" rel="noopener" data-en="Naccache" data-ar="النقّاش">Naccache</a></div>
    <div><h4 data-en="Egypt" data-ar="مصر">Egypt</h4><span data-en="Zamalek" data-ar="الزمالك">Zamalek</span><span data-en="Tahrir" data-ar="التحرير">Tahrir</span></div>
    <div><h4 data-en="Sip" data-ar="Sip">Sip</h4><a href="menu.html" data-en="Menu" data-ar="المنيو">Menu</a><a href="order.html" data-en="Order ahead" data-ar="اطلب سلف">Order ahead</a><a href="inhousemenu.html" data-en="Table menu" data-ar="منيو الطاولة">Table menu</a><a href="https://www.instagram.com/siplebanon/" target="_blank" rel="noopener">Instagram</a></div>
  </div>
  <div class="by"><span dir="ltr">© 2026 Sip</span><span data-en='Website by <a href="https://yallawebsite.vercel.app" target="_blank" rel="noopener">Yalla Website</a>' data-ar='الموقع من <a href="https://yallawebsite.vercel.app" target="_blank" rel="noopener">Yalla Website</a>'>Website by <a href="https://yallawebsite.vercel.app" target="_blank" rel="noopener">Yalla Website</a></span></div>
</div></footer>
'''
    if fab:
        f += f'<a class="toastbar" href="order.html" data-track="cart_bar"><span><b data-count>0</b> {T("in your order", "بطلبك")}</span><span class="tb-r"><span data-total>$0</span>{ARROW}</span></a>\n'
        f += f'<a class="fab" href="#" data-wa="ask" data-where="fab" aria-label="WhatsApp Sip">{WA}</a>\n'
    return f

SCRIPTS = '<script src="js/data.js"></script>\n<script src="js/live.js" data-site="sip"></script>\n<script src="js/app.js"></script>\n'

def page(name, title, desc, body, plain=False, fab=True, foot=True):
    p = name.replace('.html', '')
    html = head(title, desc, p, '' if name == 'index.html' else name) + header(p, plain) + body + (footer(fab) if foot else '') + SCRIPTS + '</body>\n</html>\n'
    open(os.path.join(R, name), 'w').write(html)

def words(en, ar, cls='h1'):
    """Headline that rises word by word (signature motion)."""
    def split(s): return ' '.join(f'<span class="w"><span style="--i:{i}">{w}</span></span>' for i, w in enumerate(s.split(' ')))
    return f'<h1 class="{cls}" data-en=\'{split(en)}\' data-ar=\'{split(ar)}\'>{split(en)}</h1>'

def branch_card(bid, img, en, ar, area_en, area_ar, extra_en='', extra_ar=''):
    ph = f'<img src="img/{img}" alt="" loading="lazy" width="172" height="172">' if img else '<span class="noimg">sip</span>'
    return f'''<article class="br">
      <div class="br-ph">{ph}</div>
      <div class="br-tx">{T(en, ar, "h3")}{T(area_en, area_ar, "p")}{T(extra_en, extra_ar, "p", "x") if extra_en else ""}<span data-hours="{bid}" hidden></span></div>
      <div class="br-act">
        <a class="btn sm" href="order.html?b={bid}" data-track="order_branch" data-where="{bid}">{T("Order here", "اطلب من هون")}</a>
        <a class="lnk" href="{MAPS[bid]}" target="_blank" rel="noopener" data-track="map_click" data-where="{bid}">{T("Directions", "الاتجاهات")}{ARROW}</a>
        <a class="lnk" href="#" data-tel="{bid}" hidden>{T("Call", "اتّصل")}</a>
      </div>
    </article>'''

INDEX = f'''
<main id="main">
<section class="hero">
  <div class="wrap hgrid">
    <div class="htx">
      {words("specialty coffee in beirut, since 2017.", "قهوة مختصّة ببيروت، من ٢٠١٧.")}
      {T("Single-origin, small-batch beans brewed by our baristas in Gemmayzeh, Ramlet el Bayda and Naccache. Order ahead on WhatsApp and pick it up without the wait.", "حبوب من مصدر واحد، محمّصة بكمّيات صغيرة، بيحضّرها الباريستا عنّا بالجمّيزة، الرملة البيضا والنقّاش. اطلب سلف عالواتساب واستلم بلا انتظار.", "p", "lead")}
      <div class="ctas">
        <a class="btn pri" href="menu.html" data-track="order_click" data-where="hero">{T("Order ahead", "اطلب سلف")}{ARROW}</a>
        <a class="btn ol" href="#branches">{T("Find your Sip", "لاقي أقرب Sip")}</a>
      </div>
    </div>
    <figure class="pourbox">
      <img src="img/pour.webp" alt="A barista pouring latte art at Sip" width="355" height="475" fetchpriority="high">
      <svg class="pour" viewBox="0 0 100 140" preserveAspectRatio="none" aria-hidden="true"><path d="M0 0H100V128C84 136 66 120 50 128S16 136 0 128Z"/></svg>
      <figcaption><a href="{MONOCLE}" target="_blank" rel="noopener" class="mono-tag">{T("No. 3 on Monocle’s list of the world’s best coffee shops, 2026", "رقم ٣ على لائحة Monocle لأحسن محلات القهوة بالعالم، ٢٠٢٦")}</a></figcaption>
    </figure>
  </div>
</section>

<section class="blk offers" data-offers hidden><div class="wrap">{T("on now at sip", "هلّق بـ Sip", "h2", "t2 rv")}<div class="olist" data-offer-list></div></div></section>

<section class="blk best">
  <div class="wrap two">
    <div class="sticky rv">
      {T("what we do best.", "أكتر شي منتقنه.", "h2", "t2")}
      {T("Straight from the Sip Station board. Tap + to add it to your order.", "مباشرة من لوح Sip Station. كبوس + لتزيدها عطلبك.", "p", "sub")}
      <img class="bimg" src="img/latte-art.webp" alt="Latte art at Sip" width="356" height="475" loading="lazy">
    </div>
    <div class="rows rv" data-list="mont-blanc,aerocano,freddo-cap,freddo-fw,flat-white,spanish-latte,matcha-latte,cold-brew"></div>
  </div>
</section>

<section class="blk brew">
  <div class="wrap">
    {T("slow brew, today’s beans.", "تخمير على مهل، بحبوب اليوم.", "h2", "t2 rv")}
    <div class="tools3 st">
      <div class="tool">{CHEMEX}<b>chemex</b><span data-price="chemex"></span><button class="add" data-add="chemex" aria-label="Add Chemex"><span>+</span></button></div>
      <div class="tool">{PRESS}<b>french press</b><span data-price="french-press"></span><button class="add" data-add="french-press" aria-label="Add French press"><span>+</span></button></div>
      <div class="tool">{V60}<b>v60 drip</b><span data-price="v60"></span><button class="add" data-add="v60" aria-label="Add V60"><span>+</span></button></div>
    </div>
    <a class="pill rv" href="#" data-wa="beans" data-where="beans">{T("Ask about today’s specialty beans", "اسأل عن حبوب اليوم المختصّة")}</a>
  </div>
</section>

<section class="blk food">
  <div class="wrap">
    <div class="fh rv">{T("while you sip.", "وإنت عم تشرب.", "h2", "t2")}<a class="lnk" href="menu.html#c-morning">{T("Full food menu", "منيو الأكل كامل")}{ARROW}</a></div>
    <div class="cards st">
      <article class="card"><div class="cph"><img src="img/salmon-toast.webp" alt="Avo salmon open toast at Sip" width="356" height="475" loading="lazy"></div><div class="cbd">{T("avo salmon open toast", "توست أفوكادو وسلمون", "h3")}{T("Avo mix, egg, smoked salmon, lemon on sourdough.", "أفوكادو، بيض، سلمون مدخّن وحامض عالساوردو.", "p")}<div class="cft"><b data-price="avo-salmon"></b><button class="add" data-add="avo-salmon" aria-label="Add avo salmon open toast"><span>+</span></button></div></div></article>
      <article class="card"><div class="cph"><img src="img/breakfast.webp" alt="Eggs, sourdough and coffee at Sip" width="356" height="475" loading="lazy"></div><div class="cbd">{T("eggs your way", "بيض متل ما بتحب", "h3")}{T("Your eggs your way on sourdough, parmesan, sucrine salad.", "البيض متل ما بتحبّه عالساوردو، بارميزان، سلطة سوكرين.", "p")}<div class="cft"><b data-price="eggs-toast"></b><button class="add" data-add="eggs-toast" aria-label="Add eggs your way"><span>+</span></button></div></div></article>
      <article class="card txt"><div class="cbd">{T("the poke bowl", "بوكي بول", "h3")}{T("Marinated salmon, black rice, avocado, mango, edamame, ginger pickles, kewpie sriracha.", "سلمون متبّل، رز أسود، أفوكادو، مانغو، إدامامي، كبيس زنجبيل، صوص كيوبي سريراتشا.", "p")}<div class="cft"><b data-price="poke"></b><button class="add" data-add="poke" aria-label="Add the poke bowl"><span>+</span></button></div></div></article>
    </div>
  </div>
</section>

<section class="blk sweets">
  <div class="wrap sw rv">
    <img src="img/sweets.webp" alt="Cakes and brownies in the Sip counter" width="1280" height="780" loading="lazy">
    <div class="swtx">{T("something sweet with that?", "بدّك شي حلو معو؟", "h2", "t2")}{T("Chocolate date cake, brownies, cookies and loaf cakes in the counter. Ask what’s in when you order.", "كيك شوكولا وتمر، براونيز، كوكيز وكيك بالكونتوار. اسأل شو في وقت تطلب.", "p")}<span class="pill static">{T("Ask about today’s sweet treat", "اسأل عن حلو اليوم")}</span></div>
  </div>
</section>

<section class="blk" id="branches">
  <div class="wrap">
    {T("find your sip.", "لاقي الـ Sip تبعك.", "h2", "t2 rv")}
    <div class="brs st">
      {branch_card("gemmayze", "gemmayze.webp", "Gemmayzeh", "الجمّيزة", "The original, since 2017. Building 341, Gemmayze.", "الفرع الأوّل، من ٢٠١٧. بناية ٣٤١، الجمّيزة.")}
      {branch_card("ramlet", "ramlet.webp", "Ramlet el Bayda", "الرملة البيضا", "At Padelbay, Farid Trad street. Coffee by the padel courts.", "بـ Padelbay، شارع فريد طراد. قهوة جنب ملاعب البادل.")}
      {branch_card("naccache", "", "Naccache", "النقّاش", "Our Metn branch.", "فرعنا بالمتن.")}
    </div>
    {T("Also in Cairo: Zamalek and Tahrir.", "كمان بالقاهرة: الزمالك والتحرير.", "p", "cairo rv")}
  </div>
</section>

<section class="blk story" id="story">
  <div class="wrap two">
    <div class="rv">
      {T("from an upholstery workshop to Monocle’s top three.", "من محل تنجيد لأوّل تلاتة عند Monocle.", "h2", "t2")}
    </div>
    <div class="rv stx">
      {T("Omar Jheir opened Sip in 2017 in a former upholstery workshop in Gemmayzeh, and kept its industrial bones. It was one of the first places in Beirut to serve artisanal, specialty coffee.", "فتح عمر جهير Sip سنة ٢٠١٧ بمحل تنجيد قديم بالجمّيزة، وخلّى طابعه الصناعي متل ما هو. وكان من أوّل المحلات ببيروت يلّي قدّمت قهوة مختصّة حرفيّة.", "p")}
      {T("In June 2026, Monocle put Sip third in its 25 best coffee shops in the world, run by next-generation owners, and called it “the creative choice”.", "بحزيران ٢٠٢٦، حطّت مجلّة Monocle الـ Sip بالمرتبة التالتة بين أحسن ٢٥ محل قهوة بالعالم، وسمّتو «الخيار الإبداعي».", "p")}
      <a class="lnk" href="{MONOCLE}" target="_blank" rel="noopener">{T("Read it on Monocle", "اقرا المقال على Monocle")}{ARROW}</a>
    </div>
  </div>
</section>

<section class="blk final">
  <div class="wrap fin rv">
    {T("skip the line.<br>order ahead.", "بلا دور.<br>اطلب سلف.", "h2", "t2")}
    {T("Pick your drink, choose your Sip, send it on WhatsApp. It’s ready when you walk in.", "اختار مشروبك، اختار الفرع، ابعتو عالواتساب. بيكون جاهز وقت توصل.", "p")}
    <a class="btn inv" href="menu.html" data-track="order_click" data-where="final">{T("Start your order", "ابدأ طلبك")}{ARROW}</a>
  </div>
</section>
</main>
'''

MENU = f'''
<main id="main" class="menup">
<section class="ptop"><div class="wrap">
  {T("the menu.", "المنيو.", "h1", "t1")}
  {T("Everything on the Sip Station and While You Sip boards, in USD. Tap + to build your pickup order.", "كل شي عألواح Sip Station وWhile You Sip، بالدولار. كبوس + لتعمل طلبك للاستلام.", "p")}
</div></section>
<div class="mbar"><div class="wrap"><nav class="tabs" id="tabs"></nav></div></div>
<div class="wrap" id="menu"></div>
<div class="wrap"><span class="pill static mnote">{T("Ask about today’s specialty beans", "اسأل عن حبوب اليوم المختصّة")}</span></div>
</main>
'''

ORDER = f'''
<main id="main" class="orderp">
<section class="ptop"><div class="wrap">
  {T("order ahead.", "اطلب سلف.", "h1", "t1")}
  {T("Send it on WhatsApp, pick it up at the counter, pay when you collect.", "ابعتو عالواتساب، استلمو عالكونتوار، وادفع وقت تستلم.", "p")}
</div></section>
<div class="wrap">
<form id="ord" class="ord" onsubmit="return false">
  <section class="obox rv"><h2 data-en="your order" data-ar="طلبك">your order</h2><div id="olines"></div><div class="otot"><span data-en="Total" data-ar="المجموع">Total</span><b data-ototal>$0</b></div><a class="lnk" href="menu.html">{T("Add more from the menu", "زيد من المنيو")}{ARROW}</a></section>
  <section class="obox rv"><h2 data-en="pick it up at" data-ar="بتستلم من">pick it up at</h2><div class="opts" id="obranches"></div></section>
  <section class="obox rv"><h2 data-en="when" data-ar="إيمتى">when</h2><div class="seg"><button type="button" data-when="0">{T("ASAP", "بأسرع وقت")}</button><button type="button" data-when="15">{T("In 15 min", "بعد ١٥ د")}</button><button type="button" data-when="30">{T("In 30 min", "بعد ٣٠ د")}</button></div></section>
  <section class="obox rv">
    <label class="fld"><span data-en="Your name" data-ar="اسمك">Your name</span><input id="oname" autocomplete="name"></label>
    <label class="fld"><span data-en="Note (optional)" data-ar="ملاحظة (اختياري)">Note (optional)</span><input id="onote" data-ph-en="e.g. oat milk, extra hot" data-ph-ar="مثلاً حليب أوتلي، سخن كتير"></label>
    <button class="btn pri big" id="osend" type="button">{WA}{T("Send order on WhatsApp", "ابعت الطلب عالواتساب")}</button>
    {T("No payment online. You pay at the counter when you pick it up.", "ما في دفع أونلاين. بتدفع عالكونتوار وقت تستلم.", "p", "fine")}
  </section>
</form>
</div>
</main>
'''

TABLE = f'''
<main id="main" class="menup tablep">
<section class="ptop"><div class="wrap">{T("the menu.", "المنيو.", "h1", "t1")}{T("Order at the counter. Prices in USD.", "اطلب عالكونتوار. الأسعار بالدولار.", "p")}</div></section>
<div class="mbar"><div class="wrap"><nav class="tabs" id="tabs"></nav></div></div>
<div class="wrap" id="menu" data-view></div>
<div class="wrap tfoot"><span class="logo">sip</span></div>
</main>
'''

def data_js():
    DEMO = '71 127 767'  # Yalla Website demo number: replace with each branch's WhatsApp in /admin
    D = {"cats": sipmenu.cats(), "menu": sipmenu.MENU, "offers": [],
         "info": {"wa": "96171127767", "insta": "siplebanon",
                  "announce": {"on": False, "en": "", "ar": ""}, "closed": {"on": False, "en": "", "ar": ""}, "delivery": {"en": "", "ar": ""},
                  "branches": [
                      {"id": "gemmayze", "name": {"en": "Gemmayzeh", "ar": "الجمّيزة"}, "area": {"en": "Building 341, Gemmayze", "ar": "بناية ٣٤١، الجمّيزة"}, "phone": DEMO, "open": None, "close": None},
                      {"id": "ramlet", "name": {"en": "Ramlet el Bayda", "ar": "الرملة البيضا"}, "area": {"en": "At Padelbay, Farid Trad street", "ar": "بـ Padelbay، شارع فريد طراد"}, "phone": DEMO, "open": None, "close": None},
                      {"id": "naccache", "name": {"en": "Naccache", "ar": "النقّاش"}, "area": {"en": "Naccache, Metn", "ar": "النقّاش، المتن"}, "phone": DEMO, "open": None, "close": None}]}}
    js = ('/* Sip data. Same format the admin panel saves, so the owner edits it all from /admin. Prices in USD.\n'
          '   Branch WhatsApp numbers are a demo number until the owner sets the real ones in /admin > Shop info. */\n'
          'window.D = ' + json.dumps(D, ensure_ascii=False, indent=1) + ';\n')
    open(os.path.join(R, 'js', 'data.js'), 'w').write(js)

data_js()
page('index.html', 'Sip · Specialty coffee in Beirut since 2017 · Gemmayzeh, Ramlet el Bayda, Naccache', 'Sip serves single-origin specialty coffee and all-day food in Gemmayzeh, Ramlet el Bayda and Naccache. No. 3 on Monocle’s 2026 list of the world’s best coffee shops. Order ahead on WhatsApp.', INDEX)
page('menu.html', 'Menu · Sip specialty coffee Beirut', 'The Sip menu with prices in USD: espresso, lattes, cold brew, chemex and V60, smoothies, open toasts, bowls and sandwiches. Order ahead on WhatsApp.', MENU)
page('order.html', 'Order ahead · Sip', 'Send your Sip order on WhatsApp and pick it up at Gemmayzeh, Ramlet el Bayda or Naccache.', ORDER, fab=False)
page('inhousemenu.html', 'Menu · Sip', 'Sip table menu.', TABLE, plain=True, fab=False, foot=False)
print('built')
