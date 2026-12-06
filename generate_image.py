import sys
from PIL import Image, ImageDraw, ImageFont

# Fonts
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def get_font(size, bold=False):
    try:
        return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, int(size))
    except:
        return ImageFont.load_default()

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        if draw.textlength(test_line, font=font) <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def draw_wrapped(draw, xy, lines, font, fill, leading):
    x, y = xy
    for line in lines:
        draw.text((int(x), int(y)), line, font=font, fill=fill)
        y += leading

def draw_chip(draw, x, y, text, fill):
    font = get_font(12, bold=True)
    pad_x, pad_y = 6, 3
    w = int(draw.textlength(text, font=font) + pad_x * 2)
    h = int(12 + pad_y * 2)
    draw.rounded_rectangle([int(x), int(y), int(x + w), int(y + h)], radius=int(h/2), fill=fill)
    draw.text((int(x + pad_x), int(y + pad_y)), text, font=font, fill="#FFFFFF")
    return w

# Scene Helpers
def sky_gradient(img, y0, y1, top, bottom):
    w, h = img.size
    draw = ImageDraw.Draw(img)
    r1, g1, b1 = int(top[1:3], 16), int(top[3:5], 16), int(top[5:7], 16)
    r2, g2, b2 = int(bottom[1:3], 16), int(bottom[3:5], 16), int(bottom[5:7], 16)
    for y in range(int(y0), int(y1)):
        ratio = (y - y0) / max(1, (y1 - y0))
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        draw.line([(0, y), (w, y)], fill=(r, g, b))

def smoke_plume(draw, x, y_top, y_bot, w, fill):
    for i in range(5):
        cx = int(x + (i - 2) * (w / 5))
        cy = int(y_bot - (y_bot - y_top) * (i / 4))
        r = int(w * 0.3 + i * 2)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)

def flames(draw, x0, y_base, w):
    draw.polygon([
        (int(x0), int(y_base)),
        (int(x0 + w*0.2), int(y_base - w*0.6)),
        (int(x0 + w*0.4), int(y_base)),
        (int(x0 + w*0.5), int(y_base - w*0.8)),
        (int(x0 + w*0.6), int(y_base)),
        (int(x0 + w*0.8), int(y_base - w*0.5)),
        (int(x0 + w), int(y_base))
    ], fill="#C1272D")

def building_row(draw, x0, base_y, widths, heights, fill, win):
    cx = x0
    for w, h in zip(widths, heights):
        draw.rectangle([int(cx), int(base_y - h), int(cx + w), int(base_y)], fill=fill)
        if win:
            for wx in range(int(cx + 4), int(cx + w - 4), 8):
                for wy in range(int(base_y - h + 4), int(base_y - 4), 10):
                    draw.rectangle([wx, wy, wx + 4, wy + 6], fill="#F7F1E3")
        cx += w

def chart_down(draw, x, y_base, w, n, fill):
    pts = []
    step = w / max(1, n - 1)
    for i in range(n):
        px = x + i * step
        py = y_base - (i * 4 + (i % 2) * 12) % int(y_base * 0.5)
        pts.append((int(px), int(py)))
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i+1]], fill=fill, width=3)

def satellite(draw, cx, cy, s):
    draw.ellipse([int(cx - s/2), int(cy - s/2), int(cx + s/2), int(cy + s/2)], fill="#14213D")
    draw.rectangle([int(cx - s), int(cy - s/4), int(cx - s/2), int(cy + s/4)], outline="#14213D", width=2)
    draw.rectangle([int(cx + s/2), int(cy - s/4), int(cx + s), int(cy + s/4)], outline="#14213D", width=2)

def jet(draw, cx, cy, s, fill):
    draw.polygon([
        (int(cx - s), int(cy)),
        (int(cx + s), int(cy - s/3)),
        (int(cx + s), int(cy + s/3))
    ], fill=fill)

def tanker_ship(draw, x0, y0, x1, y1, fill):
    draw.polygon([
        (int(x0 + (x1-x0)*0.1), int(y1)),
        (int(x1 - (x1-x0)*0.1), int(y1)),
        (int(x1), int(y0)),
        (int(x0), int(y0))
    ], fill=fill)

def capitol_dome(draw, cx, base_y, s, fill):
    draw.rectangle([int(cx - s*0.4), int(base_y - s*0.6), int(cx + s*0.4), int(base_y)], fill=fill)
    draw.arc([int(cx - s*0.4), int(base_y - s*1.2), int(cx + s*0.4), int(base_y - s*0.4)], start=180, end=0, fill=fill, width=int(s*0.1))

