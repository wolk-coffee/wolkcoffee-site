#!/usr/bin/env python3
"""WOLK Coffee & Cakes — static site generator.

Run:  python3 build.py
Out:  dist/     the site to deploy (wolkcoffee.co.uk)
      preview/  flat copy with relative links, for previewing only
Photos: photos.py makes source/photos/ from the originals.
Home page animation: story.js.

All copy, prices and facts live in this file. Prices come from
WOLK_HQ/menu-master.xlsx (Square export 15.09.2026). When a price changes
there, change it here and run the script again.
"""
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
DOMAIN = "https://wolkcoffee.co.uk"
EMAIL = "info@wolkcoffee.com"
MAPS = "https://maps.app.goo.gl/ysuKY3BTDd2YXBEr5"
INSTAGRAM = "https://www.instagram.com/wolkcoffee.uk/"
CAKES_SITE = "https://www.wolkcakes.co.uk/"


def cakes_url(spot):
    """Order link to wolkcakes.co.uk, tagged so Shopify shows which button sent the visit."""
    return (f"{CAKES_SITE}?utm_source=wolkcoffee&amp;utm_medium=referral"
            f"&amp;utm_campaign=site&amp;utm_content={spot}")


def order_btn(spot, label="Order a whole cake", ghost=False):
    cls = "btn ghost" if ghost else "btn"
    return (f'<a class="{cls}" href="{cakes_url(spot)}" target="_blank" '
            f'rel="noopener">{label}<span aria-hidden="true"> ↗</span></a>')
LASTMOD = "2026-12-23"
LASTMOD_BY_PAGE = {}  # pages changed after LASTMOD, for example {"menu": "2027-01-10"}
# Food Standards Agency record for 16 Hill Rise
LAT, LON = 51.4579827, -0.3049772
INDEXNOW_KEY = "9d2ae1e2ccd6f66017fe070081be15b8"  # public by design: lets Bing accept URL updates from this site

FONTS = ("https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500"
         "&family=DM+Serif+Display&display=swap")

e = html.escape


def gbp(p):
    return f"£{p:.2f}"


# ───────────────────────── MENU DATA ─────────────────────────
# (name, price, description)

ESPRESSO_BAR = [
    ("Espresso", 3.20, None), ("Lungo", 3.20, None), ("Macchiato", 3.70, None),
    ("Cortado", 3.70, None), ("Americano", 3.60, None), ("Flat White", 3.90, None),
    ("Cappuccino", 4.10, None), ("Latte", 4.10, None), ("Mocha", 4.20, None),
    ("Red Eye", 4.20, None),
]
FILTER = [
    ("Batch Brew", 3.80, None),
    ("Pour Over", "from £6.00", "single origin, brewed to order. The list changes."),
    ("Coffee Flight", 7.50, None),
]
TURKISH = [("Turkish Coffee", 3.50, None), ("Turkish Tea", 2.00, None)]
NOT_COFFEE = [
    ("Chai Latte", 4.10, None), ("Dirty Chai Latte", 4.50, None),
    ("Matcha Latte", 4.50, None), ("Hot Chocolate", 4.20, None),
    ("Babyccino", 1.50, None),
]
TEA = [(n, 3.40, None) for n in (
    "English Breakfast", "Earl Grey", "Jasmine Green", "Four Seasons Oolong",
    "Peppermint", "Lemongrass", "Rooibos", "Hibiscus")]

BRUNCH_TURKISH = [
    ("Menemen", 11.50, "slow-cooked tomato & pepper, soft-set eggs, feta, sourdough"),
    ("Turkish Breakfast Bowl", 12.00,
     "tomato & cucumber salad, feta, olives, walnuts, soft boiled egg, simit"),
    ("Sucuk & Kaşar Melt", 8.50, "sucuk, kaşar, ezme, paprika butter, pressed sourdough"),
    ("Çılbır", 11.00,
     "Turkish poached eggs, strained yoghurt, chilli oil, sourdough, seed mix"),
]
BRUNCH_CLASSICS = [
    ("Avocado on Toast (VG)", 8.50, "add eggs £1.50"),
    ("Syrnyky / Сирники", 11.50,
     "Ukrainian curd cheese pancakes, seasonal jam, honey, soured cream"),
    ("Smoked Salmon & Poached Eggs", 14.50, None),
]
BRUNCH_SWEET = [("Granola Bowl", 7.50, None), ("Toasted Banana Bread", 7.00, None)]

MORNING_TOAST = [
    ("Toasted Banana Bread", 7.00, None),
    ("Avocado on Toast (VG)", 8.50, None),
    ("Feta & Roasted Pepper", 8.00, None),
    ("Sucuk & Kaşar Melt", 8.50, "sucuk, kaşar, ezme, paprika butter, pressed sourdough"),
]
MORNING_CROISSANT = [
    ("The Caprese", 8.00, None),
    ("Smoked Salmon & Avocado", 9.50, None),
]

BAKERY = [
    ("Croissant", 3.20, None), ("Almond Croissant", 4.20, None),
    ("Cinnamon Bun", 4.00, None), ("Spinach & Cheese Börek", 4.00, None),
    ("Banana Bread", 4.20, None), ("Orange Cake", 4.20, None),
    ("Mixed Berry Muffin", 4.50, None), ("Sesame Cookie", 3.80, None),
]
CAKES = [
    ("San Sebastián Cheesecake", 7.00, None), ("Honey Cake", 5.80, None),
    ("Napoleon Cake", 6.50, None), ("Coffee & Pecan Cake", 5.80, None),
    ("Gateau Chocolat", 5.80, None), ("Glazed Cheesecake Bar", 4.00, None),
    ("Macaron", 4.00, None),
]
# Not on sale (Taha, 05.10.2026) — in menu-master but kept off the site:
# Cheese Ball, Hazelnut Brownie, Donut, Matcha Cookie, Vegan Almond Joys, Tiramisu,
# Chai Latte Cake, Pavlova, Lemon Meringue Tart, Raspberry Tart

# ───────────────────────── FAQ DATA ─────────────────────────
FAQ = [
    ("Visiting", [
        ("Where is WOLK Coffee & Cakes?",
         "16 Hill Rise, Richmond, London TW10 6UA. On Hill Rise, between Richmond "
         "Bridge and Richmond Hill."),
        ("What are the opening hours?", "Every day, 7:30am–5:30pm."),
        ("How far is WOLK from Richmond station?", "About 10 minutes on foot."),
        ("Do I need to book?", "No. WOLK is walk-in only, including weekend brunch."),
        ("Is WOLK dog friendly?", "Yes. Dogs are welcome."),
        ("Is there Wi-Fi? Can I work from WOLK?",
         "Yes. There is Wi-Fi and laptops are welcome when the shop isn't busy."),
        ("Is there outdoor seating?", "Yes. There are tables outside."),
        ("Is the entrance step-free?", "Yes. There is no step at the entrance."),
        ("What is WOLK's food hygiene rating?",
         "5, the top score. Food Standards Agency, inspected 16 April 2025."),
    ]),
    ("Brunch & food", [
        ("When is weekend brunch served?", "Saturday and Sunday only, 8am–2pm."),
        ("Do you serve brunch on weekdays?",
         "No. Brunch is Saturday & Sunday, 8am–2pm. On weekdays, Morning at WOLK is "
         "served until 2pm: toasts and croissant sandwiches."),
        ("Where can I have a Turkish breakfast in Richmond?",
         "At WOLK, 16 Hill Rise, on Saturday and Sunday, 8am–2pm. The Turkish side of the "
         "menu is menemen, çılbır, the Turkish Breakfast Bowl and the Sucuk & Kaşar Melt."),
        ("What is menemen?",
         "A Turkish egg dish: slow-cooked tomato and pepper with soft-set eggs. Ours "
         "comes with feta and sourdough."),
        ("What is çılbır?",
         "Turkish poached eggs on strained yoghurt with chilli oil, served with "
         "sourdough."),
        ("What are syrnyky?",
         "Ukrainian curd cheese pancakes, served with seasonal jam, honey and soured "
         "cream."),
        ("Is there a vegan option?",
         "Yes. Avocado on Toast is vegan, and oat and coconut milk are available for "
         "drinks."),
        ("Where can I find allergen information?",
         "Ask our team before you order."),
    ]),
    ("Coffee & drinks", [
        ("What coffee do you serve?",
         "Espresso drinks, batch brew, single origin pour over and Turkish coffee."),
        ("Who roasts your beans?",
         "We work with Elsewhere Coffee, who roast in Deptford, south-east London, "
         "and serve their whole range, on rotation as batch brew and by the cup as pour "
         "over. On espresso it is Daydreamer and Juicebox, and the decaf is Night Rider."),
        ("Do you have decaf and plant milks?",
         "Yes. The decaf is Night Rider, from Elsewhere Coffee. Milk is whole, "
         "semi-skimmed, oat or coconut."),
        ("Do you use flavoured syrups?",
         "Only our own. Syrups and infusions are made in house."),
        ("Do you serve Turkish coffee and Turkish tea?",
         "Yes. Turkish coffee is £3.50 and Turkish tea is £2.00."),
        ("Do you sell coffee beans?", "Yes. Bags to take home start at £12.00."),
    ]),
    ("Cakes", [
        ("Do you have Basque cheesecake?",
         "Yes. San Sebastián cheesecake, also called Basque cheesecake, is baked on "
         "site and sold by the slice at £7.00."),
        ("Can I order a whole cake?",
         "Yes. Order at wolkcakes.co.uk with 48 hours' notice and collect from the "
         "shop."),
    ]),
]

