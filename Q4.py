import heapq
import random
import matplotlib.pyplot as plt  # Add this import for plotting

# Simulation parameters
NUM_TRUCKS = 4
LOADING_BAYS = 2
SIMULATION_END_TIME = 100  # run for 100 minutes (open-ended in principle)

# 3Event types
LOAD_FINISH = "End_Load"
WEIGH_FINISH = "End_Weigh"
RETURN_TRAVEL = "Return"

# Activity time rules
def generate_time(activity):
    r = random.random()
    if activity == "load":
        return (5 if r < 0.3 else 10, r)
    elif activity == "weigh":
        return (5 if r < 0.4 else 7, r)
    elif activity == "travel":
        return (30 if r < 0.5 else 45, r)

# Truck class to track status
class Truck:
    def __init__(self, id):
        self.id = id

    def __lt__(self, other):
        # Compare trucks based on their IDs to ensure heap operations work
        return self.id < other.id

# Global state
clock = 0
loading_bays = []
weighing_queue = []
loading_queue = []
transit = []
weighing_busy = False
fel = []  # future event list: (time, event_type, truck)

# Track cycle times for all trucks
truck_cycles = {f"T{i+1}": [] for i in range(NUM_TRUCKS)}
truck_start_times = {f"T{i+1}": None for i in range(NUM_TRUCKS)}

# Track cycle completion times for plotting
truck_cycle_completion_times = {f"T{i+1}": [] for i in range(NUM_TRUCKS)}

# Additional tracking for cycle times
cycle_time_records = []  # list of tuples (simulation_time, cycle_time)

# Add a global counter for WQ=2 or WQ=3
wq_count = 0

# Add a global counter for LQ=2
lq_count = 0

def schedule_event(time, event_type, truck):
    heapq.heappush(fel, (time, event_type, truck))

def start_loading(truck):
    global loading_bays, truck_start_times
    if truck_start_times[truck.id] is None:
        truck_start_times[truck.id] = clock  # Start tracking the truck's cycle
    if len(loading_bays) < LOADING_BAYS:
        loading_bays.append(truck)
        time_needed, rand_num = generate_time("load")
        print(f"Truck {truck.id} starts loading. Random number: {rand_num:.4f}, Time needed: {time_needed} minutes.")
        schedule_event(clock + time_needed, LOAD_FINISH, truck)
        # Start of a new cycle
        if truck.id not in truck_cycles:
            truck_cycles[truck.id] = []
        truck_cycles[truck.id].append([clock, None])
    else:
        loading_queue.append(truck)

def process_load_finish(truck):
    global loading_bays, weighing_busy
    loading_bays.remove(truck)
    if not weighing_busy:
        weighing_busy = True
        time_needed, rand_num = generate_time("weigh")
        print(f"Truck {truck.id} starts weighing. Random number: {rand_num:.4f}, Time needed: {time_needed} minutes.")
        schedule_event(clock + time_needed, WEIGH_FINISH, truck)
    else:
        weighing_queue.append(truck)
    # Check if anyone is waiting to load
    if loading_queue:
        next_truck = loading_queue.pop(0)
        start_loading(next_truck)

def process_weigh_finish(truck):
    global weighing_busy
    weighing_busy = False
    travel_time, rand_num = generate_time("travel")
    print(f"Truck {truck.id} starts traveling. Random number: {rand_num:.4f}, Travel time: {travel_time} minutes.")
    transit.append(truck)
    schedule_event(clock + travel_time, RETURN_TRAVEL, truck)
    # Assign next truck in weigh queue if exists
    if weighing_queue:
        next_truck = weighing_queue.pop(0)
        weighing_busy = True
        time_needed, rand_num = generate_time("weigh")
        print(f"Truck {next_truck.id} starts weighing. Random number: {rand_num:.4f}, Time needed: {time_needed} minutes.")
        schedule_event(clock + time_needed, WEIGH_FINISH, next_truck)

def process_return(truck):
    global truck_start_times, truck_cycles, truck_cycle_completion_times
    transit.remove(truck)
    # Mark return time and compute cycle time
    for cycle in reversed(truck_cycles[truck.id]):
        if cycle[1] is None:  # Ensure we are accessing a [start_time, return_time] pair
            cycle[1] = clock
            cycle_time = cycle[1] - cycle[0]
            cycle_time_records.append((clock, cycle_time))
            print(f"Truck {truck.id} completed a cycle in {cycle_time} minutes at simulation time {clock}.")
            break
    start_loading(truck)

