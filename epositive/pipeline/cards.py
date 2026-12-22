"""E Positive post images: single quote cards and carousel slides, 1080x1350 (4:5), rendered with Chromium.
Usage: python3 cards.py post.json outdir
post.json: {"theme": "teal|sunrise|night|mint|rose",
            "slides": [{"kind":"cover|tip|cta", "art":"<name>", "kicker":"...", "title":"... <b>hl</b> ...", "body":"...", "num":"1"}]}
One slide = a single image post; 3-6 slides = a carousel (album) post.
"""
import json, sys, os
from playwright.sync_api import sync_playwright
from scenes import ART as REEL_ART

THEMES = {
    "teal":    dict(bg="radial-gradient(120% 80% at 50% 15%, #17707A 0%, #0F5257 50%, #0A3B3F 100%)", ink="#FFFFFF", hl="#F4A623", sub="#D6ECE9", chip="#F4A623", chipink="#0A3B3F"),
    "sunrise": dict(bg="linear-gradient(170deg, #FFE3C2 0%, #FFC48C 45%, #F28C6B 100%)", ink="#3A1F14", hl="#B23A48", sub="#5C3326", chip="#3A1F14", chipink="#FFE3C2"),
    "night":   dict(bg="radial-gradient(120% 80% at 50% 10%, #2B3A67 0%, #1B2445 55%, #10162B 100%)", ink="#FFFFFF", hl="#FFC857", sub="#C9D3F2", chip="#FFC857", chipink="#1B2445"),
    "mint":    dict(bg="linear-gradient(170deg, #E8F7EF 0%, #C6EBD6 55%, #9FD9BB 100%)", ink="#123B2B", hl="#0F7B55", sub="#2E5A47", chip="#123B2B", chipink="#E8F7EF"),
    "rose":    dict(bg="linear-gradient(170deg, #FFF1F3 0%, #FFD3DB 55%, #F7A8B8 100%)", ink="#4A1626", hl="#C2185B", sub="#6B2A3C", chip="#4A1626", chipink="#FFF1F3"),
}