def book_phone(draw, cx, cy, s, fill):
    draw.rectangle([int(cx - s*0.6), int(cy - s*0.4), int(cx + s*0.6), int(cy + s*0.4)], fill=fill)
    draw.line([(int(cx), int(cy - s*0.4)), (int(cx), int(cy + s*0.4))], fill="#F7F1E3", width=2)

def chess_board(draw, x, y, s):
    sz = s / 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                draw.rectangle([int(x + c*sz), int(y + r*sz), int(x + (c+1)*sz), int(y + (r+1)*sz)], fill="#14213D")

def quake_crack(draw, x, y, w, h):
    draw.line([(int(x + w*0.5), int(y)), (int(x + w*0.3), int(y + h*0.3)), (int(x + w*0.7), int(y + h*0.6)), (int(x + w*0.4), int(y + h))], fill="#C1272D", width=3)

def coin_circle(draw, cx, cy, r, fill, label):
    draw.ellipse([int(cx - r), int(cy - r), int(cx + r), int(cy + r)], fill=fill)
    font = get_font(int(r), bold=True)
    draw.text((int(cx - r*0.5), int(cy - r*0.6)), label, font=font, fill="#F7F1E3")

def crown(draw, cx, cy, s, fill):
    draw.polygon([
        (int(cx - s*0.5), int(cy + s*0.3)),
        (int(cx + s*0.5), int(cy + s*0.3)),
        (int(cx + s*0.4), int(cy - s*0.3)),
        (int(cx), int(cy)),
        (int(cx - s*0.4), int(cy - s*0.3))
    ], fill=fill)

