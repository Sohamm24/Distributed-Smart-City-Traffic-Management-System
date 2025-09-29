import xmlrpc.client
import random
import time

# Connect to Signal Manipulator
server = xmlrpc.client.ServerProxy("http://localhost:8000/", allow_none=True)

def signal_controller():
    active_pair = random.choice([12, 34])
    pair_to_turn_off = 34 if active_pair == 12 else 12

    print(f"\n✅ Active Junction: {active_pair}")
    print(f"🚦 Turning OFF Junction: {pair_to_turn_off}")

    # Initiate the sequence
    server.signal_manipulator(pair_to_turn_off)

    print("\n📩 Full Response (Vehicles + Pedestrians):")
    while True:
        msg = server.get_next_message()
        if msg is None:
            break
        print(msg)

if __name__ == "__main__":
    print("=" * 60)
    print("🚗 VEHICLE TRAFFIC SIGNAL CONTROLLER - CLIENT 🚙")
    print("=" * 60)
    print("📍 Connected to Signal Manipulator Server")
    print("🔄 Controls vehicle traffic signals at Junctions 12 and 34")
    print("=" * 60)

    try:
        while True:
            signal_controller()
            print("\n⏳ Waiting before next cycle...\n")
            time.sleep(2)
    except KeyboardInterrupt:
        print("\n🛑 Vehicle signal controller stopped manually.\n")
