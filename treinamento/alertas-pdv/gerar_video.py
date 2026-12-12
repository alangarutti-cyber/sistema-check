#!/usr/bin/env python3
"""Gera o vídeo de treinamento "Alertas do PDV" a partir do print da tela.

Uso:  python3 gerar_video.py   (precisa de Pillow e ffmpeg)
Saída: alertas-pdv.mp4 nesta mesma pasta.

Para mudar textos, ordem ou áreas destacadas, edite a lista CENAS abaixo.
As coordenadas das áreas (x1, y1, x2, y2) são em pixels do print tela-pdv.png (1280x800).
"""
import math
import os
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
PRINT = os.path.join(AQUI, "tela-pdv.png")
SAIDA = os.path.join(AQUI, "alertas-pdv.mp4")

W, H = 1920, 1080
FPS = 25
VIEW_H = 730            # altura da área do print; o resto é a legenda
FONT_DIR = "/usr/share/fonts/opentype/inter"

VERMELHO = (239, 68, 68)
AMARELO = (250, 204, 21)
VERDE = (34, 197, 94)
ROXO = (139, 92, 246)
AZUL = (96, 165, 250)
FUNDO = (11, 16, 38)

# Área da janela do PDV dentro do print (visão geral)
JANELA = (33, 59, 1247, 741)