# ───────────────────────── LOGO ─────────────────────────
# Vector redraw of WOLK_HQ "Logo/wolklogo2 siyah.png". The "COFFEE & MORE" subline
# is the Istanbul name and is left out. Replace with the original vector if found.
LOGO_ICON = '<g fill="none" stroke="currentColor" stroke-width="1.5"><line class="ray" style="--i:0" pathLength="1" x1="80.83" y1="107.8" x2="80.83" y2="0"/><line class="ray" style="--i:3" pathLength="1" x1="61.0" y1="113.5" x2="1.1" y2="40.0"/><line class="ray" style="--i:1" pathLength="1" x1="69.9" y1="109.5" x2="45.7" y2="42.0"/><line class="ray" style="--i:5" pathLength="1" x1="53.3" y1="119.8" x2="14.9" y2="94.8"/><line class="ray" style="--i:4" pathLength="1" x1="100.66" y1="113.5" x2="160.56" y2="40.0"/><line class="ray" style="--i:2" pathLength="1" x1="91.76" y1="109.5" x2="115.96" y2="42.0"/><line class="ray" style="--i:6" pathLength="1" x1="108.36" y1="119.8" x2="146.76" y2="94.8"/><circle class="ring" pathLength="1" cx="80.83" cy="145.33" r="37.5"/><circle class="ring" pathLength="1" cx="80.83" cy="154.67" r="37.5"/></g><g class="look"><circle class="pupil" cx="80.83" cy="150" r="12.75" fill="currentColor"/></g>'
LOGO_WORD = '<g fill="currentColor"><polygon points="11.25,214.25 21.4,246.9 27.7,246.9 35.6,223.9 43.1,246.9 49.4,246.9 59.4,214.25 54.2,214.25 45.8,238.4 38.3,214.25 33.2,214.25 25.3,238.4 17.0,214.25"/><polygon points="101.25,214.25 107.25,214.25 107.25,241.7 123.1,241.7 123.1,246.9 101.25,246.9"/><polygon points="127.95,214.25 133.8,214.25 133.8,229.8 149.1,214.25 155.6,214.25 143.0,228.9 155.9,246.9 149.4,246.9 138.6,233.9 133.8,238.75 133.8,246.9 127.95,246.9"/><circle cx="78.68" cy="230.68" r="3.5"/></g><circle cx="78.68" cy="230.68" r="14.3" fill="none" stroke="currentColor" stroke-width="6"/>'
WORDMARK_SVG = ('<svg viewBox="10 212.5 147 36.5" aria-hidden="true" focusable="false">'
                + LOGO_WORD + "</svg>")
LOGO_FILE = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 169.66 258" '
             'color="#000">' + LOGO_ICON + LOGO_WORD + "</svg>")
FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">'
           '<rect width="48" height="48" fill="#FAF6EE"/>'
           '<circle cx="24" cy="24" r="14.3" fill="none" stroke="#000" stroke-width="6"/>'
           '<circle cx="24" cy="24" r="3.5" fill="#000"/></svg>')

# ───────────────────────── HOME STORY ─────────────────────────
# story.js draws the animation. This still logo is what shows without JavaScript.
STORY_JS = (ROOT / "story.js").read_text(encoding="utf-8")
STILL_EYE = ('<svg class="still" viewBox="-4 -4 169.66 202" aria-hidden="true">'
             + LOGO_ICON + "</svg>")

