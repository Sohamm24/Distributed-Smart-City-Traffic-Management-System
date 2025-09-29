#client
import xmlrpc.client
import random
import time
import threading
from queue import Queue

server = xmlrpc.client.ServerProxy("http://127.0.0.1:8000/", allow_none=True)


def register_time_and_sync():
    """Register this client's time and trigger Berkeley synchronization"""
    print("🚗 FOUR-WAY VEHICLE CONTROLLER - REGULAR REQUESTS ONLY 🚙")
    print("🔥 GENERATES REGULAR SIGNAL REQUESTS (NO VIP)")
    print("⚡ REQUESTING ACCESS TO CHANGE SIGNALS (ONLY 1 GREEN AT A TIME)")
    print("👑 VIP requests now handled by manual_t6.py")
    print("📊 Shows current signal status array")

    while True:
        traffic_time = input("🕐 Enter Traffic Signal time (HH:MM:SS): ")
        try:
            hour, minute, second = map(int, traffic_time.split(':'))
            if 0 <= hour <= 23 and 0 <= minute <= 59 and 0 <= second <= 59:
                break
            else:
                print("❌ Invalid time values. Please use valid HH:MM:SS format.")
        except:
            print("❌ Invalid time format. Please use HH:MM:SS")

    print("🔗 Connecting to Signal Manipulator Server...")

    try:
        success = server.register_client_time("Traffic Signal", traffic_time)
        if success:
            print("✅ Traffic Signal time registered successfully!")
        else:
            print("❌ Failed to register time")
            return False

        print("⏳ Waiting for all clients to connect...")
        time.sleep(3)

        sync_time = server.berkeley_synchronization()
        if sync_time:
            print(f"\n🎯 FINAL SYNCHRONIZED TIME: {sync_time}")
            print("✅ All traffic systems are now synchronized!")
        else:
            print("⏳ Synchronization pending - waiting for all clients...")

        return True

    except Exception as e:
        print(f"❌ Error during time synchronization: {e}")
        return False


def display_signal_status():
    """Display current signal status array"""
    try:
        status = server.get_signal_status()
        print("📊 CURRENT SIGNAL STATUS:")
        print(f"   Traffic:     T1:{status['t1']} | T2:{status['t2']} | T3:{status['t3']} | T4:{status['t4']}")
        print(f"   Pedestrian:  P1:{status['p1']} | P2:{status['p2']} | P3:{status['p3']} | P4:{status['p4']}")
    except Exception as e:
        print(f"❌ Failed to get signal status: {e}")


def generate_signal_requests():
    """Generate 1-2 random signal requests (1, 2, 3, or 4)"""
    all_signals = [1, 2, 3, 4]
    num_requests = random.choice([1, 2])  # Randomly choose to make 1 or 2 requests

    if num_requests == 1:
        return [random.choice(all_signals)]
    else:
        # For 2 requests, ensure they're different signals
        selected = random.sample(all_signals, 2)
        return selected


def process_single_signal_request(signal_id, worker_id, results_queue):
    """Process a single signal request and put results in queue"""
    try:
        print(f"🔥 Worker {worker_id}: Requesting regular signal {signal_id}")
        success = server.signal_manipulator(signal_id)

        if not success:
            print(f"❌ Worker {worker_id}: Signal {signal_id} request was denied or failed")
            results_queue.put((worker_id, signal_id, False, []))
            return

        # Collect all messages for this request
        messages = []
        message_count = 0

        print(f"\n🚦 Worker {worker_id} - SIGNAL {signal_id} CHANGE SEQUENCE:")

        while True:
            msg = server.get_next_message()
            if msg is None:
                break
            message_count += 1
            messages.append(msg)
            print(f"🚗 Worker {worker_id}: {msg}")

        if message_count == 0:
            print(f"ℹ️ Worker {worker_id}: No signal changes were needed for signal {signal_id}.")
            messages.append(f"ℹ️ Signal {signal_id} was already active or no change needed")
        else:
            print(f"✅ Worker {worker_id}: Signal change to {signal_id} completed!")

        results_queue.put((worker_id, signal_id, True, messages))

    except Exception as e:
        print(f"❌ Worker {worker_id} error communicating with server: {e}")
        results_queue.put((worker_id, signal_id, False, [str(e)]))


