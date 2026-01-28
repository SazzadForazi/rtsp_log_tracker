'''
import paho.mqtt.client as mqtt

# Configuration from your settings
broker_address = "192.168.1.233"
port = 1883
username = "tigerit"
password = "MqttTigerit123"
topic = "/job/results"  # Adjust if needed

# Callback when the client connects to the broker
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected to MQTT Broker!")
        client.subscribe(topic)
        print(f"Subscribed to topic: {topic}")
    else:
        print("Failed to connect, return code %d\n", rc)

# Callback when a message is received
def on_message(client, userdata, msg):
    print(f"Message received on {msg.topic}: {msg.payload.decode()}")

# Create a new MQTT client instance
client = mqtt.Client()

# Set authentication
client.username_pw_set(username, password)

# Assign the callbacks
client.on_connect = on_connect
client.on_message = on_message

# Connect to the broker
client.connect(broker_address, port, keepalive=60)

# Start the loop to process network traffic and dispatch callbacks
client.loop_forever()
'''
'''

import json
import time
from datetime import datetime, timezone
import paho.mqtt.client as mqtt

broker_address = "192.168.1.233"
port = 1883
username = "tigerit"
password = "MqttTigerit123"
topic = "/job/results"


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def banner(title: str):
    print("\n" + "=" * 70)
    print(f"[{now_str()}] {title}")
    print("=" * 70)


def epoch_ms_now() -> int:
    return int(time.time() * 1000)


def to_ms(epoch_val) -> int:
    """
    Convert epoch to milliseconds.
    If it's already ms (>= 1e12) keep it.
    If it's seconds (< 1e12) convert to ms.
    """
    v = int(epoch_val)
    return v if v >= 1_000_000_000_000 else v * 1000


def ms_to_utc_str(ms: int) -> str:
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + " UTC"


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        banner("✅ Connected to MQTT Broker")
        client.subscribe(topic)
        print(f"Subscribed: {topic}")
    else:
        print(f"Failed to connect, rc={rc}")


def on_message(client, userdata, msg):
    payload_raw = msg.payload.decode(errors="replace")

    banner("📩 Message Received")
    print(f"Topic     : {msg.topic}")

    try:
        data = json.loads(payload_raw)
        if isinstance(data, str):  # double encoded JSON
            data = json.loads(data)

        print(json.dumps(data, indent=2, ensure_ascii=False))

        event_epoch = data.get("event_epoch")
        if event_epoch is None:
            print("\nLatency   : event_epoch not found")
            return

        event_ms = to_ms(event_epoch)
        now_ms = epoch_ms_now()
        latency_sec = (now_ms - event_ms) // 1000

        print(f"\nEvent time : {ms_to_utc_str(event_ms)}")
        print(f"Recv time  : {ms_to_utc_str(now_ms)}")
        print(f"Latency    : {latency_sec} s")

    except json.JSONDecodeError:
        # not JSON, just print raw payload
        print(payload_raw)
    except Exception as e:
        print(f"Error while processing message: {e}")
        print("Raw payload:")
        print(payload_raw)


client = mqtt.Client()
client.username_pw_set(username, password)
client.on_connect = on_connect
client.on_message = on_message

banner("🚀 Starting MQTT Listener")
client.connect(broker_address, port, keepalive=60)
client.loop_forever()
'''


# import json
# import time
# from datetime import datetime, timezone
# import paho.mqtt.client as mqtt

# # =======================
# # MQTT Configuration
# # =======================
# broker_address = "192.168.1.233"
# port = 1883
# username = "tigerit"
# password = "MqttTigerit123"
# topic = "/job/results"

# # =======================
# # Logging Configuration
# # =======================
# LOG_FILE = "all_analytics.log"

# # =====================
# # Helper Functions
# # =======================
# def now_str():
#     return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# def banner(title: str):
#     print("\n" + "=" * 70)
#     print(f"[{now_str()}] {title}")
#     print("=" * 70)


# def epoch_ms_now() -> int:
#     return int(time.time() * 1000)


# def to_ms(epoch_val) -> int:
#     """
#     Convert epoch to milliseconds.
#     If it's already ms (>= 1e12) keep it.
#     If it's seconds (< 1e12) convert to ms.
#     """
#     v = int(epoch_val)
#     return v if v >= 1_000_000_000_000 else v * 1000


# def ms_to_utc_str(ms: int) -> str:
#     return (
#         datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
#         .strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
#         + " UTC"
#     )


# def log_latency(log_path: str, topic: str, event_ms: int, recv_ms: int, raw_payload: str = ""):
#     """
#     Append latency info to a log file.
#     """
#     latency_ms = recv_ms - event_ms
#     latency_sec = latency_ms / 1000.0

#     line = (
#         f"{now_str()} | topic={topic} | "
#         f"event_ms={event_ms} | recv_ms={recv_ms} | "
#         f"latency_ms={latency_ms} | latency_sec={latency_sec:.3f}"
#     )

#     # Optional: also store payload (trimmed)
#     if raw_payload:
#         safe_payload = raw_payload.replace("\n", " ")[:500]
#         line += f" | payload={safe_payload}"

#     line += "\n"

#     with open(log_path, "a", encoding="utf-8") as f:
#         f.write(line)


# # =======================
# # MQTT Callbacks
# # =======================
# def on_connect(client, userdata, flags, rc):
#     if rc == 0:
#         banner("✅ Connected to MQTT Broker")
#         client.subscribe(topic)
#         print(f"Subscribed: {topic}")
#     else:
#         print(f"Failed to connect, rc={rc}")