# ───────────────────────── STYLES ─────────────────────────
CSS = """
/* Black, white and cream only: the food photos bring the colour.
   Serif headings, sans text, one column of reading width. */
:root{
  --cream:#FAF6EE; --ink:#000; --paper:#FFF;
  --display:"DM Serif Display",Georgia,"Times New Roman",serif;
  --text:"DM Sans",system-ui,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;
  --pad:clamp(1.125rem,4vw,2.5rem); --gap:clamp(1.5rem,4vw,3.5rem);
  --band:clamp(3rem,8vw,6rem);
  color-scheme:light;
}
*,*::before,*::after{box-sizing:border-box;min-width:0}
html{-webkit-text-size-adjust:100%;scroll-padding-top:1.5rem}
body{margin:0;background:var(--cream);color:var(--ink);font:400 1.0625rem/1.6 var(--text)}
img,svg{display:block;max-width:100%}
img{width:100%;height:auto}
a{color:inherit;text-decoration-thickness:1px;text-underline-offset:.2em}
a:hover{text-decoration-thickness:2px}
a:focus-visible{outline:2px solid currentColor;outline-offset:3px}
h1,h2,h3{margin:0;font-family:var(--display);font-weight:400;text-wrap:balance}
h1{font-size:clamp(2.375rem,6vw,4rem);line-height:1.04}
h2{font-size:clamp(1.875rem,4.4vw,2.875rem);line-height:1.08}
h3{font-size:1.4375rem;line-height:1.2}
p,ul,dl,dd,figure,address{margin:0}
ul{padding:0;list-style:none}
address{font-style:normal}
[hidden]{display:none!important}
.wrap{max-width:74rem;margin-inline:auto;padding-inline:var(--pad)}
.nw{white-space:nowrap}
.skip{position:absolute;left:-99rem}
.skip:focus{left:1rem;top:1rem;z-index:9;padding:.5rem 1rem;background:var(--ink);color:var(--cream)}

.top{display:flex;flex-wrap:wrap;align-items:center;gap:.25rem 2rem;padding-block:1rem}
.mark{padding-block:.5rem}
.mark svg{height:1.625rem;width:auto}
.top nav{margin-left:auto}
.nav{display:flex;flex-wrap:wrap;gap:0 1.375rem}
.nav a{display:inline-block;padding-block:.625rem;text-decoration:none;font-size:1rem}
.nav a:hover,.nav a[aria-current]{text-decoration:underline;text-underline-offset:.35em}
.btn{display:inline-flex;align-items:center;min-height:2.875rem;padding:.625rem 1.25rem;
  border:1px solid var(--ink);background:var(--ink);color:var(--cream);font-weight:500;
  font-size:1rem;line-height:1.2;text-decoration:none}
.btn:hover{background:var(--paper);color:var(--ink)}
.btn.ghost{background:transparent;color:var(--ink)}
.btn.ghost:hover{background:var(--ink);color:var(--cream)}
.btn span{white-space:pre}
.ctas{display:flex;flex-wrap:wrap;gap:.75rem}
@media (max-width:52rem){
  .top{justify-content:space-between}
  .top nav{order:3;width:100%;margin:0}
  .nav{justify-content:space-between;gap:0 .375rem}
  .nav a{font-size:clamp(.875rem,4vw,1rem)}
  .top .btn{min-height:2.5rem;padding:.375rem .875rem;font-size:.9375rem}
}

.hero{display:grid;gap:var(--gap);align-items:center;padding-block:clamp(1.5rem,4vw,3rem) var(--band)}
.hero.pic{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr)}
.hero.pic img{aspect-ratio:1/1.08;object-fit:cover}
.stack{display:grid;gap:1.25rem;align-content:start;max-width:40rem}
.kick{font-weight:500}
.lede{font-size:clamp(1.125rem,1.6vw,1.25rem);line-height:1.5}
.status{display:flex;gap:.625rem;align-items:baseline;font-weight:500}
.status::before{content:"";flex:none;width:.625rem;height:.625rem;border:2px solid var(--ink);border-radius:50%}
.status.open::before{background:var(--ink)}
@media (max-width:52rem){
  .hero.pic{grid-template-columns:minmax(0,1fr)}
  .hero.pic figure{margin-inline:calc(var(--pad)*-1)}
  .hero.pic img{aspect-ratio:1/.95;object-position:50% 80%}
}

.facts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1.5rem var(--gap);
  padding-block:2rem;border-block:1px solid var(--ink)}
.facts dt{font-weight:500}
.facts dd{line-height:1.45}
@media (max-width:60rem){.facts{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:26rem){.facts{grid-template-columns:minmax(0,1fr);gap:1rem}}

.band{padding-block:var(--band)}
.band.black{background:var(--ink);color:var(--cream)}
.band.white{background:var(--paper)}
.band.black .btn{background:var(--cream);color:var(--ink);border-color:var(--cream)}
.band.black .btn:hover{background:var(--ink);color:var(--cream)}
.split{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--gap);align-items:center}
.split.top-align{align-items:start}
.split figure img{aspect-ratio:1/1;object-fit:cover}
@media (max-width:52rem){.split{grid-template-columns:minmax(0,1fr)}}
.head{display:grid;gap:1rem;max-width:42rem;margin-bottom:clamp(1.75rem,4vw,3rem)}
figcaption{padding-top:.625rem;font-size:.9375rem;line-height:1.4}

.dishes{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(2rem,5vw,3.5rem) var(--gap)}
.dish{display:grid;gap:.5rem;align-content:start}
.dish img{aspect-ratio:1/1;object-fit:cover;margin-bottom:.5rem}
.dish .line{display:flex;justify-content:space-between;align-items:baseline;gap:1rem}
.courses{display:grid;gap:2rem}
.price{font-variant-numeric:tabular-nums;white-space:nowrap;font-weight:500}
@media (max-width:40rem){.dishes{grid-template-columns:minmax(0,1fr)}}

.row{display:grid;grid-template-columns:minmax(0,17rem) minmax(0,1fr);gap:1.5rem var(--gap);
  padding-block:clamp(2rem,5vw,3.25rem);border-top:1px solid var(--ink)}
.row>h2{font-size:clamp(1.625rem,3vw,2rem)}
.body{display:grid;gap:1rem;align-content:start;max-width:42rem}
.body h3:not(:first-child){margin-top:1.25rem}
@media (max-width:52rem){.row{grid-template-columns:minmax(0,1fr)}}
.menu{display:grid}
.menu li{display:grid;grid-template-columns:minmax(0,1fr) auto;column-gap:1.5rem;padding-block:.5625rem;
  border-bottom:1px solid rgb(0 0 0/.16)}
.black .menu li{border-color:rgb(250 246 238/.3)}
.menu .n{font-weight:500}
.menu .d{grid-column:1/-1;line-height:1.45;font-size:1rem;padding-right:4rem}
.list{display:grid;gap:.375rem}
.jump{display:flex;flex-wrap:wrap;gap:.25rem 1.25rem}
.jump a{padding-block:.375rem}
.qa{display:grid;gap:.375rem}
.qa+.qa{margin-top:1rem}
.body .qa h3,.qs .qa h3{margin:0;font-size:1.3125rem}
.qs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2rem var(--gap)}
.qs .qa{margin:0;align-content:start}
@media (max-width:52rem){.qs{grid-template-columns:minmax(0,1fr)}}

.story-band{position:relative;background:var(--cream);color:var(--ink)}
.still{width:9rem;height:auto;margin-block:2rem}
.ch{display:grid;gap:1.125rem;align-content:start;max-width:33rem;padding-block:1.5rem}
.ch h2{font-size:clamp(2rem,4.6vw,3.75rem);line-height:1.04}
.ch .btn{justify-self:start}
.home .top{position:absolute;z-index:3;left:0;right:0}
.home:not(:has(.live)) .story-band{padding-top:7rem}
.live .still{display:none}
.live .story{height:760vh;height:760svh}
.live .pin{position:sticky;top:0;height:100vh;height:100svh;overflow:hidden}
.live canvas{position:absolute;inset:0;width:100%;height:100%;touch-action:pan-y}
.live .chapters{position:relative;height:100%;pointer-events:none}
.live .ch{position:absolute;left:var(--pad);width:min(33rem,42%);max-width:none;top:44%;
  transform:translateY(-50%);padding:0;opacity:0}
.live .ch:first-of-type{width:min(37rem,48%);top:47%}
.live .ch.on{opacity:1;pointer-events:auto}
.dark .ch{color:var(--cream)}
.dark .btn{background:var(--cream);color:var(--ink);border-color:var(--cream)}
@media (max-width:52rem){
  .live .ch,.live .ch:first-of-type{left:var(--pad);right:var(--pad);width:auto;top:56%;transform:none;gap:.75rem}
  .live .ch:first-of-type{top:49.5%}
  .live .ch:first-of-type .kick{display:none}
  .live h1{font-size:clamp(1.875rem,min(9.4vw,5.4svh),2.5rem)}
  .live .ch p{line-height:1.45}
}
@media (max-width:52rem) and (max-height:38rem){.live .ch .lede{display:none}
  .live .ch{gap:.5rem!important;top:54%!important}.live .ch:first-of-type{top:50%!important}
  .live .ch p{font-size:.9375rem;line-height:1.35}.live .ch h2{font-size:1.75rem}.live .ch .btn{min-height:2.5rem}}
@media (prefers-reduced-motion:no-preference){
  .live .ch{transition:opacity .35s ease,translate .5s ease;translate:0 1.25rem}
  .live .ch.past{translate:0 -1.25rem}
  .live .ch.on{translate:0 0}
}

.trio{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:2.5rem clamp(1.25rem,2.5vw,2rem)}
.trio .dish img{aspect-ratio:4/5}
@media (max-width:52rem){.trio{grid-template-columns:minmax(0,1fr)}.trio .dish img{aspect-ratio:1/1}}

.foot{background:var(--ink);color:var(--cream)}
.foot .wrap{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2.25rem var(--gap);
  padding-block:clamp(2.5rem,6vw,4rem)}
.foot h2{margin-bottom:.625rem;font-size:1.375rem}
.foot li{padding-block:.1875rem}
.foot p,.foot address,.foot li{font-size:1rem;line-height:1.5}
@media (max-width:60rem){.foot .wrap{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:30rem){.foot .wrap{grid-template-columns:minmax(0,1fr)}}

"""

STATUS_JS = """
(function(){var el=document.querySelector('[data-status]');if(!el)return;try{
var parts=new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/London',weekday:'short',
hour:'2-digit',minute:'2-digit',hour12:false}).formatToParts(new Date()),m={};
parts.forEach(function(x){m[x.type]=x.value});
var t=(Number(m.hour)%24)*60+Number(m.minute),wk=m.weekday==='Sat'||m.weekday==='Sun',s;
if(t>=450&&t<1050){s='Open now, until 5:30pm.';
if(wk&&t>=480&&t<840)s+=' Weekend brunch is on until 2pm.';}
else{s=t<450?'Closed now. Opens today at 7:30am.':'Closed now. Opens tomorrow at 7:30am.';}
el.textContent=s;el.classList.toggle('open',t>=450&&t<1050);
}catch(err){}})();
"""

