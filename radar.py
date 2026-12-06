import tkinter as tk 
import serial 
import serial.tools.list_ports 
import math 
import sys 
 
DISTANCIA_MAXIMA = 192 
LARGURA = 900 
ALTURA = 520 
CENTRO_X = LARGURA // 2 
CENTRO_Y = ALTURA - 55 
RAIO = 380 
 
def encontrar_porta_arduino(): 
    portas = list(serial.tools.list_ports.comports()) 
    if not portas: 
        print("Nenhuma porta COM encontrada. Verifique o cabo USB.") 
        sys.exit(1) 
    for p in portas: 
        if "Arduino" in p.description or "CH340" in p.description or "USB" in p.description: 
            return p.device 
    return portas[0].device 
 
PORTA = encontrar_porta_arduino() 
print(f"Conectando ao Arduino na porta {PORTA}...") 
 
try: 
    arduino = serial.Serial(PORTA, 9600, timeout=0.05) 
except Exception as e: 
    print(f"Erro ao abrir {PORTA}: {e}") 
    print("Feche o Monitor Serial do Arduino IDE antes de rodar o Python.") 
    sys.exit(1) 
 
janela = tk.Tk() 
janela.title("Radar Ultrassônico - Arduino") 
janela.configure(bg="#001200") 
janela.resizable(False, False) 
 
canvas = tk.Canvas(janela, width=LARGURA, height=ALTURA, bg="#001200", highlightthickness=0) 
canvas.pack() 

angulo_atual = 0
distancia_atual = 400
feixes_ativos = {}
 
def desenhar_grade(): 
    for i in range(1, 5): 
        r = (RAIO / 4) * i 
        cm = int((DISTANCIA_MAXIMA / 4) * i) 
        canvas.create_arc( 
            CENTRO_X - r, CENTRO_Y - r, CENTRO_X + r, CENTRO_Y + r, 
            start=0, extent=180, style=tk.ARC, outline="#006600", width=2 
        ) 
        canvas.create_text( 
            CENTRO_X + r - 22, CENTRO_Y + 15, 
            text=f"{cm}cm", fill="#00aa00", font=("Consolas", 10) 
        ) 
 
    canvas.create_line(CENTRO_X - RAIO, CENTRO_Y, CENTRO_X + RAIO, CENTRO_Y, fill="#008800", width=2) 
 
    for deg in range(0, 181, 30): 
        rad = math.radians(deg) 
        x = CENTRO_X + RAIO * math.cos(rad) 
        y = CENTRO_Y - RAIO * math.sin(rad) 
        canvas.create_line(CENTRO_X, CENTRO_Y, x, y, fill="#004d00", width=1) 
 
        tx = CENTRO_X + (RAIO + 22) * math.cos(rad) 
        ty = CENTRO_Y - (RAIO + 22) * math.sin(rad) 
        canvas.create_text(tx, ty, text=f"{deg}°", fill="#00cc00", font=("Consolas", 11, "bold")) 
 
def atualizar_tela():
    global angulo_atual, distancia_atual

    while arduino.in_waiting > 0:
        try:
            linha = arduino.readline().decode("utf-8", errors="ignore").strip()
            if "," in linha:
                partes = linha.split(",")
                if len(partes) == 2:
                    ang = int(partes[0])
                    dist = int(partes[1])
                    if 0 <= ang <= 180:
                        angulo_atual = ang
                        distancia_atual = dist

                        if 5 <= dist < DISTANCIA_MAXIMA:
                            feixes_ativos[ang] = {"dist": dist, "vida": 1.0}
                        else:
                            feixes_ativos.pop(ang, None)
        except ValueError:
            pass

    canvas.delete("all")
    desenhar_grade()

    expirados = []
    for ang, dados in feixes_ativos.items():
        rad = math.radians(ang)
        dist_px = (dados["dist"] / DISTANCIA_MAXIMA) * RAIO

        x_obj = CENTRO_X + dist_px * math.cos(rad)
        y_obj = CENTRO_Y - dist_px * math.sin(rad)
        x_fim = CENTRO_X + RAIO * math.cos(rad)
        y_fim = CENTRO_Y - RAIO * math.sin(rad)

        intensidade = int(255 * dados["vida"])
        cor = f"#{intensidade:02x}0000"

        canvas.create_line(x_obj, y_obj, x_fim, y_fim, fill=cor, width=4)
        dados["vida"] -= 0.02
        if dados["vida"] <= 0:
            expirados.append(ang)

    for ang in expirados:
        del feixes_ativos[ang]

    rad_atual = math.radians(angulo_atual)
    x_varredura = CENTRO_X + RAIO * math.cos(rad_atual)
    y_varredura = CENTRO_Y - RAIO * math.sin(rad_atual)
    canvas.create_line(CENTRO_X, CENTRO_Y, x_varredura, y_varredura, fill="#00ff00", width=3)

    canvas.create_text(130, 30, text=f"Ângulo: {angulo_atual}°", fill="#00ff00", font=("Consolas", 14, "bold"))

    if 5 <= distancia_atual < DISTANCIA_MAXIMA:
        dist_px = (distancia_atual / DISTANCIA_MAXIMA) * RAIO
        x_alvo = CENTRO_X + dist_px * math.cos(rad_atual)
        y_alvo = CENTRO_Y - dist_px * math.sin(rad_atual)

        canvas.create_oval(
            x_alvo - 5, y_alvo - 5, x_alvo + 5, y_alvo + 5,
            fill="#ffff00", outline="#ff0000", width=2
        )

        canvas.create_text(
            x_alvo, y_alvo - 16,
            text=f"{distancia_atual} cm", fill="#ffff66", font=("Consolas", 11, "bold")
        )

        texto_status = f"Distância: {distancia_atual} cm [OBJETO]"
        cor_status = "#ff3333"
    else:
        texto_status = "Distância: Área Livre"
        cor_status = "#00ff00"

    canvas.create_text(LARGURA - 210, 30, text=texto_status, fill=cor_status, font=("Consolas", 14, "bold"))

    janela.after(15, atualizar_tela)

atualizar_tela()
janela.mainloop()