def simulate():
    global clock, wq_count, lq_count
    trucks = [Truck(f"T{i+1}") for i in range(NUM_TRUCKS)]  # Fixed missing closing parenthesis
    
    # Initialize with 2 trucks loading, 2 in load queue
    for i in range(2):
        start_loading(trucks[i])
    for i in range(2, NUM_TRUCKS):
        loading_queue.append(trucks[i])

    # Run event loop
    while fel:
        clock, event_type, truck = heapq.heappop(fel)
        print(f"[{clock:>3}] {event_type:12} | Truck: {truck.id} | LQ: {len(loading_queue)}, LB: {len(loading_bays)}, WQ: {len(weighing_queue)}, WS: {int(weighing_busy)}, TT: {len(transit)}")

        # Increment the counter if WQ=2 or WQ=3
        if len(weighing_queue) in [2, 3]:
            wq_count += 1

        # Increment the counter if LQ=2
        if len(loading_queue) == 2:
            lq_count += 1

        if event_type == LOAD_FINISH:
            process_load_finish(truck)
        elif event_type == WEIGH_FINISH:
            process_weigh_finish(truck)
        elif event_type == RETURN_TRAVEL:
            process_return(truck)

        # Debug: Check if all trucks have completed 20 cycles
        if all(len(truck_cycles[truck.id]) >= 20 for truck in trucks):
            print("All trucks completed 20 cycles.")
            for truck_id, cycles in truck_cycles.items():
                print(f"{truck_id}: {cycles}")
            break

    # Debug: Confirm the loop has exited
    print("\nSimulation loop exited. Proceeding to plot results and analyze.")
    
    # Print the WQ=2 or WQ=3 count
    print(f"\nThe weighing queue had a length of 2 or 3 a total of {wq_count} times.")

    # Print the LQ=2 count
    print(f"\nThe loading queue had a length of 2 a total of {lq_count} times.")

    # Plot the results
    plot_cycle_times()

    # Debug: Confirm analyze_results is called
    print("\nCalling analyze_results()...")
    analyze_results()

def plot_cycle_times():
    if not cycle_time_records:
        print("No cycle time data to plot.")
        return
    times, cycles = zip(*cycle_time_records)
    plt.plot(times, cycles, label='Cycle time (per truck)', marker='o', linestyle='--')
    plt.axvline(x=20, color='green', linestyle='dotted', label='Steady state start (est.)')
    plt.xlabel("Simulation Time")
    plt.ylabel("Cycle Time")
    plt.title("Truck Cycle Time Over Simulation Time")
    plt.legend()
    plt.grid(True)
    plt.show()

def analyze_results():
    print("\n--- Simulation Analysis ---")
    
    # Debug: Check if truck_cycles contains data
    print(f"Truck cycles data: {truck_cycles}")
    if not any(truck_cycles.values()):
        print("No cycles completed. Ensure the simulation runs correctly.")
        return

    # Debug: Confirm data is being processed
    print("Processing analysis results...")
    for truck_id, cycles in truck_cycles.items():
        avg_cycle_time = sum(cycles) / len(cycles) if cycles else 0
        min_cycle_time = min(cycles) if cycles else 0
        max_cycle_time = max(cycles) if cycles else 0
        print(f"{truck_id}:")
        print(f"  - Total Cycles: {len(cycles)}")
        print(f"  - Average Cycle Time: {avg_cycle_time:.2f} minutes")
        print(f"  - Min Cycle Time: {min_cycle_time:.2f} minutes")
        print(f"  - Max Cycle Time: {max_cycle_time:.2f} minutes")
        print(f"  - Completion Times: {truck_cycle_completion_times[truck_id]}")

    # Identify potential bottlenecks
    avg_cycle_times = {truck_id: sum(cycles) / len(cycles) for truck_id, cycles in truck_cycles.items() if cycles}
    print(f"Average cycle times: {avg_cycle_times}")  # Debug: Print average cycle times
    slowest_truck = max(avg_cycle_times, key=avg_cycle_times.get)
    fastest_truck = min(avg_cycle_times, key=avg_cycle_times.get)
    print("\n--- Bottleneck Analysis ---")
    print(f"Truck with the slowest average cycle time: {slowest_truck} ({avg_cycle_times[slowest_truck]:.2f} minutes)")
    print(f"Truck with the fastest average cycle time: {fastest_truck} ({avg_cycle_times[fastest_truck]:.2f} minutes)")

    # System-wide performance
    overall_avg_cycle_time = sum(sum(cycles) for cycles in truck_cycles.values()) / sum(len(cycles) for cycles in truck_cycles.values())
    print("\n--- System Performance ---")
    print(f"Overall Average Cycle Time: {overall_avg_cycle_time:.2f} minutes")

# Run the simulation
random.seed(2025)  # for reproducibility
simulate()
plot_cycle_times()
analyze_results()