# ───────────────────────── PHOTOS ─────────────────────────
# Files come from photos.py. A photo that is missing is left out of the page.
# name: (alt text, caption)
PHOTO_DIR = ROOT / "photos"
PHOTOS = {
    "menemen": ("Menemen at WOLK: soft-set eggs in tomato and pepper, topped with dill, "
                "with slices of sourdough", "Menemen, with sourdough"),
    "menemen-bowl": ("A bowl of menemen with dill and sourdough, seen from above",
                     "Menemen"),
    "menemen-feta": ("Menemen with crumbled feta, rocket and sourdough",
                     "Menemen with feta"),
    "avocado-egg": ("Avocado on toast with a poached egg, salad leaves, seeds and chilli",
                    "Avocado on Toast, with an egg added"),
    "avocado-toast": ("Avocado on toast with tomato, rocket and seeds",
                      "Avocado on Toast"),
    "feta-pepper": ("Feta and roasted red pepper on sourdough toast with rocket and sesame",
                    "Feta & Roasted Pepper"),
    "cheesecake": ("Whole San Sebastián cheesecake with a dark caramelised top",
                   "San Sebastián cheesecake"),
    "cheesecake-slice": ("A slice of San Sebastián cheesecake",
                         "San Sebastián cheesecake, by the slice"),
    "honey-cake": ("Honey cake with thin layers", "Honey cake"),
    "napoleon": ("Napoleon cake with layers of puff pastry", "Napoleon"),
    "cinnamon-buns": ("Cinnamon buns", "Cinnamon buns"),
}
DISH_PHOTO = {
    "Menemen": "menemen-feta", "Avocado on Toast (VG)": "avocado-toast",
    "Feta & Roasted Pepper": "feta-pepper", "San Sebastián Cheesecake": "cheesecake",
    "Honey Cake": "honey-cake", "Napoleon Cake": "napoleon", "Cinnamon Bun": "cinnamon-buns",
}


HERO_PHOTO = {"weekend-brunch": "menemen", "morning": "feta-pepper",
              "cakes": "cheesecake"}


def has_photo(name):
    return (PHOTO_DIR / f"{name}-1280.jpg").exists()


def photo_url(name):
    return f"{DOMAIN}/photos/{name}-1280.jpg"


def jpeg_size(path):
    """Width and height from a JPEG header, so the page reserves the right space."""
    b, i = path.read_bytes(), 2
    while True:
        size = int.from_bytes(b[i + 2:i + 4], "big")
        if b[i + 1] in (0xC0, 0xC1, 0xC2):
            return (int.from_bytes(b[i + 7:i + 9], "big"),
                    int.from_bytes(b[i + 5:i + 7], "big"))
        i += 2 + size


def img(c, name, sizes="(max-width: 52rem) 100vw, 36rem", first=False):
    if not has_photo(name):
        return ""
    w, h = jpeg_size(PHOTO_DIR / f"{name}-1280.jpg")
    base = f"{'' if c.preview else '/'}photos/{name}"
    load = 'fetchpriority="high"' if first else 'loading="lazy" decoding="async"'
    return (f'<img src="{base}-1280.jpg" srcset="{base}-640.jpg 640w, {base}-1280.jpg 1280w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{e(PHOTOS[name][0])}" {load}>')


def figure(c, name, caption=True, first=False):
    i = img(c, name, first=first)
    cap = f"<figcaption>{e(PHOTOS[name][1])}</figcaption>" if caption else ""
    return f"<figure>{i}{cap}</figure>" if i else ""


# ───────────────────────── HTML HELPERS ─────────────────────────
PAGES = ["", "menu", "weekend-brunch", "morning", "coffee", "cakes", "visit", "faq",
         "about"]
NAV = [("menu", "Menu"), ("weekend-brunch", "Brunch"), ("morning", "Morning"),
       ("coffee", "Coffee"), ("cakes", "Cakes"), ("visit", "Visit")]
PAGE_NAMES = dict(NAV, faq="FAQ", about="About") | {
    "weekend-brunch": "Weekend Brunch", "morning": "Morning at WOLK"}


class Ctx:
    def __init__(self, preview):
        self.preview = preview

    def href(self, slug):
        if self.preview:
            return "index.html" if slug == "" else f"{slug}.html"
        return "/" if slug == "" else f"/{slug}/"


def canonical(slug):
    return f"{DOMAIN}/" if slug == "" else f"{DOMAIN}/{slug}/"


def price(p):
    return p if isinstance(p, str) else gbp(p)


def menu_list(items):
    out = ['<ul class="menu">']
    for name, p, desc in items:
        out.append(f'<li><span class="n">{e(name)}</span>'
                   f'<span class="price">{e(price(p))}</span>')
        if desc:
            out.append(f'<span class="d">{e(desc)}</span>')
        out.append("</li>")
    out.append("</ul>")
    return "".join(out)


def dish(c, item, about="", photo=None):
    """One dish with its photo, price, ingredients and a plain explanation."""
    name, p, desc = item
    text = "".join(f"<p>{e(t)}</p>" for t in (desc, about) if t)
    pic = img(c, photo, "(max-width: 40rem) 100vw, 34rem") if photo else ""
    return (f'<article class="dish">{pic}<div class="line"><h3>{e(name)}</h3>'
            f'<span class="price">{e(price(p))}</span></div>{text}</article>')


def row(label, inner, anchor=""):
    a = f' id="{anchor}"' if anchor else ""
    return (f'<section class="row"{a}><h2>{e(label)}</h2>'
            f'<div class="body">{inner}</div></section>')


def band(inner, tone=""):
    return f'<section class="band {tone}"><div class="wrap">{inner}</div></section>'


def qa(q, a):
    return f'<div class="qa"><h3>{e(q)}</h3><p>{e(a)}</p></div>'


def answers(*questions):
    """Questions repeated from the FAQ, so each answer is written once."""
    known = {q: a for _, qs in FAQ for q, a in qs}
    return "".join(qa(q, known[q]) for q in questions)


STATUS = '<p class="status" data-status>Open every day, 7:30am–5:30pm.</p>'


def hero(c, kick, h1, lede, photo=None, status=False, ctas=""):
    s = STATUS if status else ""
    k = f'<p class="ctas">{ctas}</p>' if ctas else ""
    pic = figure(c, photo, caption=False, first=True) if photo else ""
    return (f'<div class="wrap"><div class="hero{" pic" if pic else ""}"><div class="stack">'
            f'<p class="kick">{e(kick)}</p><h1>{e(h1)}</h1>'
            f'<p class="lede">{lede}</p>{s}{k}</div>{pic}</div></div>')


def rows(*parts):
    return f'<div class="wrap">{"".join(parts)}</div>'


def header(ctx, slug):
    items = "".join(
        f'<li><a href="{ctx.href(s)}"{" aria-current=" + chr(34) + "page" + chr(34) if s == slug else ""}>'
        f'{e(t)}</a></li>' for s, t in NAV)
    return (f'<a class="skip" href="#main">Skip to content</a>'
            f'<header class="wrap top"><a class="mark" href="{ctx.href("")}" '
            f'aria-label="WOLK Coffee &amp; Cakes, home">{WORDMARK_SVG}</a>'
            f'<nav aria-label="Main"><ul class="nav">{items}</ul></nav>'
            f'{order_btn("header", "Order a cake", ghost=True)}</header>')


def footer(ctx):
    return f"""<footer class="foot"><div class="wrap">
<div><h2>Visit</h2><address>WOLK Coffee &amp; Cakes<br>16 Hill Rise, Richmond<br>London TW10 6UA</address>
<p><a href="{MAPS}">Google Maps</a></p></div>
<div><h2>Hours</h2><p>Open every day, 7:30am–5:30pm</p>
<p>Weekend brunch: Saturday &amp; Sunday, 8am–2pm</p></div>
<div><h2>More</h2><ul>
<li><a href="{ctx.href('faq')}">FAQ</a></li>
<li><a href="{ctx.href('about')}">About</a></li>
<li><a href="{cakes_url('footer')}">Whole cakes: wolkcakes.co.uk</a></li>
<li><a href="{INSTAGRAM}">Instagram</a></li>
<li><a href="mailto:{EMAIL}">{EMAIL}</a></li></ul></div>
<div><h2>Istanbul</h2><p>WOLK Coffee &amp; More<br>Yeniköy, Sarıyer</p>
<p>Born in Istanbul, Brewed in London.</p></div>
</div></footer>"""