def draw_variant1():
    img = Image.new("RGB", (1024, 1024), "#F7F1E3")
    draw = ImageDraw.Draw(img)

    # (1) Masthead y 0-64 NAVY
    draw.rectangle([0, 0, 1024, 64], fill="#1B2A4A")
    font_date = get_font(32, bold=True)
    font_sub = get_font(14, bold=False)
    draw.text((512 - draw.textlength("SUNDAY 6 DECEMBER 2026", font=font_date)/2, 8), "SUNDAY 6 DECEMBER 2026", font=font_date, fill="#D9A441")
    draw.text((512 - draw.textlength("40 STORIES  |  27 REGIONS", font=font_sub)/2, 44), "40 STORIES  |  27 REGIONS", font=font_sub, fill="#FFFFFF")

    # (2) Hero y 64-280
    sky_gradient(img, 64, 232, "#0E7C7B", "#F7F1E3")
    building_row(draw, 50, 200, [60, 40, 80, 50, 70], [100, 130, 90, 140, 110], "#14213D", True)
    smoke_plume(draw, 300, 100, 180, 40, "#888888")
    flames(draw, 280, 200, 50)
    draw.rectangle([0, 232, 1024, 280], fill="#1B2A4A")
    font_hero_h = get_font(24, bold=True)
    font_hero_s = get_font(14, bold=False)
    draw.text((512 - draw.textlength("Fort Hood shooter executed by firing squad", font=font_hero_h)/2, 236), "Fort Hood shooter executed by firing squad", font=font_hero_h, fill="#FFFFFF")
    draw.text((512 - draw.textlength("Nidal Hasan pronounced dead 1:17 p.m. CT after Supreme Court rejects final plea", font=font_hero_s)/2, 262), "Nidal Hasan pronounced dead 1:17 p.m. CT after Supreme Court rejects final plea", font=font_hero_s, fill="#D9A441")

    # (3) Twelve scene cards y 280-848, 4 cols x 3 rows
    stories_cards = [
        (2, "Bitcoin sinks to $40,703, new low for sell-off", "Crypto rout deepens; $3.76B liquidated", chart_down, ("#D9A441",)),
        (3, "Eight hostages die in Pakistan mine attack", "Militants storm Barrick copper-gold mine", building_row, ([30, 40, 30], [50, 70, 40], "#C1272D", False)),
        (4, "Tunnel fire in China kills 26", "Truck catches fire in Fujian expressway tunnel", smoke_plume, (200, 30, 80, 40, "#555555")),
        (5, "US F-16 goes down near Strait of Hormuz", "Pilot rescued off Oman coast after crash", jet, (512, 120, 30, "#0E7C7B")),
        (6, "Trump names Mike Waltz press secretary", "UN ambassador takes White House podium job", capitol_dome, (512, 120, 40, "#1B2A4A")),
        (7, "Ex-Trump adviser John Bolton jailed", "Six months in prison for classified material", book_phone, (512, 120, 40, "#14213D")),
        (8, "MI6 chief: 600k Russian troops killed", "Spy chief puts Russia's war dead above 600k", chart_down, ("#C1272D",)),
        (9, "Saudi-led coalition strikes Houthis", "Coalition responds as threats target Riyadh", jet, (512, 120, 30, "#C1272D")),
        (10, "China tested satellite missile interception", "Reuters reports space-based interception test", satellite, (512, 120, 30)),
        (11, "US economy loses 6,000 jobs in November", "Payrolls fall against forecasts of 90,000", chart_down, ("#1B2A4A",)),
        (12, "Lagarde elected chair of World Econ Forum", "ECB president takes helm of Davos forum", crown, (512, 120, 30, "#D9A441")),
        (13, "Trump renames California forest after Wayne", "San Bernardino forest renamed for film star", book_phone, (512, 120, 40, "#0E7C7B"))
    ];

    card_w, card_h = 246, 189
    for idx, (s_num, head, summ, helper, h_args) in enumerate(stories_cards):
        col = idx % 4
        row = idx // 4
        cx = 8 + col * (card_w + 8)
        cy = 280 + row * card_h

        draw.rectangle([cx, cy, cx + card_w, cy + card_h], outline="#14213D", width=1)
        draw.rectangle([cx+1, cy+1, cx + card_w - 1, cy + 96], fill="#F7F1E3")
        
        # Call helper inside top box
        if helper == chart_down:
            helper(draw, cx + 20, cy + 80, card_w - 40, 5, h_args[0])
        elif helper == building_row:
            helper(draw, cx + 40, cy + 90, h_args[0], h_args[1], h_args[2], h_args[3])
        elif helper == smoke_plume:
            helper(draw, cx + card_w/2, cy + 30, cy + 90, 40, h_args[4])
        elif helper == jet:
            helper(draw, cx + card_w/2, cy + 50, 30, h_args[3])
        elif helper == capitol_dome or helper == book_phone or helper == crown:
            helper(draw, cx + card_w/2, cy + 50, 40, h_args[3])
        elif helper == satellite:
            helper(draw, cx + card_w/2, cy + 50, 30)

        draw.line([cx, cy + 96, cx + card_w, cy + 96], fill="#14213D", width=1)
        draw.rectangle([cx+1, cy+97, cx + card_w - 1, cy + card_h - 1], fill="#FFFFFF")

        draw_chip(draw, cx + 8, cy + 102, f"#{s_num}", "#1B2A4A")
        font_h = get_font(13, bold=True)
        lines = wrap_text(draw, head, font_h, card_w - 16)
        draw_wrapped(draw, (cx + 8, cy + 126), lines[:2], font_h, "#14213D", 15)
        font_s = get_font(11, bold=False)
        t_summ = summ
        while draw.textlength(t_summ, font=font_s) > 230 and len(t_summ) > 3:
            t_summ = t_summ[:-1]
        if t_summ != summ:
            t_summ = t_summ[:-3] + "..."
        draw.text((cx + 8, cy + 168), t_summ, font=font_s, fill="#555555")

    # (4) Briefs strip y 848-1024 NAVY
    draw.rectangle([0, 848, 1024, 1024], fill="#1B2A4A")
    font_b_head = get_font(14, bold=True)
    draw.text((12, 854), "MORE FROM 6 DECEMBER", font=font_b_head, fill="#D9A441")

    briefs = [
        "14. Brentford hold Manchester City 1-1",
        "15. Isack Hadjar takes maiden F1 pole",
        "16. Man Utd fans block bus, match delayed",
        "17. Chelsea beat Liverpool 3-0 at home",
        "18. Leeds beat Ipswich 2-1 with late goal",
        "19. Crystal Palace draw 3-3 after 3-0 lead",
        "20. Hull City beat Bournemouth 2-0 away",
        "21. Barcelona beat Celta de Vigo 4-1",
        "22. Frosinone and Inter draw 4-4 thriller",
        "23. Australia heatwave tops 40C everywhere",
        "24. Hezbollah vows open protests in Beirut",
        "25. Trump Media borrows $450M on Bitcoin",
        "26. Metaplanet may sell $400M in Bitcoin",
        "27. EA shuts down BioWare, cuts 400 jobs",
        "28. Fortnite Infinite adds first-person mode",
        "29. Nvidia delays filing amid Huang probe",
        "30. Doha Forum debates AI safety & war",
        "31. Migrant boat capsizes off Mauritania",
        "32. Five killed in Russian nuclear accident",
        "33. Cuba condemns leaflet plane over capital",
        "34. Greece tax site offline by cyber-attack",
        "35. Nepal declares 3,915 flood missing dead",
        "36. Hong Kong court convicts in Abby Choi",
        "37. Indian minister uses slur in Parliament",
        "38. Haiti forces retake gang stronghold",
        "39. ICE officers shoot Texas man critically",
        "40. Gold climbs toward $3,800 after jobs"
    ]

    font_brief = get_font(11, bold=False)
    col_xs = [12, 356, 700]
    max_w = 312

    for idx, text in enumerate(briefs):
        col = idx // 9
        row = idx % 9
        x = col_xs[col]
        y = 878 + row * 14
        
        # truncate if needed
        t = text
        while draw.textlength(t, font=font_brief) > max_w and len(t) > 3:
            t = t[:-1]
        if t != text:
            t = t[:-3] + "..."
            
        draw.text((x, y), t, font=font_brief, fill="#FFFFFF")

    font_foot = get_font(12, bold=False)
    draw.text((512 - draw.textlength("All stories first reported 6 December 2026", font=font_foot)/2, 1006), "All stories first reported 6 December 2026", font=font_foot, fill="#D9A441")

    img.save("variant_1.png")
    print("wrote variant_1.png 1024x1024 bytes 1024")

