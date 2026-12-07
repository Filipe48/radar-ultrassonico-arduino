# 📡 Radar Ultrassônico 180° com Arduino e Telemetria Sonar em Python

Sistema embarcado de detecção de proximidade e varredura angular semicircular (`0°` a `180°`), desenvolvido para a disciplina de **MICROPROC. E MICROCONTROL** (Curso de Ciência da Computação — 6º período), sob orientação do **Professor Josivan**.

O protótipo utiliza um microcontrolador **ATmega328P (Arduino Uno R3)** acoplado a uma **Motor Shield L293D**, um **micro servomotor SG90**, um **sensor ultrassônico HC-SR04** e um **buzzer piezoelétrico**, enviando telemetria em tempo real via **UART (USB)** para uma interface gráfica estilo sonar desenvolvida em **Python**.

---

## 🧰 Materiais, Hardware e Tecnologias Utilizadas

### Componentes de Hardware (Lista de Materiais — BOM)
* **1× Placa Arduino Uno R3** (Microcontrolador ATmega328P, arquitetura Harvard/RISC, clock de 16 MHz)
* **1× Motor Shield L293D** (Expansão acoplada ao Arduino para alimentação dedicada e conectores de servo `SERVO_2` e `SER1`)
* **1× Micro Servomotor SG90** (Atuador angular operando de `0°` a `180°`)
* **1× Sensor Ultrassônico HC-SR04** (Transdutor acústico de `40 kHz` para medição de distância por tempo de voo)
* **1× Buzzer Piezoelétrico** (Sinalizador sonoro local operando em `1000 Hz`)
* **Jumpers Macho-Fêmea / Macho-Macho** e **Suporte Mecânico** para fixação do sensor sobre o eixo de rotação
* **1× Cabo USB Tipo A/B** (Alimentação da lógica e comunicação serial UART com o computador)

### Linguagens, Bibliotecas e Ferramentas de Software
* **Firmware Embarcado:** C/C++ para Arduino (`Code.ino`)
  * Biblioteca nativa `<Servo.h>` para geração de sinais PWM nos pinos `D9` e `D10`
* **Estação Gráfica (IHM):** Python 3.8+ (`radar.py`)
  * `tkinter` (biblioteca nativa para renderização vetorial via `Canvas` em ~66 FPS)
  * `pyserial` (`serial` e `serial.tools.list_ports` para auto-detecção de porta COM e leitura UART)
  * `math` (conversão de coordenadas polares para cartesianas usando seno e cosseno)
* **Ambientes e Controle de Versão:** Arduino IDE, VS Code e Git / GitHub

---

## 🎯 Funcionalidades Principais

* **Varredura Angular Contínua (`0°` a `180°`):** Movimentação passo a passo de `1°` com leitura bidirecional (ida e volta) e alívio térmico do servo (`detach()`/`attach()`) ao fim de cada ciclo.
* **Filtragem Estatística de Ruído:** Coleta 3 amostras ultrassônicas por ângulo e aplica **filtro de mediana** (ordenação crescente), eliminando picos espúrios de leitura.
* **Trava Anti-Salto de Borda:** Algoritmo de continuidade espacial que evita saltos abruptos (`> 50 cm`) nas quinas de objetos próximos (`< 100 cm`).
* **Alerta Sonoro Local:** Acionamento do buzzer (`1000 Hz`) sincronizado com o alcance útil do radar (`5 cm` a `191 cm`).
* **Interface Gráfica Sonar (`~66 FPS`):**
  * Detecção automática da porta serial (`Arduino` / `CH340` / `USB`).
  * Drenagem completa do buffer serial (`while arduino.in_waiting > 0`) para evitar atraso visual (*lag*).
  * Efeito de persistência fosforescente (rastro vermelho com decaimento gradual de brilho).
  * Marcação de alvo em tempo real com distância em centímetros.

---

## 🏗️ Arquitetura do Sistema