S, C = "#F4A623", "#FFF7E8"
ART = dict(REEL_ART)
ART.update({
 "wish_500k": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='250' r='225' fill='{S}' opacity='.16'/>
  <g fill='#E76F51'><path d='M50 260 C20 240 18 218 32 212 C42 208 50 215 52 222 C54 215 62 208 72 212 C86 218 84 240 54 260z' opacity='.8'/>
  <path d='M540 250 C506 228 504 202 520 195 C532 190 541 198 544 206 C547 198 556 190 568 195 C584 202 582 228 548 250z' opacity='.85'/>
  <path d='M520 380 C496 364 494 346 506 341 C514 338 520 343 522 349 C524 343 530 338 538 341 C550 346 548 364 524 380z' opacity='.7'/>
  <path d='M80 400 C56 384 54 366 66 361 C74 358 80 363 82 369 C84 363 90 358 98 361 C110 366 108 384 84 400z' opacity='.75'/></g>
  <path d='M300 470 C150 380 140 270 205 235 C248 212 286 236 300 266 C314 236 352 212 395 235 C460 270 450 380 300 470z' fill='#E76F51'/>
  <text x='300' y='205' font-family='Poppins' font-weight='800' font-size='100' fill='{C}' text-anchor='middle'>500,000</text>
  <rect x='240' y='315' width='120' height='70' rx='12' fill='{C}'/><text x='300' y='365' font-family='Poppins' font-weight='800' font-size='44' fill='#E76F51' text-anchor='middle'>O/L</text>
  <path d='M300 40 l9 26 l27 0 l-22 16 l9 26 l-23 -16 l-23 16 l9 -26 l-22 -16 l27 0z' fill='{S}'/></svg>""",
 "thanks_500": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='250' r='225' fill='{S}' opacity='.16'/>
  <circle cx='300' cy='250' r='165' fill='none' stroke='{S}' stroke-width='18'/>
  <text x='300' y='285' font-family='Poppins' font-weight='800' font-size='130' fill='{C}' text-anchor='middle'>500</text>
  <path d='M300 345 C255 318 250 290 270 282 C284 277 296 286 300 296 C304 286 316 277 330 282 C350 290 345 318 300 345z' fill='#E76F51'/>
  <g><rect x='90' y='90' width='22' height='10' rx='4' fill='#E76F51' transform='rotate(30 100 95)'/><rect x='480' y='70' width='22' height='10' rx='4' fill='#5EC4E8' transform='rotate(-25 490 75)'/>
  <rect x='520' y='330' width='22' height='10' rx='4' fill='#3FAE6B' transform='rotate(40 530 335)'/><rect x='60' y='360' width='22' height='10' rx='4' fill='{S}' transform='rotate(-35 70 365)'/>
  <circle cx='150' cy='60' r='8' fill='{S}'/><circle cx='455' cy='450' r='9' fill='#E76F51'/><circle cx='120' cy='460' r='7' fill='#5EC4E8'/><circle cx='545' cy='200' r='7' fill='{C}'/><circle cx='50' cy='220' r='6' fill='{C}'/></g>
  <path d='M455 140 l8 24 l25 0 l-20 15 l8 24 l-21 -15 l-21 15 l8 -24 l-20 -15 l25 0z' fill='{S}'/>
  <path d='M120 150 l6 18 l19 0 l-15 11 l6 18 l-16 -11 l-16 11 l6 -18 l-15 -11 l19 0z' fill='{C}'/></svg>""",
 "thanks_1000": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='250' r='225' fill='{S}' opacity='.16'/>
  <circle cx='300' cy='250' r='165' fill='none' stroke='{S}' stroke-width='18'/>
  <text x='300' y='285' font-family='Poppins' font-weight='800' font-size='112' fill='{C}' text-anchor='middle'>1000</text>
  <g transform='translate(0 22)'><path d='M300 345 C255 318 250 290 270 282 C284 277 296 286 300 296 C304 286 316 277 330 282 C350 290 345 318 300 345z' fill='#E76F51'/></g>
  <g><rect x='90' y='90' width='22' height='10' rx='4' fill='#E76F51' transform='rotate(30 100 95)'/><rect x='480' y='70' width='22' height='10' rx='4' fill='#5EC4E8' transform='rotate(-25 490 75)'/>
  <rect x='520' y='330' width='22' height='10' rx='4' fill='#3FAE6B' transform='rotate(40 530 335)'/><rect x='60' y='360' width='22' height='10' rx='4' fill='{S}' transform='rotate(-35 70 365)'/>
  <circle cx='150' cy='60' r='8' fill='{S}'/><circle cx='455' cy='450' r='9' fill='#E76F51'/><circle cx='120' cy='460' r='7' fill='#5EC4E8'/><circle cx='545' cy='200' r='7' fill='{C}'/><circle cx='50' cy='220' r='6' fill='{C}'/></g>
  <path d='M455 140 l8 24 l25 0 l-20 15 l8 24 l-21 -15 l-21 15 l8 -24 l-20 -15 l25 0z' fill='{S}'/>
  <path d='M120 150 l6 18 l19 0 l-15 11 l6 18 l-16 -11 l-16 11 l6 -18 l-15 -11 l19 0z' fill='{C}'/></svg>""",
 "ol_done": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='250' r='225' fill='{S}' opacity='.16'/>
  <path d='M300 95 L470 165 L300 235 L130 165z' fill='{C}'/><path d='M190 190 v70 q110 55 220 0 v-70 l-110 45z' fill='{C}' opacity='.92'/>
  <line x1='445' y1='175' x2='445' y2='265' stroke='{S}' stroke-width='8'/><circle cx='445' cy='272' r='12' fill='{S}'/>
  <rect x='200' y='300' width='200' height='86' rx='16' fill='#E76F51'/><text x='300' y='360' font-family='Poppins' font-weight='800' font-size='50' fill='{C}' text-anchor='middle'>O/L ✓</text>
  <g><rect x='90' y='90' width='22' height='10' rx='4' fill='#E76F51' transform='rotate(30 100 95)'/><rect x='500' y='70' width='22' height='10' rx='4' fill='#5EC4E8' transform='rotate(-25 510 75)'/>
  <rect x='520' y='350' width='22' height='10' rx='4' fill='#3FAE6B' transform='rotate(40 530 355)'/><rect x='60' y='370' width='22' height='10' rx='4' fill='{S}' transform='rotate(-35 70 375)'/>
  <circle cx='150' cy='60' r='8' fill='{S}'/><circle cx='455' cy='460' r='9' fill='#E76F51'/><circle cx='130' cy='465' r='7' fill='#5EC4E8'/><circle cx='550' cy='220' r='7' fill='{C}'/><circle cx='45' cy='230' r='6' fill='{C}'/></g>
  <path d='M520 120 l8 24 l25 0 l-20 15 l8 24 l-21 -15 l-21 15 l8 -24 l-20 -15 l25 0z' fill='{S}'/>
  <path d='M70 140 l6 18 l19 0 l-15 11 l6 18 l-16 -11 l-16 11 l6 -18 l-15 -11 l19 0z' fill='{C}'/></svg>""",
 "drops": f"""<svg viewBox='0 0 600 520'><path d='M300 40 C260 110 230 150 230 190 a70 70 0 0 0 140 0 C370 150 340 110 300 40z' fill='#5EC4E8'/>
  <path d='M170 300 h260 l-25 190 h-210 z' fill='{C}' opacity='.95'/><rect x='170' y='380' width='260' height='12' fill='#5EC4E8' opacity='.5'/>
  <path d='M182 395 h236 l-14 95 h-208 z' fill='#5EC4E8' opacity='.85'/><circle cx='300' cy='250' r='9' fill='#5EC4E8'/></svg>""",
 "sunrise": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='330' r='150' fill='{S}'/>
  <g stroke='{S}' stroke-width='14' stroke-linecap='round'><line x1='300' y1='120' x2='300' y2='80'/><line x1='150' y1='190' x2='122' y2='162'/><line x1='450' y1='190' x2='478' y2='162'/><line x1='90' y1='330' x2='50' y2='330'/><line x1='510' y1='330' x2='550' y2='330'/></g>
  <rect x='0' y='330' width='600' height='190' fill='#0F5257' opacity='.55'/><path d='M0 400 Q150 360 300 400 T600 400 V520 H0z' fill='#0A3B3F' opacity='.7'/></svg>""",
 "heart": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='260' r='230' fill='{S}' opacity='.15'/>
  <path d='M300 430 C120 320 110 190 190 150 C240 125 285 155 300 190 C315 155 360 125 410 150 C490 190 480 320 300 430z' fill='#E76F51'/>
  <path d='M230 200 q20 -25 45 -10' stroke='#fff' stroke-width='10' fill='none' stroke-linecap='round' opacity='.7'/></svg>""",
 "phone_off": f"""<svg viewBox='0 0 600 520'><rect x='210' y='60' width='180' height='340' rx='30' fill='#2B2D42'/><rect x='225' y='90' width='150' height='270' rx='10' fill='#4A4E69'/>
  <circle cx='300' cy='225' r='60' fill='none' stroke='#E76F51' stroke-width='14'/><line x1='258' y1='267' x2='342' y2='183' stroke='#E76F51' stroke-width='14' stroke-linecap='round'/>
  <circle cx='460' cy='120' r='45' fill='{S}'/><path d='M80 470 q60 -80 120 0' fill='#3FAE6B'/><path d='M400 470 q60 -90 130 0' fill='#57C77F'/></svg>""",
 "rain_sun": f"""<svg viewBox='0 0 600 520'><circle cx='390' cy='170' r='90' fill='{S}'/>
  <g fill='#E8F1F5'><circle cx='230' cy='220' r='70'/><circle cx='310' cy='200' r='85'/><circle cx='390' cy='240' r='60'/><rect x='170' y='220' width='280' height='70' rx='35'/></g>
  <g stroke='#5EC4E8' stroke-width='9' stroke-linecap='round'><line x1='210' y1='320' x2='195' y2='360'/><line x1='270' y1='320' x2='255' y2='360'/><line x1='330' y1='320' x2='315' y2='360'/><line x1='390' y1='320' x2='375' y2='360'/></g>
  <path d='M120 470 a180 180 0 0 1 360 0' fill='none' stroke='#E76F51' stroke-width='14'/><path d='M140 470 a160 160 0 0 1 320 0' fill='none' stroke='{S}' stroke-width='14'/><path d='M160 470 a140 140 0 0 1 280 0' fill='none' stroke='#3FAE6B' stroke-width='14'/></svg>""",
 "lamp": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='250' r='200' fill='{S}' opacity='.18'/>
  <path d='M300 120 C270 170 270 210 300 230 C330 210 330 170 300 120z' fill='#FFC857'/><path d='M300 160 C288 185 290 205 300 215 C310 205 312 185 300 160z' fill='#fff'/>
  <path d='M170 260 h260 C420 340 360 380 300 380 C240 380 180 340 170 260z' fill='#C9733F'/><rect x='250' y='380' width='100' height='30' rx='8' fill='#A85A2E'/></svg>""",
 "javelin": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='260' r='220' fill='{S}' opacity='.15'/>
  <line x1='90' y1='420' x2='520' y2='110' stroke='{C}' stroke-width='12' stroke-linecap='round'/><path d='M520 110 l-40 12 l18 18z' fill='{C}'/>
  <circle cx='300' cy='400' r='55' fill='{S}'/><text x='300' y='420' font-family='Poppins' font-weight='800' font-size='54' fill='#0A3B3F' text-anchor='middle'>1</text></svg>""",
 "gift": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='270' r='220' fill='{S}' opacity='.15'/>
  <rect x='170' y='230' width='260' height='200' rx='14' fill='#E76F51'/><rect x='150' y='180' width='300' height='70' rx='14' fill='#F4845F'/>
  <rect x='280' y='180' width='40' height='250' fill='#F4A623'/><rect x='150' y='200' width='300' height='0' fill='none'/>
  <path d='M300 180 C250 110 190 130 215 170 C230 190 270 185 300 180z' fill='#F4A623'/><path d='M300 180 C350 110 410 130 385 170 C370 190 330 185 300 180z' fill='#F4A623'/>
  <circle cx='300' cy='180' r='16' fill='#E0901A'/><circle cx='120' cy='120' r='8' fill='#F4A623'/><circle cx='480' cy='100' r='6' fill='#F4A623'/><circle cx='500' cy='300' r='7' fill='#F4A623'/></svg>""",
 "star": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='250' r='220' fill='{S}' opacity='.15'/>
  <path d='M300 70 L345 190 L470 195 L372 272 L408 395 L300 322 L192 395 L228 272 L130 195 L255 190z' fill='#F4A623'/>
  <path d='M300 120 L330 200 L300 280 L270 200z' fill='#FFF3C4' opacity='.7'/>
  <circle cx='110' cy='110' r='7' fill='#F4A623'/><circle cx='500' cy='90' r='9' fill='#F4A623'/><circle cx='480' cy='420' r='6' fill='#F4A623'/><circle cx='130' cy='430' r='8' fill='#F4A623'/></svg>""",
 "lotus": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='240' r='210' fill='{S}' opacity='.15'/>
  <ellipse cx='300' cy='430' rx='230' ry='34' fill='#3FAE6B' opacity='.55'/>
  <path d='M300 140 C250 220 250 330 300 410 C350 330 350 220 300 140z' fill='#F7A1B5'/>
  <path d='M300 410 C230 380 170 300 175 220 C240 240 290 320 300 410z' fill='#F28DA6'/><path d='M300 410 C370 380 430 300 425 220 C360 240 310 320 300 410z' fill='#F28DA6'/>
  <path d='M300 410 C210 410 120 360 100 300 C180 295 260 350 300 410z' fill='#EE7A97'/><path d='M300 410 C390 410 480 360 500 300 C420 295 340 350 300 410z' fill='#EE7A97'/>
  <circle cx='300' cy='330' r='14' fill='#F4A623'/></svg>""",
 "jar": f"""<svg viewBox='0 0 600 520'><rect x='190' y='120' width='220' height='40' rx='10' fill='#A85A2E'/>
  <path d='M180 170 h240 v230 a40 40 0 0 1 -40 40 h-160 a40 40 0 0 1 -40 -40z' fill='{C}' opacity='.9'/>
  <g fill='{S}' stroke='#C98A1A' stroke-width='4'><ellipse cx='260' cy='400' rx='45' ry='16'/><ellipse cx='340' cy='400' rx='45' ry='16'/><ellipse cx='300' cy='378' rx='45' ry='16'/><ellipse cx='265' cy='356' rx='45' ry='16'/><ellipse cx='335' cy='340' rx='45' ry='16'/></g>
  <path d='M300 40 l10 30 l30 0 l-24 18 l9 30 l-25 -18 l-25 18 l9 -30 l-24 -18 l30 0z' fill='{S}'/></svg>""",
 "bed": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='250' r='220' fill='{S}' opacity='.18'/>
  <circle cx='470' cy='110' r='55' fill='{S}'/><g stroke='{S}' stroke-width='9' stroke-linecap='round'><line x1='470' y1='30' x2='470' y2='10'/><line x1='550' y1='110' x2='572' y2='110'/><line x1='527' y1='53' x2='543' y2='37'/></g>
  <rect x='90' y='200' width='30' height='260' rx='10' fill='#8C5A3C'/><rect x='480' y='300' width='26' height='160' rx='10' fill='#8C5A3C'/>
  <rect x='110' y='330' width='390' height='60' rx='14' fill='#FFF7E8'/>
  <rect x='130' y='270' width='120' height='62' rx='26' fill='#FFFFFF' stroke='#E8DCC8' stroke-width='4'/>
  <path d='M240 300 h250 a14 14 0 0 1 14 14 v62 h-264z' fill='#2A9D8F'/><path d='M240 318 h264' stroke='#FFF7E8' stroke-width='8'/>
  <rect x='110' y='388' width='396' height='22' rx='8' fill='#A86B47'/>
  <circle cx='250' cy='170' r='52' fill='#3FAE6B'/><path d='M225 172 l18 18 l34 -38' fill='none' stroke='#FFFFFF' stroke-width='14' stroke-linecap='round' stroke-linejoin='round'/></svg>""",
 "moon": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='240' r='210' fill='{S}' opacity='.12'/>
  <path d='M340 70 a170 170 0 1 0 150 250 a135 135 0 1 1 -150 -250z' fill='#FFE08A'/>
  <g fill='{C}'><circle cx='130' cy='110' r='7'/><circle cx='480' cy='90' r='5'/><circle cx='520' cy='200' r='8'/><circle cx='95' cy='300' r='5'/></g>
  <text x='450' y='170' font-family='Poppins' font-weight='800' font-size='54' fill='{C}' opacity='.9'>z</text><text x='490' y='120' font-family='Poppins' font-weight='800' font-size='40' fill='{C}' opacity='.7'>z</text>
  <rect x='110' y='420' width='380' height='46' rx='23' fill='#2A9D8F'/><rect x='110' y='400' width='120' height='40' rx='20' fill='{C}'/></svg>""",
 "habit_loop": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='260' r='230' fill='{S}' opacity='.14'/>
  <circle cx='300' cy='260' r='150' fill='none' stroke='{C}' stroke-width='14' stroke-dasharray='190 46' opacity='.85'/>
  <circle cx='300' cy='110' r='62' fill='{S}'/><circle cx='430' cy='335' r='62' fill='#2A9D8F'/><circle cx='170' cy='335' r='62' fill='#E76F51'/>
  <text x='300' y='126' font-family='Poppins' font-weight='800' font-size='46' fill='#0A3B3F' text-anchor='middle'>1</text>
  <text x='430' y='351' font-family='Poppins' font-weight='800' font-size='46' fill='{C}' text-anchor='middle'>2</text>
  <text x='170' y='351' font-family='Poppins' font-weight='800' font-size='46' fill='{C}' text-anchor='middle'>3</text>
  <text x='300' y='275' font-family='Noto Sans Sinhala' font-weight='800' font-size='40' fill='{C}' text-anchor='middle'>පුරුද්ද</text></svg>""",
 "timer": f"""<svg viewBox='0 0 600 520'><circle cx='300' cy='270' r='230' fill='{S}' opacity='.15'/>
  <rect x='270' y='40' width='60' height='34' rx='8' fill='#E76F51'/><rect x='290' y='70' width='20' height='30' fill='#E76F51'/>
  <circle cx='300' cy='285' r='180' fill='{C}'/><circle cx='300' cy='285' r='180' fill='none' stroke='#E76F51' stroke-width='18'/>
  <path d='M300 285 L300 123 A162 162 0 0 1 440 366 Z' fill='{S}' opacity='.85'/>
  <text x='300' y='330' font-family='Poppins' font-weight='800' font-size='120' fill='#0A3B3F' text-anchor='middle'>25</text>
  <text x='478' y='120' font-family='Poppins' font-weight='800' font-size='56' fill='#2A9D8F'>+5</text></svg>""",
})