CENAS = [
    dict(tipo="capa",
         titulo="Alertas do PDV",
         sub="Guia rápido para atendentes: o que cada aviso significa e o que fazer",
         dur=5),
    dict(areas=[JANELA], zoom_em=JANELA, cor=AZUL, tag="VISÃO GERAL",
         titulo="Leia as cores antes de tudo",
         texto="Vermelho = agir agora.  Amarelo = atenção.  Verde = funcionando "
               "ou aguardando você.  Roxo = informativo.",
         acao="Olhe a tela inteira a cada poucos minutos: topo, faixa colorida e barra de baixo."),
    dict(areas=[(33, 203, 1247, 255)], cor=VERMELHO, tag="VERMELHO · AGIR AGORA",
         titulo="Faixa vermelha: avaliação ruim no iFood",
         texto="Aparece quando um cliente dá nota baixa. O motivo vem escrito "
               "(ex.: \"Nota 3 no iFood: muito salgado\").",
         acao="Clique em \"Ver agora\", avise o gerente e a cozinha sobre o motivo "
              "e responda o cliente com educação."),
    dict(areas=[(614, 140, 770, 168)], cor=AMARELO, tag="CONTADORES",
         titulo="Botão Conversas e seus números",
         texto="Cada bolinha conta conversas pendentes: amarela = pedidos de ajuda "
               "pelo app, vermelha = conversa urgente/atrasada, verde = mensagens "
               "do WhatsApp da loja.",
         acao="Número na tela é cliente esperando. Abra Conversas e trabalhe até zerar."),
    dict(areas=[(240, 262, 700, 290)], cor=ROXO, tag="ABAS",
         titulo="As abas de atendimento",
         texto="iFood (chat dos pedidos), Ajuda do app (cliente pedindo ajuda), "
               "WhatsApp da loja e Avaliações. O número em cada aba mostra o que está pendente.",
         acao="Comece pela aba com bolinha vermelha ou amarela. Avaliações (roxo) "
              "pode ser visto depois."),
    dict(areas=[(170, 316, 245, 352), (163, 377, 213, 398)], zoom_em=(40, 310, 290, 450),
         cor=VERMELHO, tag="VERMELHO · TEMPO DE ESPERA",
         titulo="\"Esperando resposta\" e o contador de minutos",
         texto="O selo vermelho mostra há quantos minutos o cliente espera "
               "(ex.: 841 min). Quanto maior o número, mais urgente.",
         acao="Responda primeiro quem está esperando há mais tempo."),
    dict(areas=[(45, 449, 278, 520)], zoom_em=(40, 440, 290, 530), cor=AZUL, tag="STATUS",
         titulo="Conversa \"Respondida\"",
         texto="A loja já respondeu e a conversa está com o cliente. "
               "A conversa aberta no momento fica com a borda destacada.",
         acao="Se o problema já foi resolvido, encerre a conversa para não ficar pendente."),
    dict(areas=[(985, 362, 1230, 600)], zoom_em=(900, 300, 1240, 690), cor=VERDE,
         tag="RESOLVER",
         titulo="Resolver com um toque",
         texto="Crédito na conta (vale em todas as lojas por 90 dias), Reenviar "
               "(pedido novo, sem custo), Devolver em PIX (feito pelos donos) "
               "e Só encerrar, já resolveu.",
         acao="Escolha a solução combinada com o gerente. Não prometa PIX: ele é feito pelos donos."),
    dict(areas=[(300, 619, 370, 673), (875, 619, 970, 673)], zoom_em=(295, 560, 985, 680),
         cor=AZUL, tag="RESPONDER",
         titulo="Respostas prontas e botão Responder",
         texto="O botão Responder fica apagado até você escrever algo. "
               "Respostas prontas trazem textos já aprovados.",
         acao="Use respostas prontas sempre que possível e revise o texto antes de enviar."),
    dict(areas=[(919, 141, 1102, 167)], zoom_em=(880, 125, 1240, 185), cor=AMARELO,
         tag="TEMPOS",
         titulo="ENT · RET · iFOOD",
         texto="Tempo em minutos que a loja está informando para Entrega (25), "
               "Retirada (10) e pedidos do iFood (36).",
         acao="Se a cozinha atrasar e o tempo real passar disso, avise o gerente para ajustar."),
    dict(areas=[(1106, 143, 1143, 165), (1155, 140, 1233, 168)], zoom_em=(1040, 120, 1245, 185),
         cor=VERMELHO, tag="SOM E CHAMAR",
         titulo="Som dos alertas e botão Chamar",
         texto="A nota musical com bolinha verde indica som de alertas ligado. "
               "O botão vermelho Chamar serve para acionar ajuda.",
         acao="Nunca deixe o som desligado durante o turno."),
    dict(areas=[(986, 86, 1049, 110)], zoom_em=(800, 80, 1245, 120), cor=VERDE, tag="CONEXÃO",
         titulo="Indicador Online",
         texto="Verde \"Online\" = o PDV está conectado e recebendo pedidos.",
         acao="Se ficar diferente de verde, avise o gerente na hora: pedidos podem não chegar."),
    dict(areas=[(36, 685, 870, 701)], zoom_em=(33, 676, 880, 708), cor=AMARELO, tag="BARRA DE BAIXO",
         titulo="Barra de status",
         texto="Bolinha verde = ok. Mostra caixa Delivery aberto, caixa aberto "
               "(quem abriu e desde quando), iFood online e mensagens aguardando resposta.",
         acao="Confira no início do turno: caixas abertos e iFood online."),
    dict(areas=[(562, 685, 678, 701)], zoom_em=(430, 676, 880, 708), cor=AMARELO,
         tag="AMARELO · ATENÇÃO",
         titulo="\"Impressão na reserva\"",
         texto="A bolinha amarela indica que a impressão está indo para a "
               "impressora reserva, não para a principal.",
         acao="Verifique a impressora principal (papel, cabo, ligada) e confirme "
              "que os pedidos estão saindo."),
    dict(tipo="resumo",
         titulo="Rotina de alertas",
         itens=[
             (VERMELHO, "Faixa vermelha ou selo de minutos: resolva primeiro"),
             (AMARELO, "Conversas com número: abra e zere os contadores"),
             (AMARELO, "Amarelo na barra de baixo: verifique o equipamento"),
             (VERDE, "Online, som ligado, caixa e iFood verdes: tudo certo"),
             (AZUL, "Dúvida? Chame o gerente antes de prometer algo ao cliente"),
         ],
         dur=10),
]


# --------------------------------------------------------------------------- utilidades
def fonte(peso, tamanho):
    return ImageFont.truetype(os.path.join(FONT_DIR, f"Inter-{peso}.otf"), tamanho)


F_TAG = fonte("Bold", 24)
F_TIT = fonte("ExtraBold", 50)
F_TXT = fonte("Medium", 32)
F_ACAO = fonte("SemiBold", 32)
F_PEQ = fonte("Medium", 22)


def quebrar(draw, texto, font, largura):
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = (atual + " " + palavra).strip()
        if draw.textlength(teste, font=font) <= largura:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def duracao(c):
    if "dur" in c:
        return c["dur"]
    chars = len(c["titulo"]) + len(c["texto"]) + len(c["acao"])
    return max(8.0, 3.0 + chars / 17.0)


