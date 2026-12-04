from machine import Pin, Timer
import sys
import select
import time

# Configuracion de LEDs.
led_fanta = Pin(2, Pin.OUT, value=0)
led_power = Pin(3, Pin.OUT, value=0)

Pin(4, Pin.OUT, value=0)
Pin(5, Pin.OUT, value=0)

# Variables iniciales.
intervalo = 1000
estado = "apagado"
primera_botella = False
inicio_vacio = None

# Temporizadores independientes.
timer_led = Timer()
timer_vacio = Timer()


def apagar_leds():
    led_fanta.off()
    led_power.off()

# Temporizador periodico de parpadeo.
def parpadear(timer):

    if estado == "fanta":
        led_fanta.toggle()

    elif estado == "powerade":
        led_power.toggle()


# Temporizador de tres segundos sin botella.
def cambiar_intervalo(timer):
    global intervalo

    if estado == "vacio" and primera_botella:
        intervalo = 3000


def cambiar_estado(nuevo):
    global estado
    global intervalo
    global primera_botella
    global inicio_vacio

    # No reiniciar timers por mensajes repetidos.
    if nuevo == estado:
        return

    # Comprobar el tiempo de ausencia antes de salir.
    if estado == "vacio" and inicio_vacio is not None:

        if time.ticks_diff(time.ticks_ms(), inicio_vacio) >= 3000:
            intervalo = 3000

    timer_led.deinit()
    timer_vacio.deinit()

    apagar_leds()

    estado = nuevo
    inicio_vacio = None

    if estado == "fanta":

        primera_botella = True
        led_fanta.on()

        timer_led.init(
            period=intervalo,
            mode=Timer.PERIODIC,
            callback=parpadear,
            hard=False
        )

    elif estado == "powerade":

        primera_botella = True
        led_power.on()

        timer_led.init(
            period=intervalo,
            mode=Timer.PERIODIC,
            callback=parpadear,
            hard=False
        )

    elif estado == "vacio":

        # Solo contar despues de la primera botella.
        if primera_botella:

            inicio_vacio = time.ticks_ms()

            timer_vacio.init(
                period=3000,
                mode=Timer.ONE_SHOT,
                callback=cambiar_intervalo,
                hard=False
            )


def reiniciar_intervalo():
    global estado
    global intervalo
    global primera_botella
    global inicio_vacio

    timer_led.deinit()
    timer_vacio.deinit()

    apagar_leds()

    estado = "apagado"
    intervalo = 1000
    primera_botella = False
    inicio_vacio = None

def procesar(comando):

    if comando == "ping":
        print("PONG")

    elif comando in ("fanta", "powerade", "vacio"):

        cambiar_estado(comando)
        print("OK:" + comando)

    elif comando == "apagar":

        cambiar_estado("apagado")
        print("OK:apagar")

    elif comando in (
        "coca_cola",
        "aquarius_pomelo",
        "desconocido"
    ):

        cambiar_estado("otro")
        print("OK:" + comando)

    elif comando == "intervalo":
        print("INTERVALO:", intervalo)

    elif comando == "reiniciar_intervalo":

        reiniciar_intervalo()
        print("OK:reiniciar_intervalo")


# Comunicacion serial no bloqueante.
poll = select.poll()
poll.register(sys.stdin, select.POLLIN)

buffer = ""

try:
    while True:

        if poll.poll(0):

            c = sys.stdin.read(1)

            if c == "\n":

                comando = buffer.strip().lower()
                buffer = ""

                if comando:
                    procesar(comando)

            elif c and c != "\r":

                buffer += c

                if len(buffer) > 100:
                    buffer = ""

        time.sleep_ms(5)

finally:
    timer_led.deinit()
    timer_vacio.deinit()
    apagar_leds()