def t_signal():
    """Control four-way traffic signals with regular requests only"""
    try:
        # Generate 1-2 random REGULAR signal requests
        requested_signals = generate_signal_requests()
        num_regular_requests = len(requested_signals)

        print(f"\n📍 REGULAR SIGNAL REQUESTS:")
        print(f"   🔥 Regular signals requested: {requested_signals} ({num_regular_requests} requests)")
        print(f"   ⚡ RULE: Only ONE signal can be GREEN at a time!")
        print(f"   👑 VIP requests handled separately by manual_t6.py")

        # Process all requests sequentially
        results_queue = Queue()

        print(f"\n⏱️ PROCESSING ALL REQUESTS:")
        print(f"   📋 Total requests: {len(requested_signals)} regular")

        # Process requests sequentially to avoid XML-RPC conflicts
        for i, signal_id in enumerate(requested_signals, 1):
            print(f"\n📍 PROCESSING REGULAR REQUEST #{i}:")
            print(f"   🎯 Regular Signal: {signal_id}")
            print(f"   🔄 Normal priority processing")

            # Process one request at a time
            worker_thread = threading.Thread(
                target=process_single_signal_request,
                args=(signal_id, f"T{i}", results_queue),
                name=f"SignalWorker-{signal_id}-REG"
            )
            worker_thread.start()
            worker_thread.join()  # Wait for this request to complete
            # Small delay between requests
            time.sleep(0.5)

        # Collect and display results
        print(f"\n📊 PROCESSING RESULTS:")
        regular_processed = 0

        while not results_queue.empty():
            worker_id, signal_id, success, messages = results_queue.get()

            if success:
                regular_processed += 1
                print(f"✅ {worker_id}: Regular signal {signal_id} processed successfully")
            else:
                print(f"❌ {worker_id}: Regular signal {signal_id} failed")

        print(f"\n✅ ALL REQUESTS PROCESSED!")
        print(f"   📍 Regular requests completed: {regular_processed}")
        print("🔒 Mutual exclusion maintained - all requests processed atomically")

    except Exception as e:
        print("❌ Error communicating with server:", e)


def display_status():
    """Display current synchronized time, active signal, and system status"""
    try:
        sync_time = server.get_synchronized_time()
        active_signal = server.get_active_signal()
        stats = server.get_system_stats()

        if sync_time:
            print(f"⏰ Current synchronized time: {sync_time}")
        if active_signal:
            print(f"🟢 Currently GREEN signal: {active_signal}")
            red_signals = [sig for sig in [1, 2, 3, 4] if sig != active_signal]
            print(f"🔴 Currently RED signals: {red_signals}")

        # Display system statistics
        if stats:
            print(f"📊 System Status:")
            print(f"   Total requests processed: {stats.get('total_requests_processed', 0)}")
            print(f"   VIP requests processed: {stats.get('vip_requests_processed', 0)}")
            print(f"   Pending requests: {stats.get('pending_requests', 0)}")

        # Display signal status array
        display_signal_status()

    except Exception as e:
        print(f"❌ Status check failed: {e}")


if __name__ == "__main__":
    if not register_time_and_sync():
        print("❌ Failed to initialize. Exiting...")
        exit(1)

    print("🚦 FOUR-WAY INTERSECTION - REGULAR SIGNAL CONTROLLER")
    print("🔒 Using Ricart-Agrawala Algorithm for Critical Section Access")
    print("📍 REGULAR REQUESTS ONLY: No VIP generation in this client")
    print("⚡ RULE: Only ONE signal can be GREEN at a time!")
    print("🎲 Regular signals: Always generated (1-2 requests)")
    print("👑 VIP vehicles: Handled by manual_t6.py")
    print("📊 Signal status array: Real-time updates from server")
    print("🔥 Processes requests sequentially to avoid conflicts")

    # Display initial status
    display_status()

    while True:
        try:
            t_signal()
            print(f"\n⏳ Waiting before next cycle (regular requests only)...\n")
            time.sleep(4)
        except KeyboardInterrupt:
            print("\n🛑 Four-way vehicle signal controller stopped manually.")
            break
        except Exception as e:
            print(f"❌ Connection error: {e}")
            print("🔄 Attempting to reconnect...")
            time.sleep(5)