def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else "1"
    fn = globals().get("draw_variant" + variant)
    if fn:
        fn()
    else:
        draw_variant1()

import sys
from PIL import Image, ImageDraw, ImageFont

# Fonts
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def get_font(size, bold=False):
    try:
        return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, int(size))
    except:
        return ImageFont.load_default()

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        if draw.textlength(test_line, font=font) <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def draw_wrapped(draw, xy, lines, font, fill, leading):
    x, y = xy
    for line in lines:
        draw.text((int(x), int(y)), line, font=font, fill=fill)
        y += leading

def draw_chip(draw, x, y, text, fill):
    font = get_font(12, bold=True)
    pad_x, pad_y = 6, 3
    w = int(draw.textlength(text, font=font) + pad_x * 2)
    h = int(12 + pad_y * 2)
    draw.rounded_rectangle([int(x), int(y), int(x + w), int(y + h)], radius=int(h/2), fill=fill)
    draw.text((int(x + pad_x), int(y + pad_y)), text, font=font, fill="#FFFFFF")
    return w

# Scene Helpers
def sky_gradient(img, y0, y1, top, bottom):
    w, h = img.size
    draw = ImageDraw.Draw(img)
    r1, g1, b1 = int(top[1:3], 16), int(top[3:5], 16), int(top[5:7], 16)
    r2, g2, b2 = int(bottom[1:3], 16), int(bottom[3:5], 16), int(bottom[5:7], 16)
    for y in range(int(y0), int(y1)):
        ratio = (y - y0) / max(1, (y1 - y0))
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        draw.line([(0, y), (w, y)], fill=(r, g, b))

def smoke_plume(draw, x, y_top, y_bot, w, fill):
    for i in range(5):
        cx = int(x + (i - 2) * (w / 5))
        cy = int(y_bot - (y_bot - y_top) * (i / 4))
        r = int(w * 0.3 + i * 2)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)

def flames(draw, x0, y_base, w):
    draw.polygon([
        (int(x0), int(y_base)),
        (int(x0 + w*0.2), int(y_base - w*0.6)),
        (int(x0 + w*0.4), int(y_base)),
        (int(x0 + w*0.5), int(y_base - w*0.8)),
        (int(x0 + w*0.6), int(y_base)),
        (int(x0 + w*0.8), int(y_base - w*0.5)),
        (int(x0 + w), int(y_base))
    ], fill="#C1272D")

def building_row(draw, x0, base_y, widths, heights, fill, win):
    cx = x0
    for w, h in zip(widths, heights):
        draw.rectangle([int(cx), int(base_y - h), int(cx + w), int(base_y)], fill=fill)
        if win:
            for wx in range(int(cx + 4), int(cx + w - 4), 8):
                for wy in range(int(base_y - h + 4), int(base_y - 4), 10):
                    draw.rectangle([wx, wy, wx + 4, wy + 6], fill="#F7F1E3")
        cx += w

def chart_down(draw, x, y_base, w, n, fill):
    pts = []
    step = w / max(1, n - 1)
    for i in range(n):
        px = x + i * step
        py = y_base - (i * 4 + (i % 2) * 12) % int(y_base * 0.5)
        pts.append((int(px), int(py)))
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i+1]], fill=fill, width=3)

def satellite(draw, cx, cy, s):
    draw.ellipse([int(cx - s/2), int(cy - s/2), int(cx + s/2), int(cy + s/2)], fill="#14213D")
    draw.rectangle([int(cx - s), int(cy - s/4), int(cx - s/2), int(cy + s/4)], outline="#14213D", width=2)
    draw.rectangle([int(cx + s/2), int(cy - s/4), int(cx + s), int(cy + s/4)], outline="#14213D", width=2)

def jet(draw, cx, cy, s, fill):
    draw.polygon([
        (int(cx - s), int(cy)),
        (int(cx + s), int(cy - s/3)),
        (int(cx + s), int(cy + s/3))
    ], fill=fill)

