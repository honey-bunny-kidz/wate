"""Render E Positive reel scenes (1080x1920 PNG, 9:16) from a JSON script with Playwright/Chromium.
Usage: python3 scenes.py script.json outdir
Script JSON: {"voice":"line 1 ... line 2 ...", "scenes":[{"art":"<svg-name>","caption":"...","kicker":"..."}]}
Mobile safe zones: nothing below y=1536 (bottom 20%: Reels/Shorts buttons and caption) and nothing in the
right 15% beside the text block (like/share buttons). Closed captions are added later by build.py at y~1290-1500.
"""
import json, sys, os
from playwright.sync_api import sync_playwright

TEAL, DEEP, SUN, CREAM = "#0F5257", "#0A3B3F", "#F4A623", "#FFF7E8"

ART = {
 "lamp_one": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='240' fill='{SUN}' opacity='.12'/><circle cx='200' cy='290.0' r='95.0' fill='{SUN}' opacity='.22'/><path d='M200 210.0 C172.0 255.0 174.0 290.0 200 308.0 C226.0 290.0 228.0 255.0 200 210.0z' fill='#FFC857'/><path d='M200 245.0 C189.0 268.0 191.0 288.0 200 297.0 C209.0 288.0 211.0 268.0 200 245.0z' fill='#fff'/><path d='M90.0 315.0 h220.0 C300.0 385.0 250.0 410.0 200 410.0 C150.0 410.0 100.0 385.0 90.0 315.0z' fill='#C9733F'/><rect x='160.0' y='408.0' width='80.0' height='24.0' rx='7.0' fill='#A85A2E'/><line x1='420' y1='310.0' x2='420' y2='292.0' stroke='#3a2a20' stroke-width='5.0' stroke-linecap='round'/><path d='M310.0 315.0 h220.0 C520.0 385.0 470.0 410.0 420 410.0 C370.0 410.0 320.0 385.0 310.0 315.0z' fill='#C9733F'/><rect x='380.0' y='408.0' width='80.0' height='24.0' rx='7.0' fill='#A85A2E'/><text x='310' y='160' font-family='Poppins' font-weight='800' font-size='90' fill='{CREAM}' text-anchor='middle'>?</text></svg>""",
 "lamps_two": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='250' fill='{SUN}' opacity='.20'/><circle cx='200' cy='290.0' r='95.0' fill='{SUN}' opacity='.22'/><path d='M200 210.0 C172.0 255.0 174.0 290.0 200 308.0 C226.0 290.0 228.0 255.0 200 210.0z' fill='#FFC857'/><path d='M200 245.0 C189.0 268.0 191.0 288.0 200 297.0 C209.0 288.0 211.0 268.0 200 245.0z' fill='#fff'/><path d='M90.0 315.0 h220.0 C300.0 385.0 250.0 410.0 200 410.0 C150.0 410.0 100.0 385.0 90.0 315.0z' fill='#C9733F'/><rect x='160.0' y='408.0' width='80.0' height='24.0' rx='7.0' fill='#A85A2E'/><circle cx='410' cy='290.0' r='95.0' fill='{SUN}' opacity='.22'/><path d='M410 210.0 C382.0 255.0 384.0 290.0 410 308.0 C436.0 290.0 438.0 255.0 410 210.0z' fill='#FFC857'/><path d='M410 245.0 C399.0 268.0 401.0 288.0 410 297.0 C419.0 288.0 421.0 268.0 410 245.0z' fill='#fff'/><path d='M300.0 315.0 h220.0 C510.0 385.0 460.0 410.0 410 410.0 C360.0 410.0 310.0 385.0 300.0 315.0z' fill='#C9733F'/><rect x='370.0' y='408.0' width='80.0' height='24.0' rx='7.0' fill='#A85A2E'/><g fill='{CREAM}' opacity='.9'><circle cx='80' cy='110' r='7'/><circle cx='530' cy='90' r='6'/><circle cx='300' cy='60' r='5'/></g></svg>""",
 "lamps_row": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='250' fill='{SUN}' opacity='.14'/><circle cx='90' cy='228.0' r='52.25000000000001' fill='{SUN}' opacity='.22'/><path d='M90 184.0 C74.6 208.75 75.7 228.0 90 237.9 C104.3 228.0 105.4 208.75 90 184.0z' fill='#FFC857'/><path d='M90 203.25 C83.95 215.9 85.05 226.9 90 231.85 C94.95 226.9 96.05 215.9 90 203.25z' fill='#fff'/><path d='M29.499999999999993 241.75 h121.00000000000001 C145.0 280.25 117.5 294.0 90 294.0 C62.5 294.0 34.99999999999999 280.25 29.499999999999993 241.75z' fill='#C9733F'/><rect x='68.0' y='292.9' width='44.0' height='13.200000000000001' rx='3.8500000000000005' fill='#A85A2E'/><circle cx='195' cy='248.0' r='52.25000000000001' fill='{SUN}' opacity='.22'/><path d='M195 204.0 C179.6 228.75 180.7 248.0 195 257.9 C209.3 248.0 210.4 228.75 195 204.0z' fill='#FFC857'/><path d='M195 223.25 C188.95 235.9 190.05 246.9 195 251.85 C199.95 246.9 201.05 235.9 195 223.25z' fill='#fff'/><path d='M134.5 261.75 h121.00000000000001 C250.0 300.25 222.5 314.0 195 314.0 C167.5 314.0 140.0 300.25 134.5 261.75z' fill='#C9733F'/><rect x='173.0' y='312.9' width='44.0' height='13.200000000000001' rx='3.8500000000000005' fill='#A85A2E'/><circle cx='300' cy='228.0' r='52.25000000000001' fill='{SUN}' opacity='.22'/><path d='M300 184.0 C284.6 208.75 285.7 228.0 300 237.9 C314.3 228.0 315.4 208.75 300 184.0z' fill='#FFC857'/><path d='M300 203.25 C293.95 215.9 295.05 226.9 300 231.85 C304.95 226.9 306.05 215.9 300 203.25z' fill='#fff'/><path d='M239.5 241.75 h121.00000000000001 C355.0 280.25 327.5 294.0 300 294.0 C272.5 294.0 245.0 280.25 239.5 241.75z' fill='#C9733F'/><rect x='278.0' y='292.9' width='44.0' height='13.200000000000001' rx='3.8500000000000005' fill='#A85A2E'/><circle cx='405' cy='248.0' r='52.25000000000001' fill='{SUN}' opacity='.22'/><path d='M405 204.0 C389.6 228.75 390.7 248.0 405 257.9 C419.3 248.0 420.4 228.75 405 204.0z' fill='#FFC857'/><path d='M405 223.25 C398.95 235.9 400.05 246.9 405 251.85 C409.95 246.9 411.05 235.9 405 223.25z' fill='#fff'/><path d='M344.5 261.75 h121.00000000000001 C460.0 300.25 432.5 314.0 405 314.0 C377.5 314.0 350.0 300.25 344.5 261.75z' fill='#C9733F'/><rect x='383.0' y='312.9' width='44.0' height='13.200000000000001' rx='3.8500000000000005' fill='#A85A2E'/><circle cx='510' cy='228.0' r='52.25000000000001' fill='{SUN}' opacity='.22'/><path d='M510 184.0 C494.6 208.75 495.7 228.0 510 237.9 C524.3 228.0 525.4 208.75 510 184.0z' fill='#FFC857'/><path d='M510 203.25 C503.95 215.9 505.05 226.9 510 231.85 C514.95 226.9 516.05 215.9 510 203.25z' fill='#fff'/><path d='M449.5 241.75 h121.00000000000001 C565.0 280.25 537.5 294.0 510 294.0 C482.5 294.0 455.0 280.25 449.5 241.75z' fill='#C9733F'/><rect x='488.0' y='292.9' width='44.0' height='13.200000000000001' rx='3.8500000000000005' fill='#A85A2E'/><circle cx='140' cy='398.0' r='52.25000000000001' fill='{SUN}' opacity='.22'/><path d='M140 354.0 C124.6 378.75 125.7 398.0 140 407.9 C154.3 398.0 155.4 378.75 140 354.0z' fill='#FFC857'/><path d='M140 373.25 C133.95 385.9 135.05 396.9 140 401.85 C144.95 396.9 146.05 385.9 140 373.25z' fill='#fff'/><path d='M79.5 411.75 h121.00000000000001 C195.0 450.25 167.5 464.0 140 464.0 C112.5 464.0 85.0 450.25 79.5 411.75z' fill='#C9733F'/><rect x='118.0' y='462.9' width='44.0' height='13.200000000000001' rx='3.8500000000000005' fill='#A85A2E'/><circle cx='250' cy='398.0' r='52.25000000000001' fill='{SUN}' opacity='.22'/><path d='M250 354.0 C234.6 378.75 235.7 398.0 250 407.9 C264.3 398.0 265.4 378.75 250 354.0z' fill='#FFC857'/><path d='M250 373.25 C243.95 385.9 245.05 396.9 250 401.85 C254.95 396.9 256.05 385.9 250 373.25z' fill='#fff'/><path d='M189.5 411.75 h121.00000000000001 C305.0 450.25 277.5 464.0 250 464.0 C222.5 464.0 195.0 450.25 189.5 411.75z' fill='#C9733F'/><rect x='228.0' y='462.9' width='44.0' height='13.200000000000001' rx='3.8500000000000005' fill='#A85A2E'/><circle cx='355' cy='398.0' r='52.25000000000001' fill='{SUN}' opacity='.22'/><path d='M355 354.0 C339.6 378.75 340.7 398.0 355 407.9 C369.3 398.0 370.4 378.75 355 354.0z' fill='#FFC857'/><path d='M355 373.25 C348.95 385.9 350.05 396.9 355 401.85 C359.95 396.9 361.05 385.9 355 373.25z' fill='#fff'/><path d='M294.5 411.75 h121.00000000000001 C410.0 450.25 382.5 464.0 355 464.0 C327.5 464.0 300.0 450.25 294.5 411.75z' fill='#C9733F'/><rect x='333.0' y='462.9' width='44.0' height='13.200000000000001' rx='3.8500000000000005' fill='#A85A2E'/><circle cx='460' cy='398.0' r='52.25000000000001' fill='{SUN}' opacity='.22'/><path d='M460 354.0 C444.6 378.75 445.7 398.0 460 407.9 C474.3 398.0 475.4 378.75 460 354.0z' fill='#FFC857'/><path d='M460 373.25 C453.95 385.9 455.05 396.9 460 401.85 C464.95 396.9 466.05 385.9 460 373.25z' fill='#fff'/><path d='M399.5 411.75 h121.00000000000001 C515.0 450.25 487.5 464.0 460 464.0 C432.5 464.0 405.0 450.25 399.5 411.75z' fill='#C9733F'/><rect x='438.0' y='462.9' width='44.0' height='13.200000000000001' rx='3.8500000000000005' fill='#A85A2E'/></svg>""",
 "books": f"""<svg viewBox='0 0 600 520' width='760'>
  <circle cx='300' cy='230' r='210' fill='{SUN}' opacity='.18'/>
  <rect x='120' y='380' width='360' height='60' rx='10' fill='#E76F51'/>
  <rect x='140' y='320' width='330' height='60' rx='10' fill='{SUN}'/>
  <rect x='110' y='260' width='350' height='60' rx='10' fill='#2A9D8F'/>
  <rect x='150' y='200' width='310' height='60' rx='10' fill='{CREAM}'/>
  <rect x='130' y='140' width='340' height='60' rx='10' fill='#E9C46A'/>
  <text x='300' y='183' font-family='Poppins' font-weight='800' font-size='40' fill='{DEEP}' text-anchor='middle'>O/L 2026</text>
  <g fill='{CREAM}' opacity='.9'><circle cx='90' cy='120' r='8'/><circle cx='520' cy='90' r='6'/><circle cx='540' cy='300' r='5'/></g>
 </svg>""",
 "note_cant": f"""<svg viewBox='0 0 600 520' width='760'>
  <rect x='90' y='60' width='420' height='400' rx='18' fill='{CREAM}' transform='rotate(-3 300 260)'/>
  <g stroke='#9CC9C4' stroke-width='3'><line x1='120' y1='160' x2='480' y2='145'/><line x1='122' y1='230' x2='482' y2='215'/><line x1='124' y1='300' x2='484' y2='285'/><line x1='126' y1='370' x2='486' y2='355'/></g>
  <text x='300' y='262' font-family='Noto Sans Sinhala' font-weight='800' font-size='44' fill='#B23A48' text-anchor='middle' transform='rotate(-3 300 260)'>මට මේ විෂය බෑ</text>
 </svg>""",
 "note_yet": f"""<svg viewBox='0 0 600 520' width='760'>
  <circle cx='300' cy='260' r='250' fill='{SUN}' opacity='.16'/>
  <rect x='90' y='60' width='420' height='400' rx='18' fill='{CREAM}' transform='rotate(-3 300 260)'/>
  <g stroke='#9CC9C4' stroke-width='3'><line x1='120' y1='160' x2='480' y2='145'/><line x1='124' y1='300' x2='484' y2='285'/><line x1='126' y1='370' x2='486' y2='355'/></g>
  <g transform='rotate(-3 300 260)' font-family='Noto Sans Sinhala' font-weight='800' text-anchor='middle'>
   <text x='300' y='250' font-size='33' fill='{DEEP}'>මට මේ විෂය <tspan fill='#E07B00' font-size='44'>තාම</tspan> බෑ</text>
  </g>
  <path d='M330 210 l11 -26 l11 26' fill='none' stroke='#E07B00' stroke-width='6' stroke-linecap='round' transform='rotate(-3 300 260)'/>
 </svg>""",
 "trees": f"""<svg viewBox='0 0 600 520' width='760'>
  <circle cx='300' cy='250' r='230' fill='{SUN}' opacity='.12'/>
  <rect x='40' y='470' width='520' height='14' rx='7' fill='#2E8B57'/>
  <rect x='130' y='250' width='26' height='222' rx='10' fill='#8DB85A'/>
  <path d='M143 255 C90 230 60 190 55 140 C105 165 135 205 143 255z' fill='#3FAE6B'/>
  <path d='M143 255 C200 225 225 180 225 130 C180 160 150 205 143 255z' fill='#57C77F'/>
  <path d='M143 250 C130 200 140 150 160 110 C170 160 160 210 143 250z' fill='#7EDB98'/>
  <g fill='#F4D35E'><ellipse cx='170' cy='300' rx='9' ry='26' transform='rotate(-25 170 300)'/><ellipse cx='186' cy='306' rx='9' ry='26' transform='rotate(-15 186 306)'/><ellipse cx='155' cy='306' rx='9' ry='26' transform='rotate(-35 155 306)'/></g>
  <rect x='410' y='300' width='34' height='172' rx='12' fill='#8B5A2B'/>
  <path d='M427 330 L380 280 M427 320 L470 270' stroke='#8B5A2B' stroke-width='14' stroke-linecap='round'/>
  <circle cx='427' cy='200' r='118' fill='#2E8B57'/><circle cx='360' cy='240' r='70' fill='#3FAE6B'/><circle cx='495' cy='235' r='72' fill='#3FAE6B'/><circle cx='430' cy='130' r='70' fill='#57C77F'/>
  <g fill='{SUN}'><ellipse cx='380' cy='250' rx='16' ry='22'/><ellipse cx='470' cy='265' rx='16' ry='22'/><ellipse cx='430' cy='180' rx='16' ry='22'/><ellipse cx='505' cy='200' rx='16' ry='22'/></g>
 </svg>""",
 "plant": f"""<svg viewBox='0 0 600 520' width='760'>
  <circle cx='470' cy='110' r='70' fill='{SUN}'/>
  <g stroke='{SUN}' stroke-width='8' stroke-linecap='round' opacity='.8'><line x1='470' y1='15' x2='470' y2='0'/><line x1='565' y1='110' x2='590' y2='110'/><line x1='537' y1='43' x2='552' y2='28'/></g>
  <path d='M120 470 h360 l-30 -80 h-300 z' fill='#C9733F'/>
  <rect x='140' y='370' width='320' height='28' rx='8' fill='#A85A2E'/>
  <path d='M300 380 C300 300 300 230 300 150' stroke='#2E8B57' stroke-width='12' fill='none' stroke-linecap='round'/>
  <path d='M300 300 C240 290 200 250 190 200 C250 205 290 240 300 300z' fill='#3FAE6B'/>
  <path d='M300 240 C360 230 400 190 410 140 C350 145 310 180 300 240z' fill='#57C77F'/>
  <path d='M300 170 C270 150 260 120 265 90 C295 105 305 135 300 170z' fill='#7EDB98'/>
 </svg>""",
 "steps": f"""<svg viewBox='0 0 600 520' width='760'>
  <circle cx='500' cy='90' r='60' fill='{SUN}'/>
  <g fill='{CREAM}'><rect x='60' y='420' width='110' height='60' rx='6'/><rect x='170' y='360' width='110' height='120' rx='6'/><rect x='280' y='300' width='110' height='180' rx='6'/><rect x='390' y='240' width='110' height='240' rx='6'/></g>
  <g font-family='Poppins' font-weight='800' font-size='34' fill='{TEAL}' text-anchor='middle'><text x='115' y='462'>1</text><text x='225' y='402'>2</text><text x='335' y='342'>3</text><text x='445' y='282'>4</text></g>
  <path d='M430 200 l20 20 l40 -46' fill='none' stroke='{SUN}' stroke-width='12' stroke-linecap='round' stroke-linejoin='round'/>
 </svg>""",
 "endcard": f"""<svg viewBox='0 0 600 600' width='620'>
  <g stroke='{SUN}' stroke-width='14' stroke-linecap='round'><line x1='300' y1='40' x2='300' y2='80'/><line x1='300' y1='520' x2='300' y2='560'/><line x1='40' y1='300' x2='80' y2='300'/><line x1='520' y1='300' x2='560' y2='300'/><line x1='116' y1='116' x2='144' y2='144'/><line x1='456' y1='456' x2='484' y2='484'/><line x1='484' y1='116' x2='456' y2='144'/><line x1='144' y1='456' x2='116' y2='484'/></g>
  <circle cx='300' cy='300' r='190' fill='{SUN}'/>
  <text x='300' y='330' font-family='Poppins' font-weight='800' font-size='170' fill='{DEEP}' text-anchor='middle' letter-spacing='-6'>E<tspan fill='#fff'>+</tspan></text>
  <text x='300' y='400' font-family='Poppins' font-weight='700' font-size='34' fill='{DEEP}' text-anchor='middle' letter-spacing='7'>POSITIVE</text>
 </svg>""",
 "rain_cloud": f"""<svg viewBox='0 0 600 520' width='760'>
  <g fill='#5B7C85'><circle cx='210' cy='200' r='85'/><circle cx='310' cy='160' r='110'/><circle cx='410' cy='210' r='80'/><rect x='130' y='200' width='360' height='90' rx='45'/></g>
  <g stroke='#5EC4E8' stroke-width='10' stroke-linecap='round'><line x1='180' y1='330' x2='160' y2='385'/><line x1='250' y1='330' x2='230' y2='385'/><line x1='320' y1='330' x2='300' y2='385'/><line x1='390' y1='330' x2='370' y2='385'/><line x1='215' y1='410' x2='195' y2='465'/><line x1='285' y1='410' x2='265' y2='465'/><line x1='355' y1='410' x2='335' y2='465'/><line x1='425' y1='410' x2='405' y2='465'/></g>
  <text x='300' y='215' font-family='Poppins' font-weight='800' font-size='90' fill='{CREAM}' text-anchor='middle'>?</text>
 </svg>""",
 "paddy": f"""<svg viewBox='0 0 600 520' width='760'>
  <g fill='#E8F1F5' opacity='.95'><circle cx='200' cy='110' r='55'/><circle cx='270' cy='90' r='70'/><circle cx='340' cy='115' r='50'/><rect x='150' y='110' width='240' height='50' rx='25'/></g>
  <g stroke='#5EC4E8' stroke-width='7' stroke-linecap='round'><line x1='190' y1='185' x2='180' y2='215'/><line x1='250' y1='185' x2='240' y2='215'/><line x1='310' y1='185' x2='300' y2='215'/><line x1='370' y1='185' x2='360' y2='215'/></g>
  <rect x='40' y='400' width='520' height='90' rx='14' fill='#3E8E9A' opacity='.6'/>
  <g stroke='#7EDB98' stroke-width='7' stroke-linecap='round' fill='none'>
   <path d='M90 420 q-10 -70 -30 -110'/><path d='M90 420 q10 -80 30 -120'/><path d='M170 420 q-10 -70 -30 -110'/><path d='M170 420 q10 -80 30 -120'/>
   <path d='M250 420 q-10 -70 -30 -110'/><path d='M250 420 q10 -80 30 -120'/><path d='M330 420 q-10 -70 -30 -110'/><path d='M330 420 q10 -80 30 -120'/>
   <path d='M410 420 q-10 -70 -30 -110'/><path d='M410 420 q10 -80 30 -120'/><path d='M490 420 q-10 -70 -30 -110'/><path d='M490 420 q10 -80 30 -120'/></g>
  <g fill='{SUN}'><circle cx='120' cy='300' r='9'/><circle cx='280' cy='300' r='9'/><circle cx='440' cy='300' r='9'/><circle cx='200' cy='305' r='8'/><circle cx='360' cy='305' r='8'/><circle cx='520' cy='305' r='8'/></g>
 </svg>""",
 "glasses": f"""<svg viewBox='0 0 600 520' width='760'>
  <circle cx='300' cy='260' r='230' fill='{SUN}' opacity='.14'/>
  <circle cx='190' cy='270' r='105' fill='#5B7C85'/><circle cx='410' cy='270' r='105' fill='{SUN}'/>
  <g stroke='#5EC4E8' stroke-width='8' stroke-linecap='round'><line x1='160' y1='230' x2='150' y2='255'/><line x1='200' y1='250' x2='190' y2='275'/><line x1='175' y1='295' x2='165' y2='320'/><line x1='225' y1='300' x2='215' y2='325'/></g>
  <circle cx='410' cy='270' r='40' fill='#FFF3C4'/>
  <g stroke='{CREAM}' stroke-width='16' fill='none'><circle cx='190' cy='270' r='105'/><circle cx='410' cy='270' r='105'/><path d='M295 260 q15 -22 30 0'/><line x1='85' y1='250' x2='40' y2='225'/><line x1='515' y1='250' x2='560' y2='225'/></g>
 </svg>""",
 "bulb": f"""<svg viewBox='0 0 600 520' width='760'>
  <circle cx='300' cy='220' r='210' fill='{SUN}' opacity='.16'/>
  <g stroke='{SUN}' stroke-width='12' stroke-linecap='round'><line x1='300' y1='20' x2='300' y2='60'/><line x1='140' y1='90' x2='168' y2='118'/><line x1='460' y1='90' x2='432' y2='118'/><line x1='90' y1='240' x2='130' y2='240'/><line x1='510' y1='240' x2='470' y2='240'/></g>
  <path d='M300 100 C210 100 170 170 180 230 C190 290 240 310 245 360 h110 C360 310 410 290 420 230 C430 170 390 100 300 100z' fill='#FFC857'/>
  <rect x='245' y='370' width='110' height='26' rx='8' fill='{CREAM}'/><rect x='255' y='402' width='90' height='26' rx='8' fill='{CREAM}'/><rect x='275' y='434' width='50' height='20' rx='8' fill='{CREAM}'/>
  <text x='300' y='280' font-family='Poppins' font-weight='800' font-size='120' fill='{DEEP}' text-anchor='middle'>?</text>
 </svg>""",
 "bed": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='250' r='220' fill='{SUN}' opacity='.18'/>
  <circle cx='470' cy='110' r='55' fill='{SUN}'/><g stroke='{SUN}' stroke-width='9' stroke-linecap='round'><line x1='470' y1='30' x2='470' y2='10'/><line x1='550' y1='110' x2='572' y2='110'/><line x1='527' y1='53' x2='543' y2='37'/></g>
  <rect x='90' y='200' width='30' height='260' rx='10' fill='#8C5A3C'/><rect x='480' y='300' width='26' height='160' rx='10' fill='#8C5A3C'/>
  <rect x='110' y='330' width='390' height='60' rx='14' fill='#FFF7E8'/>
  <rect x='130' y='270' width='120' height='62' rx='26' fill='#FFFFFF' stroke='#E8DCC8' stroke-width='4'/>
  <path d='M240 300 h250 a14 14 0 0 1 14 14 v62 h-264z' fill='#2A9D8F'/><path d='M240 318 h264' stroke='#FFF7E8' stroke-width='8'/>
  <rect x='110' y='388' width='396' height='22' rx='8' fill='#A86B47'/>
  <circle cx='250' cy='170' r='52' fill='#3FAE6B'/><path d='M225 172 l18 18 l34 -38' fill='none' stroke='#FFFFFF' stroke-width='14' stroke-linecap='round' stroke-linejoin='round'/></svg>""",
 "sunrise": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='330' r='230' fill='{SUN}' opacity='.12'/>
  <g stroke='{SUN}' stroke-width='12' stroke-linecap='round'><line x1='300' y1='90' x2='300' y2='150'/><line x1='150' y1='160' x2='190' y2='200'/><line x1='450' y1='160' x2='410' y2='200'/><line x1='80' y1='300' x2='140' y2='300'/><line x1='520' y1='300' x2='460' y2='300'/></g>
  <path d='M150 380 a150 150 0 0 1 300 0z' fill='{SUN}'/>
  <rect x='40' y='378' width='520' height='14' rx='7' fill='#F7D9A0'/>
  <path d='M40 420 q130 -40 260 0 t260 0 v80 h-520z' fill='#3FAE6B'/><path d='M40 455 q130 -30 260 0 t260 0 v45 h-520z' fill='#2E8A55'/></svg>""",
 "rain_sun": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='390' cy='170' r='90' fill='{SUN}'/>
  <g fill='#E8F1F5'><circle cx='230' cy='220' r='70'/><circle cx='310' cy='200' r='85'/><circle cx='390' cy='240' r='60'/><rect x='170' y='220' width='280' height='70' rx='35'/></g>
  <g stroke='#5EC4E8' stroke-width='9' stroke-linecap='round'><line x1='210' y1='320' x2='195' y2='360'/><line x1='270' y1='320' x2='255' y2='360'/><line x1='330' y1='320' x2='315' y2='360'/><line x1='390' y1='320' x2='375' y2='360'/></g>
  <path d='M120 470 a180 180 0 0 1 360 0' fill='none' stroke='#E76F51' stroke-width='14'/><path d='M140 470 a160 160 0 0 1 320 0' fill='none' stroke='{SUN}' stroke-width='14'/><path d='M160 470 a140 140 0 0 1 280 0' fill='none' stroke='#3FAE6B' stroke-width='14'/></svg>""",
 "frog": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='220' fill='{SUN}' opacity='.15'/>
  <ellipse cx='300' cy='330' rx='190' ry='130' fill='#3FAE6B'/><ellipse cx='300' cy='370' rx='120' ry='70' fill='#9BE0B0'/>
  <circle cx='215' cy='200' r='62' fill='#3FAE6B'/><circle cx='385' cy='200' r='62' fill='#3FAE6B'/>
  <circle cx='215' cy='195' r='38' fill='#fff'/><circle cx='385' cy='195' r='38' fill='#fff'/><circle cx='222' cy='200' r='18' fill='#1B2445'/><circle cx='378' cy='200' r='18' fill='#1B2445'/>
  <path d='M230 300 q70 50 140 0' stroke='#1B5E3A' stroke-width='12' fill='none' stroke-linecap='round'/>
  <circle cx='190' cy='300' r='14' fill='#F7A8B8'/><circle cx='410' cy='300' r='14' fill='#F7A8B8'/>
  <ellipse cx='150' cy='450' rx='70' ry='24' fill='#2E8A55'/><ellipse cx='450' cy='450' rx='70' ry='24' fill='#2E8A55'/></svg>""",
 "trophy": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='250' r='220' fill='{SUN}' opacity='.15'/>
  <path d='M200 90 h200 v90 a100 100 0 0 1 -200 0z' fill='{SUN}'/><path d='M200 110 h-55 a50 50 0 0 0 55 80' fill='none' stroke='{SUN}' stroke-width='16'/><path d='M400 110 h55 a50 50 0 0 1 -55 80' fill='none' stroke='{SUN}' stroke-width='16'/>
  <rect x='280' y='275' width='40' height='70' fill='#C98A1A'/><rect x='220' y='345' width='160' height='34' rx='8' fill='#C98A1A'/>
  <g fill='{CREAM}'><rect x='120' y='440' width='60' height='40' rx='6'/><rect x='200' y='415' width='60' height='65' rx='6'/><rect x='280' y='390' width='60' height='90' rx='6' opacity='0'/><rect x='360' y='415' width='60' height='65' rx='6'/><rect x='440' y='440' width='60' height='40' rx='6'/></g>
  <path d='M300 125 l10 25 l27 2 l-21 17 l7 26 l-23 -14 l-23 14 l7 -26 l-21 -17 l27 -2z' fill='#fff'/></svg>""",
 "coconut": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='220' fill='{SUN}' opacity='.15'/><ellipse cx='300' cy='270' rx='150' ry='180' fill='#7A4A26'/><ellipse cx='300' cy='270' rx='150' ry='180' fill='none' stroke='#5C3418' stroke-width='5' stroke-dasharray='22 16' opacity='.7'/><g fill='#3B2210'><circle cx='272' cy='150' r='12'/><circle cx='328' cy='150' r='12'/><circle cx='300' cy='185' r='12'/></g><text x='470' y='130' font-family='Poppins' font-weight='800' font-size='90' fill='{CREAM}' text-anchor='middle'>?</text><ellipse cx='300' cy='455' rx='170' ry='16' fill='#000' opacity='.18'/></svg>""",
 "coconut_hits": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='220' fill='{SUN}' opacity='.15'/><ellipse cx='270' cy='280' rx='140' ry='170' fill='#7A4A26'/><ellipse cx='270' cy='280' rx='140' ry='170' fill='none' stroke='#5C3418' stroke-width='5' stroke-dasharray='22 16' opacity='.7'/><g fill='#3B2210'><circle cx='242' cy='170' r='12'/><circle cx='298' cy='170' r='12'/><circle cx='270' cy='205' r='12'/></g><g transform='rotate(-30 470 150)'><rect x='455' y='120' width='26' height='170' rx='8' fill='#A0703C'/><rect x='420' y='80' width='96' height='56' rx='12' fill='#6C757D'/></g><g stroke='{CREAM}' stroke-width='9' stroke-linecap='round'><line x1='60' y1='120' x2='60' y2='190'/><line x1='85' y1='120' x2='85' y2='190'/><line x1='110' y1='120' x2='110' y2='190'/><line x1='135' y1='120' x2='135' y2='190'/><line x1='45' y1='175' x2='150' y2='135'/></g><text x='100' y='250' font-family='Poppins' font-weight='800' font-size='56' fill='{SUN}' text-anchor='middle'>x20</text><ellipse cx='300' cy='455' rx='170' ry='16' fill='#000' opacity='.18'/></svg>""",
 "coconut_crack": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='235' fill='{SUN}' opacity='.25'/><g transform='rotate(-14 200 300)'><path d='M90 300 a110 110 0 0 0 220 0z' fill='#7A4A26'/><path d='M104 300 a96 96 0 0 0 192 0z' fill='#FFF7E8'/><path d='M126 300 a74 74 0 0 0 148 0z' fill='#E8F4F1'/></g><g transform='rotate(14 400 300)'><path d='M290 300 a110 110 0 0 0 220 0z' fill='#7A4A26'/><path d='M304 300 a96 96 0 0 0 192 0z' fill='#FFF7E8'/><path d='M326 300 a74 74 0 0 0 148 0z' fill='#E8F4F1'/></g><g stroke='{SUN}' stroke-width='10' stroke-linecap='round'><line x1='300' y1='200' x2='300' y2='120'/><line x1='240' y1='215' x2='200' y2='150'/><line x1='360' y1='215' x2='400' y2='150'/></g><g fill='#9AD1F5'><circle cx='250' cy='420' r='10'/><circle cx='350' cy='430' r='8'/><circle cx='300' cy='445' r='7'/></g><text x='300' y='95' font-family='Poppins' font-weight='800' font-size='64' fill='{CREAM}' text-anchor='middle'>101</text></svg>""",
 "hourglass": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='220' fill='{SUN}' opacity='.15'/>
  <rect x='180' y='50' width='240' height='30' rx='12' fill='{CREAM}'/><rect x='180' y='440' width='240' height='30' rx='12' fill='{CREAM}'/>
  <path d='M205 80 h190 C395 170 330 220 310 260 C330 300 395 350 395 440 h-190 C205 350 270 300 290 260 C270 220 205 170 205 80z' fill='none' stroke='{CREAM}' stroke-width='12'/>
  <path d='M240 120 h120 C350 170 315 205 300 235 C285 205 250 170 240 120z' fill='{SUN}'/>
  <path d='M230 425 C240 375 275 350 300 340 C325 350 360 375 370 425z' fill='{SUN}'/><line x1='300' y1='240' x2='300' y2='340' stroke='{SUN}' stroke-width='6' stroke-dasharray='10 8'/>
  <circle cx='480' cy='130' r='58' fill='{SUN}'/><text x='480' y='150' font-family='Poppins' font-weight='800' font-size='56' fill='{DEEP}' text-anchor='middle'>20</text></svg>""",
 "phone_off": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='250' r='220' fill='{SUN}' opacity='.15'/><rect x='210' y='60' width='180' height='340' rx='30' fill='#2B2D42'/><rect x='225' y='90' width='150' height='270' rx='10' fill='#4A4E69'/>
  <circle cx='300' cy='225' r='60' fill='none' stroke='#E76F51' stroke-width='14'/><line x1='258' y1='267' x2='342' y2='183' stroke='#E76F51' stroke-width='14' stroke-linecap='round'/>
  <circle cx='460' cy='120' r='45' fill='{SUN}'/><path d='M80 470 q60 -80 120 0' fill='#3FAE6B'/><path d='M400 470 q60 -90 130 0' fill='#57C77F'/></svg>""",
 "heart": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='230' fill='{SUN}' opacity='.15'/>
  <path d='M300 430 C120 320 110 190 190 150 C240 125 285 155 300 190 C315 155 360 125 410 150 C490 190 480 320 300 430z' fill='#E76F51'/>
  <path d='M230 200 q20 -25 45 -10' stroke='#fff' stroke-width='10' fill='none' stroke-linecap='round' opacity='.7'/></svg>""",
 "tea": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='220' fill='{SUN}' opacity='.15'/>
  <g fill='none' stroke='{CREAM}' stroke-width='10' stroke-linecap='round' opacity='.8'><path d='M240 170 q-20 -35 0 -70 q20 -35 0 -70'/><path d='M300 170 q-20 -35 0 -70 q20 -35 0 -70'/><path d='M360 170 q-20 -35 0 -70 q20 -35 0 -70'/></g>
  <path d='M170 200 h260 v120 a100 100 0 0 1 -100 100 h-60 a100 100 0 0 1 -100 -100z' fill='{CREAM}'/>
  <path d='M430 230 h30 a50 50 0 0 1 0 100 h-40' fill='none' stroke='{CREAM}' stroke-width='22'/>
  <path d='M300 360 C250 330 248 290 272 280 C287 274 297 284 300 292 C303 284 313 274 328 280 C352 290 350 330 300 360z' fill='#E76F51'/>
  <ellipse cx='300' cy='450' rx='200' ry='22' fill='{CREAM}' opacity='.6'/></svg>""",
 "five": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='220' fill='{SUN}' opacity='.15'/>
  <circle cx='300' cy='260' r='150' fill='{SUN}'/><text x='300' y='330' font-family='Poppins' font-weight='800' font-size='210' fill='{DEEP}' text-anchor='middle'>5</text>
  <g fill='#E76F51'><path d='M110 120 C80 100 80 78 94 72 C102 69 108 74 110 79 C112 74 118 69 126 72 C140 78 140 100 110 120z'/><path d='M490 110 C460 90 460 68 474 62 C482 59 488 64 490 69 C492 64 498 59 506 62 C520 68 520 90 490 110z'/>
  <path d='M95 420 C65 400 65 378 79 372 C87 369 93 374 95 379 C97 374 103 369 111 372 C125 378 125 400 95 420z'/><path d='M505 430 C475 410 475 388 489 382 C497 379 503 384 505 389 C507 384 513 379 521 382 C535 388 535 410 505 430z'/>
  <path d='M300 500 C270 480 270 458 284 452 C292 449 298 454 300 459 C302 454 308 449 316 452 C330 458 330 480 300 500z'/></g></svg>""",
 "rocks_jar": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='220' fill='{SUN}' opacity='.15'/>
  <rect x='195' y='55' width='210' height='34' rx='10' fill='#A85A2E'/>
  <path d='M180 95 h240 v300 a50 50 0 0 1 -50 50 h-140 a50 50 0 0 1 -50 -50z' fill='{CREAM}' opacity='.18' stroke='{CREAM}' stroke-width='10'/>
  <path d='M188 360 q112 -30 224 0 v35 a42 42 0 0 1 -42 42 h-140 a42 42 0 0 1 -42 -42z' fill='#E9C46A'/>
  <g stroke='#4A4E69' stroke-width='4'><ellipse cx='245' cy='330' rx='48' ry='38' fill='#8D99AE'/><ellipse cx='350' cy='325' rx='52' ry='40' fill='#A3AAB8'/>
  <ellipse cx='295' cy='255' rx='55' ry='42' fill='#8D99AE'/><ellipse cx='240' cy='180' rx='40' ry='32' fill='#A3AAB8'/><ellipse cx='355' cy='190' rx='45' ry='35' fill='#8D99AE'/></g>
  <g fill='#E9C46A'><circle cx='300' cy='175' r='6'/><circle cx='205' cy='255' r='5'/><circle cx='395' cy='260' r='6'/><circle cx='300' cy='320' r='5'/><circle cx='215' cy='395' r='4'/></g>
</svg>""",
 "ice": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='220' fill='{SUN}' opacity='.15'/>
  <rect x='150' y='150' width='230' height='230' rx='34' fill='#BDE6F5' stroke='{CREAM}' stroke-width='10'/>
  <path d='M175 185 h60 M175 205 h30' stroke='#fff' stroke-width='12' stroke-linecap='round' opacity='.9'/>
  <rect x='170' y='370' width='190' height='14' rx='7' fill='#8FD3EA' opacity='.6'/>
  <rect x='440' y='90' width='44' height='300' rx='22' fill='{CREAM}'/><circle cx='462' cy='410' r='42' fill='#5EC4E8'/>
  <rect x='452' y='250' width='20' height='150' rx='10' fill='#5EC4E8'/>
  <g stroke='{DEEP}' stroke-width='5'><line x1='440' y1='130' x2='458' y2='130'/><line x1='440' y1='180' x2='458' y2='180'/><line x1='440' y1='230' x2='458' y2='230'/><line x1='440' y1='280' x2='458' y2='280'/><line x1='440' y1='330' x2='458' y2='330'/></g>
  <text x='265' y='470' font-family='Poppins' font-weight='800' font-size='48' fill='{SUN}' text-anchor='middle'>-5° -4° -3°</text></svg>""",
 "ice_melt": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='220' fill='{SUN}' opacity='.15'/>
  <ellipse cx='270' cy='405' rx='190' ry='40' fill='#5EC4E8' opacity='.75'/>
  <path d='M175 395 C165 300 190 240 230 230 h90 C360 235 380 300 368 395z' fill='#BDE6F5' stroke='{CREAM}' stroke-width='8'/>
  <path d='M200 270 h40' stroke='#fff' stroke-width='12' stroke-linecap='round' opacity='.9'/>
  <path d='M300 120 C285 150 275 165 275 180 a25 25 0 0 0 50 0 C325 165 315 150 300 120z' fill='#5EC4E8'/>
  <path d='M430 405 C424 375 438 350 455 340 M455 340 c-25 -5 -40 -25 -40 -45 c25 0 40 20 40 45 M455 340 c25 -5 40 -25 40 -45 c-25 0 -40 20 -40 45' stroke='#3FAE6B' stroke-width='9' fill='#57C77F' stroke-linecap='round'/>
  <circle cx='470' cy='130' r='62' fill='{SUN}'/><text x='470' y='152' font-family='Poppins' font-weight='800' font-size='62' fill='{DEEP}' text-anchor='middle'>0°</text></svg>""",
 "alarm": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='220' fill='{SUN}' opacity='.15'/>
  <path d='M150 150 a60 60 0 0 1 85 -60' stroke='{SUN}' stroke-width='22' fill='none' stroke-linecap='round'/><path d='M450 150 a60 60 0 0 0 -85 -60' stroke='{SUN}' stroke-width='22' fill='none' stroke-linecap='round'/>
  <line x1='200' y1='420' x2='170' y2='465' stroke='{CREAM}' stroke-width='16' stroke-linecap='round'/><line x1='400' y1='420' x2='430' y2='465' stroke='{CREAM}' stroke-width='16' stroke-linecap='round'/>
  <circle cx='300' cy='275' r='170' fill='{CREAM}'/><circle cx='300' cy='275' r='145' fill='#fff' stroke='#E76F51' stroke-width='10'/>
  <text x='300' y='330' font-family='Poppins' font-weight='800' font-size='150' fill='#E76F51' text-anchor='middle'>5</text>
  <g font-family='Poppins' font-weight='800' font-size='40' fill='{DEEP}' text-anchor='middle' opacity='.55'><text x='300' y='170'>4</text><text x='400' y='290'>3</text><text x='300' y='405'>2</text><text x='200' y='290'>1</text></g></svg>""",
 "battery_low": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='220' fill='{SUN}' opacity='.15'/>
  <rect x='110' y='150' width='340' height='200' rx='34' fill='none' stroke='{CREAM}' stroke-width='20'/><rect x='450' y='210' width='40' height='80' rx='12' fill='{CREAM}'/>
  <rect x='138' y='178' width='46' height='144' rx='14' fill='#E76F51'/>
  <text x='300' y='292' font-family='Poppins' font-weight='800' font-size='96' fill='#E76F51' text-anchor='middle'>10%</text>
  <g font-family='Poppins' font-weight='800' font-size='70' fill='{SUN}'><text x='470' y='130'>!</text></g>
  <path d='M150 440 q60 -50 120 0 t120 0 t120 0' stroke='{CREAM}' stroke-width='8' fill='none' opacity='.5'/></svg>""",
 "battery_full": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='220' fill='{SUN}' opacity='.18'/>
  <rect x='110' y='150' width='340' height='200' rx='34' fill='none' stroke='{CREAM}' stroke-width='20'/><rect x='450' y='210' width='40' height='80' rx='12' fill='{CREAM}'/>
  <rect x='138' y='178' width='284' height='144' rx='16' fill='#3FAE6B'/>
  <path d='M300 185 l-55 75 h45 l-20 60 l70 -85 h-45 l25 -50z' fill='{CREAM}'/>
  <path d='M480 90 a45 45 0 1 0 30 80 a55 55 0 0 1 -30 -80z' fill='{SUN}'/>
  <g fill='{CREAM}'><circle cx='110' cy='100' r='7'/><circle cx='170' cy='60' r='5'/><circle cx='540' cy='420' r='6'/></g></svg>""",
 "circles": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='245' fill='{SUN}' opacity='.10'/><circle cx='300' cy='260' r='235' fill='none' stroke='{CREAM}' stroke-width='6' stroke-dasharray='18 14' opacity='.7'/><circle cx='300' cy='260' r='95' fill='{SUN}'/><text x='300' y='118' font-family='Noto Sans Sinhala' font-weight='700' font-size='26' fill='{CREAM}' opacity='.75' text-anchor='middle'>ආර්ථිකය</text><text x='175' y='178' font-family='Noto Sans Sinhala' font-weight='700' font-size='26' fill='{CREAM}' opacity='.75' text-anchor='middle'>කාලගුණය</text><text x='432' y='178' font-family='Noto Sans Sinhala' font-weight='700' font-size='26' fill='{CREAM}' opacity='.75' text-anchor='middle'>අනුන්</text><text x='170' y='345' font-family='Noto Sans Sinhala' font-weight='700' font-size='26' fill='{CREAM}' opacity='.75' text-anchor='middle'>ප්‍රවෘත්ති</text><text x='430' y='345' font-family='Noto Sans Sinhala' font-weight='700' font-size='26' fill='{CREAM}' opacity='.75' text-anchor='middle'>අතීතය</text><text x='300' y='255' font-family='Noto Sans Sinhala' font-weight='800' font-size='44' fill='{DEEP}' text-anchor='middle'>මම</text><text x='300' y='305' font-family='Noto Sans Sinhala' font-weight='800' font-size='34' fill='{DEEP}' text-anchor='middle'>කරන දේ</text></svg>""",
 "circles_big": f"""<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='245' fill='{SUN}' opacity='.10'/><circle cx='300' cy='260' r='235' fill='none' stroke='{CREAM}' stroke-width='6' stroke-dasharray='18 14' opacity='.7'/><circle cx='300' cy='260' r='155' fill='{SUN}'/><text x='300' y='80' font-family='Noto Sans Sinhala' font-weight='700' font-size='26' fill='{CREAM}' opacity='.75' text-anchor='middle'>ආර්ථිකය</text><text x='300' y='462' font-family='Noto Sans Sinhala' font-weight='700' font-size='26' fill='{CREAM}' opacity='.75' text-anchor='middle'>අනුන්</text><text x='300' y='200' font-family='Noto Sans Sinhala' font-weight='800' font-size='38' fill='{DEEP}' text-anchor='middle'>පාඩම</text><text x='220' y='265' font-family='Noto Sans Sinhala' font-weight='800' font-size='36' fill='{DEEP}' text-anchor='middle'>නින්ද</text><text x='380' y='265' font-family='Noto Sans Sinhala' font-weight='800' font-size='36' fill='{DEEP}' text-anchor='middle'>වචන</text><text x='300' y='330' font-family='Noto Sans Sinhala' font-weight='800' font-size='34' fill='{DEEP}' text-anchor='middle'>අලුත් දෙයක්</text></svg>""",
}


def _coin_stack(x, base, n, r=46):
    """n coins stacked upward from base, centred at x (ellipse coins, amber/gold)."""
    out = []
    for k in range(n):
        y = base - k * 18
        out.append(f"<rect x='{x-r}' y='{y-14}' width='{2*r}' height='18' fill='#C98A12'/><ellipse cx='{x}' cy='{y+4}' rx='{r}' ry='14' fill='#C98A12'/><ellipse cx='{x}' cy='{y-14}' rx='{r}' ry='14' fill='#FFC857' stroke='#E09B16' stroke-width='3'/>")
    return "".join(out)


def _coins(stacks, glow=.14, label=""):
    xs = [300] if len(stacks) == 1 else [120 + i * (360 / (len(stacks) - 1)) for i in range(len(stacks))]
    body = "".join(_coin_stack(x, 450, n) for x, n in zip(xs, stacks))
    lab = f"<text x='300' y='90' font-family='Poppins' font-weight='800' font-size='64' fill='{CREAM}' text-anchor='middle'>{label}</text>" if label else ""
    return f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='290' r='230' fill='{SUN}' opacity='{glow}'/>{body}{lab}</svg>"


# Compound effect / magic rupee (12 Nov): one coin -> small stacks -> huge stacks
ART["coin_one"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='220' fill='{SUN}' opacity='.15'/>"
                   f"<circle cx='300' cy='270' r='150' fill='#E09B16'/><circle cx='300' cy='270' r='128' fill='#FFC857'/>"
                   f"<text x='300' y='318' font-family='Poppins' font-weight='800' font-size='150' fill='#9A6408' text-anchor='middle'>1</text>"
                   f"<text x='470' y='120' font-family='Poppins' font-weight='800' font-size='90' fill='{CREAM}' text-anchor='middle'>×2</text></svg>")
ART["coins_10"] = _coins([1, 2, 3], .12, "")
ART["coins_20"] = _coins([3, 5, 7, 9], .18, "")
ART["coins_30"] = _coins([9, 13, 17, 21, 17], .30, "")

# Share your umbrella (13 Nov, World Kindness Day): amber umbrella over two heads, rain around
ART["umbrella"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='230' fill='{SUN}' opacity='.14'/>"
                   "<g stroke='#5EC4E8' stroke-width='8' stroke-linecap='round' opacity='.85'>"
                   "<line x1='70' y1='60' x2='55' y2='105'/><line x1='140' y1='30' x2='125' y2='75'/><line x1='460' y1='35' x2='445' y2='80'/>"
                   "<line x1='540' y1='80' x2='525' y2='125'/><line x1='50' y1='200' x2='35' y2='245'/><line x1='565' y1='220' x2='550' y2='265'/>"
                   "<line x1='70' y1='330' x2='55' y2='375'/><line x1='555' y1='360' x2='540' y2='405'/></g>"
                   f"<path d='M110 230 Q300 20 490 230 Q458 205 426 230 Q394 205 362 230 Q331 205 300 230 Q269 205 238 230 Q206 205 174 230 Q142 205 110 230z' fill='{SUN}'/>"
                   "<path d='M300 70 L300 230' stroke='#E09B16' stroke-width='5'/>"
                   "<line x1='300' y1='60' x2='300' y2='44' stroke='#3a2a20' stroke-width='8' stroke-linecap='round'/>"
                   "<path d='M300 230 L300 420 Q300 455 268 455 Q240 455 240 428' fill='none' stroke='#3a2a20' stroke-width='12' stroke-linecap='round'/>"
                   f"<circle cx='215' cy='300' r='42' fill='{CREAM}'/><path d='M150 470 Q150 360 215 360 Q280 360 280 470z' fill='#2A9D8F'/>"
                   f"<circle cx='385' cy='310' r='38' fill='{CREAM}'/><path d='M325 470 Q325 368 385 368 Q445 368 445 470z' fill='#E76F51'/></svg>")

# 1% better every day (15 Nov, The Slight Edge): 1.01^365 = 37.8, 0.99^365 = 0.03
def _curve(up):
    pts = []
    for i in range(0, 366, 15):
        v = (1.01 ** i) if up else (0.99 ** i)
        y = 440 - (v / 38) * 360 if up else 440 - v * 300
        pts.append(f"{90 + i * 1.2:.0f},{y:.0f}")
    col = SUN if up else '#E76F51'
    end = pts[-1].split(',')
    lab = '37×' if up else '0.03'
    return (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='230' fill='{SUN}' opacity='.12'/>"
            f"<line x1='80' y1='450' x2='540' y2='450' stroke='{CREAM}' stroke-width='6' stroke-linecap='round' opacity='.7'/>"
            f"<line x1='80' y1='450' x2='80' y2='60' stroke='{CREAM}' stroke-width='6' stroke-linecap='round' opacity='.7'/>"
            f"<polyline points='{' '.join(pts)}' fill='none' stroke='{col}' stroke-width='14' stroke-linecap='round' stroke-linejoin='round'/>"
            f"<circle cx='{end[0]}' cy='{end[1]}' r='18' fill='{col}'/>"
            f"<text x='{min(int(end[0]), 470)}' y='{int(end[1]) - 34 if up else 120}' font-family='Poppins' font-weight='800' font-size='72' fill='{CREAM}' text-anchor='middle'>{lab}</text>"
            f"<text x='310' y='500' font-family='Noto Sans Sinhala' font-weight='700' font-size='30' fill='{CREAM}' opacity='.8' text-anchor='middle'>දවස් 365</text></svg>")


ART["pct_one"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='220' fill='{SUN}' opacity='.15'/>"
                  f"<circle cx='300' cy='270' r='160' fill='{SUN}'/>"
                  f"<text x='300' y='322' font-family='Poppins' font-weight='800' font-size='150' fill='{DEEP}' text-anchor='middle'>1%</text>"
                  f"<text x='490' y='120' font-family='Poppins' font-weight='800' font-size='90' fill='{CREAM}' text-anchor='middle'>?</text></svg>")
ART["graph_up"] = _curve(True)
ART["graph_down"] = _curve(False)
ART["hourglass_24"] = ART["hourglass"].replace(">20</text>", ">24</text>")  # 18 Dec: 24 hours (morning reel)

# Fold a paper 42 times (16 Nov, Atomic Habits: results lag behind effort): 0.1 mm x 2^n
def _paper_stack(n, label):
    h = 12 + n * 9
    layers = "".join(f"<rect x='{190 - k % 2 * 6}' y='{450 - (k + 1) * 9}' width='220' height='8' rx='2' fill='{CREAM if k % 2 else '#FFE7B8'}'/>" for k in range(n))
    return (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='230' fill='{SUN}' opacity='.13'/>"
            f"<line x1='120' y1='452' x2='480' y2='452' stroke='{CREAM}' stroke-width='6' stroke-linecap='round' opacity='.6'/>{layers}"
            f"<text x='300' y='{max(110, 410 - n * 9)}' font-family='Poppins' font-weight='800' font-size='84' fill='{SUN}' text-anchor='middle'>{label}</text></svg>")


ART["paper_fold"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='220' fill='{SUN}' opacity='.15'/>"
                     f"<path d='M150 140 L360 120 L380 420 L170 440z' fill='{CREAM}'/>"
                     f"<path d='M360 120 L460 200 L470 400 L380 420z' fill='#FFE7B8'/>"
                     f"<path d='M360 120 L380 420' stroke='#E0C79A' stroke-width='5'/>"
                     f"<g stroke='#D9CFC0' stroke-width='5' stroke-linecap='round'><line x1='195' y1='210' x2='330' y2='198'/><line x1='200' y1='260' x2='335' y2='248'/><line x1='204' y1='310' x2='338' y2='298'/></g>"
                     f"<text x='500' y='120' font-family='Poppins' font-weight='800' font-size='96' fill='{SUN}' text-anchor='middle'>42?</text></svg>")
ART["paper_x2"] = _paper_stack(2, "×2")
ART["paper_10"] = _paper_stack(8, "10 cm")
ART["paper_30"] = _paper_stack(26, "100 km")
ART["moon_reach"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='235' fill='{SUN}' opacity='.10'/>"
                     f"<g fill='{CREAM}'><circle cx='80' cy='90' r='5'/><circle cx='540' cy='300' r='6'/><circle cx='120' cy='300' r='4'/><circle cx='500' cy='470' r='5'/></g>"
                     f"<circle cx='420' cy='130' r='90' fill='#FFF3D6'/><circle cx='390' cy='110' r='16' fill='#E9DDBE'/><circle cx='445' cy='165' r='12' fill='#E9DDBE'/><circle cx='455' cy='100' r='9' fill='#E9DDBE'/>"
                     f"<circle cx='160' cy='420' r='70' fill='#2A9D8F'/><path d='M120 395 q25 -25 50 -5 q20 20 45 5 q-5 40 -40 50 q-35 0 -55 -50z' fill='#7BC67E'/>"
                     f"<line x1='205' y1='370' x2='355' y2='195' stroke='{SUN}' stroke-width='10' stroke-dasharray='20 16' stroke-linecap='round'/>"
                     f"<text x='415' y='430' font-family='Poppins' font-weight='800' font-size='48' fill='{SUN}' text-anchor='middle'>4,40,000 km</text></svg>")

# 80/20 + Eat That Frog (17 Nov): 10 task cards, the 2 that matter glow amber, then the 80% bar
def _tasks(hi, mark=""):
    out = []
    for k in range(10):
        x, y = 70 + (k % 5) * 96, 150 + (k // 5) * 150
        on = k in hi
        out.append(f"<rect x='{x}' y='{y}' width='80' height='120' rx='12' fill='{SUN if on else CREAM}' opacity='{1 if on or not hi else .35}'/>"
                   f"<rect x='{x+14}' y='{y+18}' width='22' height='22' rx='5' fill='none' stroke='{DEEP}' stroke-width='4' opacity='.6'/>"
                   f"<g stroke='{DEEP}' stroke-width='5' stroke-linecap='round' opacity='.35'><line x1='{x+14}' y1='{y+62}' x2='{x+66}' y2='{y+62}'/><line x1='{x+14}' y1='{y+84}' x2='{x+54}' y2='{y+84}'/></g>")
    m = f"<text x='300' y='110' font-family='Poppins' font-weight='800' font-size='80' fill='{SUN}' text-anchor='middle'>{mark}</text>" if mark else ""
    return f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='290' r='230' fill='{SUN}' opacity='.12'/>{''.join(out)}{m}</svg>"


ART["tasks_q"] = _tasks([], "10 ?")
ART["tasks_2"] = _tasks([1, 7], "2")
ART["pct_80"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='230' fill='{SUN}' opacity='.12'/>"
                 f"<text x='70' y='190' font-family='Poppins' font-weight='800' font-size='54' fill='{SUN}'>2</text>"
                 f"<rect x='130' y='140' width='400' height='70' rx='14' fill='{SUN}'/><text x='510' y='192' font-family='Poppins' font-weight='800' font-size='50' fill='{DEEP}' text-anchor='end'>80%</text>"
                 f"<text x='70' y='350' font-family='Poppins' font-weight='800' font-size='54' fill='{CREAM}' opacity='.7'>8</text>"
                 f"<rect x='130' y='300' width='100' height='70' rx='14' fill='{CREAM}' opacity='.55'/><text x='245' y='352' font-family='Poppins' font-weight='800' font-size='50' fill='{CREAM}' opacity='.8'>20%</text></svg>")

# Chinese bamboo story (18 Nov, Atomic Habits "plateau of latent potential"): 4 years of nothing above ground,
# roots growing below, then a huge shoot in weeks
def _bamboo(stage, label=""):
    soil = (f"<rect x='60' y='330' width='480' height='170' rx='20' fill='#7A4A2A'/>"
            f"<rect x='60' y='322' width='480' height='22' rx='10' fill='#5E9E4A'/>")
    roots = ""
    if stage in ("roots", "tall"):
        roots = ("<g stroke='#E9C46A' stroke-width='7' fill='none' stroke-linecap='round'>"
                 "<path d='M300 340 C300 390 250 410 180 450'/><path d='M300 340 C305 400 360 420 430 470'/>"
                 "<path d='M300 345 C290 420 300 450 300 490'/><path d='M260 400 C220 400 160 390 110 410'/>"
                 "<path d='M345 395 C390 385 450 380 500 400'/><path d='M230 430 C200 460 150 470 120 480'/>"
                 "<path d='M370 440 C400 470 450 480 480 488'/></g>")
    above = ""
    if stage == "seed":
        above = (f"<ellipse cx='300' cy='318' rx='26' ry='10' fill='#5E3B22'/>"
                 f"<g transform='translate(390 150) rotate(20)'><rect x='0' y='40' width='110' height='70' rx='14' fill='#2A9D8F'/>"
                 f"<path d='M110 55 l60 -30' stroke='#2A9D8F' stroke-width='14' stroke-linecap='round'/>"
                 f"<path d='M20 40 q35 -40 70 0' stroke='#2A9D8F' stroke-width='10' fill='none'/></g>"
                 f"<g fill='#8ECAE6'><circle cx='560' cy='170' r='7'/><circle cx='545' cy='205' r='6'/><circle cx='570' cy='235' r='6'/></g>")
    if stage == "tall":
        segs = "".join(f"<rect x='284' y='{318 - (k + 1) * 46}' width='32' height='44' rx='6' fill='#3FAE6B'/>" for k in range(6))
        leaves = ("<g fill='#7BC67E'><path d='M300 60 C250 40 210 50 190 80 C240 85 275 80 300 60z'/>"
                  "<path d='M300 110 C350 90 395 100 415 130 C365 135 330 130 300 110z'/>"
                  "<path d='M300 170 C250 150 210 160 190 190 C240 195 275 190 300 170z'/></g>")
        above = segs + leaves
    lx, ly = (300, 150) if len(label) > 5 else (130, 280)
    lab = (f"<text x='{lx}' y='{ly}' font-family='Poppins' font-weight='800' font-size='72' fill='{SUN}' text-anchor='middle'>{label}</text>"
           if label else "")
    return f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='235' fill='{SUN}' opacity='.12'/>{soil}{roots}{above}{lab}</svg>"


ART["bamboo_seed"] = _bamboo("seed")
ART["bamboo_years"] = _bamboo("empty", "1·2·3·4")
ART["bamboo_tall"] = _bamboo("tall", "80 ft")
ART["bamboo_roots"] = _bamboo("roots")
# effort vs results: results stay flat, then jump (the line under the curve = effort, steady)
ART["plateau"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='230' fill='{SUN}' opacity='.12'/>"
                  f"<line x1='80' y1='450' x2='540' y2='450' stroke='{CREAM}' stroke-width='6' stroke-linecap='round' opacity='.7'/>"
                  f"<line x1='80' y1='450' x2='80' y2='60' stroke='{CREAM}' stroke-width='6' stroke-linecap='round' opacity='.7'/>"
                  f"<line x1='90' y1='420' x2='520' y2='200' stroke='{CREAM}' stroke-width='8' stroke-dasharray='18 14' stroke-linecap='round' opacity='.75'/>"
                  f"<path d='M90 430 C250 428 360 425 420 395 C470 360 500 250 520 100' fill='none' stroke='{SUN}' stroke-width='14' stroke-linecap='round'/>"
                  f"<circle cx='520' cy='100' r='18' fill='{SUN}'/>"
                  f"<text x='240' y='300' font-family='Noto Sans Sinhala' font-weight='700' font-size='34' fill='{CREAM}' text-anchor='middle'>මහන්සිය</text>"
                  f"<text x='400' y='130' font-family='Noto Sans Sinhala' font-weight='800' font-size='38' fill='{SUN}' text-anchor='middle'>ප්‍රතිඵල</text></svg>")

PAGE = """<!doctype html><html><head><meta charset='utf-8'><style>
body{{margin:0;width:1080px;height:1920px;overflow:hidden;font-family:'Noto Sans Sinhala',sans-serif;
background:radial-gradient(120% 70% at 50% 18%, #17707A 0%, {teal} 45%, {deep} 100%);}}
.top{{position:absolute;top:96px;left:0;right:0;text-align:center;font-family:Poppins;font-weight:700;letter-spacing:6px;color:{sun};font-size:34px}}
.kick{{position:absolute;top:150px;left:110px;right:170px;text-align:center;color:{cream};opacity:.85;font-size:32px;font-weight:600}}
.art{{position:absolute;top:240px;left:0;right:56px;display:flex;justify-content:center}}
.art svg{{width:640px;height:auto;max-height:600px}}
.cap{{position:absolute;left:110px;right:170px;top:880px;text-align:center;color:#fff;font-weight:800;font-size:{fs}px;line-height:1.4;text-shadow:0 4px 18px rgba(0,0,0,.35)}}
.cap b{{color:{sun}}}
</style></head><body><div class='top'>E POSITIVE</div><div class='kick'>{kick}</div><div class='art'>{art}</div><div class='cap'>{cap}</div></body></html>"""


# Three good things (19 Nov, Seligman Flourish): notebook with 3 ticked lines, 7-day week, 6 months of sunny pages
def _notebook(n):
    rows = []
    for k in range(3):
        y = 190 + k * 90
        on = k < n
        rows.append(f"<circle cx='205' cy='{y}' r='22' fill='{SUN if on else 'none'}' stroke='{DEEP}' stroke-width='5' opacity='{1 if on else .4}'/>"
                    + (f"<path d='M194 {y} l8 9 l15 -17' fill='none' stroke='{DEEP}' stroke-width='6' stroke-linecap='round'/>" if on else "")
                    + f"<line x1='245' y1='{y}' x2='{420 - k*30}' y2='{y}' stroke='{DEEP}' stroke-width='9' stroke-linecap='round' opacity='.45'/>")
    return (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='230' fill='{SUN}' opacity='.13'/>"
            f"<rect x='150' y='90' width='310' height='380' rx='22' fill='{CREAM}'/>"
            f"<g fill='{TEAL}'>" + "".join(f"<circle cx='150' cy='{130 + j*50}' r='9'/>" for j in range(7)) + "</g>"
            f"<text x='305' y='140' font-family='Poppins' font-weight='800' font-size='38' fill='{TEAL}' text-anchor='middle'>1 · 2 · 3</text>"
            + "".join(rows) +
            f"<path d='M470 90 l14 30 l32 4 l-24 22 l7 32 l-29 -16 l-29 16 l7 -32 l-24 -22 l32 -4z' fill='{SUN}'/></svg>")


def _months(label):
    pages = []
    for k in range(6):
        x = 75 + k * 78
        h = 90 + k * 34
        y = 420 - h
        pages.append(f"<rect x='{x}' y='{y}' width='62' height='{h}' rx='10' fill='{SUN}' opacity='{.45 + k*.11:.2f}'/>"
                     f"<circle cx='{x+31}' cy='{y+30}' r='14' fill='{DEEP}' opacity='.55'/>"
                     f"<path d='M{x+22} {y+30} q9 9 18 0' fill='none' stroke='{SUN}' stroke-width='3'/>")
    m = f"<text x='300' y='120' font-family='Poppins' font-weight='800' font-size='84' fill='{SUN}' text-anchor='middle'>{label}</text>" if label else ""
    return (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='290' r='230' fill='{SUN}' opacity='.12'/>"
            + "".join(pages) + f"<line x1='60' y1='432' x2='540' y2='432' stroke='{CREAM}' stroke-width='6' stroke-linecap='round' opacity='.6'/>{m}</svg>")


ART["notebook_3"] = _notebook(3)
ART["months_q"] = _months("?")
ART["months_6"] = _months("6")


def _weeks(n_hi, label, faded=False):
    """4000 weeks of an 80-year life as an 80 x 50 grid of tiny squares; the last n_hi are amber (Four Thousand Weeks)."""
    lo, hi = [], []
    for k in range(4000):
        x, y = 20 + (k % 80) * 7, 150 + (k // 80) * 7
        (hi if k >= 4000 - n_hi else lo).append(f"M{x} {y}h6v6h-6z")
    m = f"<text x='300' y='120' font-family='Poppins' font-weight='800' font-size='84' fill='{SUN}' text-anchor='middle'>{label}</text>" if label else ""
    return (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='300' r='230' fill='{SUN}' opacity='.12'/>"
            f"<path d='{''.join(lo)}' fill='{CREAM}' opacity='{.35 if faded else .85}'/>"
            + (f"<path d='{''.join(hi)}' fill='{SUN}'/>" if hi else "") + m + "</svg>")


ART["weeks_q"] = _weeks(0, "?", faded=True)
ART["weeks_4000"] = _weeks(0, "4000")
ART["weeks_phone"] = _weeks(560, "≈ 560")
ART["phone_4h"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='280' r='230' fill='{SUN}' opacity='.13'/>"
                   f"<rect x='200' y='70' width='200' height='390' rx='30' fill='{DEEP}' stroke='{CREAM}' stroke-width='8'/>"
                   f"<rect x='222' y='110' width='156' height='300' rx='10' fill='{TEAL}'/>"
                   f"<circle cx='300' cy='230' r='62' fill='{CREAM}'/><line x1='300' y1='230' x2='300' y2='185' stroke='{DEEP}' stroke-width='7' stroke-linecap='round'/>"
                   f"<line x1='300' y1='230' x2='335' y2='250' stroke='{DEEP}' stroke-width='7' stroke-linecap='round'/>"
                   f"<path d='M300 230 L300 168 A62 62 0 0 1 353.7 261 Z' fill='{SUN}' opacity='.55'/>"
                   f"<text x='300' y='365' font-family='Poppins' font-weight='800' font-size='64' fill='{SUN}' text-anchor='middle'>4h</text>"
                   f"<g stroke='{CREAM}' stroke-width='6' stroke-linecap='round' opacity='.8'><path d='M440 160 q20 30 0 60'/><path d='M470 140 q34 50 0 100'/></g></svg>")


# Kindness ripple (21 Nov, The How of Happiness): you help 3, each helps 3 more -> 3, 9, 27 ... round 16 > all of Sri Lanka
def _person(x, y, s, col):
    return (f"<circle cx='{x:.1f}' cy='{y-s*0.9:.1f}' r='{s*0.42:.1f}' fill='{col}'/>"
            f"<path d='M{x-s*0.62:.1f} {y+s*0.55:.1f} Q{x-s*0.62:.1f} {y-s*0.32:.1f} {x:.1f} {y-s*0.32:.1f} Q{x+s*0.62:.1f} {y-s*0.32:.1f} {x+s*0.62:.1f} {y+s*0.55:.1f}z' fill='{col}'/>")


def _ripple(levels, label=""):
    import math
    cx, cy = 300, 300
    out = [f"<circle cx='{cx}' cy='{cy}' r='{[100, 170, 230, 270, 290][levels]}' fill='{SUN}' opacity='.12'/>"]
    rings = [(0, 1, 62, SUN), (120, 3, 44, CREAM), (195, 9, 30, '#7FD1C7'), (245, 27, 16, '#E9C46A'), (272, 81, 8, CREAM)]
    for k, (r, n, s, col) in enumerate(rings[:levels + 1]):
        if k:
            out.append(f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='none' stroke='{CREAM}' stroke-width='3' stroke-dasharray='10 10' opacity='.35'/>")
        for i in range(n):
            a = -math.pi / 2 + 2 * math.pi * i / n
            out.append(_person(cx + r * math.cos(a), cy + r * math.sin(a) + s * 0.2, s, col))
    h = {0: 130, 1: 200, 2: 260}.get(levels, 300)  # zoom in when there are few people so the art fills the frame
    lab = (f"<text x='{300 + h * .72:.0f}' y='{300 - h * .62:.0f}' font-family='Poppins' font-weight='800' font-size='{h * .24:.0f}' "
           f"fill='{SUN}' text-anchor='middle'>{label}</text>") if label else ""
    return f"<svg viewBox='{300 - h} {300 - h} {2 * h} {2 * h}' width='760'>{''.join(out)}{lab}</svg>"


ART["ripple_1"] = _ripple(0, "?")
ART["ripple_3"] = _ripple(1, "×3")
ART["ripple_9"] = _ripple(3, "10")
ART["ripple_16"] = _ripple(4, "16")


# Learning to walk (22 Nov, Mindset): toddlers fall ~17 times an hour but take thousands of steps a day
def _toddler(pose, label="", steps=0):
    SKIN, SHIRT, PANTS = "#E3A777", "#E76F51", CREAM
    out = [f"<circle cx='300' cy='250' r='230' fill='{SUN}' opacity='{.22 if pose == 'up' else .13}'/>",
           f"<rect x='40' y='440' width='520' height='10' rx='5' fill='{CREAM}' opacity='.35'/>"]
    for i in range(steps):  # footprints marching left to right along the floor
        x = 70 + i * 52
        y = 418 if i % 2 else 432
        out.append(f"<ellipse cx='{x}' cy='{y}' rx='15' ry='8' fill='{SUN}' opacity='{.35 + .6 * i / max(steps, 1):.2f}'/>")
    if pose == "fall":
        g = (f"<g transform='rotate(-14 300 380)'>"
             f"<ellipse cx='300' cy='395' rx='70' ry='34' fill='{PANTS}'/>"
             f"<path d='M245 395 q-60 10 -80 40' stroke='{SKIN}' stroke-width='28' stroke-linecap='round' fill='none'/>"
             f"<path d='M355 395 q60 5 85 35' stroke='{SKIN}' stroke-width='28' stroke-linecap='round' fill='none'/>"
             f"<rect x='250' y='265' width='100' height='120' rx='40' fill='{SHIRT}'/>"
             f"<path d='M255 300 q-55 20 -70 70' stroke='{SKIN}' stroke-width='22' stroke-linecap='round' fill='none'/>"
             f"<path d='M345 300 q55 20 70 70' stroke='{SKIN}' stroke-width='22' stroke-linecap='round' fill='none'/>"
             f"<circle cx='300' cy='215' r='62' fill='{SKIN}'/>"
             f"<path d='M250 190 q50 -60 100 0' fill='#3a2a20'/>"
             f"<circle cx='280' cy='220' r='6' fill='#3a2a20'/><circle cx='320' cy='220' r='6' fill='#3a2a20'/>"
             f"<ellipse cx='300' cy='248' rx='10' ry='8' fill='#B23A48'/></g>"
             f"<g fill='{SUN}'><path d='M170 120 l8 18 l20 2 l-15 13 l5 20 l-18 -11 l-18 11 l5 -20 l-15 -13 l20 -2z'/>"
             f"<path d='M120 250 l6 14 l15 1 l-11 10 l4 15 l-14 -8 l-14 8 l4 -15 l-11 -10 l15 -1z'/></g>")
    else:
        arm_l = "M258 300 q-50 -40 -60 -100" if pose == "up" else "M258 300 q-50 -10 -70 -60"
        arm_r = "M342 300 q50 -40 60 -100" if pose == "up" else "M342 300 q50 -10 70 -60"
        leg_l = "M280 375 l-30 62" if pose != "up" else "M282 375 l-12 62"
        leg_r = "M320 375 l34 58" if pose != "up" else "M318 375 l12 62"
        g = (f"<path d='{leg_l}' stroke='{PANTS}' stroke-width='34' stroke-linecap='round'/>"
             f"<path d='{leg_r}' stroke='{PANTS}' stroke-width='34' stroke-linecap='round'/>"
             f"<rect x='250' y='255' width='100' height='130' rx='40' fill='{SHIRT}'/>"
             f"<path d='{arm_l}' stroke='{SKIN}' stroke-width='22' stroke-linecap='round' fill='none'/>"
             f"<path d='{arm_r}' stroke='{SKIN}' stroke-width='22' stroke-linecap='round' fill='none'/>"
             f"<circle cx='300' cy='195' r='64' fill='{SKIN}'/>"
             f"<path d='M248 172 q52 -64 104 0' fill='#3a2a20'/>"
             f"<circle cx='280' cy='200' r='6' fill='#3a2a20'/><circle cx='320' cy='200' r='6' fill='#3a2a20'/>"
             f"<path d='M282 225 q18 16 36 0' stroke='#3a2a20' stroke-width='5' fill='none' stroke-linecap='round'/>")
    out.append(g)
    if label:
        out.append(f"<text x='490' y='150' font-family='Poppins' font-weight='800' font-size='{86 if len(label) < 4 else 62}' "
                   f"fill='{SUN}' text-anchor='middle'>{label}</text>")
    return f"<svg viewBox='0 0 600 520' width='760'>{''.join(out)}</svg>"


ART["toddler_q"] = _toddler("walk", "?")
ART["toddler_fall"] = _toddler("fall", "17×")
ART["toddler_steps"] = _toddler("walk", "1000s", steps=9)
ART["toddler_up"] = _toddler("up", "", steps=5)


# O/L hours (23 Nov, Deep Work): 15 days = 360 h as a 15 x 24 grid (one row per day):
# 8 h sleep, 6 h daily life, 4 h phone, 6 h free -> phone away = 10 h free a day = 150 h
def _hours(stage, label, days=15):
    cols = {"base": (CREAM, .85), "faded": (CREAM, .3), "sleep": ("#2B2D42", .9), "daily": (CREAM, .25),
            "phone": ("#E76F51", 1), "free": (SUN, 1)}
    groups = {}
    for d in range(days):
        for h in range(24):
            kind = "sleep" if h < 8 else "daily" if h < 14 else "phone" if h < 18 else "free"
            order = ["q", "360", "sleep", "daily", "phone", "left"].index(stage)
            if order == 0: c = "faded"
            elif order == 1: c = "base"
            elif kind == "sleep": c = "sleep"
            elif kind == "daily" and order >= 3: c = "daily"
            elif kind == "phone" and order == 4: c = "phone"
            elif kind == "phone" and order == 5: c = "free"
            elif kind == "free" and order >= 4: c = "free"
            else: c = "base"
            x, y = 36 + h * 22.5, 160 + d * 22
            groups.setdefault(c, []).append(f"M{x:.1f} {y}h19v19h-19z")
    body = "".join(f"<path d='{''.join(v)}' fill='{cols[k][0]}' opacity='{cols[k][1]}'/>" for k, v in groups.items())
    m = f"<text x='300' y='125' font-family='Poppins' font-weight='800' font-size='84' fill='{SUN}' text-anchor='middle'>{label}</text>" if label else ""
    return (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='300' r='230' fill='{SUN}' opacity='.10'/>" + body + m + "</svg>")


for _st, _lab in [("q", "?"), ("360", "360"), ("sleep", "−120"), ("daily", "−90"), ("phone", "90"), ("left", "150")]:
    ART["hours_" + _st] = _hours(_st, _lab)
# 24 Nov: same grid for 14 days (336 h: sleep -112, daily -84, phone -56 -> 84 left; phone away -> 140)
for _st, _lab in [("q", "?"), ("360", "336"), ("sleep", "−112"), ("daily", "−84"), ("phone", "84"), ("left", "140")]:
    ART["hours14_" + _st] = _hours(_st, _lab, days=14)
# 25 Nov: 13 days (312 h: sleep -104, daily -78, phone -52 -> 78 left; phone away -> 130)
for _st, _lab in [("q", "?"), ("360", "312"), ("sleep", "−104"), ("daily", "−78"), ("phone", "78"), ("left", "130")]:
    ART["hours13_" + _st] = _hours(_st, _lab, days=13)


# Bird by Bird (29 Nov): a pile of study books like a mountain, one small bird, a phone that buzzes 90+ times
ART["mountain"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='250' r='230' fill='{SUN}' opacity='.13'/>"
                   "<path d='M40 470 L230 130 L330 290 L400 200 L560 470z' fill='#2A9D8F'/>"
                   f"<path d='M230 130 L275 210 L250 200 L230 225 L205 205 L185 212z' fill='{CREAM}'/>"
                   f"<path d='M400 200 L432 255 L412 248 L398 265 L380 250z' fill='{CREAM}'/>"
                   "<path d='M40 470 L230 130 L250 166 L120 470z' fill='#0A3B3F' opacity='.35'/>"
                   f"<g fill='{CREAM}'><rect x='230' y='420' width='140' height='16' rx='4'/><rect x='240' y='402' width='120' height='16' rx='4' fill='{SUN}'/><rect x='250' y='384' width='100' height='16' rx='4' fill='#E76F51'/></g>"
                   f"<text x='300' y='95' font-family='Poppins' font-weight='800' font-size='80' fill='{CREAM}' text-anchor='middle'>?</text></svg>")
def _bird(cx, cy, s, col, op=1):
    return (f"<g transform='translate({cx} {cy}) scale({s})' opacity='{op}'><ellipse cx='0' cy='0' rx='70' ry='52' fill='{col}'/>"
            f"<circle cx='58' cy='-40' r='34' fill='{col}'/><path d='M88 -44 L118 -34 L88 -26z' fill='#E76F51'/>"
            f"<circle cx='66' cy='-46' r='6' fill='{DEEP}'/><path d='M-20 -10 Q-70 -70 -110 -30 Q-60 -20 -20 10z' fill='{CREAM}' opacity='.85'/>"
            f"<path d='M-66 10 L-112 30 L-70 30z' fill='{col}'/><line x1='-10' y1='50' x2='-14' y2='82' stroke='#3a2a20' stroke-width='6'/>"
            f"<line x1='18' y1='50' x2='22' y2='82' stroke='#3a2a20' stroke-width='6'/></g>")
ART["bird_one"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='230' fill='{SUN}' opacity='.16'/>"
                   + _bird(290, 250, 1.6, SUN) + "</svg>")
ART["birds_row"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='240' fill='{SUN}' opacity='.14'/>"
                    + _bird(110, 330, .7, SUN) + _bird(240, 260, .7, SUN) + _bird(370, 190, .7, SUN)
                    + _bird(500, 120, .7, CREAM, .45) +
                    f"<g stroke='{CREAM}' stroke-width='10' stroke-linecap='round' fill='none'><path d='M80 430 l18 18 l34 -40'/><path d='M210 360 l18 18 l34 -40'/><path d='M340 290 l18 18 l34 -40'/></g></svg>")
ART["phone_90"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='280' r='230' fill='{SUN}' opacity='.13'/>"
                   "<g stroke='#5EC4E8' stroke-width='9' stroke-linecap='round' fill='none' opacity='.8'><path d='M150 180 q-30 80 0 160'/><path d='M110 150 q-45 110 0 220'/><path d='M450 180 q30 80 0 160'/><path d='M490 150 q45 110 0 220'/></g>"
                   f"<rect x='200' y='70' width='200' height='390' rx='30' fill='{DEEP}' stroke='{CREAM}' stroke-width='8'/>"
                   f"<rect x='222' y='110' width='156' height='300' rx='10' fill='{TEAL}'/>"
                   f"<g fill='{CREAM}' opacity='.85'><rect x='238' y='140' width='124' height='34' rx='8'/><rect x='238' y='186' width='124' height='34' rx='8'/><rect x='238' y='232' width='124' height='34' rx='8'/></g>"
                   f"<circle cx='395' cy='85' r='62' fill='#E76F51'/><text x='395' y='106' font-family='Poppins' font-weight='800' font-size='54' fill='{CREAM}' text-anchor='middle'>90+</text></svg>")
ART["family_tea"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='235' fill='{SUN}' opacity='.15'/>"
                     "<rect x='60' y='400' width='480' height='22' rx='8' fill='#A85A2E'/>"
                     f"<circle cx='150' cy='220' r='50' fill='{CREAM}'/><path d='M70 400 Q70 290 150 290 Q230 290 230 400z' fill='#2A9D8F'/>"
                     f"<circle cx='450' cy='230' r='46' fill='{CREAM}'/><path d='M375 400 Q375 298 450 298 Q525 298 525 400z' fill='#E76F51'/>"
                     f"<rect x='262' y='340' width='76' height='60' rx='10' fill='{CREAM}'/><path d='M338 352 q26 0 26 18 q0 18 -26 18' fill='none' stroke='{CREAM}' stroke-width='8'/>"
                     f"<g stroke='{CREAM}' stroke-width='6' fill='none' stroke-linecap='round' opacity='.8'><path d='M285 325 q-10 -20 0 -40'/><path d='M310 325 q-10 -20 0 -40'/></g>"
                     f"<path d='M300 150 C300 120 260 115 255 140 C250 165 300 190 300 200 C300 190 350 165 345 140 C340 115 300 120 300 150z' fill='{SUN}'/>"
                     "<g transform='translate(470 420) rotate(0)'><rect x='-28' y='-14' width='56' height='14' rx='4' fill='#3a2a20'/></g></svg>")

# 30 Nov: sleep before the exam (Why We Sleep): crescent moon + label (2:00 clock / 8 h)
def _moon(label, zz=False):
    z = (f"<g fill='{CREAM}' font-family='Noto Sans Sinhala, sans-serif' font-weight='800' opacity='.85'>"
         "<text x='420' y='150' font-size='56'>z</text><text x='465' y='105' font-size='42'>z</text><text x='500' y='70' font-size='30'>z</text></g>") if zz else ""
    stars = "".join(f"<circle cx='{x}' cy='{y}' r='{r}' fill='{CREAM}' opacity='.7'/>" for x, y, r in [(90,90,5),(520,200,4),(130,330,4),(480,420,5),(60,220,3)])
    return (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='235' fill='{SUN}' opacity='.12'/>{stars}"
            f"<path d='M330 70 A190 190 0 1 0 470 380 A150 150 0 1 1 330 70z' fill='{SUN}'/>"
            f"<rect x='330' y='330' width='220' height='120' rx='26' fill='{DEEP}' stroke='{CREAM}' stroke-width='6'/>"
            f"<text x='440' y='415' text-anchor='middle' font-family='Noto Sans Sinhala, sans-serif' font-size='74' font-weight='800' fill='{CREAM}'>{label}</text>{z}</svg>")
ART["moon_2am"] = _moon("2:00")
ART["moon_8"] = _moon("8 h", zz=True)

# Calendar pages (9 Dec 2026: O/L papers moved). _cal_page draws one page; header "DEC".
def _cal_page(x, y, w, day, fill, ink, cross=False):
    h = w * 1.1
    x_mark = (f"<path d='M{x+w*.18} {y+h*.32} L{x+w*.82} {y+h*.92} M{x+w*.82} {y+h*.32} L{x+w*.18} {y+h*.92}' "
              f"stroke='#C0392B' stroke-width='{w*.07}' stroke-linecap='round'/>") if cross else ""
    return (f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{w*.1}' fill='{fill}' stroke='{CREAM}' stroke-width='5'/>"
            f"<rect x='{x}' y='{y}' width='{w}' height='{h*.24}' rx='{w*.1}' fill='{ink}'/>"
            f"<text x='{x+w/2}' y='{y+h*.18}' text-anchor='middle' font-family='Noto Sans Sinhala, sans-serif' font-size='{w*.15}' font-weight='800' fill='{CREAM}'>DEC</text>"
            f"<text x='{x+w/2}' y='{y+h*.80}' text-anchor='middle' font-family='Noto Sans Sinhala, sans-serif' font-size='{w*.48}' font-weight='800' fill='{ink}'>{day}</text>{x_mark}")
def _cal_one(day):
    return (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='235' fill='{SUN}' opacity='.15'/>"
            + _cal_page(170, 70, 260, day, CREAM, TEAL) + "</svg>")
ART["cal_moved"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='260' r='240' fill='{SUN}' opacity='.12'/>"
                    + _cal_page(30, 60, 120, "9", "#BFC9C9", DEEP, True) + _cal_page(30, 270, 120, "10", "#BFC9C9", DEEP, True)
                    + f"<path d='M190 260 L330 260' stroke='{SUN}' stroke-width='16' stroke-linecap='round'/><path d='M310 225 L360 260 L310 295z' fill='{SUN}'/>"
                    + _cal_page(400, 60, 150, "18", CREAM, TEAL) + _cal_page(400, 270, 150, "19", CREAM, TEAL) + "</svg>")
ART["cal_11"] = _cal_one("11")
ART["cal_18"] = _cal_one("18")
ART["cal_19"] = _cal_one("19")

# 23 Dec: lotus (Poya) copied from cards.py
ART["lotus"] = "<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='240' r='210' fill='#F4A623' opacity='.15'/>\n  <ellipse cx='300' cy='430' rx='230' ry='34' fill='#3FAE6B' opacity='.55'/>\n  <path d='M300 140 C250 220 250 330 300 410 C350 330 350 220 300 140z' fill='#F7A1B5'/>\n  <path d='M300 410 C230 380 170 300 175 220 C240 240 290 320 300 410z' fill='#F28DA6'/><path d='M300 410 C370 380 430 300 425 220 C360 240 310 320 300 410z' fill='#F28DA6'/>\n  <path d='M300 410 C210 410 120 360 100 300 C180 295 260 350 300 410z' fill='#EE7A97'/><path d='M300 410 C390 410 480 360 500 300 C420 295 340 350 300 410z' fill='#EE7A97'/>\n  <circle cx='300' cy='330' r='14' fill='#F4A623'/></svg>"


def main(script, outdir):
    os.makedirs(outdir, exist_ok=True)
    data = json.load(open(script))
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        for i, sc in enumerate(data["scenes"], 1):
            cap = sc["caption"]
            fs = 72 if len(cap) < 60 else 62
            if i == 1 and len(cap) < 40:
                fs = 96  # scene-1 hook: big enough to read in under 2 s
            html = PAGE.format(teal=TEAL, deep=DEEP, sun=SUN, cream=CREAM, art=ART[sc["art"]], cap=cap, kick=sc.get("kicker", ""), fs=fs)
            pg.set_content(html)
            pg.wait_for_timeout(300)
            # keep the headline clear of the closed-caption band (y >= 1280): shrink until it fits
            pg.evaluate("""() => { const c = document.querySelector('.cap'); let f = parseFloat(getComputedStyle(c).fontSize);
              while (c.getBoundingClientRect().bottom > 1250 && f > 40) { f -= 3; c.style.fontSize = f + 'px'; } }""")
            pg.screenshot(path=f"{outdir}/s{i}.png")
        b.close()


# 15 Dec: science flask (O/L Science eve)
ART["flask"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='230' fill='{SUN}' opacity='.14'/>"
                f"<path d='M255 70 h90 v120 L460 430 Q470 460 440 460 H160 Q130 460 140 430 L255 190z' fill='{CREAM}' opacity='.95'/>"
                "<path d='M198 330 Q300 300 402 330 L440 430 Q446 448 428 448 H172 Q154 448 160 430z' fill='#2A9D8F'/>"
                f"<rect x='240' y='52' width='120' height='26' rx='10' fill='{SUN}'/>"
                f"<g fill='{CREAM}'><circle cx='260' cy='390' r='12'/><circle cx='330' cy='360' r='9'/><circle cx='370' cy='405' r='14'/><circle cx='300' cy='420' r='7'/></g>"
                f"<g fill='{SUN}'><circle cx='300' cy='270' r='11'/><circle cx='320' cy='225' r='8'/><circle cx='292' cy='180' r='6'/></g>"
                f"<g stroke='{SUN}' stroke-width='7' stroke-linecap='round'><line x1='120' y1='120' x2='150' y2='150'/><line x1='480' y1='120' x2='450' y2='150'/><line x1='100' y1='240' x2='140' y2='240'/><line x1='500' y1='240' x2='460' y2='240'/></g></svg>")

# 24 Dec: gift and star (Christmas) copied from cards.py
ART["gift"] = "<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='220' fill='#F4A623' opacity='.15'/>\n  <rect x='170' y='230' width='260' height='200' rx='14' fill='#E76F51'/><rect x='150' y='180' width='300' height='70' rx='14' fill='#F4845F'/>\n  <rect x='280' y='180' width='40' height='250' fill='#F4A623'/><rect x='150' y='200' width='300' height='0' fill='none'/>\n  <path d='M300 180 C250 110 190 130 215 170 C230 190 270 185 300 180z' fill='#F4A623'/><path d='M300 180 C350 110 410 130 385 170 C370 190 330 185 300 180z' fill='#F4A623'/>\n  <circle cx='300' cy='180' r='16' fill='#E0901A'/><circle cx='120' cy='120' r='8' fill='#F4A623'/><circle cx='480' cy='100' r='6' fill='#F4A623'/><circle cx='500' cy='300' r='7' fill='#F4A623'/></svg>"
ART["star"] = "<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='250' r='220' fill='#F4A623' opacity='.15'/>\n  <path d='M300 70 L345 190 L470 195 L372 272 L408 395 L300 322 L192 395 L228 272 L130 195 L255 190z' fill='#F4A623'/>\n  <path d='M300 120 L330 200 L300 280 L270 200z' fill='#FFF3C4' opacity='.7'/>\n  <circle cx='110' cy='110' r='7' fill='#F4A623'/><circle cx='500' cy='90' r='9' fill='#F4A623'/><circle cx='480' cy='420' r='6' fill='#F4A623'/><circle cx='130' cy='430' r='8' fill='#F4A623'/></svg>"

# 29 Dec: worry written on paper (Carnegie: write the worry down) - sheet with scribble lines, a pencil and a small grey cloud.
ART["worry_note"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='230' fill='{SUN}' opacity='.13'/>"
  f"<rect x='170' y='110' width='260' height='330' rx='14' fill='{CREAM}' transform='rotate(-5 300 275)'/>"
  f"<g transform='rotate(-5 300 275)' stroke='{TEAL}' stroke-width='9' stroke-linecap='round' opacity='.75'>"
  f"<path d='M205 190 q20 -14 40 0 t40 0 t40 0 t40 0'/><path d='M205 245 q20 -14 40 0 t40 0 t40 0'/>"
  f"<path d='M205 300 q20 -14 40 0 t40 0 t40 0 t40 0'/><path d='M205 355 q20 -14 40 0 t40 0'/></g>"
  f"<g transform='rotate(35 450 330)'><rect x='435' y='200' width='30' height='190' rx='6' fill='{SUN}'/>"
  f"<polygon points='435,390 465,390 450,425' fill='#E8C9A0'/><polygon points='444,410 456,410 450,425' fill='{DEEP}'/>"
  f"<rect x='435' y='192' width='30' height='16' rx='4' fill='#E76F51'/></g>"
  f"<g fill='#B8C4C6'><circle cx='150' cy='110' r='30'/><circle cx='185' cy='95' r='38'/><circle cx='222' cy='112' r='28'/><rect x='130' y='110' width='110' height='28' rx='14'/></g></svg>")


# 31 Dec: letter to your 2027 self (envelope with a heart seal, "2027" on the letter)
ART["letter"] = (f"<svg viewBox='0 0 600 520' width='760'><circle cx='300' cy='270' r='230' fill='{SUN}' opacity='.13'/>"
                 f"<rect x='150' y='60' width='300' height='260' rx='14' fill='{CREAM}'/>"
                 "<text x='300' y='140' font-family='Poppins' font-weight='800' font-size='70' fill='#0F5257' text-anchor='middle'>2027</text>"
                 "<g stroke='#C9B79C' stroke-width='10' stroke-linecap='round'><line x1='190' y1='190' x2='410' y2='190'/><line x1='190' y1='230' x2='380' y2='230'/></g>"
                 "<path d='M110 230 L490 230 L490 460 L110 460z' fill='#E09B16'/>"
                 "<path d='M110 230 L300 370 L490 230' fill='#F4A623' stroke='#C98510' stroke-width='6' stroke-linejoin='round'/>"
                 "<path d='M110 460 L250 340 M490 460 L350 340' stroke='#C98510' stroke-width='6'/>"
                 "<path d='M300 395 C270 365 238 380 250 405 C258 425 300 445 300 445 C300 445 342 425 350 405 C362 380 330 365 300 395z' fill='#D64550'/></svg>")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