#pede
import xmlrpc.client
import time

server = xmlrpc.client.ServerProxy("http://127.0.0.1:8000/", allow_none=True)


def register_time_and_sync():
    """Register this client's time and trigger Berkeley synchronization"""
    print("🚶‍♂️ FOUR-WAY PEDESTRIAN CONTROLLER - WITH SIGNAL STATUS ARRAY 🚶‍♀️")
    print("🚶‍♂️ MONITORING PEDESTRIAN CROSSINGS & SIGNAL STATUS")
    print("⚡ MONITORING PEDESTRIAN CROSSINGS (OPPOSITE TO VEHICLE SIGNALS)")
    print("🚨 VIP vehicles handled by manual_t7.py with HIGHER PRIORITY")
    print("👑 VIPs processed FIRST, then regular requests in same cycle")
    print("📊 Shows real-time signal status array (on request)")

    while True:
        pedestrian_time = input("🕑 Enter Pedestrian Signal time (HH:MM:SS): ")
        try:
            hour, minute, second = map(int, pedestrian_time.split(':'))
            if 0 <= hour <= 23 and 0 <= minute <= 59 and 0 <= second <= 59:
                break
            else:
                print("❌ Invalid time values. Please use valid HH:MM:SS format.")
        except:
            print("❌ Invalid time format. Please use HH:MM:SS")

    print("🔗 Connecting to Signal Manipulator Server...")

    try:
        success = server.register_client_time("Pedestrian Signal", pedestrian_time)
        if success:
            print("✅ Pedestrian Signal time registered successfully!")
        else:
            print("❌ Failed to register time")
            return False

        print("⏳ Waiting for Berkeley Algorithm synchronization...")
        time.sleep(2)

        sync_time = server.get_synchronized_time()
        if sync_time:
            print(f"\n🎯 FINAL SYNCHRONIZED TIME: {sync_time}")
            print("✅ All traffic systems are now synchronized!")
        else:
            print("⏳ Synchronization pending - waiting for all clients...")

        return True

    except Exception as e:
        print(f"❌ Error during time synchronization: {e}")
        return False


def display_signal_status():
    """Display current signal status array"""
    try:
        status = server.get_signal_status()
        print("📊 CURRENT SIGNAL STATUS:")
        print(f"   Traffic:     T1:{status['t1']} | T2:{status['t2']} | T3:{status['t3']} | T4:{status['t4']}")
        print(f"   Pedestrian:  P1:{status['p1']} | P2:{status['p2']} | P3:{status['p3']} | P4:{status['p4']}")
    except Exception as e:
        print(f"❌ Failed to get signal status: {e}")


def p_signal():
    """Monitor four-way pedestrian crossing signals with VIP awareness"""
    print("🚶‍♂️ Monitoring four-way pedestrian crossing signals...")
    print("🔄 Pedestrian signals change when vehicle signals change (mutual exclusion)")
    print("⚡ When vehicle signal X turns GREEN → Pedestrian crossing X turns RED")
    print("⚡ When vehicle signal X turns RED → Pedestrian crossing X turns GREEN")
    print("👑 VIP PRIORITY: Emergency vehicles cause immediate pedestrian signal changes!")
    print("🚨 VIP crossing = Pedestrians must IMMEDIATELY stop for emergency vehicles")
    print("🎯 KEY: Signal trying to turn GREEN = Pedestrian crossing turns RED")

    try:
        message_count = 0
        vip_alert_shown = False

        while True:
            msg = server.get_next_pedestrian_message()
            if msg is None:
                # Sleep briefly and check again, but don't print anything
                time.sleep(0.5)
                continue

            message_count += 1

            # Enhanced display for VIP-related messages - only show VIP was involved in processing
            if "VIP" in msg or "👑" in msg:
                if not vip_alert_shown:
                    print(f"\n🚨 VIP PRIORITY PROCESSING DETECTED!")
                    print(f"🚶‍♂️ VIP requests were processed with higher priority!")
                    vip_alert_shown = True

                # Remove VIP-specific content, show normal pedestrian messages
                clean_msg = msg.replace("VIP PRIORITY: ", "").replace("👑 VIP PRIORITY: ", "").replace(
                    "🚨 VIP PRIORITY: ", "").replace("🚶‍♂️ VIP PRIORITY: ", "").replace("🚶‍♀️ VIP PRIORITY: ", "")
                print(f"🚶‍♂️ PEDESTRIAN: {clean_msg}")

                # Reset VIP alert after processing VIP messages
                if "VIP" not in msg and "👑" not in msg:
                    vip_alert_shown = False
            else:
                print(f"🚶‍♂️ PEDESTRIAN: {msg}")
                vip_alert_shown = False

    except Exception as e:
        print("❌ Error communicating with server:", e)