# ───────────────────────── SCHEMA ─────────────────────────
def cafe_schema():
    feats = ["Dogs welcome", "Free Wi-Fi", "Outdoor seating", "Step-free entrance",
             "Walk-in only", "Oat milk", "Coconut milk", "Decaf coffee"]
    return {
        "@context": "https://schema.org",
        "@type": "CafeOrCoffeeShop",
        "@id": f"{DOMAIN}/#cafe",
        "name": "WOLK Coffee & Cakes",
        "alternateName": ["WOLK Coffee", "WOLK"],
        "slogan": "Born in Istanbul, Brewed in London.",
        "description": ("Specialty coffee shop and bakery at 16 Hill Rise, Richmond, "
                        "London. Coffee all day, cakes baked on site, and a Turkish "
                        "weekend brunch on Saturday and Sunday, 8am–2pm."),
        "url": f"{DOMAIN}/",
        "image": [photo_url(n) for n in PHOTOS if has_photo(n)],
        "foundingDate": "2025-02",
        "geo": {"@type": "GeoCoordinates", "latitude": LAT, "longitude": LON},
        "logo": f"{DOMAIN}/logo.svg",
        "email": EMAIL,
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "16 Hill Rise",
            "addressLocality": "Richmond",
            "addressRegion": "London",
            "postalCode": "TW10 6UA",
            "addressCountry": "GB",
        },
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
                          "Saturday", "Sunday"],
            "opens": "07:30", "closes": "17:30",
        }],
        "servesCuisine": ["Coffee", "Bakery", "Cakes", "Brunch", "Turkish"],
        "priceRange": "££",
        "currenciesAccepted": "GBP",
        "acceptsReservations": False,
        "hasMenu": f"{DOMAIN}/menu/",
        "hasMap": MAPS,
        "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": f,
                            "value": True} for f in feats],
        "sameAs": [INSTAGRAM, CAKES_SITE],
    }


def page_schema(slug, p):
    s = {"@context": "https://schema.org", "@type": "WebPage",
         "@id": f"{canonical(slug)}#page", "url": canonical(slug), "name": p["title"],
         "description": p["desc"], "inLanguage": "en-GB",
         "dateModified": LASTMOD_BY_PAGE.get(slug, LASTMOD),
         "isPartOf": {"@id": f"{DOMAIN}/#website"}, "about": {"@id": f"{DOMAIN}/#cafe"}}
    if slug in HERO_PHOTO and has_photo(HERO_PHOTO[slug]):
        s["primaryImageOfPage"] = {"@type": "ImageObject",
                                   "url": photo_url(HERO_PHOTO[slug]),
                                   "caption": PHOTOS[HERO_PHOTO[slug]][0]}
    return s


def crumbs_schema(slug):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "WOLK Coffee & Cakes",
                 "item": f"{DOMAIN}/"},
                {"@type": "ListItem", "position": 2, "name": PAGE_NAMES[slug],
                 "item": canonical(slug)}]}


def menu_schema(*only):
    """The whole menu, or only the named sections for a page that shows just those."""
    def sec(name, items, desc=None):
        s = {"@type": "MenuSection", "name": name, "hasMenuItem": []}
        if desc:
            s["description"] = desc
        for n, p, d in items:
            it = {"@type": "MenuItem", "name": n}
            if d:
                it["description"] = d
            if "(VG)" in n:
                it["suitableForDiet"] = "https://schema.org/VeganDiet"
            if has_photo(DISH_PHOTO.get(n, "")):
                it["image"] = photo_url(DISH_PHOTO[n])
            if not isinstance(p, str):
                it["offers"] = {"@type": "Offer", "price": f"{p:.2f}",
                                "priceCurrency": "GBP"}
            s["hasMenuItem"].append(it)
        return s

    full = {
        "@context": "https://schema.org", "@type": "Menu",
        "@id": f"{DOMAIN}/menu/#menu", "name": "WOLK Coffee & Cakes menu",
        "url": f"{DOMAIN}/menu/", "inLanguage": "en-GB",
        "provider": {"@id": f"{DOMAIN}/#cafe"},
        "hasMenuSection": [
            sec("Weekend Brunch",
                BRUNCH_TURKISH + BRUNCH_CLASSICS + BRUNCH_SWEET,
                "Saturday & Sunday only, 8am–2pm."),
            sec("Morning at WOLK", MORNING_TOAST + MORNING_CROISSANT,
                "Monday to Friday, until 2pm."),
            sec("Coffee", ESPRESSO_BAR + FILTER + TURKISH[:1]),
            sec("Tea & more", TURKISH[1:] + TEA + NOT_COFFEE),
            sec("Bakery", BAKERY),
            sec("Cakes & pastry", CAKES),
        ],
    }
    if only:
        full["hasMenuSection"] = [x for x in full["hasMenuSection"] if x["name"] in only]
        del full["@id"], full["name"]
    return full


def faq_schema():
    return {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}}
                       for _, qs in FAQ for q, a in qs],
    }


# ───────────────────────── PAGES ─────────────────────────
def page_home(c):
    link = lambda slug, text: f'<a class="btn" href="{c.href(slug)}">{text}</a>'
    chapters = [
        ("Istanbul, March 2020", "Born in Istanbul.",
         "<p>WOLK opened in Istanbul in March 2020. The Turkish coffee came with us: it is "
         "on the menu in Richmond every day, next to Turkish tea.</p>"),
        ("Richmond, February 2025", "Brewed in London.",
         "<p>Five years later, WOLK opened at 16 Hill Rise. Istanbul's hospitality, "
         "London's specialty coffee.</p>"
         f'<p><a href="{c.href("about")}">About WOLK</a></p>'),
        ("Every day, from 7:30am", "Coffee, all day.",
         "<p>The beans come from Elsewhere Coffee, who roast in Deptford. Daydreamer and "
         "Juicebox on espresso, the rest of the range as batch brew and pour over.</p>"
         "<p>Syrups and infusions are made in house.</p>" + link("coffee", "Coffee")),
        ("Monday to Friday", "Weekdays we bake.",
         "<p>San Sebastián cheesecake, honey cake and Napoleon, baked on site and sold by "
         "the slice.</p>"
         "<p>Whole cakes to order, with 48 hours' notice.</p>"
         f'<p class="ctas">{link("cakes", "Cakes")}{order_btn("home-bake", ghost=True)}</p>'),
        ("Saturday & Sunday only, 8am–2pm", "Weekends we cook.",
         "<p>Eggs, mostly. Menemen. Çılbır. A Turkish Breakfast Bowl. And syrnyky / "
         "Сирники, for something sweeter.</p>" + link("weekend-brunch", "Weekend Brunch")),
        ("16 Hill Rise, Richmond", "See you on the hill.",
         "<p>Open every day, 7:30am–5:30pm. 10 minutes' walk from Richmond station. Walk "
         "in, bring the dog, sit outside.</p>" + link("visit", "Find us")),
    ]
    b = ('<section class="story-band"><div class="story"><div class="pin">'
         f'<div class="wrap chapters">{STILL_EYE}'
         '<div class="ch"><p class="kick">Born in Istanbul, Brewed in London.</p>'
         "<h1>Specialty coffee, cakes and weekend brunch in Richmond.</h1>"
         '<p class="lede">WOLK Coffee &amp; Cakes is a specialty coffee shop and bakery at '
         f"16 Hill Rise, Richmond, London.</p>{STATUS}"
         f'<p class="ctas">{link("menu", "See the menu")}'
         f'<a class="btn ghost" href="{c.href("visit")}">Find us</a></p></div>'
         + "".join(f'<div class="ch"><p class="kick">{e(k)}</p><h2>{e(h)}</h2>{t}</div>'
                   for k, h, t in chapters) + "</div></div></div></section>")
    b += band('<div class="head"><h2>On the plate</h2></div><div class="trio">'
              + dish(c, BRUNCH_TURKISH[0], "Saturday & Sunday, 8am–2pm.", "menemen")
              + dish(c, BRUNCH_CLASSICS[0], "Every day until 2pm. Shown with an egg added.",
                     "avocado-egg")
              + dish(c, MORNING_TOAST[2], "Monday to Friday, until 2pm.", "feta-pepper")
              + f'</div><p class="ctas" style="margin-top:2.5rem">'
                f'{link("menu", "Full menu with prices")}</p>', "white")
    b += band('<div class="head"><h2>Before you come</h2></div><div class="qs">'
              + answers("Where is WOLK Coffee & Cakes?", "Do I need to book?",
                        "Where can I have a Turkish breakfast in Richmond?",
                        "Do you serve brunch on weekdays?", "Is WOLK dog friendly?",
                        "Is there Wi-Fi? Can I work from WOLK?")
              + f'</div><p style="margin-top:2rem"><a href="{c.href("faq")}">All questions'
                "</a></p>")
    site = {"@context": "https://schema.org", "@type": "WebSite",
            "@id": f"{DOMAIN}/#website", "name": "WOLK Coffee & Cakes",
            "url": f"{DOMAIN}/", "inLanguage": "en-GB",
            "publisher": {"@id": f"{DOMAIN}/#cafe"}}
    return dict(
        title="WOLK Coffee & Cakes | Specialty Coffee, Cakes & Weekend Brunch in "
              "Richmond, London",
        desc="Specialty coffee shop and bakery at 16 Hill Rise, Richmond TW10. Open "
             "daily 7:30am–5:30pm. Cakes baked on site. Turkish weekend brunch, "
             "Saturday & Sunday 8am–2pm.",
        body=b, schema=[site], js=True, story=True)