# def on_message(client, userdata, msg):
#     payload_raw = msg.payload.decode(errors="replace")

#     banner("📩 Message Received")
#     print(f"Topic     : {msg.topic}")

#     try:
#         data = json.loads(payload_raw)
#         if isinstance(data, str):  # double encoded JSON
#             data = json.loads(data)

#         print(json.dumps(data, indent=2, ensure_ascii=False))

#         event_epoch = data.get("event_epoch")
#         if event_epoch is None:
#             print("\nLatency   : event_epoch not found (not logging)")
#             return

#         event_ms = to_ms(event_epoch)
#         now_ms = epoch_ms_now()
#         latency_ms = now_ms - event_ms

#         print(f"\nEvent time : {ms_to_utc_str(event_ms)}")
#         print(f"Recv time  : {ms_to_utc_str(now_ms)}")
#         print(f"Latency    : {latency_ms} ms ({latency_ms/1000:.3f} s)")

#         # Write to log file (append)
#         log_latency(LOG_FILE, msg.topic, event_ms, now_ms, raw_payload=payload_raw)
#         print(f"Logged to  : {LOG_FILE}")

#     except json.JSONDecodeError:
#         print("Payload is not JSON:")
#         print(payload_raw)
#     except Exception as e:
#         print(f"Error while processing message: {e}")
#         print("Raw payload:")
#         print(payload_raw)


# # =======================
# # Main
# # =======================
# # 1) Clear the log file at program start
# open(LOG_FILE, "w", encoding="utf-8").close()
# print(f"Cleared old log: {LOG_FILE}")

# # 2) Connect and append new lines during runtime
# client = mqtt.Client()
# client.username_pw_set(username, password)
# client.on_connect = on_connect
# client.on_message = on_message

# client.connect(broker_address, port, keepalive=60)
# client.loop_forever()

# banner("🚀 Starting MQTT Listener")
# client.connect(broker_address, port, keepalive=60)
# client.loop_forever()




import json
import time
import re
import os
import signal
import sys
from datetime import datetime
import paho.mqtt.client as mqtt

# =======================
# Configuration
# =======================
broker_address = "192.168.1.233"
port = 1883
username = "tigerit"
password = "MqttTigerit123"
topic = "/job/results"

# NEW LOGIC: Generate a unique folder name based on the current Start Time
# This ensures that every time you run the script, a new "session" folder is created.
START_TIME_STR = datetime.now().strftime("%Y%m%d_%H%M%S")
LOG_DIR = f"analytic_performance_logs_{START_TIME_STR}"

if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# =====================
# Helper Functions
# =======================
def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def epoch_ms_now() -> int:
    return int(time.time() * 1000)

def to_ms(epoch_val) -> int:
    v = int(epoch_val)
    # Corrects for seconds vs milliseconds
    return v if v >= 1_000_000_000_000 else v * 1000

def log_by_analytic_type(analytic_name, topic, event_ms, recv_ms, raw_payload):
    """
    Saves logs into the session-specific folder.
    """
    latency_ms = recv_ms - event_ms
    latency_sec = latency_ms / 1000.0
    
    # Sanitize the analytic name
    safe_name = re.sub(r'[^\w\s-]', '', str(analytic_name)).strip().replace(' ', '_')
    log_path = os.path.join(LOG_DIR, f"analytic_{safe_name}.log")

    line = (
        f"{now_str()} | topic={topic} | "
        f"event_ms={event_ms} | recv_ms={recv_ms} | "
        f"latency_ms={latency_ms} | latency_sec={latency_sec:.3f}"
    )

    if raw_payload:
        safe_payload = raw_payload.replace("\n", " ")[:200]
        line += f" | payload={safe_payload}"

    line += "\n"

    with open(log_path, "a", encoding="utf-8") as f:
        f.write(line)

# =======================
# MQTT Callbacks
# =======================
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"[{now_str()}] ✅ System Online. Recording to: {LOG_DIR}")
        client.subscribe(topic)
    else:
        print(f"Connection failed, rc={rc}")

def on_message(client, userdata, msg):
    payload_raw = msg.payload.decode(errors="replace")
    now_ms = epoch_ms_now()

    try:
        data = json.loads(payload_raw)
        if isinstance(data, str): data = json.loads(data)

        analytic_type = data.get("analytic", "General")
        event_epoch = data.get("event_epoch")

        if event_epoch:
            event_ms = to_ms(event_epoch)
            latency_ms = now_ms - event_ms
            
            log_by_analytic_type(analytic_type, msg.topic, event_ms, now_ms, payload_raw)
            
            status = f"TYPE: {analytic_type:10} | LATENCY: {latency_ms/1000:6.3f}s"
            print(f"[{now_str()}] {status}")

    except Exception as e:
        print(f"[{now_str()}] Processing Error: {e}")

# =======================
# Graceful Shutdown Logic
# =======================
def signal_handler(sig, frame):
    print(f"\n[{now_str()}] 🛑 Stopping Monitor...")
    print(f"📁 Session logs are saved in: {LOG_DIR}")
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

# =======================
# Main Execution
# =======================
client = mqtt.Client()
client.username_pw_set(username, password)
client.on_connect = on_connect
client.on_message = on_message

print(f"🚀 Initializing Analytic-Wise Performance Monitor...")
print(f"📁 Session Folder: ./{LOG_DIR}/")

try:
    client.connect(broker_address, port, keepalive=60)
    client.loop_forever()
except Exception as e:
    print(f"Could not connect to MQTT: {e}")