def display_status():
    """Display current synchronized time, signal status, and VIP system status"""
    try:
        sync_time = server.get_synchronized_time()
        active_signal = server.get_active_signal()
        stats = server.get_system_stats()

        if sync_time:
            print(f"⏰ Current synchronized time: {sync_time}")
        if active_signal:
            print(f"🚗 Vehicle signal currently GREEN: {active_signal}")
            print(f"🚶‍♀️ Pedestrian crossing currently RED: {active_signal}")

            pedestrian_green = [sig for sig in [1, 2, 3, 4] if sig != active_signal]
            if pedestrian_green:
                print(f"🚶‍♂️ Pedestrian crossings currently GREEN: {pedestrian_green}")

        # Display VIP system status
        if stats:
            print(f"\n👑 VIP SYSTEM STATUS:")
            if stats.get('vip_processing', False):
                print(f"   🚨 VIP emergency processing ACTIVE - pedestrians be alert!")
            else:
                print(f"   ✅ VIP system monitoring - ready for emergency vehicles")

            vip_total = stats.get('vip_requests_processed', 0)
            total_requests = stats.get('total_requests_processed', 0)

            if vip_total > 0:
                print(f"   📊 VIP requests handled: {vip_total}/{total_requests}")
                print(f"   🚶‍♂️ Pedestrians have responded to {vip_total} VIP emergencies")

            if stats.get('vip_pending_requests', 0) > 0:
                print(f"   ⚠️ VIP requests pending: {stats['vip_pending_requests']}")
                print(f"   🚶‍♀️ Pedestrians should prepare for signal changes!")

        # Display signal status array
        display_signal_status()

    except Exception as e:
        print(f"❌ Status check failed: {e}")


if __name__ == "__main__":
    if not register_time_and_sync():
        print("❌ Failed to initialize. Exiting...")
        exit(1)
 
    print("🔗 Connected to VIP-Enhanced Four-Way Signal Manipulator Server")
    print("🔄 PEDESTRIAN SIGNAL LOGIC (Opposite to Vehicle Signals):")
    print("   🟢 When Vehicle Signal X is RED  → Pedestrian Crossing X is GREEN")
    print("   🔴 When Vehicle Signal X is GREEN → Pedestrian Crossing X is RED")
    print("👑 VIP EMERGENCY PRIORITY:")
    print("   🚨 VIP vehicles get immediate GREEN → Pedestrian crossing immediately RED")
    print("   ⚡ Faster signal changes for emergency vehicles")
    print("   🚶‍♂️ Pedestrians must respond quickly to VIP priority changes")
    print("🔒 Enhanced Ricart-Agrawala ensures coordinated signal changes")
    print("⚡ Only ONE vehicle signal GREEN at a time = THREE pedestrian crossings GREEN")
    print("🎲 VIP Generation: Manual control via manual_t7.py")
    print("📊 Signal Status Array: Shown at startup and on request")

    # Display status once at startup
    display_status()

    try:
        # Run the pedestrian signal controller
        p_signal()
    except KeyboardInterrupt:
        print("\n🛑 VIP-enhanced four-way pedestrian signal monitor stopped manually.")

        # Show final VIP statistics
        try:
            stats = server.get_system_stats()
            if stats and stats.get('vip_requests_processed', 0) > 0:
                print(f"\n📊 FINAL VIP STATISTICS:")
                print(f"   Total VIP emergencies handled: {stats['vip_requests_processed']}")
                print(f"   Pedestrian responses to VIP: {stats['vip_requests_processed']}")
                print(f"   🚶‍♂️ Thank you for responding to emergency vehicles!")
        except:
            pass

    except Exception as e:
        print(f"❌ Connection error: {e}")
        print("🔄 Retrying connection...")
        time.sleep(5)