def page_menu(c):
    jump = "".join(f'<a href="#{a}">{t}</a>' for a, t in (
        ("brunch", "Weekend Brunch"), ("morning", "Morning"), ("coffee", "Coffee"),
        ("tea", "Tea &amp; more"), ("bakery", "Bakery"), ("cakes", "Cakes")))
    b = hero(c, "WOLK Coffee & Cakes, Richmond", "Menu",
             "Everything served at 16 Hill Rise, with prices. Open every day, "
             "7:30am–5:30pm.")
    b = b.replace("</div></div></div>", f'<nav class="jump" aria-label="Menu sections">{jump}'
                  "</nav></div></div></div>")
    b += rows(
        row("Weekend Brunch",
            "<p>Saturday &amp; Sunday only, 8am–2pm.</p>"
            "<h3>Turkish Mornings</h3>" + menu_list(BRUNCH_TURKISH) +
            "<h3>House Classics</h3>" + menu_list(BRUNCH_CLASSICS) +
            "<h3>Something Sweet</h3>" + menu_list(BRUNCH_SWEET), "brunch"),
        row("Morning at WOLK",
            "<p>Monday to Friday, until 2pm.</p>"
            "<h3>On Toast</h3>" + menu_list(MORNING_TOAST) +
            "<h3>Croissant Sandwiches</h3>" + menu_list(MORNING_CROISSANT), "morning"),
        row("Coffee",
            "<h3>Espresso Bar</h3>" + menu_list(ESPRESSO_BAR) +
            "<h3>Filter</h3>" + menu_list(FILTER) +
            "<h3>Turkish</h3>" + menu_list(TURKISH) +
            "<p>Milk: whole, semi-skimmed, oat and coconut. Decaf is available. Syrups "
            "and infusions are made in house.</p>", "coffee"),
        row("Tea & more",
            "<h3>Tea</h3>" + menu_list(TEA) +
            "<h3>Chai, Matcha, Chocolate</h3>" + menu_list(NOT_COFFEE), "tea"),
        row("Bakery", menu_list(BAKERY) +
            "<p>Baked on site. The counter changes daily.</p>", "bakery"),
        row("Cakes & pastry", menu_list(CAKES) +
            "<p>By the slice. Whole cakes to order at wolkcakes.co.uk, with 48 hours' "
            f'notice.</p><p class="ctas">{order_btn("menu")}</p>', "cakes"),
        row("Allergens", "<p>Ask our team before you order.</p>"))
    return dict(
        title="Menu | Coffee, Brunch, Bakery & Cakes | WOLK Richmond",
        desc="Full menu with prices at WOLK Coffee & Cakes, 16 Hill Rise, Richmond: "
             "coffee, tea, weekday toasts and croissant sandwiches, Turkish weekend "
             "brunch, bakery and cakes.",
        body=b, schema=[menu_schema()])


def page_brunch(c):
    t, k = BRUNCH_TURKISH, BRUNCH_CLASSICS
    b = hero(c, "Saturday & Sunday only, 8am–2pm", "Weekend Brunch in Richmond",
             "A Turkish brunch at 16 Hill Rise, between Richmond Bridge and Richmond Hill. "
             "Menemen, çılbır, a Turkish Breakfast Bowl, and the classics next to them. "
             "Walk-in only.", photo="menemen",
             ctas=f'<a class="btn" href="{c.href("visit")}">Find us</a>')
    b += band('<div class="head"><h2>Turkish Mornings</h2></div>'
              f'<div class="split top-align">{figure(c, "menemen-feta")}<div class="courses">'
              + dish(c, t[0], "A Turkish egg dish. The eggs are cooked into the tomato and "
                              "pepper and stay soft. The bread does the rest.")
              + dish(c, t[3])
              + dish(c, t[1], "Simit is a Turkish bread ring with sesame.")
              + dish(c, t[2], "Sucuk is a spiced Turkish sausage. Kaşar is a mild Turkish "
                              "cheese.") + "</div></div>", "white")
    b += band('<div class="head"><h2>House Classics</h2></div>'
              '<div class="split top-align"><div class="courses">'
              + dish(c, k[0], "Vegan without the eggs.") + dish(c, k[1]) + dish(c, k[2])
              + "<h2>Something Sweet</h2>" + menu_list(BRUNCH_SWEET)
              + f'</div>{figure(c, "avocado-egg")}</div>')
    b += band('<div class="head"><h2>Good to know</h2></div><div class="qs">'
              + answers("When is weekend brunch served?", "Do I need to book?",
                        "Where can I have a Turkish breakfast in Richmond?",
                        "Do you serve brunch on weekdays?", "Is there a vegan option?",
                        "Where can I find allergen information?")
              + f'</div><p style="margin-top:2rem">On a weekday? <a href="{c.href("morning")}">'
                "Morning at WOLK</a> is served until 2pm.</p>", "white")
    return dict(
        title="Weekend Brunch in Richmond | Menemen, Çılbır, Turkish Breakfast | WOLK",
        desc="Weekend brunch at WOLK, 16 Hill Rise, Richmond. Saturday & Sunday only, "
             "8am–2pm. Menemen, çılbır, Turkish Breakfast Bowl, syrnyky. Walk-in only.",
        body=b, schema=[menu_schema("Weekend Brunch")])


def page_morning(c):
    b = hero(c, "Monday to Friday, until 2pm", "Morning at WOLK",
             "Weekday breakfast in Richmond: toasts and croissant sandwiches, made to order "
             "at 16 Hill Rise. Brunch is Saturday &amp; Sunday.", photo="feta-pepper")
    b += rows(
        row("On Toast", menu_list(MORNING_TOAST) + figure(c, "avocado-toast")),
        row("Croissant Sandwiches", menu_list(MORNING_CROISSANT)),
        row("Good to know",
            "<p>Weekdays we bake. The kitchen makes cakes and pastry Monday to Friday, so "
            "the counter is full from 7:30am.</p>"
            "<p>Allergens: ask our team before you order.</p>"
            f'<p><a href="{c.href("weekend-brunch")}">Weekend Brunch</a>: Saturday &amp; '
            "Sunday, 8am–2pm.</p>"))
    return dict(
        title="Weekday Breakfast in Richmond | Morning at WOLK",
        desc="Morning at WOLK: toasts and croissant sandwiches, Monday to Friday until "
             "2pm at 16 Hill Rise, Richmond. Brunch is Saturday & Sunday.",
        body=b, schema=[menu_schema("Morning at WOLK")])


