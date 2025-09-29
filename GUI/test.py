# # import tkinter as tk
# # from tkinter import ttk
# # import threading
# # import time
# # import random
# # import rpyc
# # from rpyc.utils.server import ThreadedServer
# # import queue
# # from dataclasses import dataclass
# # from enum import Enum
# # from typing import Dict, List, Optional
# #
# #
# # class SignalState(Enum):
# #     RED = "red"
# #     YELLOW = "yellow"
# #     GREEN = "green"
# #
# #
# # class Direction(Enum):
# #     NORTH = "N"
# #     SOUTH = "S"
# #     EAST = "E"
# #     WEST = "W"
# #
# #
# # @dataclass
# # class Vehicle:
# #     id: str
# #     direction: Direction
# #     is_vip: bool = False
# #     arrival_time: float = 0
# #
# #
# # @dataclass
# # class Pedestrian:
# #     id: str
# #     crossing_direction: str  # "NS" or "EW"
# #     arrival_time: float = 0
# #
# #
# # class RicartAgrawalaNode:
# #     def __init__(self, node_id: int, total_nodes: int):
# #         self.node_id = node_id
# #         self.total_nodes = total_nodes
# #         self.clock = 0
# #         self.requesting = False
# #         self.in_critical_section = False
# #         self.request_timestamp = 0
# #         self.replies_received = 0
# #         self.deferred_replies = []
# #         self.pending_requests = queue.Queue()
# #
# #     def request_critical_section(self):
# #         """Request access to critical section (VIP lane)"""
# #         if self.requesting or self.in_critical_section:
# #             return False
# #
# #         self.clock += 1
# #         self.requesting = True
# #         self.request_timestamp = self.clock
# #         self.replies_received = 0
# #
# #         # In a real system, would send to other nodes
# #         # For simulation, we'll simulate replies
# #         self.simulate_replies()
# #         return True
# #
# #     def simulate_replies(self):
# #         """Simulate receiving replies from other nodes"""
# #         # In real implementation, would wait for actual replies
# #         threading.Timer(random.uniform(0.1, 0.5),
# #                         self.receive_all_replies).start()
# #
# #     def receive_all_replies(self):
# #         """Simulate receiving all replies"""
# #         self.replies_received = self.total_nodes - 1
# #         if self.replies_received >= self.total_nodes - 1 and self.requesting:
# #             self.enter_critical_section()
# #
# #     def enter_critical_section(self):
# #         """Enter critical section (VIP lane access)"""
# #         self.requesting = False
# #         self.in_critical_section = True
# #         print(f"[Ricart-Agrawala] Node {self.node_id} entered VIP lane")
# #
# #         # Stay in critical section for VIP processing time
# #         threading.Timer(2.0, self.exit_critical_section).start()
# #
# #     def exit_critical_section(self):
# #         """Exit critical section and send deferred replies"""
# #         self.in_critical_section = False
# #         self.clock += 1
# #
# #         # Send deferred replies
# #         for node_id in self.deferred_replies:
# #             print(f"[Ricart-Agrawala] Sending deferred reply to node {node_id}")
# #         self.deferred_replies.clear()
# #
# #         print(f"[Ricart-Agrawala] Node {self.node_id} exited VIP lane")
# #
# #
# # class TrafficControllerService(rpyc.Service):
# #     def __init__(self, controller_id: str, gui_callback=None):
# #         super().__init__()
# #         self.controller_id = controller_id
# #         self.gui_callback = gui_callback
# #         self.vehicle_queue = queue.Queue()
# #         self.pedestrian_queue = queue.Queue()
# #         self.current_signal = SignalState.RED
# #         self.pedestrian_signal = SignalState.RED
# #         self.is_vip_processing = False
# #
# #     def exposed_add_vehicle(self, vehicle_data):
# #         """Add vehicle to processing queue"""
# #         vehicle = Vehicle(**vehicle_data)
# #         self.vehicle_queue.put(vehicle)
# #         if self.gui_callback:
# #             self.gui_callback("vehicle_added", vehicle)
# #         return True
# #
# #     def exposed_add_pedestrian(self, pedestrian_data):
# #         """Add pedestrian to processing queue"""
# #         pedestrian = Pedestrian(**pedestrian_data)
# #         self.pedestrian_queue.put(pedestrian)
# #         if self.gui_callback:
# #             self.gui_callback("pedestrian_added", pedestrian)
# #         return True
# #
# #     def exposed_set_signal(self, signal_type, state):
# #         """Set traffic or pedestrian signal state"""
# #         if signal_type == "traffic":
# #             self.current_signal = SignalState(state)
# #         elif signal_type == "pedestrian":
# #             self.pedestrian_signal = SignalState(state)
# #
# #         if self.gui_callback:
# #             self.gui_callback("signal_changed",
# #                               {"type": signal_type, "state": state})
# #         return True
# #
# #     def exposed_process_vip(self, vip_data):
# #         """Process VIP vehicle using Ricart-Agrawala"""
# #         self.is_vip_processing = True
# #         if self.gui_callback:
# #             self.gui_callback("vip_processing", vip_data)
# #         return True
# #
# #     def exposed_get_status(self):
# #         """Get current controller status"""
# #         return {
# #             "controller_id": self.controller_id,
# #             "vehicle_queue_size": self.vehicle_queue.qsize(),
# #             "pedestrian_queue_size": self.pedestrian_queue.qsize(),
# #             "current_signal": self.current_signal.value,
# #             "pedestrian_signal": self.pedestrian_signal.value,
# #             "is_vip_processing": self.is_vip_processing
# #         }
# #
# #
# # class TrafficManagementGUI:
# #     def __init__(self):
# #         self.root = tk.Tk()
# #         self.root.title("Traffic Management System - 2-Way Junction")
# #         self.root.geometry("1200x800")
# #         self.root.configure(bg="#2c3e50")
# #
# #         # Traffic state
# #         self.traffic_signals = {
# #             Direction.NORTH: SignalState.RED,
# #             Direction.SOUTH: SignalState.RED,
# #             Direction.EAST: SignalState.GREEN,
# #             Direction.WEST: SignalState.GREEN
# #         }
# #         self.pedestrian_signals = {"NS": SignalState.RED, "EW": SignalState.RED}
# #
# #         # Vehicle and pedestrian tracking
# #         self.vehicles = {direction: [] for direction in Direction}
# #         self.pedestrians = {"NS": [], "EW": []}
# #         self.vip_vehicles = []
# #
# #         # RPC controllers
# #         self.controllers = {}
# #         self.zookeeper_conn = None
# #         self.ricart_agrawala = RicartAgrawalaNode(1,
# #                                                   4)  # Assuming 4 controllers
# #
# #         # Setup GUI
# #         self.setup_gui()
# #
# #         # Start background threads
# #         self.start_background_processes()
# #
# #         # Connect to Zookeeper and register controllers
# #         self.setup_rpc_connections()
# #
# #     def setup_gui(self):
# #         """Setup the GUI components"""
# #         # Title
# #         title_label = tk.Label(self.root, text="Traffic Management System",
# #                                font=("Arial", 20, "bold"), fg="white",
# #                                bg="#2c3e50")
# #         title_label.pack(pady=10)
# #
# #         # Main container
# #         main_frame = tk.Frame(self.root, bg="#2c3e50")
# #         main_frame.pack(expand=True, fill="both", padx=20, pady=10)
# #
# #         # Left panel - Junction view
# #         self.setup_junction_view(main_frame)
# #
# #         # Right panel - Control and status
# #         self.setup_control_panel(main_frame)
# #
# #     def setup_junction_view(self, parent):
# #         """Setup the traffic junction visualization"""
# #         junction_frame = tk.Frame(parent, bg="#34495e", relief="raised", bd=2)
# #         junction_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
# #
# #         tk.Label(junction_frame, text="Traffic Junction",
# #                  font=("Arial", 16, "bold"),
# #                  fg="white", bg="#34495e").pack(pady=10)
# #
# #         # Junction canvas
# #         self.junction_canvas = tk.Canvas(junction_frame, width=500, height=400,
# #                                          bg="gray20", highlightthickness=0)
# #         self.junction_canvas.pack(pady=20)
# #
# #         self.draw_junction()
# #
# #         # Traffic signal status
# #         signal_frame = tk.Frame(junction_frame, bg="#34495e")
# #         signal_frame.pack(pady=10)
# #
# #         tk.Label(signal_frame, text="Traffic Signals",
# #                  font=("Arial", 14, "bold"),
# #                  fg="white", bg="#34495e").pack()
# #
# #         self.signal_labels = {}
# #         for direction in Direction:
# #             frame = tk.Frame(signal_frame, bg="#34495e")
# #             frame.pack(side="left", padx=10)
# #
# #             tk.Label(frame, text=direction.value, font=("Arial", 10, "bold"),
# #                      fg="white", bg="#34495e").pack()
# #
# #             self.signal_labels[direction] = tk.Label(frame, text="●",
# #                                                      font=("Arial", 20),
# #                                                      fg="red", bg="#34495e")
# #             self.signal_labels[direction].pack()
# #
# #         # Pedestrian signals
# #         ped_frame = tk.Frame(junction_frame, bg="#34495e")
# #         ped_frame.pack(pady=10)
# #
# #         tk.Label(ped_frame, text="Pedestrian Signals",
# #                  font=("Arial", 14, "bold"),
# #                  fg="white", bg="#34495e").pack()
# #
# #         self.ped_signal_labels = {}
# #         for direction in ["NS", "EW"]:
# #             frame = tk.Frame(ped_frame, bg="#34495e")
# #             frame.pack(side="left", padx=20)
# #
# #             tk.Label(frame, text=direction, font=("Arial", 10, "bold"),
# #                      fg="white", bg="#34495e").pack()
# #
# #             self.ped_signal_labels[direction] = tk.Label(frame, text="●",
# #                                                          font=("Arial", 20),
# #                                                          fg="red", bg="#34495e")
# #             self.ped_signal_labels[direction].pack()
# #
# #     def setup_control_panel(self, parent):
# #         """Setup the control and status panel"""
# #         control_frame = tk.Frame(parent, bg="#34495e", relief="raised", bd=2)
# #         control_frame.pack(side="right", fill="y", padx=(10, 0))
# #
# #         tk.Label(control_frame, text="Control Panel",
# #                  font=("Arial", 16, "bold"),
# #                  fg="white", bg="#34495e").pack(pady=10)
# #
# #         # VIP Vehicle section
# #         vip_frame = tk.LabelFrame(control_frame, text="VIP Vehicles",
# #                                   font=("Arial", 12, "bold"), fg="white",
# #                                   bg="#34495e")
# #         vip_frame.pack(fill="x", padx=10, pady=5)
# #
# #         self.vip_listbox = tk.Listbox(vip_frame, height=5, bg="#2c3e50",
# #                                       fg="white",
# #                                       selectbackground="#e74c3c")
# #         self.vip_listbox.pack(fill="x", padx=5, pady=5)
# #
# #         # Vehicle queues
# #         queue_frame = tk.LabelFrame(control_frame, text="Vehicle Queues",
# #                                     font=("Arial", 12, "bold"), fg="white",
# #                                     bg="#34495e")
# #         queue_frame.pack(fill="x", padx=10, pady=5)
# #
# #         self.queue_labels = {}
# #         for direction in Direction:
# #             frame = tk.Frame(queue_frame, bg="#34495e")
# #             frame.pack(fill="x", padx=5, pady=2)
# #
# #             tk.Label(frame, text=f"{direction.value}:", font=("Arial", 10),
# #                      fg="white", bg="#34495e").pack(side="left")
# #
# #             self.queue_labels[direction] = tk.Label(frame, text="0",
# #                                                     font=("Arial", 10),
# #                                                     fg="yellow", bg="#34495e")
# #             self.queue_labels[direction].pack(side="right")
# #
# #         # Pedestrian queues
# #         ped_queue_frame = tk.LabelFrame(control_frame, text="Pedestrian Queues",
# #                                         font=("Arial", 12, "bold"), fg="white",
# #                                         bg="#34495e")
# #         ped_queue_frame.pack(fill="x", padx=10, pady=5)
# #
# #         self.ped_queue_labels = {}
# #         for direction in ["NS", "EW"]:
# #             frame = tk.Frame(ped_queue_frame, bg="#34495e")
# #             frame.pack(fill="x", padx=5, pady=2)
# #
# #             tk.Label(frame, text=f"{direction}:", font=("Arial", 10),
# #                      fg="white", bg="#34495e").pack(side="left")
# #
# #             self.ped_queue_labels[direction] = tk.Label(frame, text="0",
# #                                                         font=("Arial", 10),
# #                                                         fg="yellow",
# #                                                         bg="#34495e")
# #             self.ped_queue_labels[direction].pack(side="right")
# #
# #         # System status
# #         status_frame = tk.LabelFrame(control_frame, text="System Status",
# #                                      font=("Arial", 12, "bold"), fg="white",
# #                                      bg="#34495e")
# #         status_frame.pack(fill="both", expand=True, padx=10, pady=5)
# #
# #         self.status_text = tk.Text(status_frame, height=10, bg="#2c3e50",
# #                                    fg="white",
# #                                    font=("Courier", 9))
# #         self.status_text.pack(fill="both", expand=True, padx=5, pady=5)
# #
# #         scrollbar = tk.Scrollbar(status_frame, command=self.status_text.yview)
# #         scrollbar.pack(side="right", fill="y")
# #         self.status_text.config(yscrollcommand=scrollbar.set)
# #
# #     def draw_junction(self):
# #         """Draw the traffic junction on canvas"""
# #         canvas = self.junction_canvas
# #         canvas.delete("all")
# #
# #         # Draw roads
# #         # Horizontal road
# #         canvas.create_rectangle(50, 150, 450, 250, fill="gray30",
# #                                 outline="white")
# #         # Vertical road
# #         canvas.create_rectangle(200, 50, 300, 350, fill="gray30",
# #                                 outline="white")
# #
# #         # Draw lane markings
# #         # Horizontal lanes
# #         for x in range(60, 440, 20):
# #             canvas.create_line(x, 200, x + 10, 200, fill="yellow", width=2)
# #
# #         # Vertical lanes
# #         for y in range(60, 340, 20):
# #             canvas.create_line(250, y, 250, y + 10, fill="yellow", width=2)
# #
# #         # Draw traffic lights
# #         light_positions = {
# #             Direction.NORTH: (240, 140),
# #             Direction.SOUTH: (260, 260),
# #             Direction.EAST: (310, 190),
# #             Direction.WEST: (190, 210)
# #         }
# #
# #         for direction, (x, y) in light_positions.items():
# #             color = self.get_signal_color(self.traffic_signals[direction])
# #             canvas.create_oval(x - 8, y - 8, x + 8, y + 8, fill=color,
# #                                outline="black", width=2)
# #
# #         # Draw vehicles
# #         self.draw_vehicles()
# #
# #         # Draw pedestrians
# #         self.draw_pedestrians()
# #
# #     def draw_vehicles(self):
# #         """Draw vehicles on the junction"""
# #         canvas = self.junction_canvas
# #
# #         vehicle_positions = {
# #             Direction.NORTH: [(230, 100), (240, 80), (250, 60)],
# #             Direction.SOUTH: [(270, 300), (260, 320), (250, 340)],
# #             Direction.EAST: [(350, 180), (370, 190), (390, 200)],
# #             Direction.WEST: [(150, 220), (130, 210), (110, 200)]
# #         }
# #
# #
# #
# #         for direction, positions in vehicle_positions.items():
# #             # vehicles = self.vehicles[direction][:len(positions)]
# #             all_vehicles = self.vehicles[direction] + [v for v in
# #                                                        self.vip_vehicles if
# #                                                        v.direction == direction]
# #             vehicles = all_vehicles[:len(positions)]
# #
# #
# #             for i, vehicle in enumerate(vehicles):
# #                 # print(vehicles)
# #                 x, y = positions[i]
# #                 color = "white" if vehicle.is_vip else "blue"
# #                 canvas.create_rectangle(x - 8, y - 12, x + 8, y + 12,
# #                                         fill=color, outline="black")
# #                 if vehicle.is_vip:
# #                     canvas.create_text(x, y, text="VIP",
# #                                        font=("Arial", 6, "bold"), fill="black")
# #
# #     def draw_pedestrians(self):
# #         """Draw pedestrians waiting to cross"""
# #         canvas = self.junction_canvas
# #
# #         # NS pedestrians
# #         ns_peds = self.pedestrians["NS"][:3]
# #         for i, ped in enumerate(ns_peds):
# #             x, y = 180 + i * 10, 300
# #             canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="orange",
# #                                outline="black")
# #
# #         # EW pedestrians
# #         ew_peds = self.pedestrians["EW"][:3]
# #         for i, ped in enumerate(ew_peds):
# #             x, y = 350, 160 + i * 10
# #             canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="orange",
# #                                outline="black")
# #
# #     def get_signal_color(self, signal_state):
# #         """Get color for signal state"""
# #         color_map = {
# #             SignalState.RED: "red",
# #             SignalState.YELLOW: "yellow",
# #             SignalState.GREEN: "green"
# #         }
# #         return color_map.get(signal_state, "red")
# #
# #     def setup_rpc_connections(self):
# #         """Setup RPC connections to Zookeeper and controllers"""
# #         try:
# #             # Connect to Zookeeper
# #             self.zookeeper_conn = rpyc.connect("localhost", 18850)
# #             self.log_status("Connected to Zookeeper")
# #
# #             # Start controllers on different ports
# #             controller_ports = [18851, 18852, 18853, 18854]
# #             controller_names = ["TrafficSignal", "PedestrianSignal",
# #                                 "VIPController", "QueueManager"]
# #
# #             for i, (port, name) in enumerate(
# #                     zip(controller_ports, controller_names)):
# #                 self.start_controller(name, port)
# #
# #         except Exception as e:
# #             self.log_status(f"Failed to connect to Zookeeper: {e}")
# #
# #     def start_controller(self, controller_id, port):
# #         """Start a controller service"""
# #
# #         def run_controller():
# #             try:
# #                 service = TrafficControllerService(controller_id,
# #                                                    self.controller_callback)
# #                 server = ThreadedServer(service, port=port, protocol_config={
# #                     "allow_public_attrs": True})
# #
# #                 # Register with Zookeeper
# #                 if self.zookeeper_conn:
# #                     self.zookeeper_conn.root.register_controller(
# #                         controller_id, "localhost", port, 0
# #                     )
# #
# #                 self.log_status(
# #                     f"Started controller {controller_id} on port {port}")
# #                 server.start()
# #
# #             except Exception as e:
# #                 self.log_status(
# #                     f"Failed to start controller {controller_id}: {e}")
# #
# #         thread = threading.Thread(target=run_controller, daemon=True)
# #         thread.start()
# #
# #     def controller_callback(self, event_type, data):
# #         """Handle callbacks from controllers"""
# #         if event_type == "vehicle_added":
# #             self.root.after(0, lambda: self.handle_vehicle_added(data))
# #         elif event_type == "pedestrian_added":
# #             self.root.after(0, lambda: self.handle_pedestrian_added(data))
# #         elif event_type == "signal_changed":
# #             self.root.after(0, lambda: self.handle_signal_changed(data))
# #         elif event_type == "vip_processing":
# #             self.root.after(0, lambda: self.handle_vip_processing(data))
# #
# #     def handle_vehicle_added(self, vehicle):
# #         """Handle vehicle added to queue"""
# #         if vehicle.is_vip:
# #             self.vip_vehicles.append(vehicle)
# #             self.vip_listbox.insert(tk.END,
# #                                     f"VIP-{vehicle.id} ({vehicle.direction.value})")
# #             self.process_vip_vehicle(vehicle)
# #         else:
# #             self.vehicles[vehicle.direction].append(vehicle)
# #
# #         self.update_displays()
# #
# #     def handle_pedestrian_added(self, pedestrian):
# #         """Handle pedestrian added to queue"""
# #         self.pedestrians[pedestrian.crossing_direction].append(pedestrian)
# #         self.update_displays()
# #
# #     def handle_signal_changed(self, data):
# #         """Handle signal state change"""
# #         signal_type = data["type"]
# #         state = SignalState(data["state"])
# #
# #         if signal_type == "traffic":
# #             # Update traffic signals (simplified logic)
# #             for direction in Direction:
# #                 self.traffic_signals[direction] = state
# #         elif signal_type == "pedestrian":
# #             # Update pedestrian signals
# #             for direction in ["NS", "EW"]:
# #                 self.pedestrian_signals[direction] = state
# #
# #         self.update_displays()
# #
# #     def handle_vip_processing(self, vip_data):
# #         """Handle VIP vehicle processing"""
# #         self.log_status(f"Processing VIP vehicle: {vip_data}")
# #
# #     def process_vip_vehicle(self, vip_vehicle):
# #         """Process VIP vehicle using Ricart-Agrawala algorithm"""
# #
# #         def process():
# #             if self.ricart_agrawala.request_critical_section():
# #                 self.log_status(
# #                     f"VIP vehicle {vip_vehicle.id} requesting priority access")
# #                 # The critical section entry is handled in RicartAgrawalaNode
# #
# #                 # After processing, remove from VIP queue
# #                 time.sleep(3)  # Simulate processing time
# #                 if vip_vehicle in self.vip_vehicles:
# #                     self.vip_vehicles.remove(vip_vehicle)
# #                     self.root.after(0, self.update_vip_display)
# #
# #         threading.Thread(target=process, daemon=True).start()
# #
# #     def start_background_processes(self):
# #         """Start background processes for traffic management"""
# #         # Traffic signal controller
# #         threading.Thread(target=self.traffic_signal_controller,
# #                          daemon=True).start()
# #
# #         # Pedestrian signal controller
# #         threading.Thread(target=self.pedestrian_signal_controller,
# #                          daemon=True).start()
# #
# #         # Vehicle and pedestrian generator
# #         threading.Thread(target=self.generate_traffic, daemon=True).start()
# #
# #         # Display updater
# #         threading.Thread(target=self.update_display_loop, daemon=True).start()
# #
# #     def traffic_signal_controller(self):
# #         """Control traffic signals"""
# #         while True:
# #             try:
# #                 # Simple 2-way traffic control
# #                 # EW green, NS red
# #                 self.traffic_signals[Direction.EAST] = SignalState.GREEN
# #                 self.traffic_signals[Direction.WEST] = SignalState.GREEN
# #                 self.traffic_signals[Direction.NORTH] = SignalState.RED
# #                 self.traffic_signals[Direction.SOUTH] = SignalState.RED
# #
# #                 time.sleep(15)  # Green for 15 seconds
# #
# #                 # Yellow transition
# #                 self.traffic_signals[Direction.EAST] = SignalState.YELLOW
# #                 self.traffic_signals[Direction.WEST] = SignalState.YELLOW
# #                 time.sleep(3)
# #
# #                 # NS green, EW red
# #                 self.traffic_signals[Direction.NORTH] = SignalState.GREEN
# #                 self.traffic_signals[Direction.SOUTH] = SignalState.GREEN
# #                 self.traffic_signals[Direction.EAST] = SignalState.RED
# #                 self.traffic_signals[Direction.WEST] = SignalState.RED
# #
# #                 time.sleep(15)  # Green for 15 seconds
# #
# #                 # Yellow transition
# #                 self.traffic_signals[Direction.NORTH] = SignalState.YELLOW
# #                 self.traffic_signals[Direction.SOUTH] = SignalState.YELLOW
# #                 time.sleep(3)
# #
# #             except Exception as e:
# #                 self.log_status(f"Traffic signal error: {e}")
# #
# #     def pedestrian_signal_controller(self):
# #         """Control pedestrian signals"""
# #         while True:
# #             try:
# #                 # Pedestrian signals complement traffic signals
# #                 if (self.traffic_signals[Direction.NORTH] == SignalState.RED and
# #                         self.traffic_signals[
# #                             Direction.SOUTH] == SignalState.RED):
# #                     self.pedestrian_signals["NS"] = SignalState.GREEN
# #                 else:
# #                     self.pedestrian_signals["NS"] = SignalState.RED
# #
# #                 if (self.traffic_signals[Direction.EAST] == SignalState.RED and
# #                         self.traffic_signals[
# #                             Direction.WEST] == SignalState.RED):
# #                     self.pedestrian_signals["EW"] = SignalState.GREEN
# #                 else:
# #                     self.pedestrian_signals["EW"] = SignalState.RED
# #
# #                 time.sleep(1)
# #
# #             except Exception as e:
# #                 self.log_status(f"Pedestrian signal error: {e}")
# #
# #     def generate_traffic(self):
# #         """Generate random vehicles and pedestrians"""
# #         vehicle_id = 0
# #         pedestrian_id = 0
# #
# #         while True:
# #             try:
# #                 # Generate vehicles
# #                 if random.random() < 0.7:  # 70% chance
# #                     vehicle_id += 1
# #                     direction = random.choice(list(Direction))
# #                     is_vip = random.random() < 0.5  # 10% VIP chance
# #                     print(f"Generated vehicle {vehicle_id}: is_vip = {is_vip}")
# #
# #                     vehicle = Vehicle(
# #                         id=str(vehicle_id),
# #                         direction=direction,
# #                         is_vip=is_vip,
# #                         arrival_time=time.time()
# #                     )
# #
# #                     if is_vip:
# #                         self.vip_vehicles.append(vehicle)
# #                         self.root.after(0, self.update_vip_display)
# #                         self.process_vip_vehicle(vehicle)
# #                     else:
# #                         self.vehicles[direction].append(vehicle)
# #
# #                 # Generate pedestrians
# #                 if random.random() < 0.3:  # 30% chance
# #                     pedestrian_id += 1
# #                     crossing_direction = random.choice(["NS", "EW"])
# #
# #                     pedestrian = Pedestrian(
# #                         id=str(pedestrian_id),
# #                         crossing_direction=crossing_direction,
# #                         arrival_time=time.time()
# #                     )
# #
# #                     self.pedestrians[crossing_direction].append(pedestrian)
# #
# #                 time.sleep(random.uniform(1, 4))  # Random arrival interval
# #
# #             except Exception as e:
# #                 self.log_status(f"Traffic generation error: {e}")
# #
# #     def update_display_loop(self):
# #         """Update display periodically"""
# #         while True:
# #             try:
# #                 self.root.after(0, self.update_displays)
# #                 time.sleep(0.5)
# #             except Exception as e:
# #                 self.log_status(f"Display update error: {e}")
# #
# #     def update_displays(self):
# #         """Update all GUI displays"""
# #         try:
# #             # Update traffic signals
# #             for direction in Direction:
# #                 color = self.get_signal_color(self.traffic_signals[direction])
# #                 self.signal_labels[direction].config(fg=color)
# #
# #             # Update pedestrian signals
# #             for direction in ["NS", "EW"]:
# #                 color = self.get_signal_color(
# #                     self.pedestrian_signals[direction])
# #                 self.ped_signal_labels[direction].config(fg=color)
# #
# #             # Update vehicle queues
# #             for direction in Direction:
# #                 count = len(self.vehicles[direction])
# #                 self.queue_labels[direction].config(text=str(count))
# #
# #             # Update pedestrian queues
# #             for direction in ["NS", "EW"]:
# #                 count = len(self.pedestrians[direction])
# #                 self.ped_queue_labels[direction].config(text=str(count))
# #
# #             # Update junction display
# #             self.draw_junction()
# #
# #             # Process vehicles through intersection
# #             self.process_traffic()
# #
# #         except Exception as e:
# #             self.log_status(f"Display update error: {e}")
# #
# #     def update_vip_display(self):
# #         """Update VIP vehicle display"""
# #         self.vip_listbox.delete(0, tk.END)
# #         for vehicle in self.vip_vehicles:
# #             self.vip_listbox.insert(tk.END,
# #                                     f"VIP-{vehicle.id} ({vehicle.direction.value})")
# #
# #     def process_traffic(self):
# #         """Process vehicles and pedestrians through intersection"""
# #         # Process vehicles based on traffic signals
# #         for direction in Direction:
# #             if (self.traffic_signals[direction] == SignalState.GREEN and
# #                     len(self.vehicles[direction]) > 0):
# #                 # Remove processed vehicle
# #                 self.vehicles[direction].pop(0)
# #
# #         # Process pedestrians based on pedestrian signals
# #         for direction in ["NS", "EW"]:
# #             if (self.pedestrian_signals[direction] == SignalState.GREEN and
# #                     len(self.pedestrians[direction]) > 0):
# #                 # Remove processed pedestrian
# #                 self.pedestrians[direction].pop(0)
# #
# #     def log_status(self, message):
# #         """Log status message"""
# #
# #         def update_log():
# #             timestamp = time.strftime("%H:%M:%S")
# #             log_message = f"[{timestamp}] {message}\n"
# #             self.status_text.insert(tk.END, log_message)
# #             self.status_text.see(tk.END)
# #
# #             # Keep only last 100 lines
# #             lines = self.status_text.get("1.0", tk.END).split("\n")
# #             if len(lines) > 100:
# #                 self.status_text.delete("1.0", f"{len(lines) - 100}.0")
# #
# #         try:
# #             self.root.after(0, update_log)
# #         except:
# #             print(f"[{time.strftime('%H:%M:%S')}] {message}")
# #
# #     def run(self):
# #         """Start the GUI"""
# #         self.log_status("Traffic Management System started")
# #         self.log_status("Generating random traffic...")
# #         self.root.mainloop()
# #
# #
# # if __name__ == "__main__":
# #     app = TrafficManagementGUI()
# #     app.run()
#
#
# import tkinter as tk
# from tkinter import ttk
# import threading
# import time
# import random
# import rpyc
# from rpyc.utils.server import ThreadedServer
# import queue
# from dataclasses import dataclass
# from enum import Enum
# from typing import Dict, List, Optional
# import math
#
#
# class SignalState(Enum):
#     RED = "red"
#     YELLOW = "yellow"
#     GREEN = "green"
#
#
# class Direction(Enum):
#     NORTH = "N"
#     SOUTH = "S"
#     EAST = "E"
#     WEST = "W"
#
#
# @dataclass
# class Vehicle:
#     id: str
#     direction: Direction
#     is_vip: bool = False
#     arrival_time: float = 0
#     x: float = 0
#     y: float = 0
#     target_x: float = 0
#     target_y: float = 0
#     is_moving: bool = False
#     lane: int = 0  # 0 or 1 for two-way roads
#
#
# @dataclass
# class Pedestrian:
#     id: str
#     crossing_direction: str  # "NS" or "EW"
#     arrival_time: float = 0
#
#
# class RicartAgrawalaNode:
#     def __init__(self, node_id: int, total_nodes: int):
#         self.node_id = node_id
#         self.total_nodes = total_nodes
#         self.clock = 0
#         self.requesting = False
#         self.in_critical_section = False
#         self.request_timestamp = 0
#         self.replies_received = 0
#         self.deferred_replies = []
#         self.pending_requests = queue.Queue()
#         self.vip_override_callback = None
#
#     def set_vip_callback(self, callback):
#         """Set callback for VIP signal override"""
#         self.vip_override_callback = callback
#
#     def request_critical_section(self, vip_direction):
#         """Request access to critical section (VIP lane)"""
#         if self.requesting or self.in_critical_section:
#             return False
#
#         self.clock += 1
#         self.requesting = True
#         self.request_timestamp = self.clock
#         self.replies_received = 0
#         self.vip_direction = vip_direction
#
#         # Simulate replies from other nodes
#         self.simulate_replies()
#         return True
#
#     def simulate_replies(self):
#         """Simulate receiving replies from other nodes"""
#         threading.Timer(random.uniform(0.1, 0.5),
#                         self.receive_all_replies).start()
#
#     def receive_all_replies(self):
#         """Simulate receiving all replies"""
#         self.replies_received = self.total_nodes - 1
#         if self.replies_received >= self.total_nodes - 1 and self.requesting:
#             self.enter_critical_section()
#
#     def enter_critical_section(self):
#         """Enter critical section (VIP lane access)"""
#         self.requesting = False
#         self.in_critical_section = True
#         print(
#             f"[Ricart-Agrawala] Node {self.node_id} entered VIP lane for {self.vip_direction}")
#
#         # Override signals for VIP
#         if self.vip_override_callback:
#             self.vip_override_callback(self.vip_direction, True)
#
#         # Stay in critical section for VIP processing time
#         threading.Timer(4.0, self.exit_critical_section).start()
#
#     def exit_critical_section(self):
#         """Exit critical section and restore normal signals"""
#         self.in_critical_section = False
#         self.clock += 1
#
#         # Restore normal signal operation
#         if self.vip_override_callback:
#             self.vip_override_callback(self.vip_direction, False)
#
#         # Send deferred replies
#         for node_id in self.deferred_replies:
#             print(f"[Ricart-Agrawala] Sending deferred reply to node {node_id}")
#         self.deferred_replies.clear()
#
#         print(f"[Ricart-Agrawala] Node {self.node_id} exited VIP lane")
#
#
# class TrafficControllerService(rpyc.Service):
#     def __init__(self, controller_id: str, gui_callback=None):
#         super().__init__()
#         self.controller_id = controller_id
#         self.gui_callback = gui_callback
#         self.vehicle_queue = queue.Queue()
#         self.pedestrian_queue = queue.Queue()
#         self.current_signal = SignalState.RED
#         self.pedestrian_signal = SignalState.RED
#         self.is_vip_processing = False
#
#     def exposed_add_vehicle(self, vehicle_data):
#         """Add vehicle to processing queue"""
#         vehicle = Vehicle(**vehicle_data)
#         self.vehicle_queue.put(vehicle)
#         if self.gui_callback:
#             self.gui_callback("vehicle_added", vehicle)
#         return True
#
#     def exposed_add_pedestrian(self, pedestrian_data):
#         """Add pedestrian to processing queue"""
#         pedestrian = Pedestrian(**pedestrian_data)
#         self.pedestrian_queue.put(pedestrian)
#         if self.gui_callback:
#             self.gui_callback("pedestrian_added", pedestrian)
#         return True
#
#     def exposed_set_signal(self, signal_type, state):
#         """Set traffic or pedestrian signal state"""
#         if signal_type == "traffic":
#             self.current_signal = SignalState(state)
#         elif signal_type == "pedestrian":
#             self.pedestrian_signal = SignalState(state)
#
#         if self.gui_callback:
#             self.gui_callback("signal_changed",
#                               {"type": signal_type, "state": state})
#         return True
#
#     def exposed_process_vip(self, vip_data):
#         """Process VIP vehicle using Ricart-Agrawala"""
#         self.is_vip_processing = True
#         if self.gui_callback:
#             self.gui_callback("vip_processing", vip_data)
#         return True
#
#     def exposed_get_status(self):
#         """Get current controller status"""
#         return {
#             "controller_id": self.controller_id,
#             "vehicle_queue_size": self.vehicle_queue.qsize(),
#             "pedestrian_queue_size": self.pedestrian_queue.qsize(),
#             "current_signal": self.current_signal.value,
#             "pedestrian_signal": self.pedestrian_signal.value,
#             "is_vip_processing": self.is_vip_processing
#         }
#
#
# class TrafficManagementGUI:
#     def __init__(self):
#         self.root = tk.Tk()
#         self.root.title(
#             "Traffic Management System - 2-Way Junction with Moving Cars")
#         self.root.geometry("1400x900")
#         self.root.configure(bg="#2c3e50")
#
#         # Traffic state
#         self.traffic_signals = {
#             Direction.NORTH: SignalState.RED,
#             Direction.SOUTH: SignalState.RED,
#             Direction.EAST: SignalState.GREEN,
#             Direction.WEST: SignalState.GREEN
#         }
#         self.pedestrian_signals = {"NS": SignalState.RED, "EW": SignalState.RED}
#
#         # Signal timing control
#         self.normal_signal_control = True
#         self.vip_override_active = False
#         self.vip_override_direction = None
#
#         # Vehicle and pedestrian tracking with lanes
#         self.vehicles = {
#             Direction.NORTH: [[], []],  # Two lanes per direction
#             Direction.SOUTH: [[], []],
#             Direction.EAST: [[], []],
#             Direction.WEST: [[], []]
#         }
#         self.pedestrians = {"NS": [], "EW": []}
#         self.vip_vehicles = []
#         self.moving_vehicles = []  # Vehicles currently moving through intersection
#
#         # RPC controllers
#         self.controllers = {}
#         self.zookeeper_conn = None
#         self.ricart_agrawala = RicartAgrawalaNode(1, 4)
#         self.ricart_agrawala.set_vip_callback(self.handle_vip_signal_override)
#
#         # Animation control
#         self.animation_running = True
#
#         # Setup GUI
#         self.setup_gui()
#
#         # Start background threads
#         self.start_background_processes()
#
#         # Start animation loop
#         self.start_animation_loop()
#
#         # Connect to RPC (simplified for this demo)
#         # self.setup_rpc_connections()
#
#     def setup_gui(self):
#         """Setup the GUI components"""
#         # Title
#         title_label = tk.Label(self.root,
#                                text="Enhanced Traffic Management System - Moving Cars & VIP Override",
#                                font=("Arial", 18, "bold"), fg="white",
#                                bg="#2c3e50")
#         title_label.pack(pady=10)
#
#         # Main container
#         main_frame = tk.Frame(self.root, bg="#2c3e50")
#         main_frame.pack(expand=True, fill="both", padx=20, pady=10)
#
#         # Left panel - Junction view
#         self.setup_junction_view(main_frame)
#
#         # Right panel - Control and status
#         self.setup_control_panel(main_frame)
#
#     def setup_junction_view(self, parent):
#         """Setup the traffic junction visualization"""
#         junction_frame = tk.Frame(parent, bg="#34495e", relief="raised", bd=2)
#         junction_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
#
#         tk.Label(junction_frame, text="Traffic Junction - Two-Way Roads",
#                  font=("Arial", 16, "bold"),
#                  fg="white", bg="#34495e").pack(pady=10)
#
#         # Junction canvas
#         self.junction_canvas = tk.Canvas(junction_frame, width=600, height=500,
#                                          bg="gray20", highlightthickness=0)
#         self.junction_canvas.pack(pady=20)
#
#         # Traffic signal status
#         signal_frame = tk.Frame(junction_frame, bg="#34495e")
#         signal_frame.pack(pady=10)
#
#         tk.Label(signal_frame, text="Traffic Signals",
#                  font=("Arial", 14, "bold"),
#                  fg="white", bg="#34495e").pack()
#
#         self.signal_labels = {}
#         signal_positions = [
#             (Direction.NORTH, "↑ NORTH"),
#             (Direction.SOUTH, "↓ SOUTH"),
#             (Direction.EAST, "→ EAST"),
#             (Direction.WEST, "← WEST")
#         ]
#
#         signals_grid = tk.Frame(signal_frame, bg="#34495e")
#         signals_grid.pack()
#
#         for i, (direction, label) in enumerate(signal_positions):
#             frame = tk.Frame(signals_grid, bg="#34495e")
#             frame.grid(row=i // 2, column=i % 2, padx=10, pady=5)
#
#             tk.Label(frame, text=label, font=("Arial", 10, "bold"),
#                      fg="white", bg="#34495e").pack()
#
#             self.signal_labels[direction] = tk.Label(frame, text="●",
#                                                      font=("Arial", 24),
#                                                      fg="red", bg="#34495e")
#             self.signal_labels[direction].pack()
#
#         # VIP Override indicator
#         vip_frame = tk.Frame(junction_frame, bg="#34495e")
#         vip_frame.pack(pady=10)
#
#         tk.Label(vip_frame, text="VIP Override Status",
#                  font=("Arial", 14, "bold"),
#                  fg="white", bg="#34495e").pack()
#
#         self.vip_status_label = tk.Label(vip_frame, text="NORMAL OPERATION",
#                                          font=("Arial", 12, "bold"), fg="green",
#                                          bg="#34495e")
#         self.vip_status_label.pack()
#
#     def setup_control_panel(self, parent):
#         """Setup the control and status panel"""
#         control_frame = tk.Frame(parent, bg="#34495e", relief="raised", bd=2)
#         control_frame.pack(side="right", fill="y", padx=(10, 0))
#
#         tk.Label(control_frame, text="Control Panel",
#                  font=("Arial", 16, "bold"),
#                  fg="white", bg="#34495e").pack(pady=10)
#
#         # VIP Vehicle section
#         vip_frame = tk.LabelFrame(control_frame, text="VIP Vehicles",
#                                   font=("Arial", 12, "bold"), fg="white",
#                                   bg="#34495e")
#         vip_frame.pack(fill="x", padx=10, pady=5)
#
#         self.vip_listbox = tk.Listbox(vip_frame, height=5, bg="#2c3e50",
#                                       fg="white",
#                                       selectbackground="#e74c3c")
#         self.vip_listbox.pack(fill="x", padx=5, pady=5)
#
#         # Manual VIP button for testing
#         test_vip_btn = tk.Button(vip_frame, text="Generate Test VIP (North)",
#                                  command=self.generate_test_vip, bg="#e74c3c",
#                                  fg="white")
#         test_vip_btn.pack(pady=5)
#
#         # Vehicle queues with lanes
#         queue_frame = tk.LabelFrame(control_frame,
#                                     text="Vehicle Queues (Lane 0 | Lane 1)",
#                                     font=("Arial", 12, "bold"), fg="white",
#                                     bg="#34495e")
#         queue_frame.pack(fill="x", padx=10, pady=5)
#
#         self.queue_labels = {}
#         for direction in Direction:
#             frame = tk.Frame(queue_frame, bg="#34495e")
#             frame.pack(fill="x", padx=5, pady=2)
#
#             tk.Label(frame, text=f"{direction.value}:",
#                      font=("Arial", 10, "bold"),
#                      fg="white", bg="#34495e").pack(side="left")
#
#             self.queue_labels[direction] = tk.Label(frame, text="0 | 0",
#                                                     font=("Arial", 10),
#                                                     fg="yellow", bg="#34495e")
#             self.queue_labels[direction].pack(side="right")
#
#         # System status
#         status_frame = tk.LabelFrame(control_frame, text="System Status",
#                                      font=("Arial", 12, "bold"), fg="white",
#                                      bg="#34495e")
#         status_frame.pack(fill="both", expand=True, padx=10, pady=5)
#
#         self.status_text = tk.Text(status_frame, height=15, bg="#2c3e50",
#                                    fg="white",
#                                    font=("Courier", 9))
#         self.status_text.pack(fill="both", expand=True, padx=5, pady=5)
#
#         scrollbar = tk.Scrollbar(status_frame, command=self.status_text.yview)
#         scrollbar.pack(side="right", fill="y")
#         self.status_text.config(yscrollcommand=scrollbar.set)
#
#     def get_vehicle_spawn_positions(self):
#         """Get spawn positions for vehicles in both lanes"""
#         return {
#             Direction.NORTH: [(250, 50, 275, 150), (295, 50, 295, 150)],
#             # Lane 0, Lane 1
#             Direction.SOUTH: [(295, 450, 295, 350), (250, 450, 275, 350)],
#             # Lane 0, Lane 1
#             Direction.EAST: [(500, 225, 450, 225), (500, 245, 450, 245)],
#             # Lane 0, Lane 1
#             Direction.WEST: [(50, 245, 150, 245), (50, 225, 150, 225)]
#             # Lane 0, Lane 1
#         }
#
#     def get_exit_positions(self):
#         """Get exit positions after crossing intersection"""
#         return {
#             Direction.NORTH: [(275, 450), (295, 450)],  # Exit south
#             Direction.SOUTH: [(295, 50), (275, 50)],  # Exit north
#             Direction.EAST: [(50, 225), (50, 245)],  # Exit west
#             Direction.WEST: [(550, 245), (550, 225)]  # Exit east
#         }
#
#     def draw_junction(self):
#         """Draw the traffic junction on canvas"""
#         canvas = self.junction_canvas
#         canvas.delete("all")
#
#         # Draw roads with two lanes each
#         # Horizontal road
#         canvas.create_rectangle(50, 200, 550, 270, fill="gray30",
#                                 outline="white", width=2)
#         # Vertical road
#         canvas.create_rectangle(250, 50, 320, 450, fill="gray30",
#                                 outline="white", width=2)
#
#         # Draw lane dividers
#         # Horizontal lane divider
#         for x in range(60, 540, 15):
#             canvas.create_line(x, 235, x + 8, 235, fill="yellow", width=2)
#
#         # Vertical lane divider
#         for y in range(60, 440, 15):
#             canvas.create_line(285, y, 285, y + 8, fill="yellow", width=2)
#
#         # Draw intersection area
#         canvas.create_rectangle(250, 200, 320, 270, fill="gray25",
#                                 outline="yellow", width=2)
#
#         # Draw traffic lights at intersection corners
#         light_positions = {
#             Direction.NORTH: (240, 190),
#             Direction.SOUTH: (330, 280),
#             Direction.EAST: (330, 190),
#             Direction.WEST: (240, 280)
#         }
#
#         for direction, (x, y) in light_positions.items():
#             color = self.get_signal_color(self.traffic_signals[direction])
#             # Draw light background
#             canvas.create_rectangle(x - 12, y - 12, x + 12, y + 12,
#                                     fill="black", outline="white")
#             # Draw light
#             canvas.create_oval(x - 8, y - 8, x + 8, y + 8, fill=color,
#                                outline="black", width=2)
#
#             # Add direction arrows
#             arrow_text = {"N": "↑", "S": "↓", "E": "→", "W": "←"}
#             canvas.create_text(x, y - 20, text=arrow_text[direction.value],
#                                font=("Arial", 12, "bold"), fill="white")
#
#         # Draw vehicles
#         self.draw_vehicles()
#
#         # Draw pedestrians
#         self.draw_pedestrians()
#
#     def draw_vehicles(self):
#         """Draw vehicles on the junction including moving ones"""
#         canvas = self.junction_canvas
#         spawn_positions = self.get_vehicle_spawn_positions()
#
#         # Draw queued vehicles
#         for direction in Direction:
#             for lane in [0, 1]:
#                 vehicles_in_lane = self.vehicles[direction][lane]
#                 if vehicles_in_lane:
#                     start_x, start_y, _, _ = spawn_positions[direction][lane]
#
#                     for i, vehicle in enumerate(vehicles_in_lane[
#                                                 :5]):  # Show max 5 vehicles per lane
#                         # Calculate position based on queue position
#                         if direction in [Direction.NORTH, Direction.SOUTH]:
#                             offset = 25 * i
#                             if direction == Direction.NORTH:
#                                 x, y = start_x, start_y - offset
#                             else:
#                                 x, y = start_x, start_y + offset
#                         else:  # EAST or WEST
#                             offset = 25 * i
#                             if direction == Direction.EAST:
#                                 x, y = start_x + offset, start_y
#                             else:
#                                 x, y = start_x - offset, start_y
#
#                         # Draw vehicle
#                         color = "gold" if vehicle.is_vip else "lightblue"
#                         canvas.create_rectangle(x - 10, y - 8, x + 10, y + 8,
#                                                 fill=color, outline="black",
#                                                 width=2)
#
#                         if vehicle.is_vip:
#                             canvas.create_text(x, y, text="VIP",
#                                                font=("Arial", 8, "bold"),
#                                                fill="black")
#
#                         # Show vehicle ID
#                         canvas.create_text(x, y - 15, text=f"ID:{vehicle.id}",
#                                            font=("Arial", 6), fill="white")
#
#         # Draw moving vehicles
#         for vehicle in self.moving_vehicles:
#             color = "gold" if vehicle.is_vip else "lightblue"
#             canvas.create_rectangle(vehicle.x - 10, vehicle.y - 8,
#                                     vehicle.x + 10, vehicle.y + 8,
#                                     fill=color, outline="black", width=2)
#             if vehicle.is_vip:
#                 canvas.create_text(vehicle.x, vehicle.y, text="VIP",
#                                    font=("Arial", 8, "bold"), fill="black")
#
#     def draw_pedestrians(self):
#         """Draw pedestrians waiting to cross"""
#         canvas = self.junction_canvas
#
#         # NS pedestrians
#         ns_peds = self.pedestrians["NS"][:3]
#         for i, ped in enumerate(ns_peds):
#             x, y = 200 + i * 15, 350
#             canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill="orange",
#                                outline="black")
#             canvas.create_text(x, y - 15, text=f"P{ped.id}", font=("Arial", 8),
#                                fill="white")
#
#         # EW pedestrians
#         ew_peds = self.pedestrians["EW"][:3]
#         for i, ped in enumerate(ew_peds):
#             x, y = 400, 180 + i * 15
#             canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill="orange",
#                                outline="black")
#             canvas.create_text(x + 15, y, text=f"P{ped.id}", font=("Arial", 8),
#                                fill="white")
#
#     def get_signal_color(self, signal_state):
#         """Get color for signal state"""
#         color_map = {
#             SignalState.RED: "red",
#             SignalState.YELLOW: "yellow",
#             SignalState.GREEN: "lime"
#         }
#         return color_map.get(signal_state, "red")
#
#     def handle_vip_signal_override(self, vip_direction, is_entering):
#         """Handle VIP signal override from Ricart-Agrawala"""
#         if is_entering:
#             self.log_status(
#                 f"VIP SIGNAL OVERRIDE: {vip_direction.value} direction getting priority")
#             self.vip_override_active = True
#             self.vip_override_direction = vip_direction
#             self.normal_signal_control = False
#
#             # Set VIP direction to green, others to red
#             for direction in Direction:
#                 if direction == vip_direction or self.get_opposite_direction(
#                         direction) == vip_direction:
#                     self.traffic_signals[direction] = SignalState.GREEN
#                 else:
#                     self.traffic_signals[direction] = SignalState.RED
#
#             # Update VIP status display
#             self.vip_status_label.config(
#                 text=f"VIP OVERRIDE - {vip_direction.value} PRIORITY",
#                 fg="red")
#         else:
#             self.log_status(
#                 "VIP override ended - returning to normal signal control")
#             self.vip_override_active = False
#             self.vip_override_direction = None
#             self.normal_signal_control = True
#
#             # Update VIP status display
#             self.vip_status_label.config(text="NORMAL OPERATION", fg="green")
#
#     def get_opposite_direction(self, direction):
#         """Get opposite direction for two-way roads"""
#         opposites = {
#             Direction.NORTH: Direction.SOUTH,
#             Direction.SOUTH: Direction.NORTH,
#             Direction.EAST: Direction.WEST,
#             Direction.WEST: Direction.EAST
#         }
#         return opposites.get(direction)
#
#     def generate_test_vip(self):
#         """Generate a test VIP vehicle for demonstration"""
#         vehicle_id = f"VIP{random.randint(1000, 9999)}"
#         direction = Direction.NORTH
#
#         vehicle = Vehicle(
#             id=vehicle_id,
#             direction=direction,
#             is_vip=True,
#             arrival_time=time.time(),
#             lane=0
#         )
#
#         self.handle_vehicle_added(vehicle)
#
#     def start_background_processes(self):
#         """Start background processes for traffic management"""
#         # Traffic signal controller
#         threading.Thread(target=self.traffic_signal_controller,
#                          daemon=True).start()
#
#         # Pedestrian signal controller
#         threading.Thread(target=self.pedestrian_signal_controller,
#                          daemon=True).start()
#
#         # Vehicle and pedestrian generator
#         threading.Thread(target=self.generate_traffic, daemon=True).start()
#
#         # Vehicle movement processor
#         threading.Thread(target=self.process_vehicle_movement,
#                          daemon=True).start()
#
#     def start_animation_loop(self):
#         """Start the animation loop"""
#
#         def animate():
#             if self.animation_running:
#                 self.update_displays()
#                 self.root.after(100, animate)  # 10 FPS
#
#         animate()
#
#     def traffic_signal_controller(self):
#         """Control traffic signals with VIP override capability"""
#         while True:
#             try:
#                 if self.normal_signal_control and not self.vip_override_active:
#                     # Normal 2-way traffic control
#                     # EW green, NS red
#                     self.traffic_signals[Direction.EAST] = SignalState.GREEN
#                     self.traffic_signals[Direction.WEST] = SignalState.GREEN
#                     self.traffic_signals[Direction.NORTH] = SignalState.RED
#                     self.traffic_signals[Direction.SOUTH] = SignalState.RED
#
#                     time.sleep(12)  # Green for 12 seconds
#
#                     if not self.vip_override_active:
#                         # Yellow transition
#                         self.traffic_signals[
#                             Direction.EAST] = SignalState.YELLOW
#                         self.traffic_signals[
#                             Direction.WEST] = SignalState.YELLOW
#                         time.sleep(3)
#
#                     if not self.vip_override_active:
#                         # NS green, EW red
#                         self.traffic_signals[
#                             Direction.NORTH] = SignalState.GREEN
#                         self.traffic_signals[
#                             Direction.SOUTH] = SignalState.GREEN
#                         self.traffic_signals[Direction.EAST] = SignalState.RED
#                         self.traffic_signals[Direction.WEST] = SignalState.RED
#
#                         time.sleep(12)  # Green for 12 seconds
#
#                     if not self.vip_override_active:
#                         # Yellow transition
#                         self.traffic_signals[
#                             Direction.NORTH] = SignalState.YELLOW
#                         self.traffic_signals[
#                             Direction.SOUTH] = SignalState.YELLOW
#                         time.sleep(3)
#                 else:
#                     # VIP override is active, wait
#                     time.sleep(1)
#
#             except Exception as e:
#                 self.log_status(f"Traffic signal error: {e}")
#
#     def pedestrian_signal_controller(self):
#         """Control pedestrian signals"""
#         while True:
#             try:
#                 if not self.vip_override_active:
#                     # Pedestrian signals complement traffic signals
#                     if (self.traffic_signals[
#                         Direction.NORTH] == SignalState.RED and
#                             self.traffic_signals[
#                                 Direction.SOUTH] == SignalState.RED):
#                         self.pedestrian_signals["NS"] = SignalState.GREEN
#                     else:
#                         self.pedestrian_signals["NS"] = SignalState.RED
#
#                     if (self.traffic_signals[
#                         Direction.EAST] == SignalState.RED and
#                             self.traffic_signals[
#                                 Direction.WEST] == SignalState.RED):
#                         self.pedestrian_signals["EW"] = SignalState.GREEN
#                     else:
#                         self.pedestrian_signals["EW"] = SignalState.RED
#                 else:
#                     # During VIP override, no pedestrian crossing
#                     self.pedestrian_signals["NS"] = SignalState.RED
#                     self.pedestrian_signals["EW"] = SignalState.RED
#
#                 time.sleep(1)
#
#             except Exception as e:
#                 self.log_status(f"Pedestrian signal error: {e}")
#
#     def generate_traffic(self):
#         """Generate random vehicles and pedestrians"""
#         vehicle_id = 0
#         pedestrian_id = 0
#
#         while True:
#             try:
#                 # Generate vehicles
#                 if random.random() < 0.4:  # 40% chance
#                     vehicle_id += 1
#                     direction = random.choice(list(Direction))
#                     lane = random.choice([0, 1])  # Random lane
#                     is_vip = random.random() < 0.15  # 15% VIP chance
#
#                     vehicle = Vehicle(
#                         id=str(vehicle_id),
#                         direction=direction,
#                         is_vip=is_vip,
#                         arrival_time=time.time(),
#                         lane=lane
#                     )
#
#                     self.handle_vehicle_added(vehicle)
#
#                 # Generate pedestrians
#                 if random.random() < 0.2:  # 20% chance
#                     pedestrian_id += 1
#                     crossing_direction = random.choice(["NS", "EW"])
#
#                     pedestrian = Pedestrian(
#                         id=str(pedestrian_id),
#                         crossing_direction=crossing_direction,
#                         arrival_time=time.time()
#                     )
#
#                     self.pedestrians[crossing_direction].append(pedestrian)
#
#                 time.sleep(random.uniform(2, 5))  # Random arrival interval
#
#             except Exception as e:
#                 self.log_status(f"Traffic generation error: {e}")
#
#     def handle_vehicle_added(self, vehicle):
#         """Handle vehicle added to queue"""
#         if vehicle.is_vip:
#             self.vip_vehicles.append(vehicle)
#             self.vehicles[vehicle.direction][vehicle.lane].append(vehicle)
#             self.update_vip_display()
#             self.process_vip_vehicle(vehicle)
#             self.log_status(
#                 f"VIP Vehicle {vehicle.id} arrived from {vehicle.direction.value} (Lane {vehicle.lane})")
#         else:
#             self.vehicles[vehicle.direction][vehicle.lane].append(vehicle)
#             self.log_status(
#                 f"Regular Vehicle {vehicle.id} arrived from {vehicle.direction.value} (Lane {vehicle.lane})")
#
#     def process_vip_vehicle(self, vip_vehicle):
#         """Process VIP vehicle using Ricart-Agrawala algorithm"""
#
#         def process():
#             if self.ricart_agrawala.request_critical_section(
#                     vip_vehicle.direction):
#                 self.log_status(
#                     f"VIP vehicle {vip_vehicle.id} requesting priority access")
#                 # The critical section entry is handled in RicartAgrawalaNode
#
#                 # After processing, remove from VIP queue
#                 time.sleep(6)  # Total VIP processing time
#                 if vip_vehicle in self.vip_vehicles:
#                     self.vip_vehicles.remove(vip_vehicle)
#                     self.root.after(0, self.update_vip_display)
#
#         threading.Thread(target=process, daemon=True).start()
#
#     def process_vehicle_movement(self):
#         """Process vehicle movement through intersection"""
#         while True:
#             try:
#                 # Check each direction for vehicles that can move
#                 for direction in Direction:
#                     if self.traffic_signals[direction] == SignalState.GREEN:
#                         for lane in [0, 1]:
#                             if len(self.vehicles[direction][lane]) > 0:
#                                 vehicle = self.vehicles[direction][lane].pop(0)
#                                 self.start_vehicle_movement(vehicle)
#
#                 time.sleep(1)  # Check every second
#
#             except Exception as e:
#                 self.log_status(f"Vehicle movement error: {e}")
#
#     def start_vehicle_movement(self, vehicle):
#         """Start moving a vehicle through the intersection"""
#         spawn_positions = self.get_vehicle_spawn_positions()
#         exit_positions = self.get_exit_positions()
#
#         # Set initial position
#         start_x, start_y, inter_x, inter_y = spawn_positions[vehicle.direction][
#             vehicle.lane]
#         exit_x, exit_y = exit_positions[vehicle.direction][vehicle.lane]
#
#         vehicle.x = inter_x  # Start at intersection entry
#         vehicle.y = inter_y
#         vehicle.target_x = exit_x
#         vehicle.target_y = exit_y
#         vehicle.is_moving = True
#
#         self.moving_vehicles.append(vehicle)
#         self.log_status(
#             f"Vehicle {vehicle.id} started moving through intersection")
#
#         # Start movement animation
#         threading.Thread(target=self.animate_vehicle, args=(vehicle,),
#                          daemon=True).start()
#
#     def animate_vehicle(self, vehicle):
#         """Animate vehicle movement"""
#         speed = 3  # pixels per frame
#
#         while vehicle.is_moving:
#             try:
#                 # Calculate direction vector
#                 dx = vehicle.target_x - vehicle.x
#                 dy = vehicle.target_y - vehicle.y
#                 distance = math.sqrt(dx * dx + dy * dy)
#
#                 if distance < speed:
#                     # Reached destination
#                     vehicle.x = vehicle.target_x
#                     vehicle.y = vehicle.target_y
#                     vehicle.is_moving = False
#
#                     # Remove from moving vehicles
#                     if vehicle in self.moving_vehicles:
#                         self.moving_vehicles.remove(vehicle)
#
#                     self.log_status(
#                         f"Vehicle {vehicle.id} completed intersection crossing")
#                     break
#                 else:
#                     # Move towards target
#                     vehicle.x += (dx / distance) * speed
#                     vehicle.y += (dy / distance) * speed
#
#                 time.sleep(0.1)  # Animation frame rate
#
#             except Exception as e:
#                 self.log_status(f"Vehicle animation error: {e}")
#                 break
#
#     def update_displays(self):
#         """Update all GUI displays"""
#         try:
#             # Update traffic signals
#             for direction in Direction:
#                 color = self.get_signal_color(self.traffic_signals[direction])
#                 self.signal_labels[direction].config(fg=color)
#
#             # Update vehicle queues
#             for direction in Direction:
#                 lane0_count = len(self.vehicles[direction][0])
#                 lane1_count = len(self.vehicles[direction][1])
#                 self.queue_labels[direction].config(
#                     text=f"{lane0_count} | {lane1_count}")
#
#             # Update junction display
#             self.draw_junction()
#
#             # Process pedestrians through intersection
#             self.process_pedestrians()
#
#         except Exception as e:
#             self.log_status(f"Display update error: {e}")
#
#     def update_vip_display(self):
#         """Update VIP vehicle display"""
#         self.vip_listbox.delete(0, tk.END)
#         for vehicle in self.vip_vehicles:
#             status = "MOVING" if vehicle in self.moving_vehicles else "WAITING"
#             self.vip_listbox.insert(tk.END,
#                                     f"VIP-{vehicle.id} ({vehicle.direction.value}-L{vehicle.lane}) [{status}]")
#
#     def process_pedestrians(self):
#         """Process pedestrians through intersection"""
#         # Process pedestrians based on pedestrian signals
#         for direction in ["NS", "EW"]:
#             if (self.pedestrian_signals[direction] == SignalState.GREEN and
#                     len(self.pedestrians[direction]) > 0):
#                 # Remove processed pedestrian
#                 ped = self.pedestrians[direction].pop(0)
#                 self.log_status(
#                     f"Pedestrian {ped.id} crossed intersection ({direction})")
#
#     def log_status(self, message):
#         """Log status message"""
#
#         def update_log():
#             timestamp = time.strftime("%H:%M:%S")
#             log_message = f"[{timestamp}] {message}\n"
#             self.status_text.insert(tk.END, log_message)
#             self.status_text.see(tk.END)
#
#             # Keep only last 50 lines
#             lines = self.status_text.get("1.0", tk.END).split("\n")
#             if len(lines) > 50:
#                 self.status_text.delete("1.0", f"{len(lines) - 50}.0")
#
#         try:
#             self.root.after(0, update_log)
#         except:
#             print(f"[{time.strftime('%H:%M:%S')}] {message}")
#
#     def run(self):
#         """Start the GUI"""
#         self.log_status("Enhanced Traffic Management System started")
#         self.log_status(
#             "Features: VIP Signal Override, Moving Cars, Two-Way Roads")
#         self.log_status(
#             "Click 'Generate Test VIP' to see VIP override in action")
#         self.log_status("Generating random traffic...")
#         self.root.mainloop()
#
#
# if __name__ == "__main__":
#     app = TrafficManagementGUI()
#     app.run()


