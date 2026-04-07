from PIL import Image, ImageDraw, ImageFont
import os, subprocess

W, H = 1920, 1080
FPS = 30
DURATION = 60
TOTAL_FRAMES = FPS * DURATION
BG = '#0A0A0A'
WHITE = '#FFFFFF'
GRAY = '#9CA3AF'
GREEN = '#10B981'
BLUE = '#3B82F6'
PURPLE = '#8B5CF6'
RED = '#EF4444'
OUTDIR = '/tmp/ai-agents-video/frames'
FONT_PATH = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

os.makedirs(OUTDIR, exist_ok=True)


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def lerp(a, b, t):
    return a + (b - a) * t


def alpha_color(hex_color, alpha):
    hex_color = hex_color.lstrip('#')
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return (r, g, b, int(clamp(alpha) * 255))


def get_font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_PATH, size)


def text_size(draw, text, font, spacing=0):
    bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=spacing)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def draw_text_centered(base, text, y, font, fill, alpha=1.0, spacing=4):
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    tw, _ = text_size(d, text, font, spacing=spacing)
    d.multiline_text(((W - tw) / 2, y), text, font=font, fill=alpha_color(fill, alpha), spacing=spacing, align='center')
    return Image.alpha_composite(base, overlay)


def draw_text(base, text, x, y, font, fill, alpha=1.0, spacing=4):
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.multiline_text((x, y), text, font=font, fill=alpha_color(fill, alpha), spacing=spacing)
    return Image.alpha_composite(base, overlay)


def rounded_rect(base, box, radius, fill=None, outline=None, width=1, alpha=1.0):
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    fx = alpha_color(fill, alpha) if fill else None
    ox = alpha_color(outline, alpha) if outline else None
    d.rounded_rectangle(box, radius=radius, fill=fx, outline=ox, width=width)
    return Image.alpha_composite(base, overlay)


def line(base, pts, fill, width=2, alpha=1.0):
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.line(pts, fill=alpha_color(fill, alpha), width=width)
    return Image.alpha_composite(base, overlay)


def scene_fade_alpha(t, start, end):
    fi = clamp((t - start) / 0.4)
    fo = clamp((end - t) / 0.5)
    return min(ease_out(fi), ease_out(fo))


def scene1(base, t):
    a = scene_fade_alpha(t, 0, 6)
    base = draw_text(base, 'THALLES BFC', 80, 70, get_font(34, False), GRAY, alpha=a)
    prog = ease_out(clamp((t - 0.3) / 0.7))
    scale = lerp(0.8, 1.0, prog)
    font_main = get_font(int(120 * scale), True)
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    tw, _ = text_size(d, 'AGENTES DE IA', font_main)
    d.text(((W - tw)/2, 360), 'AGENTES DE IA', font=font_main, fill=alpha_color(WHITE, a))
    base = Image.alpha_composite(base, overlay)
    y = lerp(560, 520, ease_out(clamp((t - 1.0)/0.6)))
    base = draw_text_centered(base, 'para negócios', y, get_font(64, True), GREEN, alpha=a)
    return base


def scene2(base, t):
    a = scene_fade_alpha(t, 6, 17)
    local = t - 6
    x = lerp(-700, 160, ease_out(clamp(local / 0.5)))
    base = draw_text(base, 'Sua equipe ainda faz isso manualmente?', x, 140, get_font(68, True), RED, alpha=a)
    lines = [
        '✗ Classificar documentos',
        '✗ Responder as mesmas perguntas',
        '✗ Cobrar clientes em atraso',
        '✗ Gerar relatórios toda semana'
    ]
    y0 = 290
    for i, txt in enumerate(lines):
        appear = 0.8 + i * 0.8
        pa = ease_out(clamp((local - appear)/0.35)) * a
        if pa > 0:
            bx = 170
            by = y0 + i * 110
            base = line(base, [(bx, by), (bx, by+64)], RED, width=6, alpha=pa)
            base = draw_text(base, txt, bx + 30, by - 6, get_font(48, True), WHITE, alpha=pa)
    ita = ease_out(clamp((local - 8.0)/0.5)) * a
    base = draw_text(base, 'Isso tem um custo que você pode eliminar.', 170, 815, get_font(42, False), RED, alpha=ita)
    return base