def tanker_ship(draw, x0, y0, x1, y1, fill):
    draw.polygon([
        (int(x0 + (x1-x0)*0.1), int(y1)),
        (int(x1 - (x1-x0)*0.1), int(y1)),
        (int(x1), int(y0)),
        (int(x0), int(y0))
    ], fill=fill)

def capitol_dome(draw, cx, base_y, s, fill):
    draw.rectangle([int(cx - s*0.4), int(base_y - s*0.6), int(cx + s*0.4), int(base_y)], fill=fill)
    draw.arc([int(cx - s*0.4), int(base_y - s*1.2), int(cx + s*0.4), int(base_y - s*0.4)], start=180, end=0, fill=fill, width=int(s*0.1))

def book_phone(draw, cx, cy, s, fill):
    draw.rectangle([int(cx - s*0.6), int(cy - s*0.4), int(cx + s*0.6), int(cy + s*0.4)], fill=fill)
    draw.line([(int(cx), int(cy - s*0.4)), (int(cx), int(cy + s*0.4))], fill="#F7F1E3", width=2)

def chess_board(draw, x, y, s):
    sz = s / 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                draw.rectangle([int(x + c*sz), int(y + r*sz), int(x + (c+1)*sz), int(y + (r+1)*sz)], fill="#14213D")

def quake_crack(draw, x, y, w, h):
    draw.line([(int(x + w*0.5), int(y)), (int(x + w*0.3), int(y + h*0.3)), (int(x + w*0.7), int(y + h*0.6)), (int(x + w*0.4), int(y + h))], fill="#C1272D", width=3)

def coin_circle(draw, cx, cy, r, fill, label):
    draw.ellipse([int(cx - r), int(cy - r), int(cx + r), int(cy + r)], fill=fill)
    font = get_font(int(r), bold=True)
    draw.text((int(cx - r*0.5), int(cy - r*0.6)), label, font=font, fill="#F7F1E3")

def crown(draw, cx, cy, s, fill):
    draw.polygon([
        (int(cx - s*0.5), int(cy + s*0.3)),
        (int(cx + s*0.5), int(cy + s*0.3)),
        (int(cx + s*0.4), int(cy - s*0.3)),
        (int(cx), int(cy)),
        (int(cx - s*0.4), int(cy - s*0.3))
    ], fill=fill)

