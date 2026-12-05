from fastapi import FastAPI, Path
import serial
import time
esp32 = None

def connect_esp32():

    global esp32

    if esp32 is None or not esp32.is_open:
        esp32 = serial.Serial(
            port="/dev/cu.usbserial-0001",
            baudrate=9600,
            timeout=1
        )
        time.sleep(2)  # Wait for the connection to establish

    return esp32
def send_command(command):
    esp32 = connect_esp32()
    esp32.write(f"{command}\n".encode())

app = FastAPI()

@app.get("/")
def home():
    return{"message":"Smart Iot dashboard is running"}
@app.post("/led/all/on")
def turn_on_all_leds():
    send_command("ALL:1")
    return {"message": "All LEDs turned on"}

@app.post("/led/all/off")
def turn_off_all_leds():
    send_command("ALL:0")
    return{"message": "All LEDs turned off"}

@app.post("/led/{led_number}/on")
def turn_on_led(led_number: int=Path(ge=1, le=5)):
    send_command(f"L:{led_number}:1")
    return {"message": f"LED {led_number} turned ON"}

@app.post("/led/{led_number}/off")
def turn_off_led(led_number: int=Path(ge=1, le=5)):
    send_command(f"L:{led_number}:0")
    
    return {"message": f"LED {led_number} turned OFF"}