def scene3(base, t):
    a = scene_fade_alpha(t, 17, 27)
    local = t - 17
    label_alpha = ease_out(clamp(local / 0.4)) * a
    base = rounded_rect(base, (160, 140, 520, 200), 18, fill=BLUE, alpha=0.18 * label_alpha)
    base = draw_text(base, 'A G E N T E   D E   I A', 190, 150, get_font(34, True), BLUE, alpha=label_alpha)
    base = draw_text(base, 'Um programa que executa tarefas\ndo seu negócio sozinho.', 160, 250, get_font(78, True), WHITE, alpha=a, spacing=10)
    items = [('RECEBE', BLUE), ('PROCESSA', PURPLE), ('ENTREGA', GREEN)]
    start_x = 250
    y = 610
    box_w = 330
    for i, (txt, col) in enumerate(items):
        pa = ease_out(clamp((local - (2.2 + i*0.7))/0.4)) * a
        x = start_x + i*470
        if pa > 0:
            base = rounded_rect(base, (x, y, x+box_w, y+120), 28, fill='#141414', outline=col, width=4, alpha=pa)
            base = draw_text(base, txt, x+58, y+34, get_font(48, True), WHITE, alpha=pa)
        if i < 2:
            arr_a = ease_out(clamp((local - (2.6 + i*0.7))/0.35)) * a
            if arr_a > 0:
                ax = x + box_w + 30
                ay = y + 60
                base = line(base, [(ax, ay), (ax+65, ay)], WHITE, width=5, alpha=arr_a)
                base = line(base, [(ax+45, ay-18), (ax+65, ay), (ax+45, ay+18)], WHITE, width=5, alpha=arr_a)
    base = draw_text_centered(base, '24h por dia · Sem erro · Sem folga', 820, get_font(44, True), GREEN, alpha=a)
    return base


def scene4(base, t):
    a = scene_fade_alpha(t, 27, 37)
    local = t - 27
    base = draw_text(base, 'EXEMPLOS REAIS', 160, 130, get_font(38, True), PURPLE, alpha=a)
    cards = [
        ('01 · DOCUMENTOS', 'NF-e classificada em 3 segundos', PURPLE),
        ('02 · ATENDIMENTO', 'Cliente pergunta, agente responde', BLUE),
        ('03 · PRAZOS', 'Alerta automático enviado', GREEN),
    ]
    for i, (title, desc, col) in enumerate(cards):
        pa = ease_out(clamp((local - 0.7 - i*1.0)/0.45)) * a
        y_target = 250 + i*180
        y = lerp(y_target + 60, y_target, pa)
        if pa > 0:
            base = rounded_rect(base, (180, int(y), 1740, int(y)+130), 28, fill='#121212', outline=col, width=4, alpha=pa)
            base = draw_text(base, title, 230, int(y)+26, get_font(34, True), col, alpha=pa)
            base = draw_text(base, desc, 230, int(y)+68, get_font(48, True), WHITE, alpha=pa)
    return base


def scene5(base, t):
    a = scene_fade_alpha(t, 37, 50)
    local = t - 37
    prog = clamp(local / 2.0)
    num = int(round(lerp(0, 80, ease_out(prog))))
    base = draw_text_centered(base, f'{num}%', 180, get_font(220, True), GREEN, alpha=a)
    base = draw_text_centered(base, 'menos tempo em tarefas operacionais', 450, get_font(66, True), WHITE, alpha=a)
    metrics = [
        ('2×', 'mais rápido no atendimento'),
        ('Zero', 'tarefa gerada manualmente'),
        ('100%', 'prazos monitorados')
    ]
    start_x = 150
    for i, (big, small) in enumerate(metrics):
        pa = ease_out(clamp((local - 2.5 - i*0.5)/0.35)) * a
        x = start_x + i*580
        if pa > 0:
            base = rounded_rect(base, (x, 670, x+460, 860), 28, fill='#111111', outline=GREEN, width=3, alpha=pa)
            base = draw_text(base, big, x+34, 700, get_font(82, True), GREEN, alpha=pa)
            base = draw_text(base, small, x+34, 785, get_font(34, True), WHITE, alpha=pa)
    return base, num >= 80


def scene6(base, t):
    a = scene_fade_alpha(t, 50, 60)
    local = t - 50
    wipe = ease_out(clamp(local / 0.5))
    overlay = Image.new('RGBA', (W, H), (0,0,0,0))
    d = ImageDraw.Draw(overlay)
    y0 = int(lerp(H, int(H*0.60), wipe))
    d.rectangle((0, y0, W, H), fill=alpha_color(GREEN, 1.0 * a))
    base = Image.alpha_composite(base, overlay)
    base = draw_text_centered(base, 'Comenta o tipo do seu negócio', 220, get_font(82, True), WHITE, alpha=a)
    base = draw_text_centered(base, 'Eu respondo com um roteiro personalizado', 360, get_font(42, False), GRAY, alpha=a)
    cursor_on = int(local * 2) % 2 == 0
    handle = '@thallesv.aguiar' + ('|' if cursor_on else '')
    base = draw_text_centered(base, handle, 560, get_font(76, True), GREEN, alpha=a)
    base = draw_text_centered(base, 'Thalles BFC · Automação para empresas', 905, get_font(32, True), WHITE, alpha=a)
    return base