def page_coffee(c):
    b = hero(c, "Specialty coffee in Richmond", "Coffee at WOLK",
             "Espresso, batch brew, pour over and Turkish coffee at 16 Hill Rise. Every "
             "day, 7:30am–5:30pm.")
    b += band('<div class="split top-align"><div class="stack"><h2>The beans</h2>'
              "<p>We work with Elsewhere Coffee, who roast in Deptford, south-east London. "
              "Their whole range is here: on rotation as batch brew, and by the cup as "
              "pour over.</p>"
              "<p>Beans to take home start at £12.00 a bag.</p></div>"
              '<ul class="menu">'
              '<li><span class="n">On espresso</span><span>Daydreamer, Juicebox</span></li>'
              '<li><span class="n">Decaf</span><span>Night Rider</span></li>'
              '<li><span class="n">Batch brew</span><span>On rotation</span></li>'
              '<li><span class="n">Pour over</span><span>The whole range</span></li>'
              '<li><span class="n">Milk</span><span>Whole, semi-skimmed, oat, coconut</span>'
              "</li></ul></div>", "black")
    b += rows(
        row("Espresso Bar", menu_list(ESPRESSO_BAR)).replace(
            'class="row"', 'class="row" style="border-top:0"', 1),
        row("Filter", menu_list(FILTER)),
        row("Turkish", "<p>WOLK started in Istanbul, so Turkish coffee is on the menu every "
                       "day.</p>" + menu_list(TURKISH)),
        row("Not coffee", menu_list(NOT_COFFEE) +
            "<p>Syrups and infusions are made in house.</p>"
            f'<p><a href="{c.href("menu")}#tea">Tea and the full menu</a></p>'))
    return dict(
        title="Specialty Coffee in Richmond | Espresso, Pour Over, Turkish Coffee | WOLK",
        desc="Specialty coffee at WOLK, 16 Hill Rise, Richmond: espresso bar, batch "
             "brew, single origin pour over and Turkish coffee. Beans from Elsewhere "
             "Coffee. Open daily 7:30am–5:30pm.",
        body=b, schema=[menu_schema("Coffee")])


def page_cakes(c):
    b = hero(c, "Baked on site, Monday to Friday", "Cakes at WOLK",
             "San Sebastián cheesecake, honey cake, Napoleon and more, by the slice at "
             "16 Hill Rise, Richmond. The counter changes daily.", photo="cheesecake",
             ctas=order_btn("cakes-hero"))
    pics = "".join(figure(c, n) for n in ("cheesecake-slice", "honey-cake", "napoleon",
                                          "cinnamon-buns"))
    if pics:
        b += band(f'<div class="dishes">{pics}</div>', "white")
    b += rows(
        row("By the slice", menu_list(CAKES) +
            "<p>San Sebastián cheesecake is also called Basque cheesecake.</p>"),
        row("Bakery", menu_list(BAKERY)),
        row("Whole cakes",
            "<p>Whole cakes to order at wolkcakes.co.uk. 48 hours' notice, collection "
            f'from 16 Hill Rise.</p><p class="ctas">{order_btn("cakes-whole")}</p>'),
        row("Allergens", "<p>Ask our team before you order.</p>"))
    return dict(
        title="Cakes in Richmond | San Sebastián Cheesecake, Honey Cake, Napoleon | WOLK",
        desc="Cakes baked on site at WOLK, 16 Hill Rise, Richmond: San Sebastián "
             "(Basque) cheesecake, honey cake, Napoleon and more by the slice. Whole "
             "cakes to order at wolkcakes.co.uk.",
        body=b, schema=[menu_schema("Cakes & pastry", "Bakery")])


def page_visit(c):
    b = hero(c, "16 Hill Rise, Richmond", "Visit WOLK",
             "On Hill Rise, between Richmond Bridge and Richmond Hill.", status=True,
             ctas=f'<a class="btn" href="{MAPS}">Open in Google Maps</a>')
    b += rows(
        row("Address",
            "<address>WOLK Coffee &amp; Cakes<br>16 Hill Rise<br>Richmond, London "
            "TW10 6UA</address>"),
        row("Hours",
            '<ul class="menu">'
            '<li><span class="n">Every day</span><span>7:30am–5:30pm</span></li>'
            '<li><span class="n">Weekend Brunch, Saturday &amp; Sunday</span>'
            "<span>8am–2pm</span></li>"
            '<li><span class="n">Morning at WOLK, Monday to Friday</span>'
            "<span>until 2pm</span></li></ul>"),
        row("Getting here",
            "<p>10 minutes' walk from Richmond station. Close to Richmond Hill, "
            "Terrace Gardens, the Thames path and Richmond Park.</p>"),
        row("Good to know",
            '<ul class="list"><li>Walk-in only, no booking</li><li>Dogs welcome</li>'
            "<li>Tables outside</li><li>Step-free entrance</li>"
            "<li>Wi-Fi. Laptops welcome when the shop isn't busy</li>"
            "<li>Decaf, oat milk and coconut milk</li>"
            "<li>Food hygiene rating 5, the top score. Food Standards Agency, inspected "
            "16 April 2025</li></ul>"),
        row("Contact", f'<p><a href="mailto:{EMAIL}">{EMAIL}</a></p>'
                       f'<p><a href="{INSTAGRAM}">Instagram: @wolkcoffee.uk</a></p>'))
    return dict(
        title="Visit WOLK | 16 Hill Rise, Richmond TW10 6UA | Opening Hours",
        desc="WOLK Coffee & Cakes, 16 Hill Rise, Richmond, London TW10 6UA. Open every "
             "day 7:30am–5:30pm. 10 minutes' walk from Richmond station. Walk-in only, "
             "dogs welcome, tables outside.",
        body=b, schema=[], js=True)


def page_faq(c):
    b = hero(c, "WOLK Coffee & Cakes, Richmond", "Questions",
             "Short answers about visiting, brunch, coffee and cakes at 16 Hill Rise.")
    b += rows(*(row(group, "".join(qa(q, a) for q, a in qs)) for group, qs in FAQ))
    return dict(
        title="FAQ | WOLK Coffee & Cakes, Richmond",
        desc="Opening hours, weekend brunch times, dogs, Wi-Fi, booking, outdoor "
             "seating, plant milks and whole cake orders at WOLK Coffee & Cakes, "
             "Richmond.",
        body=b, schema=[faq_schema()])


def page_about(c):
    b = hero(c, "About WOLK", "Born in Istanbul, Brewed in London.",
             "WOLK opened in Istanbul in March 2020. The Richmond shop opened in "
             "February 2025, at 16 Hill Rise.")
    b += rows(
        row("Richmond",
            "<p>WOLK Coffee &amp; Cakes is a neighbourhood coffee shop in Richmond. "
            "Istanbul's hospitality, London's specialty coffee.</p>"
            "<p>Open every day, 7:30am–5:30pm.</p>"),
        row("The kitchen",
            "<h3>Weekdays we bake. Weekends we cook.</h3>"
            "<p>Monday to Friday the kitchen is a bakery: cakes, pastry and bakes made "
            "here. On Saturday and Sunday it cooks brunch, 8am–2pm: menemen, çılbır, "
            "Turkish Breakfast Bowl and syrnyky.</p>"
            f'<p><a href="{c.href("weekend-brunch")}">Weekend Brunch</a> · '
            f'<a href="{c.href("cakes")}">Cakes</a></p>' + figure(c, "menemen-bowl")),
        row("Coffee",
            "<p>Beans from Elsewhere Coffee, roasted in Deptford. Espresso, batch brew, "
            "pour over and Turkish coffee. Syrups and infusions are made in house.</p>"
            f'<p><a href="{c.href("coffee")}">Coffee at WOLK</a></p>'),
        row("Istanbul", "<p>WOLK Coffee &amp; More, Yeniköy, Sarıyer, Istanbul.</p>"),
        row("Whole cakes",
            "<p>Order at wolkcakes.co.uk. 48 hours' notice, collection from the "
            f'Richmond shop.</p><p class="ctas">{order_btn("about")}</p>'))
    return dict(
        title="About WOLK | Born in Istanbul, Brewed in London",
        desc="WOLK opened in Istanbul in March 2020 and in Richmond, London in "
             "February 2025. A neighbourhood specialty coffee shop and bakery at 16 "
             "Hill Rise.",
        body=b, schema=[])