PAGE = """<!doctype html><html><head><meta charset='utf-8'><style>
*{{box-sizing:border-box}}
body{{margin:0;width:1080px;height:1350px;overflow:hidden;font-family:'Noto Sans Sinhala','Poppins',sans-serif;background:{bg};color:{ink};position:relative}}
.brand{{position:absolute;top:56px;left:70px;display:flex;align-items:center;gap:14px;font-family:Poppins;font-weight:700;letter-spacing:5px;font-size:28px}}
.brand i{{font-style:normal;width:58px;height:58px;border-radius:50%;background:#F4A623;color:#0A3B3F;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:28px;letter-spacing:-1px}}
.count{{position:absolute;top:62px;right:70px;font-family:Poppins;font-weight:700;font-size:28px;opacity:.75}}
.art{{position:absolute;left:0;right:0;display:flex;justify-content:center}}
.art svg{{width:{artw}px;height:auto}}
.kick{{display:inline-block;background:{chip};color:{chipink};font-weight:700;font-size:30px;padding:10px 26px;border-radius:40px;margin-bottom:26px}}
.txt{{position:absolute;left:80px;right:80px;text-align:center}}
h1{{margin:0;font-weight:800;font-size:{tfs}px;line-height:1.38}}
h1 b{{color:{hl}}}
.body{{margin-top:30px;font-size:40px;line-height:1.55;color:{sub};font-weight:500}}
.num{{font-family:Poppins;font-weight:800;font-size:170px;line-height:1;color:{hl};margin-bottom:6px}}
.foot{{position:absolute;bottom:52px;left:0;right:0;text-align:center;font-size:29px;font-weight:600;color:{sub}}}
.swipe{{position:absolute;bottom:52px;right:70px;font-family:Poppins;font-weight:700;font-size:30px;color:{hl}}}
</style></head><body>
<div class='brand'><i>E+</i>E POSITIVE</div>{count}
{art}
<div class='txt' style='top:{ttop}px;{center}'>{num}{kick}<h1>{title}</h1>{body}</div>
{foot}
</body></html>"""