```text
+-----------------------+      Pulso 10 µs (Trig: A2/D16)   +--------------------+
|                       | --------------------------------> |                    |
|     Arduino Uno       |      Eco 40 kHz (Echo: A3/D17)    |   Sensor HC-SR04   |
|     (ATmega328P)      | <-------------------------------- |                    |
|       + Shield        |                                   +--------------------+
|                       |      PWM 50 Hz (Pinos D9 e D10)   +--------------------+
|  • Filtro Mediana     | --------------------------------> | 1x Servos SG90     |
|  • Trava de Borda     |                                   +--------------------+
|  • Controle Buzzer    |      Onda 1000 Hz (Buzzer: A4/D18)+--------------------+
|                       | --------------------------------> | Buzzer Piezo       |
+-----------------------+                                   +--------------------+
           |
           |  Comunicação Serial UART (USB - 9600 bps)
           |  Protocolo ASCII: "angulo,distancia\n"
           v
+--------------------------------------------------------------------------------+
|                        Estação Gráfica Python (radar.py)                       |
|  • Auto-detecção COM   • Trigonometria Polar (X, Y)   • Rastro Fosforescente   |
+--------------------------------------------------------------------------------+
```

---

## 🔌 Pinagem e Hardware Utilizado

| Componente | Pino Arduino | Tipo de Sinal | Descrição |
| :--- | :---: | :---: | :--- |
| **Servo Motor 1** | `D9` | PWM | Controle angular sincronizado (`0°–180°`) |
| **Servo Motor 2** | `D10` | PWM | Controle angular sincronizado (`0°–180°`) |
| **HC-SR04 (Trig)** | `A2` | Saída Digital (GPIO) | Disparo do pulso ultrassônico de `10 µs` |
| **HC-SR04 (Echo)** | `A3` | Entrada Digital (GPIO) | Leitura da duração do eco (timeout `20 ms`) |
| **Buzzer Ativo/Passivo** | `A4` | Saída Digital (`tone`) | Alarme sonoro de `1000 Hz` (`5 cm` a `191 cm`) |
| **Comunicação PC** | `USB` | Serial UART | Taxa de `9600 bps` |

> **Nota de Hardware:** Os pinos analógicos `A2`, `A3` e `A4` são configurados como portas digitais (`INPUT`/`OUTPUT`) devido à ocupação dos pinos digitais inferiores pelo Motor Shield.

---

## 📂 Estrutura do Repositório

```text
├── Code.ino      # Firmware embarcado em C/C++ (Arduino Uno / ATmega328P)
├── radar.py      # Interface gráfica sonar em Python (Tkinter + PySerial)
└── README.md     # Documentação técnica do projeto
```

---

## 🚀 Como Executar o Projeto

### 1. Pré-requisitos
* **Arduino IDE** instalada para gravação do firmware.
* **Python 3.8+** instalado no computador.
* Biblioteca `pyserial` instalada:

```bash
pip install pyserial
```

*(O módulo `tkinter` já acompanha a instalação padrão do Python no Windows.)*

### 2. Gravação no Arduino
1. Conecte o Arduino Uno ao computador via cabo USB.
2. Abra o arquivo `Code.ino` na **Arduino IDE**.
3. Selecione a placa **Arduino Uno** e a respectiva porta **COM**.
4. Clique em **Carregar (Upload)**.
5. **Importante:** Certifique-se de que o **Monitor Serial** da Arduino IDE esteja **fechado** antes de iniciar o script Python, pois a porta COM permite apenas uma conexão por vez.

### 3. Execução da Interface Radar
No terminal, dentro da pasta do projeto, execute:

```bash
python radar.py
```

O script localizará automaticamente a porta `COM` do Arduino e abrirá a janela do radar em tempo real.

---

## 📡 Protocolo de Comunicação Serial

O Arduino transmite continuamente pacotes de texto terminados em quebra de linha (`\n`) a **9600 bps**:

```text
angulo,distancia
```

* **Exemplo:** `90,45` → Servo posicionado a **90°** e obstáculo detectado a **45 cm**.
* **Área Livre:** Quando não há retorno dentro do timeout de `20.000 µs` (`~3,4 m`), o firmware envia `400`.
* **Alcance Útil Sincronizado:** Tanto o buzzer no Arduino quanto a escala máxima da tela Python operam até **192 cm** (`DISTANCIA_MAXIMA = 192`).

---

## 👥 Equipe de Desenvolvimento

* **[Filipe Gabriel]** 
* **[Gabriel Lôu]** 
* **[Allyson Cesario]**
* **[Isaac Mateus]**
* **[João Batista]**