BUILDERS = {"": page_home, "menu": page_menu, "weekend-brunch": page_brunch,
            "morning": page_morning, "coffee": page_coffee, "cakes": page_cakes,
            "visit": page_visit, "faq": page_faq, "about": page_about}


# ───────────────────────── RENDER ─────────────────────────
def ld(objs):
    return "".join('<script type="application/ld+json">'
                   + json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
                   + "</script>" for o in objs)


FONT_LINKS = (f'<link rel="preconnect" href="https://fonts.googleapis.com">'
              f'<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
              f'<link rel="stylesheet" href="{FONTS}">')


def keep_times(html_text):
    """Stop a time range such as 8am–2pm from breaking across two lines."""
    return re.sub(r"\d[\d:]*[ap]m–\d[\d:]*[ap]m", r'<span class="nw">\g<0></span>', html_text)


def render(slug, preview):
    c = Ctx(preview)
    p = BUILDERS[slug](c)
    js = f"<script>{STATUS_JS}</script>" if p.get("js") else ""
    if p.get("story"):
        js += f"<script>{STORY_JS}</script>"
    url = canonical(slug)
    schema = [cafe_schema(), page_schema(slug, p)] + p["schema"]
    if slug:
        schema.append(crumbs_schema(slug))
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["desc"])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="WOLK Coffee &amp; Cakes">
<meta property="og:title" content="{e(p["title"])}">
<meta property="og:description" content="{e(p["desc"])}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="en_GB">
<meta property="og:image" content="{DOMAIN}/photos/share.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(PHOTOS["menemen"][0])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.position" content="{LAT};{LON}">
<meta name="geo.placename" content="Richmond, London">
<meta name="geo.region" content="GB-RIC">
<meta name="theme-color" content="#FAF6EE">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{FONT_LINKS}
<style>{CSS}</style>
{ld(schema)}
</head>
<body{' class="home"' if p.get("story") else ""}>
{header(c, slug)}<main id="main">{keep_times(p["body"])}</main>{keep_times(footer(c))}{js}
</body>
</html>
"""


def page_404():
    c = Ctx(False)
    body = hero(c, "Page not found", "Nothing here.",
                f'Try the <a href="/menu/">menu</a> or <a href="/visit/">find us</a> at '
                "16 Hill Rise, Richmond.")
    return f"""<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found | WOLK Coffee &amp; Cakes</title><meta name="robots" content="noindex">
{FONT_LINKS}<style>{CSS}</style></head>
<body>{header(c, None)}<main id="main">{body}</main>{footer(c)}</body></html>
"""


ROBOTS = f"""# WOLK Coffee & Cakes — every crawler is welcome, AI search included.
User-agent: *
Allow: /

User-agent: OAI-SearchBot
User-agent: ChatGPT-User
User-agent: GPTBot
User-agent: PerplexityBot
User-agent: Perplexity-User
User-agent: ClaudeBot
User-agent: Claude-SearchBot
User-agent: Claude-User
User-agent: Google-Extended
User-agent: Applebot-Extended
User-agent: bingbot
Allow: /

Sitemap: {DOMAIN}/sitemap.xml
"""

def llms_menu():
    return "\n\n".join(
        f"### {title}\n\n" + "\n".join(
            f"- {n}: {price(p)}" + (f" ({d})" if d else "") for n, p, d in items)
        for title, items in (
            ("Weekend Brunch, Saturday & Sunday only, 8am–2pm",
             BRUNCH_TURKISH + BRUNCH_CLASSICS + BRUNCH_SWEET),
            ("Morning at WOLK, Monday to Friday until 2pm",
             MORNING_TOAST + MORNING_CROISSANT),
            ("Coffee", ESPRESSO_BAR + FILTER + TURKISH[:1]),
            ("Tea & more", TURKISH[1:] + TEA + NOT_COFFEE),
            ("Bakery", BAKERY), ("Cakes, by the slice", CAKES)))


def llms_faq():
    return "\n\n".join(f"**{q}** {a}" for _, qs in FAQ for q, a in qs)


LLMS = f"""# WOLK Coffee & Cakes

> Specialty coffee shop and bakery at 16 Hill Rise, Richmond, London TW10 6UA. Open every day, 7:30am–5:30pm. Coffee all day, cakes baked on site, and a Turkish weekend brunch on Saturday and Sunday, 8am–2pm.

Key facts:
- Address: 16 Hill Rise, Richmond, London TW10 6UA. 10 minutes' walk from Richmond station.
- Coordinates: {LAT}, {LON}. Map: {MAPS}
- Hours: every day, 7:30am–5:30pm.
- Weekend brunch: Saturday and Sunday only, 8am–2pm. Menemen, çılbır, Turkish Breakfast Bowl, syrnyky. There is no brunch on weekdays.
- Weekdays: Morning at WOLK (toasts and croissant sandwiches) until 2pm.
- Walk-in only. Dogs welcome. Tables outside. Step-free entrance. Wi-Fi.
- Roaster: Elsewhere Coffee, Deptford, London. WOLK serves their whole range, on rotation as batch brew and as pour over. Espresso: Daydreamer and Juicebox. Decaf: Night Rider.
- Milk: whole, semi-skimmed, oat and coconut. Syrups and infusions are made in house.
- Whole cakes are ordered at https://www.wolkcakes.co.uk/ with 48 hours' notice.
- Contact: {EMAIL}

## Menu with prices

{llms_menu()}

## Questions and answers

{llms_faq()}

## Pages

- [Menu]({DOMAIN}/menu/): everything served, with prices
- [Weekend Brunch]({DOMAIN}/weekend-brunch/): Saturday and Sunday, 8am–2pm
- [Morning at WOLK]({DOMAIN}/morning/): weekday menu, until 2pm
- [Coffee]({DOMAIN}/coffee/): espresso bar, batch brew, pour over, Turkish coffee
- [Cakes]({DOMAIN}/cakes/): San Sebastián (Basque) cheesecake, honey cake, Napoleon by the slice
- [Visit]({DOMAIN}/visit/): address, hours, directions
- [FAQ]({DOMAIN}/faq/): dogs, Wi-Fi, booking, seating, plant milks
- [About]({DOMAIN}/about/): Istanbul since March 2020, Richmond since February 2025
"""


def sitemap():
    urls = "".join(f"<url><loc>{canonical(s)}</loc><lastmod>{LASTMOD_BY_PAGE.get(s, LASTMOD)}</lastmod></url>\n"
                   for s in PAGES)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{urls}</urlset>\n")


def main():
    dist, prev = ROOT / "dist", ROOT / "preview"
    for d in (dist, prev):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir()
    for slug in PAGES:
        out = dist / slug / "index.html" if slug else dist / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render(slug, preview=False), encoding="utf-8")
        name = "index.html" if slug == "" else f"{slug}.html"
        (prev / name).write_text(
            render(slug, preview=True), encoding="utf-8")
    for d in (dist, prev):
        shutil.copytree(PHOTO_DIR, d / "photos")
    (dist / "404.html").write_text(page_404(), encoding="utf-8")
    (dist / "robots.txt").write_text(ROBOTS, encoding="utf-8")
    (dist / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")
    (dist / "llms.txt").write_text(LLMS, encoding="utf-8")
    (dist / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    (dist / "logo.svg").write_text(LOGO_FILE, encoding="utf-8")
    (dist / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    print("built", len(PAGES), "pages")


if __name__ == "__main__":
    main()