def draw_variant1():
    img = Image.new("RGB", (1024, 1024), "#F7F1E3")
    draw = ImageDraw.Draw(img)

    # (1) Masthead y 0-64 NAVY
    draw.rectangle([0, 0, 1024, 64], fill="#1B2A4A")
    font_date = get_font(32, bold=True)
    font_sub = get_font(14, bold=False)
    draw.text((512 - draw.textlength("SUNDAY 6 DECEMBER 2026", font=font_date)/2, 8), "SUNDAY 6 DECEMBER 2026", font=font_date, fill="#D9A441")
    draw.text((512 - draw.textlength("40 STORIES  |  27 REGIONS", font=font_sub)/2, 44), "40 STORIES  |  27 REGIONS", font=font_sub, fill="#FFFFFF")

    # (2) Hero y 64-280
    sky_gradient(img, 64, 232, "#0E7C7B", "#F7F1E3")
    building_row(draw, 50, 200, [60, 40, 80, 50, 70], [100, 130, 90, 140, 110], "#14213D", True)
    smoke_plume(draw, 300, 100, 180, 40, "#888888")
    flames(draw, 280, 200, 50)
    draw.rectangle([0, 232, 1024, 280], fill="#1B2A4A")
    font_hero_h = get_font(24, bold=True)
    font_hero_s = get_font(14, bold=False)
    draw.text((512 - draw.textlength("Fort Hood shooter executed by firing squad", font=font_hero_h)/2, 236), "Fort Hood shooter executed by firing squad", font=font_hero_h, fill="#FFFFFF")
    draw.text((512 - draw.textlength("Nidal Hasan pronounced dead 1:17 p.m. CT after Supreme Court rejects final plea", font=font_hero_s)/2, 262), "Nidal Hasan pronounced dead 1:17 p.m. CT after Supreme Court rejects final plea", font=font_hero_s, fill="#D9A441")

    # (3) Twelve scene cards y 280-848, 4 cols x 3 rows
    stories_cards = [
        (2, "Bitcoin sinks to $40,703, new low for sell-off", "Crypto rout deepens; $3.76B liquidated", chart_down, ("#D9A441",)),
        (3, "Eight hostages die in Pakistan mine attack", "Militants storm Barrick copper-gold mine", building_row, ([30, 40, 30], [50, 70, 40], "#C1272D", False)),
        (4, "Tunnel fire in China kills 26", "Truck catches fire in Fujian expressway tunnel", smoke_plume, (200, 30, 80, 40, "#555555")),
        (5, "US F-16 goes down near Strait of Hormuz", "Pilot rescued off Oman coast after crash", jet, (512, 120, 30, "#0E7C7B")),
        (6, "Trump names Mike Waltz press secretary", "UN ambassador takes White House podium job", capitol_dome, (512, 120, 40, "#1B2A4A")),
        (7, "Ex-Trump adviser John Bolton jailed", "Six months in prison for classified material", book_phone, (512, 120, 40, "#14213D")),
        (8, "MI6 chief: 600k Russian troops killed", "Spy chief puts Russia's war dead above 600k", chart_down, ("#C1272D",)),
        (9, "Saudi-led coalition strikes Houthis", "Coalition responds as threats target Riyadh", jet, (512, 120, 30, "#C1272D")),
        (10, "China tested satellite missile interception", "Reuters reports space-based interception test", satellite, (512, 120, 30)),
        (11, "US economy loses 6,000 jobs in November", "Payrolls fall against forecasts of 90,000", chart_down, ("#1B2A4A",)),
        (12, "Lagarde elected chair of World Econ Forum", "ECB president takes helm of Davos forum", crown, (512, 120, 30, "#D9A441")),
        (13, "Trump renames California forest after Wayne", "San Bernardino forest renamed for film star", book_phone, (512, 120, 40, "#0E7C7B"))
    ];

    card_w, card_h = 246, 189
    for idx, (s_num, head, summ, helper, h_args) in enumerate(stories_cards):
        col = idx % 4
        row = idx // 4
        cx = 8 + col * (card_w + 8)
        cy = 280 + row * card_h

        draw.rectangle([cx, cy, cx + card_w, cy + card_h], outline="#14213D", width=1)
        draw.rectangle([cx+1, cy+1, cx + card_w - 1, cy + 96], fill="#F7F1E3")
        
        # Call helper inside top box
        if helper == chart_down:
            helper(draw, cx + 20, cy + 80, card_w - 40, 5, h_args[0])
        elif helper == building_row:
            helper(draw, cx + 40, cy + 90, h_args[0], h_args[1], h_args[2], h_args[3])
        elif helper == smoke_plume:
            helper(draw, cx + card_w/2, cy + 30, cy + 90, 40, h_args[4])
        elif helper == jet:
            helper(draw, cx + card_w/2, cy + 50, 30, h_args[3])
        elif helper == capitol_dome or helper == book_phone or helper == crown:
            helper(draw, cx + card_w/2, cy + 50, 40, h_args[3])
        elif helper == satellite:
            helper(draw, cx + card_w/2, cy + 50, 30)

        draw.line([cx, cy + 96, cx + card_w, cy + 96], fill="#14213D", width=1)
        draw.rectangle([cx+1, cy+97, cx + card_w - 1, cy + card_h - 1], fill="#FFFFFF")

        draw_chip(draw, cx + 8, cy + 102, f"#{s_num}", "#1B2A4A")
        font_h = get_font(13, bold=True)
        lines = wrap_text(draw, head, font_h, card_w - 16)
        draw_wrapped(draw, (cx + 8, cy + 126), lines[:2], font_h, "#14213D", 15)
        font_s = get_font(11, bold=False)
        t_summ = summ
        while draw.textlength(t_summ, font=font_s) > 230 and len(t_summ) > 3:
            t_summ = t_summ[:-1]
        if t_summ != summ:
            t_summ = t_summ[:-3].rstrip() + "..."
        draw.text((cx + 8, cy + 168), t_summ, font=font_s, fill="#555555")

    # (4) Briefs strip y 848-1024 NAVY
    draw.rectangle([0, 848, 1024, 1024], fill="#1B2A4A")
    font_b_head = get_font(14, bold=True)
    draw.text((12, 854), "MORE FROM 6 DECEMBER", font=font_b_head, fill="#D9A441")

    briefs = [
        "14. Brentford hold Manchester City 1-1",
        "15. Isack Hadjar takes maiden F1 pole",
        "16. Man Utd fans block bus, match delayed",
        "17. Chelsea beat Liverpool 3-0 at home",
        "18. Leeds beat Ipswich 2-1 with late goal",
        "19. Crystal Palace draw 3-3 after 3-0 lead",
        "20. Hull City beat Bournemouth 2-0 away",
        "21. Barcelona beat Celta de Vigo 4-1",
        "22. Frosinone and Inter draw 4-4 thriller",
        "23. Australia heatwave tops 40C everywhere",
        "24. Hezbollah vows open protests in Beirut",
        "25. Trump Media borrows $450M on Bitcoin",
        "26. Metaplanet may sell $400M in Bitcoin",
        "27. EA shuts down BioWare, cuts 400 jobs",
        "28. Fortnite Infinite adds first-person mode",
        "29. Nvidia delays filing amid Huang probe",
        "30. Doha Forum debates AI safety & war",
        "31. Migrant boat capsizes off Mauritania",
        "32. Five killed in Russian nuclear accident",
        "33. Cuba condemns leaflet plane over capital",
        "34. Greece tax site offline by cyber-attack",
        "35. Nepal declares 3,915 flood missing dead",
        "36. Hong Kong court convicts in Abby Choi",
        "37. Indian minister uses slur in Parliament",
        "38. Haiti forces retake gang stronghold",
        "39. ICE officers shoot Texas man critically",
        "40. Gold climbs toward $3,800 after jobs"
    ]

    font_brief = get_font(11, bold=False)
    col_xs = [12, 356, 700]
    max_w = 312

    for idx, text in enumerate(briefs):
        col = idx // 9
        row = idx % 9
        x = col_xs[col]
        y = 878 + row * 14
        
        # truncate if needed
        t = text
        while draw.textlength(t, font=font_brief) > max_w and len(t) > 3:
            t = t[:-1]
        if t != text:
            t = t[:-3] + "..."
            
        draw.text((x, y), t, font=font_brief, fill="#FFFFFF")

    font_foot = get_font(12, bold=False)
    draw.text((512 - draw.textlength("All stories first reported 6 December 2026", font=font_foot)/2, 1006), "All stories first reported 6 December 2026", font=font_foot, fill="#D9A441")

    img.save("variant_1.png")
    print("wrote variant_1.png 1024x1024 bytes 1024")