def add_global_fade(base, t):
    boundaries = [6, 17, 27, 37, 50]
    alpha = 0
    for b in boundaries:
        d = abs(t - b)
        if d < 0.15:
            alpha = max(alpha, 1 - d / 0.15)
    if t > 59.5:
        alpha = max(alpha, clamp((t - 59.5) / 0.5))
    if alpha > 0:
        overlay = Image.new('RGBA', (W, H), (0,0,0,int(alpha*255)))
        base = Image.alpha_composite(base, overlay)
    return base


def make_frame(i):
    t = i / FPS
    base = Image.new('RGBA', (W, H), alpha_color(BG, 1.0))
    ding = False
    if t < 6:
        base = scene1(base, t)
    elif t < 17:
        base = scene2(base, t)
    elif t < 27:
        base = scene3(base, t)
    elif t < 37:
        base = scene4(base, t)
    elif t < 50:
        base, ding = scene5(base, t)
    else:
        base = scene6(base, t)
    base = add_global_fade(base, t)
    return base.convert('RGB'), ding


def generate_frames():
    ding_frames = []
    existing = len([f for f in os.listdir(OUTDIR) if f.endswith('.png')]) if os.path.exists(OUTDIR) else 0
    if existing >= TOTAL_FRAMES:
        return [1170]
    for i in range(TOTAL_FRAMES):
        path = os.path.join(OUTDIR, f'frame_{i:05d}.png')
        if os.path.exists(path):
            continue
        frame, ding = make_frame(i)
        frame.save(path)
        if ding:
            ding_frames.append(i)
    return ding_frames


def run(cmd):
    print('RUN', ' '.join(cmd))
    subprocess.run(cmd, check=True)


def synth_audio(ding_time):
    music = '/tmp/ai-agents-video/music.wav'
    sfx = '/tmp/ai-agents-video/sfx.wav'
    ding = '/tmp/ai-agents-video/ding.wav'
    final = '/tmp/ai-agents-video/audio.wav'

    music_expr = "0.12*(sin(2*PI*220*t)+0.6*sin(2*PI*330*t)+0.35*sin(2*PI*440*t))*(0.7+0.3*sin(2*PI*0.5*t))*if(lt(t\\,55)\\,1\\,max(0\\,(60-t)/5))"
    run(['ffmpeg','-y','-f','lavfi','-i',f'aevalsrc={music_expr}:s=48000:d=60', music])

    whoosh_times = [0.6,1.1,6.2,7.0,7.8,8.6,9.4,14.0,17.2,19.4,20.1,20.8,27.7,28.7,29.7,39.5,40.0,40.5,50.2,52.0,55.0]
    pieces = []
    for idx, wt in enumerate(whoosh_times):
        out = f'/tmp/ai-agents-video/whoosh_{idx:02d}.wav'
        cmd = ['ffmpeg','-y','-f','lavfi','-t','0.25','-i','anoisesrc=color=white:amplitude=0.08:r=48000','-af',f'highpass=f=900,lowpass=f=5000,afade=t=out:st=0.14:d=0.1,adelay={int(wt*1000)}|{int(wt*1000)}',out]
        run(cmd)
        pieces.append(out)

    mix_inputs = []
    filter_parts = []
    for i, p in enumerate(pieces):
        mix_inputs += ['-i', p]
        filter_parts.append(f'[{i}:a]')
    filter_complex = ''.join(filter_parts) + f'amix=inputs={len(pieces)}:normalize=0,volume=0.7[a]'
    run(['ffmpeg','-y', *mix_inputs, '-filter_complex', filter_complex, '-map','[a]', sfx])

    run(['ffmpeg','-y','-f','lavfi','-i','sine=frequency=1200:duration=0.35:sample_rate=48000','-af',f'volume=0.8,afade=t=out:st=0.2:d=0.15,adelay={int(ding_time*1000)}|{int(ding_time*1000)}', ding])
    run(['ffmpeg','-y','-i',music,'-i',sfx,'-i',ding,'-filter_complex','[0:a][1:a][2:a]amix=inputs=3:normalize=0,volume=1.0[a]','-map','[a]', final])
    return final


def render_video(audio_file):
    run(['ffmpeg','-y','-framerate',str(FPS),'-i',os.path.join(OUTDIR,'frame_%05d.png'),'-i',audio_file,'-c:v','libx264','-pix_fmt','yuv420p','-r',str(FPS),'-c:a','aac','-b:a','192k','-shortest','/tmp/ai-agents-video/ai_agents_ptbr.mp4'])

if __name__ == '__main__':
    ding_frames = generate_frames()
    ding_time = (ding_frames[0] / FPS) if ding_frames else 39.0
    audio = synth_audio(ding_time)
    render_video(audio)
    print('/tmp/ai-agents-video/ai_agents_ptbr.mp4')