# --------------------------------------------------------------------------- câmera
src = Image.open(PRINT).convert("RGB")
PAD = 1200
mundo = Image.new("RGB", (src.width + 2 * PAD, src.height + 2 * PAD), FUNDO)
mundo.paste(src, (PAD, PAD))


def camera_para(rect, margem=1.25, max_zoom=2.6):
    x1, y1, x2, y2 = rect
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    bw, bh = (x2 - x1) * margem, (y2 - y1) * margem
    s = min(W / bw, VIEW_H / bh, max_zoom)
    return cx, cy, s


CAM_GERAL = camera_para(JANELA, margem=1.04)


def render_view(cam):
    cx, cy, s = cam
    vw, vh = W / s, VIEW_H / s
    box = (cx - vw / 2 + PAD, cy - vh / 2 + PAD, cx + vw / 2 + PAD, cy + vh / 2 + PAD)
    return mundo.resize((W, VIEW_H), Image.BICUBIC, box=box)


def mundo_para_tela(cam, x, y):
    cx, cy, s = cam
    return (x - cx) * s + W / 2, (y - cy) * s + VIEW_H / 2


# --------------------------------------------------------------------------- desenho
def desenhar_destaque(img, cam, areas, cor, alfa, t):
    if alfa <= 0:
        return img
    mask = Image.new("L", (W, VIEW_H), int(165 * alfa))
    md = ImageDraw.Draw(mask)
    rects = []
    for (x1, y1, x2, y2) in areas:
        a = mundo_para_tela(cam, x1, y1)
        b = mundo_para_tela(cam, x2, y2)
        r = (a[0] - 8, a[1] - 8, b[0] + 8, b[1] + 8)
        rects.append(r)
        md.rounded_rectangle(r, radius=14, fill=0)
    escuro = Image.new("RGB", (W, VIEW_H), (0, 0, 0))
    img = Image.composite(escuro, img, mask)

    pulso = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.2)
    camada = Image.new("RGBA", (W, VIEW_H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(camada)
    for r in rects:
        g = 6 + 10 * pulso
        cd.rounded_rectangle((r[0] - g, r[1] - g, r[2] + g, r[3] + g), radius=20,
                             outline=cor + (int(110 * alfa * (1 - pulso)),), width=4)
        cd.rounded_rectangle(r, radius=14, outline=cor + (int(255 * alfa),), width=5)
    img = img.convert("RGBA")
    img.alpha_composite(camada)
    return img.convert("RGB")


def desenhar_legenda(frame, c, alfa, n, total, progresso):
    d = ImageDraw.Draw(frame, "RGBA")
    d.rectangle((0, VIEW_H, W, H), fill=(17, 24, 52))
    d.rectangle((0, VIEW_H, W, VIEW_H + 4), fill=c["cor"])
    x = 90
    y = VIEW_H + 34
    a = int(255 * alfa)
    off = int((1 - alfa) * 20)

    tag = c["tag"]
    tw = d.textlength(tag, font=F_TAG)
    d.rounded_rectangle((x, y + off, x + tw + 32, y + 40 + off), radius=20, fill=c["cor"] + (a,))
    d.text((x + 16, y + 7 + off), tag, font=F_TAG, fill=(10, 12, 30, a))
    d.text((W - 90, y + 8), f"{n}/{total}", font=F_PEQ, fill=(150, 160, 200), anchor="ra")

    y += 58
    d.text((x, y + off), c["titulo"], font=F_TIT, fill=(255, 255, 255, a))
    y += 70
    for linha in quebrar(d, c["texto"], F_TXT, W - 2 * x):
        d.text((x, y + off), linha, font=F_TXT, fill=(205, 212, 235, a))
        y += 42
    y += 10
    rotulo = "O que fazer: "
    rw = d.textlength(rotulo, font=F_ACAO)
    linhas = quebrar(d, c["acao"], F_ACAO, W - 2 * x - rw)
    d.text((x, y + off), rotulo, font=F_ACAO, fill=c["cor"] + (a,))
    for linha in linhas:
        d.text((x + rw, y + off), linha, font=F_ACAO, fill=(255, 255, 255, a))
        y += 42

    d.rectangle((0, H - 8, W, H), fill=(30, 38, 74))
    d.rectangle((0, H - 8, int(W * progresso), H), fill=c["cor"])


def frame_capa(c, t, dur, progresso):
    fundo = render_view(CAM_GERAL).resize((W, H)).filter(ImageFilter.GaussianBlur(14))
    fundo = Image.blend(fundo, Image.new("RGB", (W, H), FUNDO), 0.72)
    d = ImageDraw.Draw(fundo, "RGBA")
    a = ease(t / 0.8) * (1 - ease((t - dur + 0.6) / 0.6))
    al = int(255 * a)
    d.text((W / 2, 400), "GEROO PDV · TREINAMENTO", font=fonte("Bold", 32),
           fill=(167, 139, 250, al), anchor="mm")
    d.text((W / 2, 500), c["titulo"], font=fonte("ExtraBold", 110), fill=(255, 255, 255, al), anchor="mm")
    d.text((W / 2, 610), c["sub"], font=fonte("Medium", 38), fill=(205, 212, 235, al), anchor="mm")
    cores = [VERMELHO, AMARELO, VERDE, ROXO]
    for i, cor in enumerate(cores):
        cx = W / 2 - 90 + i * 60
        d.ellipse((cx - 14, 700 - 14, cx + 14, 700 + 14), fill=cor + (al,))
    d.rectangle((0, H - 8, int(W * progresso), H), fill=ROXO)
    return fundo


def frame_resumo(c, t, dur, progresso):
    img = Image.new("RGB", (W, H), FUNDO)
    d = ImageDraw.Draw(img, "RGBA")
    a = ease(t / 0.6)
    d.text((160, 150), c["titulo"], font=fonte("ExtraBold", 80), fill=(255, 255, 255, int(255 * a)))
    d.text((160, 260), "Repita durante todo o turno", font=fonte("Medium", 36),
           fill=(167, 175, 210, int(255 * a)))
    y = 380
    for i, (cor, texto) in enumerate(c["itens"]):
        ai = ease((t - 0.6 - i * 0.7) / 0.5)
        al = int(255 * ai)
        dx = int((1 - ai) * 40)
        d.ellipse((160 + dx, y + 8, 200 + dx, y + 48), fill=cor + (al,))
        d.text((240 + dx, y + 4), texto, font=fonte("SemiBold", 44), fill=(255, 255, 255, al))
        y += 105
    d.rectangle((0, H - 8, int(W * progresso), H), fill=ROXO)
    return img


# --------------------------------------------------------------------------- render
def main():
    duracoes = [duracao(c) for c in CENAS]
    total_s = sum(duracoes)
    n_alertas = sum(1 for c in CENAS if "tipo" not in c)

    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", SAIDA],
        stdin=subprocess.PIPE)

    decorrido = 0.0
    cam_ant = CAM_GERAL
    idx = 0
    for c, dur in zip(CENAS, duracoes):
        frames = int(round(dur * FPS))
        if c.get("tipo") in ("capa", "resumo"):
            for f in range(frames):
                t = f / FPS
                prog = (decorrido + t) / total_s
                fn = frame_capa if c["tipo"] == "capa" else frame_resumo
                ff.stdin.write(fn(c, t, dur, prog).tobytes())
            decorrido += dur
            cam_ant = CAM_GERAL
            continue

        idx += 1
        alvo = camera_para(c.get("zoom_em", c["areas"][0]),
                           margem=1.04 if c.get("zoom_em") == JANELA else 1.25)
        for f in range(frames):
            t = f / FPS
            k = ease(t / 1.1)
            cam = tuple(lerp(a, b, k) for a, b in zip(cam_ant, alvo))
            # zoom bem lento enquanto a cena está parada
            cam = (cam[0], cam[1], cam[2] * (1 + 0.03 * ease((t - 1.1) / (dur - 1.1))))
            vista = render_view(cam)
            alfa_dest = ease((t - 0.9) / 0.5) * (1 - ease((t - dur + 0.4) / 0.4))
            vista = desenhar_destaque(vista, cam, c["areas"], c["cor"], alfa_dest, t)
            frame = Image.new("RGB", (W, H), FUNDO)
            frame.paste(vista, (0, 0))
            alfa_txt = ease((t - 0.5) / 0.5) * (1 - ease((t - dur + 0.3) / 0.3))
            desenhar_legenda(frame, c, alfa_txt, idx, n_alertas, (decorrido + t) / total_s)
            ff.stdin.write(frame.tobytes())
        decorrido += dur
        cam_ant = alvo

    ff.stdin.close()
    ff.wait()
    print(f"OK: {SAIDA} ({total_s:.0f}s)")


if __name__ == "__main__":
    main()