def draw_variant2():
    img = Image.new("RGB", (1024, 1024), "#F7F1E3")
    draw = ImageDraw.Draw(img)

    # Top Date Banner y 0-64 NAVY
    draw.rectangle([0, 0, 1024, 64], fill="#1B2A4A")
    font_date = get_font(32, bold=True)
    draw.text((512 - draw.textlength("SUNDAY 6 DECEMBER 2026", font=font_date)/2, 16), "SUNDAY 6 DECEMBER 2026", font=font_date, fill="#D9A441")

    stories = [
        (1, "Fort Hood shooter executed by firing squad", "Nidal Hasan pronounced dead 1:17 p.m. CT after Supreme Court rejects final plea", capitol_dome, (512, 160, 40, "#1B2A4A")),
        (2, "Bitcoin sinks to $40,703, new low for sell-off", "Crypto rout deepens into Saturday; $3.76B liquidated", chart_down, ("#D9A441",)),
        (3, "Eight hostages die in Pakistan mine attack", "Militants storm Barrick copper-gold mine; nationals dead", building_row, ([30, 40, 30], [50, 70, 40], "#C1272D", False)),
        (4, "Tunnel fire in China kills 26", "Truck catches fire inside expressway tunnel in Fujian province", smoke_plume, (512, 120, 180, 40, "#555555")),
        (5, "US F-16 goes down near Strait of Hormuz", "Pilot rescued off Oman coast after jet crashes in tense waterway", jet, (512, 160, 40, "#0E7C7B")),
        (6, "Trump names Mike Waltz press secretary", "UN ambassador takes White House podium job from 1 January", book_phone, (512, 160, 40, "#14213D"))
    ]

    grid_w = (1024 - 36) // 2  # 494
    grid_h = (1024 - 64 - 28) // 3  # 310

    for idx, (s_num, head, summ, helper, h_args) in enumerate(stories):
        col = idx % 2
        row = idx // 2
        x = 12 + col * (grid_w + 12)
        y = 76 + row * (grid_h + 12)

        draw.rectangle([x, y, x + grid_w, y + grid_h], outline="#14213D", width=1)
        draw.rectangle([x+1, y+1, x + grid_w - 1, y + 220], fill="#F7F1E3")

        # Draw scene helper
        if helper == chart_down:
            helper(draw, x + 30, y + 160, grid_w - 60, 5, h_args[0])
        elif helper == building_row:
            helper(draw, x + (grid_w - 100)/2, y + 170, h_args[0], h_args[1], h_args[2], h_args[3])
        elif helper == smoke_plume:
            helper(draw, h_args[0], h_args[1], h_args[2], h_args[3], h_args[4])
        elif helper == jet:
            helper(draw, h_args[0], y + 110, h_args[2], h_args[3])
        elif helper == capitol_dome or helper == book_phone:
            helper(draw, h_args[0], y + 130, h_args[2], h_args[3])

        draw.line([x, y + 220, x + grid_w, y + 220], fill="#14213D", width=1)
        draw.rectangle([x+1, y+221, x + grid_w - 1, y + grid_h - 1], fill="#FFFFFF")

        draw_chip(draw, x + 10, y + 230, f"Story #{s_num}", "#1B2A4A")
        font_h = get_font(14, bold=True)
        lines = wrap_text(draw, head, font_h, grid_w - 20)
        draw_wrapped(draw, (x + 10, y + 254), lines[:2], font_h, "#14213D", 18)
        font_s = get_font(12, bold=False)
        draw.text((x + 10, y + 292), summ[:58], font=font_s, fill="#555555")

    img.save("variant_2.png")
    print("wrote variant_2.png 1024x1024 bytes 1024")

