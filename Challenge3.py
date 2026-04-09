import network
import time
import machine
from machine import Pin
from umqtt.robust import MQTTClient

# Wi-Fi network credentials
WIFI_SSID = "IOT"
WIFI_PASSWORD = "EaglesFly1"

# Public MQTT broker settings
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883

# Unique user ID used to build MQTT topics for this project
USER_ID = "leover"

# MQTT topics:
# - command topic receives ON/OFF messages from MQTT Explorer
# - status topic sends the LED state back to the broker
TOPIC_COMMAND = b"wyohack/" + USER_ID.encode() + b"/led/command"
TOPIC_STATUS = b"wyohack/" + USER_ID.encode() + b"/led/status"

# GPIO pin connected to the external LED
LED_PIN = 5

# Configure the LED pin as a digital output
led = Pin(LED_PIN, Pin.OUT)

# Unique MQTT client ID for this ESP32
CLIENT_ID = b"leover_esp32_led_01"

# Global MQTT client object, assigned after connecting
client = None

def connect_wifi():
    # Connect the ESP32 to the local Wi-Fi network
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if not wlan.isconnected():
        print("Connecting to Wi-Fi...")
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)
        # Wait up to 15 seconds for the Wi-Fi connection to succeed
        timeout = 15
        while not wlan.isconnected() and timeout > 0:
            print("Waiting for Wi-Fi...")
            time.sleep(1)
            timeout -= 1
            
    # Print the assigned IP address if the connection succeeds
    if wlan.isconnected():
        print("Wi-Fi connected")
        print("IP address:", wlan.ifconfig()[0])
        return wlan
    else:
        raise Exception("Wi-Fi connection failed")
    
def publish_status(state):
    # Publish the current LED state to the MQTT status topic
    global client
    client.publish(TOPIC_STATUS, state.encode())
    print("Published status:", state)

def mqtt_callback(topic, msg):
    # Callback function that runs whenever a new MQTT message arrives on the subscribed command topic
    command = msg.decode().strip().upper()
    print("Received on", topic.decode(), ":", command)

    # Turn the LED on and publish ON to the status topic
    if command == "ON":
        led.value(1)
        print("LED turned ON")
        publish_status("ON")

    # Turn the LED off and publish OFF to the status topic
    elif command == "OFF":
        led.value(0)
        print("LED turned OFF")
        publish_status("OFF")

    # Ignore any message that is not a valid ON/OFF command
    else:
        print("Invalid command:", command)
        
def connect_umqtt():
    # Create the MQTT client, connect to the broker, and subscribe to the command topic
    global client
    print("Creating MQTT client...")
    client = MQTTClient(CLIENT_ID, MQTT_BROKER, port=MQTT_PORT, keepalive=60)
    client.set_callback(mqtt_callback)

    print("Connecting to broker...")
    client.connect()

    print("Subscribing...")
    client.subscribe(TOPIC_COMMAND)

    print("Connected to MQTT broker:", MQTT_BROKER)
    print("Subscribed to:", TOPIC_COMMAND.decode())
    print("Status topic:", TOPIC_STATUS.decode())
    
def main():
    # Step 1: connect to Wi-Fi
    connect_wifi()
    
    # Step 2: connect to MQTT and subscribe for LED commands
    connect_umqtt()

    # Step 3: stay in a loop listening for MQTT messages
    while True:
        try:
            # check_msg() looks for incoming subscribed messages
            # and runs the callback if one is received
            client.check_msg()
            time.sleep(0.1)
        except Exception as e:
            # If the MQTT connection fails, restart the board
            # so it can reconnect cleanly
            print("MQTT error:", e)
            print("Rebooting in 5 seconds...")
            time.sleep(5)
            machine.reset()
# Start the program automatically when main.py runs
main()