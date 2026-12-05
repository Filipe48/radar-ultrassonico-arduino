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
 
desenhar_grade() 
janela.mainloop()