def draw_variant3():
    img = Image.new(
        "RGB", (1024, 1024), "#F7F1E3"
    )  # Keep exact size and white/parchment background
    draw = ImageDraw.Draw(img)

    # Top Date Banner y 0-64 NAVY
    draw.rectangle([0, 0, 1024, 64], fill="#1B2A4A")
    font_date = get_font(32, bold=True)
    draw.text(
        (512 - draw.textlength("SUNDAY 6 DECEMBER 2026", font=font_date) / 2, 16),
        "SUNDAY 6 DECEMBER 2026",
        font=font_date,
        fill="#D9A441",
    )

    # Story 1 Huge Headline Area y 70-320
    draw_chip(draw, 24, 76, "FEATURED HEADLINE", "#C1272D")
    font_h1 = get_font(30, bold=True)
    h1_text = "Fort Hood shooter executed by firing squad"
    lines = wrap_text(draw, h1_text, font_h1, 976)
    draw_wrapped(draw, (24, 110), lines, font_h1, "#14213D", 36)

    font_s1 = get_font(16, bold=False)
    s1_text = (
        "Nidal Hasan pronounced dead 1:17 p.m. CT after Supreme Court rejects final plea"
    )
    draw.text((24, 190), s1_text, font=font_s1, fill="#555555")

    # Small scene for story 1 on the right
    capitol_dome(draw, 900, 260, 80, "#1B2A4A")

    # Red Rule separator
    draw.rectangle([24, 290, 1000, 294], fill="#C1272D")

    # Five Horizontal Brief Rows for Stories 2-6 (y 300 to 860)
    rows = [
        (
            2,
            "Bitcoin sinks to $40,703, new low for sell-off",
            "Crypto rout deepens; $3.76B liquidated",
        ),
        (
            3,
            "Eight hostages die in Pakistan mine attack",
            "Militants storm Barrick copper-gold mine",
        ),
        (
            4,
            "Tunnel fire in China kills 26",
            "Truck catches fire in Fujian expressway tunnel",
        ),
        (
            5,
            "US F-16 goes down near Strait of Hormuz",
            "Pilot rescued off Oman coast after crash",
        ),
        (
            6,
            "Trump names Mike Waltz press secretary",
            "UN ambassador takes White House podium job",
        ),
    ]

    y_start = 310
    row_h = 108
    for i, (s_num, head, summ) in enumerate(rows):
        ry = y_start + i * row_h
        draw.rectangle(
            [24, ry, 1000, ry + row_h - 10], outline="#14213D", width=1
        )
        draw.rectangle(
            [25, ry + 1, 999, ry + row_h - 11], fill="#FFFFFF"
        )

        draw_chip(draw, 36, ry + 12, f"#{s_num}", "#1B2A4A")
        font_h = get_font(16, bold=True)
        draw.text((90, ry + 12), head, font=font_h, fill="#14213D")

        font_s = get_font(13, bold=False)
        draw.text((90, ry + 42), summ, font=font_s, fill="#555555")

    # Bottom Strip with two ticker items from remaining stories (y 860-1024 NAVY)
    draw.rectangle([0, 860, 1024, 1024], fill="#1B2A4A")
    font_tick_label = get_font(14, bold=True)
    draw.text((24, 876), "BREAKING TICKER:", font=font_tick_label, fill="#D9A441")

    font_tick = get_font(14, bold=False)
    draw.text(
        (24,
         912),
        "#7  Ex-Trump adviser John Bolton jailed for six months for classified material",
        font=font_tick,
        fill="#FFFFFF",
    )
    draw.text(
        (24,
         952),
        "#8  MI6 chief: 600,000 Russian troops killed in Ukraine conflict",
        font=font_tick,
        fill="#FFFFFF",
    )

    font_foot = get_font(12, bold=False)
    draw.text(
        (
            512
            - draw.textlength(
                "All stories first reported 6 December 2026", font=font_foot
            )
            / 2,
            992,
        ),
        "All stories first reported 6 December 2026",
        font=font_foot,
        fill="#D9A441",
    )

    img.save("variant_3.png")
    print("wrote variant_3.png 1024x1024 bytes 1024")

def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else "1"
    fn = globals().get("draw_variant" + variant)
    if fn:
        fn()
    else:
        draw_variant1()

# __PART2__
if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()