import tkinter as tk
from tkinter import ttk
import threading
import time
import random
import rpyc
from rpyc.utils.server import ThreadedServer
import queue
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional
import math


class SignalState(Enum):
    RED = "red"
    YELLOW = "yellow"
    GREEN = "green"
    BLINKING = "orange"


class Direction(Enum):
    NORTH = "N"
    SOUTH = "S"
    EAST = "E"
    WEST = "W"


@dataclass
class Vehicle:
    id: str
    direction: Direction
    is_vip: bool = False
    arrival_time: float = 0
    x: float = 0
    y: float = 0
    target_x: float = 0
    target_y: float = 0
    is_moving: bool = False
    is_stopped: bool = False
    lane: int = 0
    distance_to_intersection: float = 0


@dataclass
class Pedestrian:
    id: str
    crossing_direction: str  # "NS" or "EW"
    arrival_time: float = 0
    x: float = 0
    y: float = 0
    is_waiting: bool = True


class RicartAgrawalaNode:
    def __init__(self, node_id: int, total_nodes: int):
        self.node_id = node_id
        self.total_nodes = total_nodes
        self.clock = 0
        self.requesting = False
        self.in_critical_section = False
        self.request_timestamp = 0
        self.replies_received = 0
        self.deferred_replies = []
        self.pending_requests = queue.Queue()
        self.vip_override_callback = None

    def set_vip_callback(self, callback):
        self.vip_override_callback = callback

    def request_critical_section(self, vip_vehicle):
        if self.requesting or self.in_critical_section:
            return False

        self.clock += 1
        self.requesting = True
        self.request_timestamp = self.clock
        self.replies_received = 0
        self.vip_vehicle = vip_vehicle

        self.simulate_replies()
        return True

    def simulate_replies(self):
        threading.Timer(random.uniform(0.1, 0.3),
                        self.receive_all_replies).start()

    def receive_all_replies(self):
        self.replies_received = self.total_nodes - 1
        if self.replies_received >= self.total_nodes - 1 and self.requesting:
            self.enter_critical_section()

    def enter_critical_section(self):
        self.requesting = False
        self.in_critical_section = True

        if self.vip_override_callback:
            self.vip_override_callback(self.vip_vehicle, True)

        # Keep VIP override active until vehicle crosses
        threading.Timer(8.0, self.exit_critical_section).start()

    def exit_critical_section(self):
        self.in_critical_section = False
        self.clock += 1

        if self.vip_override_callback:
            self.vip_override_callback(self.vip_vehicle, False)

        self.deferred_replies.clear()


class TrafficManagementGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(
            "Enhanced Traffic Management System - Complete Implementation")
        self.root.geometry("1600x1000")
        self.root.configure(bg="#2c3e50")

        # Traffic state
        self.traffic_signals = {
            Direction.NORTH: SignalState.RED,
            Direction.SOUTH: SignalState.RED,
            Direction.EAST: SignalState.GREEN,
            Direction.WEST: SignalState.GREEN
        }
        self.pedestrian_signals = {"NS": SignalState.RED, "EW": SignalState.RED}

        # Control state
        self.normal_signal_control = True
        self.vip_override_active = False
        self.vip_override_direction = None
        self.manual_override_active = False
        self.manual_override_timer = 0
        self.signal_transition_state = "normal"  # "normal", "to_yellow", "to_red"

        # Vehicle and pedestrian tracking
        self.vehicles = {
            Direction.NORTH: [[], []],
            Direction.SOUTH: [[], []],
            Direction.EAST: [[], []],
            Direction.WEST: [[], []]
        }
        self.pedestrians = {"NS": [], "EW": []}
        self.vip_vehicles = []
        self.moving_vehicles = []

        # VIP distance tracking
        self.vip_distances = {}

        # RPC and algorithm setup
        self.ricart_agrawala = RicartAgrawalaNode(1, 4)
        self.ricart_agrawala.set_vip_callback(self.handle_vip_signal_override)

        # Animation control
        self.animation_running = True
        self.blink_state = False

        self.setup_gui()
        self.start_background_processes()
        self.start_animation_loop()

    def setup_gui(self):
        title_label = tk.Label(self.root,
                               text="Enhanced Traffic Management System - Complete Implementation",
                               font=("Arial", 18, "bold"), fg="white",
                               bg="#2c3e50")
        title_label.pack(pady=10)

        main_frame = tk.Frame(self.root, bg="#2c3e50")
        main_frame.pack(expand=True, fill="both", padx=20, pady=10)

        self.setup_junction_view(main_frame)
        self.setup_control_panel(main_frame)

    def setup_junction_view(self, parent):
        junction_frame = tk.Frame(parent, bg="#34495e", relief="raised", bd=2)
        junction_frame.pack(side="left", fill="both", expand=True, )

        tk.Label(junction_frame, text="Traffic Junction - Enhanced View",
                 font=("Arial", 16, "bold"), fg="white", bg="#34495e").pack(
            pady=10)

        self.junction_canvas = tk.Canvas(junction_frame, width=700, height=530,
                                         bg="gray20", highlightthickness=0)
        self.junction_canvas.pack(pady=20)

        # Traffic signal status (restored from commented code)
        signal_frame = tk.Frame(junction_frame, bg="#34495e")
        signal_frame.pack(pady=10)

        tk.Label(signal_frame, text="Traffic Signals",
                 font=("Arial", 14, "bold"),
                 fg="white", bg="#34495e").pack()

        self.signal_labels = {}
        signal_positions = [
            (Direction.NORTH, "↑ NORTH"),
            (Direction.SOUTH, "↓ SOUTH"),
            (Direction.EAST, "→ EAST"),
            (Direction.WEST, "← WEST")
        ]

        # Remove "Traffic Signals" title label
        # signal_frame title is removed to save space

        # Combine traffic, pedestrian signals, and VIP label horizontally
        bottom_container = tk.Frame(junction_frame, bg="#34495e")
        bottom_container.pack(fill='x', pady=5)

        # Traffic signals container
        signals_grid = tk.Frame(bottom_container, bg="#34495e")
        signals_grid.pack(side='left', padx=10)

        for direction, label in signal_positions:
            frame = tk.Frame(signals_grid, bg="#34495e",
                             width=110, height=50)  # Wider frame
            frame.pack(side='left', padx=5, pady=2)
            frame.pack_propagate(
                False)  # Optional, can be left True if you want auto-fit

            tk.Label(frame, text=label, font=("Arial", 10, "bold"),
                     fg="white", bg="#34495e").pack()

            self.signal_labels[direction] = tk.Label(frame, text="●",
                                                     font=("Arial", 20),
                                                     fg="red", bg="#34495e")
            self.signal_labels[direction].pack()

        # Pedestrian signals container
        ped_frame = tk.Frame(bottom_container, bg="#34495e")
        ped_frame.pack(side='left', padx=20)

        container_frame = tk.Frame(ped_frame, bg="#34495e")
        container_frame.pack()

        self.ped_signal_labels = {}
        for direction in ["NS", "EW"]:
            frame = tk.Frame(container_frame, bg="#34495e", width=50)
            frame.pack(side="left", padx=10)

            tk.Label(frame, text=direction, font=("Arial", 9, "bold"),
                     fg="white", bg="#34495e").pack()

            self.ped_signal_labels[direction] = tk.Label(frame, text="●",
                                                         font=("Arial", 18),
                                                         fg="red", bg="#34495e")
            self.ped_signal_labels[direction].pack()

        # VIP override status label container
        vip_frame = tk.Frame(bottom_container, bg="#34495e")
        vip_frame.pack(side='left', padx=20)

        self.vip_status_label = tk.Label(vip_frame, text="NORMAL OPERATION",
                                         font=("Arial", 12, "bold"), fg="green",
                                         bg="#34495e")
        self.vip_status_label.pack()

    def setup_control_panel(self, parent):
        control_frame = tk.Frame(parent, bg="#34495e", relief="raised", bd=2)
        control_frame.pack(side="right", fill="y", padx=(10, 0))

        tk.Label(control_frame, text="Control Panel",
                 font=("Arial", 16, "bold"),
                 fg="white", bg="#34495e").pack(pady=10)

        # Manual Controls
        manual_frame = tk.LabelFrame(control_frame, text="Manual Controls",
                                     font=("Arial", 12, "bold"), fg="white",
                                     bg="#34495e")
        manual_frame.pack(fill="x", padx=10, pady=5)

        # Traffic signal controls
        traffic_control_frame = tk.Frame(manual_frame, bg="#34495e")
        traffic_control_frame.pack(fill="x", pady=5)

        tk.Label(traffic_control_frame, text="Traffic Signals:", fg="white",
                 bg="#34495e").pack()

        signal_buttons_frame = tk.Frame(traffic_control_frame, bg="#34495e")
        signal_buttons_frame.pack()

        tk.Button(signal_buttons_frame, text="NS Green",
                  command=lambda: self.manual_signal_control("NS"),
                  bg="#27ae60", fg="white", width=8).pack(side="left", padx=2)
        tk.Button(signal_buttons_frame, text="EW Green",
                  command=lambda: self.manual_signal_control("EW"),
                  bg="#27ae60", fg="white", width=8).pack(side="left", padx=2)

        # Timer control
        timer_frame = tk.Frame(manual_frame, bg="#34495e")
        timer_frame.pack(fill="x", pady=5)

        tk.Label(timer_frame, text="Duration (sec):", fg="white",
                 bg="#34495e").pack(side="left")
        self.timer_entry = tk.Entry(timer_frame, width=5)
        self.timer_entry.pack(side="left", padx=5)
        self.timer_entry.insert(0, "15")

        # Pedestrian controls
        ped_control_frame = tk.Frame(manual_frame, bg="#34495e")
        ped_control_frame.pack(fill="x", pady=5)

        tk.Label(ped_control_frame, text="Pedestrian Signals:", fg="white",
                 bg="#34495e").pack()

        ped_buttons_frame = tk.Frame(ped_control_frame, bg="#34495e")
        ped_buttons_frame.pack()

        tk.Button(ped_buttons_frame, text="NS Cross",
                  command=lambda: self.manual_pedestrian_control("NS"),
                  bg="#f39c12", fg="white", width=8).pack(side="left", padx=2)
        tk.Button(ped_buttons_frame, text="EW Cross",
                  command=lambda: self.manual_pedestrian_control("EW"),
                  bg="#f39c12", fg="white", width=8).pack(side="left", padx=2)

        # VIP Controls
        vip_frame = tk.LabelFrame(control_frame, text="VIP Controls",
                                  font=("Arial", 12, "bold"), fg="white",
                                  bg="#34495e")
        vip_frame.pack(fill="x", padx=10, pady=5)

        vip_buttons_frame = tk.Frame(vip_frame, bg="#34495e")
        vip_buttons_frame.pack()

        tk.Button(vip_buttons_frame, text="VIP North",
                  command=lambda: self.generate_test_vip(Direction.NORTH),
                  bg="#e74c3c", fg="white", width=10).pack(side="left", padx=2)
        tk.Button(vip_buttons_frame, text="VIP South",
                  command=lambda: self.generate_test_vip(Direction.SOUTH),
                  bg="#e74c3c", fg="white", width=10).pack(side="left", padx=2)
        tk.Button(vip_buttons_frame, text="VIP East",
                  command=lambda: self.generate_test_vip(Direction.EAST),
                  bg="#e74c3c", fg="white", width=10).pack(side="left", padx=2)
        tk.Button(vip_buttons_frame, text="VIP West",
                  command=lambda: self.generate_test_vip(Direction.WEST),
                  bg="#e74c3c", fg="white", width=10).pack(side="left", padx=2)

        # VIP Vehicle List
        self.vip_listbox = tk.Listbox(vip_frame, height=4, bg="#2c3e50",
                                      fg="white",
                                      selectbackground="#e74c3c")
        self.vip_listbox.pack(fill="x", padx=5, pady=5)

        # Vehicle queues
        queue_frame = tk.LabelFrame(control_frame,
                                    text="Vehicle Queues (Lane 0 | Lane 1)",
                                    font=("Arial", 12, "bold"), fg="white",
                                    bg="#34495e")
        queue_frame.pack(fill="x", padx=10, pady=5)

        self.queue_labels = {}
        for direction in Direction:
            frame = tk.Frame(queue_frame, bg="#34495e")
            frame.pack(fill="x", padx=5, pady=2)

            tk.Label(frame, text=f"{direction.value}:",
                     font=("Arial", 10, "bold"),
                     fg="white", bg="#34495e").pack(side="left")

            self.queue_labels[direction] = tk.Label(frame, text="0 | 0",
                                                    font=("Arial", 10),
                                                    fg="yellow", bg="#34495e")
            self.queue_labels[direction].pack(side="right")

        # Pedestrian queues
        ped_queue_frame = tk.LabelFrame(control_frame, text="Pedestrian Queues",
                                        font=("Arial", 12, "bold"), fg="white",
                                        bg="#34495e")
        ped_queue_frame.pack(fill="x", padx=10, pady=5)

        self.ped_queue_labels = {}
        for direction in ["NS", "EW"]:
            frame = tk.Frame(ped_queue_frame, bg="#34495e")
            frame.pack(fill="x", padx=5, pady=2)

            tk.Label(frame, text=f"{direction}:", font=("Arial", 10),
                     fg="white", bg="#34495e").pack(side="left")

            self.ped_queue_labels[direction] = tk.Label(frame, text="0",
                                                        font=("Arial", 10),
                                                        fg="yellow",
                                                        bg="#34495e")
            self.ped_queue_labels[direction].pack(side="right")

        # System status
        status_frame = tk.LabelFrame(control_frame, text="System Status",
                                     font=("Arial", 12, "bold"), fg="white",
                                     bg="#34495e")
        status_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.status_text = tk.Text(status_frame, height=12, bg="#2c3e50",
                                   fg="white",
                                   font=("Courier", 9))
        self.status_text.pack(fill="both", expand=True, padx=5, pady=5)

        scrollbar = tk.Scrollbar(status_frame, command=self.status_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.status_text.config(yscrollcommand=scrollbar.set)

    def get_vehicle_spawn_positions(self):
        """Get spawn positions for vehicles based on their direction of travel"""
        y_offset = 40
        return {
            Direction.NORTH: [(315, 50 , 315, 200 ),
                              (335, 50 , 335, 200 )],
            # Going south
            Direction.SOUTH: [(335, 500 , 335, 350 ),
                              (315, 500 , 315, 350 )],
            # Going north
            Direction.EAST: [(650, 265 , 500, 265 ),
                             # y fixed at 265 - y_offset
                             (650, 285 , 500, 285 )],
            # y fixed at 285 - y_offset
            Direction.WEST: [(50, 285 , 200, 285 ),
                             # y fixed at 285 - y_offset
                             (50, 265 , 200, 265 )]
            # Going east
        }

    def get_stop_positions(self):
        """Get positions where vehicles stop at red lights"""
        y_offset = 40
        return {
            Direction.NORTH: [(315, 200 ), (335, 200 )],
            Direction.SOUTH: [(335, 350 ), (315, 350 )],
            Direction.EAST: [(500, 265 ), (500, 285 )],
            Direction.WEST: [(200, 285 ), (200, 265 )]
        }

    def get_exit_positions(self):
        """Get exit positions after crossing intersection"""
        return {
            Direction.NORTH: [(315, 500), (335, 500)],  # Exit south
            Direction.SOUTH: [(335, 50), (315, 50)],  # Exit north
            Direction.EAST: [(50, 265), (50, 285)],  # Exit west
            Direction.WEST: [(650, 285), (650, 265)]  # Exit east
        }

    def get_pedestrian_positions(self):
        """Get pedestrian waiting positions"""
        return {
            "NS": [(220, 380), (220, 400), (220, 420), (420, 380), (420, 400),
                   (420, 420)],
            "EW": [(480, 200), (480, 180), (480, 160), (480, 390), (480, 410),
                   (480, 430)]
        }

    def draw_junction(self):
        canvas = self.junction_canvas
        canvas.delete("all")

        # Draw roads
        y_offset = 40

        canvas.create_rectangle(50, 250, 650, 300,
                                fill="gray30", outline="white",
                                width=2)  # Horizontal road
        canvas.create_rectangle(300, 50, 350, 500,
                                fill="gray30", outline="white",
                                width=2)  # Vertical road

        for x in range(60, 640, 15):
            canvas.create_line(x, 275, x + 8, 275,
                               fill="yellow", width=2)

        for y in range(60, 480, 15):
            canvas.create_line(325, y, 325, y + 8,
                               fill="yellow", width=2)

        canvas.create_rectangle(300, 250, 350, 300,
                                fill="gray25", outline="yellow", width=2)


        # Draw traffic lights
        light_positions = {
            Direction.NORTH: (280, 240 ),
            Direction.SOUTH: (370, 310 ),
            Direction.EAST: (360, 240 ),
            Direction.WEST: (280, 310)
        }
        # And so on for arrow_positions...

        for direction, (x, y) in light_positions.items():
            color = self.get_signal_color(self.traffic_signals[direction])
            canvas.create_rectangle(x - 12, y - 12, x + 12, y + 12,
                                    fill="black", outline="white")
            canvas.create_oval(x - 8, y - 8, x + 8, y + 8, fill=color,
                               outline="black", width=2)

        # Draw direction arrows
        arrow_positions = {
            Direction.NORTH: (325, 180, "↓"),  # Cars going south
            Direction.SOUTH: (325, 370, "↑"),  # Cars going north
            Direction.EAST: (520, 275, "←"),  # Cars going west
            Direction.WEST: (130, 275, "→")  # Cars going east
        }

        for direction, (x, y, arrow) in arrow_positions.items():
            canvas.create_text(x, y, text=arrow, font=("Arial", 20, "bold"),
                               fill="white")

        self.draw_vehicles()
        self.draw_pedestrians()

    def draw_vehicles(self):
        canvas = self.junction_canvas
        spawn_positions = self.get_vehicle_spawn_positions()

        # Draw queued vehicles
        for direction in Direction:
            for lane in [0, 1]:
                vehicles_in_lane = self.vehicles[direction][lane]
                if vehicles_in_lane:
                    start_x, start_y, _, _ = spawn_positions[direction][lane]

                    for i, vehicle in enumerate(vehicles_in_lane[:10]):
                        if direction in [Direction.NORTH, Direction.SOUTH]:
                            offset = 30 * i
                            if direction == Direction.NORTH:
                                x, y = start_x, start_y - offset
                            else:
                                x, y = start_x, start_y + offset
                        else:
                            offset = 30 * i
                            if direction == Direction.EAST:
                                x, y = start_x + offset, start_y
                            else:
                                x, y = start_x - offset, start_y

                        color = "gold" if vehicle.is_vip else "lightblue"
                        canvas.create_rectangle(x - 12, y - 8, x + 12, y + 8,
                                                fill=color, outline="black",
                                                width=2)

                        if vehicle.is_vip:
                            canvas.create_text(x, y, text="VIP",
                                               font=("Arial", 8, "bold"),
                                               fill="black")

                        canvas.create_text(x, y - 15, text=f"ID:{vehicle.id}",
                                           font=("Arial", 6), fill="white")

        # Draw moving vehicles
        for vehicle in self.moving_vehicles:
            color = "gold" if vehicle.is_vip else "lightblue"
            canvas.create_rectangle(vehicle.x - 12, vehicle.y - 8,
                                    vehicle.x + 12, vehicle.y + 8,
                                    fill=color, outline="black", width=2)
            if vehicle.is_vip:
                canvas.create_text(vehicle.x, vehicle.y, text="VIP",
                                   font=("Arial", 8, "bold"), fill="black")

            # Show stopped status
            if vehicle.is_stopped:
                canvas.create_text(vehicle.x, vehicle.y + 20, text="STOPPED",
                                   font=("Arial", 6, "bold"), fill="red")

    def draw_pedestrians(self):
        canvas = self.junction_canvas
        positions = self.get_pedestrian_positions()

        for direction, peds in self.pedestrians.items():
            available_positions = positions[direction]
            for i, ped in enumerate(peds[:len(available_positions)]):
                x, y = available_positions[i]
                canvas.create_oval(x - 6, y - 6, x + 6, y + 6, fill="orange",
                                   outline="black")
                canvas.create_text(x, y - 15, text=f"P{ped.id}",
                                   font=("Arial", 8), fill="white")

    def get_signal_color(self, signal_state):
        if signal_state == SignalState.BLINKING and self.blink_state:
            return "orange"
        color_map = {
            SignalState.RED: "red",
            SignalState.YELLOW: "yellow",
            SignalState.GREEN: "lime",
            SignalState.BLINKING: "orange"
        }
        return color_map.get(signal_state, "red")

    def calculate_distance_to_intersection(self, vehicle):
        """Calculate vehicle's distance to intersection"""
        intersection_center = (325, 275)
        distance = math.sqrt((vehicle.x - intersection_center[0]) ** 2 +
                             (vehicle.y - intersection_center[1]) ** 2)
        return distance

    def handle_vip_signal_override(self, vip_vehicle, is_entering):
        if is_entering:
            self.log_status(
                f"VIP OVERRIDE: {vip_vehicle.direction.value} direction priority")
            self.vip_override_active = True
            self.vip_override_direction = vip_vehicle.direction
            self.normal_signal_control = False

            # Determine directions on the same axis and opposite axis
            if vip_vehicle.direction in [Direction.EAST, Direction.WEST]:
                vip_axis = [Direction.EAST, Direction.WEST]
                other_axis = [Direction.NORTH, Direction.SOUTH]
            else:
                vip_axis = [Direction.NORTH, Direction.SOUTH]
                other_axis = [Direction.EAST, Direction.WEST]

            # Set other axis directions to yellow first (transition)
            for direction in other_axis:
                self.traffic_signals[direction] = SignalState.YELLOW

            # Wait for transition period (ideally on separate thread)
            time.sleep(
                3)  # blocking example; consider threading or async in real app

            # Then set other axis directions to red
            for direction in other_axis:
                self.traffic_signals[direction] = SignalState.RED

            # Set VIP axis directions to green
            for direction in vip_axis:
                self.traffic_signals[direction] = SignalState.GREEN

            self.vip_status_label.config(
                text=f"VIP OVERRIDE - {vip_vehicle.direction.value}", fg="red")
        else:
            self.log_status("VIP override ended - returning to normal control")
            self.vip_override_active = False
            self.vip_override_direction = None
            self.normal_signal_control = True
            self.vip_status_label.config(text="NORMAL OPERATION", fg="green")

    def get_opposite_direction(self, direction):
        opposites = {
            Direction.NORTH: Direction.SOUTH,
            Direction.SOUTH: Direction.NORTH,
            Direction.EAST: Direction.WEST,
            Direction.WEST: Direction.EAST
        }
        return opposites.get(direction)

    def manual_signal_control(self, direction):
        """Manual control of traffic signals"""
        try:
            duration = int(self.timer_entry.get())
        except ValueError:
            duration = 15

        self.manual_override_active = True
        self.manual_override_timer = duration
        self.normal_signal_control = False

        if direction == "NS":
            self.traffic_signals[Direction.NORTH] = SignalState.GREEN
            self.traffic_signals[Direction.SOUTH] = SignalState.GREEN
            self.traffic_signals[Direction.EAST] = SignalState.RED
            self.traffic_signals[Direction.WEST] = SignalState.RED
        else:  # EW
            self.traffic_signals[Direction.EAST] = SignalState.GREEN
            self.traffic_signals[Direction.WEST] = SignalState.GREEN
            self.traffic_signals[Direction.NORTH] = SignalState.RED
            self.traffic_signals[Direction.SOUTH] = SignalState.RED

        self.log_status(
            f"Manual override: {direction} green for {duration} seconds")
        threading.Timer(duration, self.end_manual_override).start()

    def manual_pedestrian_control(self, direction):
        """Manual control of pedestrian signals"""
        # Set pedestrian signal to green for crossing
        self.pedestrian_signals[direction] = SignalState.GREEN

        # Set corresponding traffic signals to red
        if direction == "NS":
            self.traffic_signals[Direction.NORTH] = SignalState.RED
            self.traffic_signals[Direction.SOUTH] = SignalState.RED
        else:  # EW
            self.traffic_signals[Direction.EAST] = SignalState.RED
            self.traffic_signals[Direction.WEST] = SignalState.RED

        self.log_status(f"Manual pedestrian crossing: {direction}")

        # Return to normal after 10 seconds
        threading.Timer(10.0,
                        lambda: self.reset_pedestrian_signal(direction)).start()

    def reset_pedestrian_signal(self, direction):
        self.pedestrian_signals[direction] = SignalState.RED
        self.log_status(f"Pedestrian crossing ended: {direction}")

    def end_manual_override(self):
        """End manual override and return to normal operation"""
        self.manual_override_active = False
        self.normal_signal_control = True
        self.log_status("Manual override ended - returning to normal control")

    def generate_test_vip(self, direction):
        vehicle_id = f"VIP{random.randint(1000, 9999)}"
        vehicle = Vehicle(
            id=vehicle_id,
            direction=direction,
            is_vip=True,
            arrival_time=time.time(),
            lane=0
        )

        # Calculate initial distance
        spawn_positions = self.get_vehicle_spawn_positions()
        start_x, start_y, _, _ = spawn_positions[direction][0]
        vehicle.x = start_x
        vehicle.y = start_y
        vehicle.distance_to_intersection = self.calculate_distance_to_intersection(
            vehicle)

        self.handle_vehicle_added(vehicle)

    def handle_vip_priority(self):
        """Handle VIP priority based on distance"""
        if not self.vip_vehicles:
            return

        # Update distances for all VIP vehicles
        for vehicle in self.vip_vehicles:
            vehicle.distance_to_intersection = self.calculate_distance_to_intersection(
                vehicle)

        # Find closest VIP vehicle
        closest_vip = min(self.vip_vehicles,
                          key=lambda v: v.distance_to_intersection)

        # If VIP override is not active or different VIP is closer
        if not self.vip_override_active or (
                self.vip_override_direction != closest_vip.direction):
            # Only override if current signal is not already green for this VIP
            if self.traffic_signals[closest_vip.direction] != SignalState.GREEN:
                if self.ricart_agrawala.request_critical_section(closest_vip):
                    self.log_status(
                        f"VIP {closest_vip.id} requesting priority (distance: {closest_vip.distance_to_intersection:.1f})")

    def start_background_processes(self):
        threading.Thread(target=self.traffic_signal_controller,
                         daemon=True).start()
        threading.Thread(target=self.pedestrian_signal_controller,
                         daemon=True).start()
        threading.Thread(target=self.generate_traffic, daemon=True).start()
        threading.Thread(target=self.process_vehicle_movement,
                         daemon=True).start()
        threading.Thread(target=self.vip_priority_monitor, daemon=True).start()
        threading.Thread(target=self.blink_controller, daemon=True).start()

    def vip_priority_monitor(self):
        """Monitor VIP vehicles and handle priority"""
        while True:
            try:
                self.handle_vip_priority()
                time.sleep(0.5)
            except Exception as e:
                self.log_status(f"VIP priority monitor error: {e}")

    def blink_controller(self):
        """Control blinking for pedestrian signals"""
        while True:
            self.blink_state = not self.blink_state
            time.sleep(0.5)

    def start_animation_loop(self):
        def animate():
            if self.animation_running:
                self.update_displays()
                self.root.after(50, animate)  # 20 FPS

        animate()

    def traffic_signal_controller(self):
        while True:
            try:
                if self.normal_signal_control and not self.vip_override_active and not self.manual_override_active:
                    # EW green phase
                    self.traffic_signals[Direction.EAST] = SignalState.GREEN
                    self.traffic_signals[Direction.WEST] = SignalState.GREEN
                    self.traffic_signals[Direction.NORTH] = SignalState.RED
                    self.traffic_signals[Direction.SOUTH] = SignalState.RED
                    time.sleep(15)

                    if not self.vip_override_active and not self.manual_override_active:
                        # EW yellow transition
                        self.traffic_signals[
                            Direction.EAST] = SignalState.YELLOW
                        self.traffic_signals[
                            Direction.WEST] = SignalState.YELLOW
                        # Start pedestrian blinking
                        self.pedestrian_signals["EW"] = SignalState.BLINKING
                        time.sleep(3)

                    # Remove waiting EW red & pedestrian red overlap, directly switch NS to green

                    if not self.vip_override_active and not self.manual_override_active:
                        # NS green phase
                        self.traffic_signals[Direction.EAST] = SignalState.RED
                        self.traffic_signals[Direction.WEST] = SignalState.RED
                        self.pedestrian_signals["EW"] = SignalState.RED

                        self.traffic_signals[
                            Direction.NORTH] = SignalState.GREEN
                        self.traffic_signals[
                            Direction.SOUTH] = SignalState.GREEN
                        time.sleep(15)

                    if not self.vip_override_active and not self.manual_override_active:
                        # NS yellow transition
                        self.traffic_signals[
                            Direction.NORTH] = SignalState.YELLOW
                        self.traffic_signals[
                            Direction.SOUTH] = SignalState.YELLOW
                        # Start pedestrian blinking
                        self.pedestrian_signals["NS"] = SignalState.BLINKING
                        time.sleep(3)

                    # Remove waiting NS red & pedestrian red overlap, directly switch EW to green
                    if not self.vip_override_active and not self.manual_override_active:
                        self.traffic_signals[Direction.NORTH] = SignalState.RED
                        self.traffic_signals[Direction.SOUTH] = SignalState.RED
                        self.pedestrian_signals["NS"] = SignalState.RED

                        self.traffic_signals[Direction.EAST] = SignalState.GREEN
                        self.traffic_signals[Direction.WEST] = SignalState.GREEN

                        time.sleep(
                            1)  # add slight delay if needed for smooth switch
                else:
                    time.sleep(1)

            except Exception as e:
                self.log_status(f"Traffic signal controller error: {e}")

    def pedestrian_signal_controller(self):
        """Enhanced pedestrian signal controller"""
        while True:
            try:
                if not self.vip_override_active and not self.manual_override_active:
                    # Pedestrian signals complement traffic signals
                    if (self.traffic_signals[
                        Direction.NORTH] == SignalState.RED and
                            self.traffic_signals[
                                Direction.SOUTH] == SignalState.RED and
                            self.pedestrian_signals[
                                "NS"] != SignalState.BLINKING):
                        self.pedestrian_signals["NS"] = SignalState.GREEN
                    elif self.pedestrian_signals["NS"] != SignalState.BLINKING:
                        self.pedestrian_signals["NS"] = SignalState.RED

                    if (self.traffic_signals[
                        Direction.EAST] == SignalState.RED and
                            self.traffic_signals[
                                Direction.WEST] == SignalState.RED and
                            self.pedestrian_signals[
                                "EW"] != SignalState.BLINKING):
                        self.pedestrian_signals["EW"] = SignalState.GREEN
                    elif self.pedestrian_signals["EW"] != SignalState.BLINKING:
                        self.pedestrian_signals["EW"] = SignalState.RED
                else:
                    # During overrides, no pedestrian crossing
                    self.pedestrian_signals["NS"] = SignalState.RED
                    self.pedestrian_signals["EW"] = SignalState.RED

                time.sleep(0.5)

            except Exception as e:
                self.log_status(f"Pedestrian signal controller error: {e}")

    def generate_traffic(self):
        """Generate vehicles in correct lanes based on direction"""
        vehicle_id = 0
        pedestrian_id = 0

        while True:
            try:
                # Generate vehicles
                if random.random() < 0.5:  # 50% chance
                    vehicle_id += 1
                    direction = random.choice(list(Direction))
                    lane = random.choice([0, 1])
                    is_vip = random.random() < 0.08  # 8% VIP chance

                    vehicle = Vehicle(
                        id=str(vehicle_id),
                        direction=direction,
                        is_vip=is_vip,
                        arrival_time=time.time(),
                        lane=lane
                    )

                    # Set initial position
                    spawn_positions = self.get_vehicle_spawn_positions()
                    start_x, start_y, _, _ = spawn_positions[direction][lane]
                    vehicle.x = start_x
                    vehicle.y = start_y
                    vehicle.distance_to_intersection = self.calculate_distance_to_intersection(
                        vehicle)

                    self.handle_vehicle_added(vehicle)

                # Generate pedestrians
                if random.random() < 0.3:  # 30% chance
                    pedestrian_id += 1
                    crossing_direction = random.choice(["NS", "EW"])

                    pedestrian = Pedestrian(
                        id=str(pedestrian_id),
                        crossing_direction=crossing_direction,
                        arrival_time=time.time()
                    )

                    self.pedestrians[crossing_direction].append(pedestrian)
                    self.log_status(
                        f"Pedestrian {pedestrian.id} waiting to cross ({crossing_direction})")

                time.sleep(random.uniform(3, 7))

            except Exception as e:
                self.log_status(f"Traffic generation error: {e}")

    def handle_vehicle_added(self, vehicle):
        """Enhanced vehicle handling"""
        if vehicle.is_vip:
            self.vip_vehicles.append(vehicle)
            self.log_status(
                f"VIP Vehicle {vehicle.id} arrived from {vehicle.direction.value} (Lane {vehicle.lane})")
        else:
            self.log_status(
                f"Vehicle {vehicle.id} arrived from {vehicle.direction.value} (Lane {vehicle.lane})")

        self.vehicles[vehicle.direction][vehicle.lane].append(vehicle)
        self.update_vip_display()

    def process_vehicle_movement(self):
        """Enhanced vehicle movement with proper stopping at red lights"""
        while True:
            try:
                # Process each direction
                for direction in Direction:
                    signal_state = self.traffic_signals[direction]

                    for lane in [0, 1]:
                        vehicles_in_lane = self.vehicles[direction][lane]

                        if vehicles_in_lane and signal_state == SignalState.GREEN:
                            # Move vehicle from queue to intersection
                            vehicle = vehicles_in_lane.pop(0)
                            self.start_vehicle_movement(vehicle)
                        elif vehicles_in_lane and signal_state in [
                            SignalState.RED, SignalState.YELLOW]:
                            # Keep vehicles stopped at red/yellow light
                            for vehicle in vehicles_in_lane:
                                vehicle.is_stopped = True

                # Update moving vehicles
                vehicles_to_remove = []
                for vehicle in self.moving_vehicles[:]:
                    self.update_vehicle_position(vehicle)

                    # Check if vehicle has exited
                    if self.has_vehicle_exited(vehicle):
                        vehicles_to_remove.append(vehicle)

                # Remove exited vehicles
                for vehicle in vehicles_to_remove:
                    self.moving_vehicles.remove(vehicle)
                    if vehicle.is_vip and vehicle in self.vip_vehicles:
                        self.vip_vehicles.remove(vehicle)
                        self.update_vip_display()
                    self.log_status(f"Vehicle {vehicle.id} exited intersection")

                time.sleep(0.1)

            except Exception as e:
                self.log_status(f"Vehicle movement error: {e}")

    def start_vehicle_movement(self, vehicle):
        """Start vehicle movement through intersection"""
        spawn_positions = self.get_vehicle_spawn_positions()
        exit_positions = self.get_exit_positions()

        # Set movement parameters
        _, _, inter_x, inter_y = spawn_positions[vehicle.direction][
            vehicle.lane]
        exit_x, exit_y = exit_positions[vehicle.direction][vehicle.lane]

        vehicle.x = inter_x
        vehicle.y = inter_y
        vehicle.target_x = exit_x
        vehicle.target_y = exit_y
        vehicle.is_moving = True
        vehicle.is_stopped = False

        self.moving_vehicles.append(vehicle)
        self.log_status(f"Vehicle {vehicle.id} started crossing intersection")

    def update_vehicle_position(self, vehicle):
        """Update vehicle position during movement"""
        if not vehicle.is_moving or vehicle.is_stopped:
            return

        speed = 4  # pixels per update
        dx = vehicle.target_x - vehicle.x
        dy = vehicle.target_y - vehicle.y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance < speed:
            vehicle.x = vehicle.target_x
            vehicle.y = vehicle.target_y
        else:
            vehicle.x += (dx / distance) * speed
            vehicle.y += (dy / distance) * speed

        # Update distance to intersection for VIP vehicles
        if vehicle.is_vip:
            vehicle.distance_to_intersection = self.calculate_distance_to_intersection(
                vehicle)


    def has_vehicle_exited(self, vehicle):
        """Check if vehicle has exited the intersection area"""
        exit_positions = self.get_exit_positions()
        exit_x, exit_y = exit_positions[vehicle.direction][vehicle.lane]

        distance_to_exit = math.sqrt(
            (vehicle.x - exit_x) ** 2 + (vehicle.y - exit_y) ** 2)
        return distance_to_exit < 10

    def update_displays(self):
        """Enhanced display updates"""
        try:
            # Update traffic signals with blinking
            for direction in Direction:
                color = self.get_signal_color(self.traffic_signals[direction])
                self.signal_labels[direction].config(fg=color)

            # Update pedestrian signals with blinking
            for direction in ["NS", "EW"]:
                color = self.get_signal_color(
                    self.pedestrian_signals[direction])
                self.ped_signal_labels[direction].config(fg=color)

            # Update vehicle queues
            for direction in Direction:
                lane0_count = len(self.vehicles[direction][0])
                lane1_count = len(self.vehicles[direction][1])
                self.queue_labels[direction].config(
                    text=f"{lane0_count} | {lane1_count}")

            # Update pedestrian queues
            for direction in ["NS", "EW"]:
                count = len(self.pedestrians[direction])
                self.ped_queue_labels[direction].config(text=str(count))

            # Update junction display
            self.draw_junction()

            # Process pedestrians
            self.process_pedestrians()

        except Exception as e:
            self.log_status(f"Display update error: {e}")

    def update_vip_display(self):
        """Update VIP vehicle display"""
        self.vip_listbox.delete(0, tk.END)
        for vehicle in self.vip_vehicles:
            if vehicle in self.moving_vehicles:
                status = "CROSSING"
            else:
                status = f"WAITING (Dist: {vehicle.distance_to_intersection:.0f})"

            self.vip_listbox.insert(tk.END,
                                    f"VIP-{vehicle.id} ({vehicle.direction.value}-L{vehicle.lane}) [{status}]")

    def process_pedestrians(self):
        """Process pedestrians through intersection"""
        for direction in ["NS", "EW"]:
            if (self.pedestrian_signals[direction] == SignalState.GREEN and
                    len(self.pedestrians[direction]) > 0):
                ped = self.pedestrians[direction].pop(0)
                self.log_status(
                    f"Pedestrian {ped.id} crossed intersection ({direction})")

    def log_status(self, message):
        """Enhanced logging with timestamps"""

        def update_log():
            timestamp = time.strftime("%H:%M:%S")
            log_message = f"[{timestamp}] {message}\n"
            self.status_text.insert(tk.END, log_message)
            self.status_text.see(tk.END)

            # Keep only last 40 lines
            lines = self.status_text.get("1.0", tk.END).split("\n")
            if len(lines) > 40:
                self.status_text.delete("1.0", f"{len(lines) - 40}.0")

        try:
            self.root.after(0, update_log)
        except:
            print(f"[{time.strftime('%H:%M:%S')}] {message}")

    def run(self):
        """Start the enhanced traffic management system"""
        self.log_status("Enhanced Traffic Management System Started")
        self.log_status(
            "Features: VIP Priority, Manual Controls, Continuous Movement")
        self.log_status("Cars move continuously and stop at red lights")
        self.log_status("Use manual controls to override signals")
        self.log_status("VIP vehicles get priority based on distance")
        self.log_status("Pedestrians can cross when their signal is green")
        self.root.mainloop()


if __name__ == "__main__":
    app = TrafficManagementGUI()
    app.run()