def render(post, outdir):
    os.makedirs(outdir, exist_ok=True)
    th = THEMES[post.get("theme", "teal")]
    slides = post["slides"]
    n = len(slides)
    paths = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(slides, 1):
            kind = s.get("kind", "cover")
            has_art = bool(s.get("art"))
            title = s.get("title", "")
            L = len(title.replace("<b>", "").replace("</b>", "").replace("<br>", ""))
            tfs = 76 if L < 40 else 66 if L < 70 else 56
            center = ""
            if kind == "tip":
                art_html = f"<div class='art' style='top:170px'>{ART[s['art']]}</div>" if has_art else ""
                artw, ttop = 520, (650 if has_art else 0)
                if not has_art:
                    center = "bottom:120px;display:flex;flex-direction:column;justify-content:center;align-items:center"
                    tfs += 8
            elif kind == "cta":
                art_html = f"<div class='art' style='top:170px'>{ART[s['art']]}</div>" if has_art else ""
                artw, ttop = 430, (690 if has_art else 0)
                if not has_art:
                    center = "bottom:120px;display:flex;flex-direction:column;justify-content:center;align-items:center"
            else:
                art_html = f"<div class='art' style='top:130px'>{ART[s['art']]}</div>" if has_art else ""
                artw, ttop = 600, (640 if has_art else 360)
            if kind == "cta":
                foot = "<div class='foot'>ඔබේ යාළුවෙක්ට <b>share</b> කරන්න · E Positive follow කරන්න</div>"
            elif n > 1 and i < n:
                foot = "<div class='swipe'>Swipe →</div>"
            else:
                foot = "<div class='foot'>ඔබේ යාළුවෙක්ට share කරන්න · E Positive</div>"
            html = PAGE.format(
                **th, artw=artw, tfs=tfs, center=center, ttop=ttop, art=art_html, title=title,
                kick=f"<div class='kick'>{s['kicker']}</div><br>" if s.get("kicker") else "",
                num=f"<div class='num'>{s['num']}</div>" if s.get("num") else "",
                body=f"<div class='body'>{s['body']}</div>" if s.get("body") else "",
                count=f"<div class='count'>{i}/{n}</div>" if n > 1 else "", foot=foot)
            pg.set_content(html)
            pg.wait_for_timeout(250)
            path = f"{outdir}/slide{i}.jpg"
            pg.screenshot(path=path, type="jpeg", quality=90)
            paths.append(path)
        b.close()
    return paths


if __name__ == "__main__":
    print("\n".join(render(json.load(open(sys.argv[1])), sys.argv[2])))
