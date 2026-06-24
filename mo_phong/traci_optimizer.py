import os
import sys
import csv

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

if 'SUMO_HOME' in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
else:
    sys.exit("Please declare environment variable 'SUMO_HOME'")

import traci

MAIN_PHASES = {
    'EW_straight':       'GGGGrrrrGGGrrrrr',
    'W_straight_left':   'rrrrrrrrGGGGrrrr',
    'W_left_S_straight': 'rrrrGGGGrrrGrrrr',
    'SN_straight':       'rrrrGGGGrrrrGGGr',
    'N_straight_left':   'rrrrrrrrrrrrGGGG'
}

PHASE_LANES = {
    'EW_straight': ['E_I2C_0', 'E_I2C_1', 'E_I2C_2', 'E_I2C_3', 'W_I2C_0', 'W_I2C_1', 'W_I2C_2'],
    'W_straight_left': ['W_I2C_0', 'W_I2C_1', 'W_I2C_2', 'W_I2C_3'],
    'W_left_S_straight': ['W_I2C_3', 'S_I2C_0', 'S_I2C_1', 'S_I2C_2', 'S_I2C_3'],
    'SN_straight': ['S_I2C_0', 'S_I2C_1', 'S_I2C_2', 'S_I2C_3', 'N_I2C_0', 'N_I2C_1', 'N_I2C_2'],
    'N_straight_left': ['N_I2C_0', 'N_I2C_1', 'N_I2C_2', 'N_I2C_3', 'N_O2I_4']
}

PHASE_SEQUENCE = [
    'EW_straight',
    'W_straight_left',
    'W_left_S_straight',
    'SN_straight',
    'N_straight_left'
]

TURN_DIRECTIONS = {
    ('N_O2I', 'S_I2O'): 'Đi thẳng',
    ('N_O2I', 'E_I2O'): 'Rẽ trái',
    ('N_O2I', 'W_I2O'): 'Rẽ phải',
    
    ('S_O2I', 'N_I2O'): 'Đi thẳng',
    ('S_O2I', 'W_I2O'): 'Rẽ trái',
    ('S_O2I', 'E_I2O'): 'Rẽ phải',
    
    ('E_O2I', 'W_I2O'): 'Đi thẳng',
    ('E_O2I', 'S_I2O'): 'Rẽ trái',
    ('E_O2I', 'N_I2O'): 'Rẽ phải',
    
    ('W_O2I', 'E_I2O'): 'Đi thẳng',
    ('W_O2I', 'N_I2O'): 'Rẽ trái',
    ('W_O2I', 'S_I2O'): 'Rẽ phải',
}

VIETNAMESE_PHASE_NAMES = {
    'EW_straight': 'Nguyễn Lương Bằng & Tôn Đức Thắng (Đi thẳng)',
    'W_straight_left': 'Tôn Đức Thắng (Đi thẳng & Rẽ trái)',
    'W_left_S_straight': 'Tôn Đức Thắng (Rẽ trái) & Ô Chợ Dừa (Đi thẳng)',
    'SN_straight': 'Ô Chợ Dừa & Xã Đàn (Đi thẳng)',
    'N_straight_left': 'Xã Đàn (Đi thẳng & Rẽ trái)'
}

def calculate_yellow_state(current_state, target_state):
    yellow_state = ""
    for c, t in zip(current_state, target_state):
        if c in ('g', 'G') and t in ('r', 'R'):
            yellow_state += 'y'
        else:
            yellow_state += c
    return yellow_state

def get_demand(phase_name):
    lanes = PHASE_LANES[phase_name]
    demand = 0
    for lane in lanes:
        halting = traci.lane.getLastStepHaltingNumber(lane)
        demand += halting
        vehs = traci.lane.getLastStepVehicleIDs(lane)
        lane_length = traci.lane.getLength(lane)
        for v in vehs:
            if traci.vehicle.getSpeed(v) > 0.1:
                pos = traci.vehicle.getLanePosition(v)
                dist = lane_length - pos
                if dist < 50:
                    demand += 1
    return demand

def run():
    sumoBinary = "sumo-gui"
    script_dir = os.path.dirname(os.path.abspath(__file__))
    cfg_path = os.path.join(script_dir, "o_cho_dua.sumocfg")
    sumoCmd = [sumoBinary, "-c", cfg_path]
    
    traci.start(sumoCmd)
    tls_id = "center"
    
    phase_idx = 0
    current_phase_name = PHASE_SEQUENCE[phase_idx]
    traci.trafficlight.setRedYellowGreenState(tls_id, MAIN_PHASES[current_phase_name])
    
    min_green = 5
    max_green = 60
    yellow_duration = 3
    
    time_in_phase = 0
    is_yellow = False
    target_phase_name = None
    
    print(f"\n[Thời gian: 0.0s] -> Bắt đầu đèn Xanh hướng: {VIETNAMESE_PHASE_NAMES[current_phase_name]}")
    
    csv_file = open("vehicle_tracking.csv", mode='w', newline='', encoding='utf-8-sig')
    csv_writer = csv.writer(csv_file)
    csv_writer.writerow(["Thời_Gian_s", "ID_Xe", "Làn_Đường", "Tốc_Độ_kmh", "Hướng_Rẽ"])
    
    while traci.simulation.getMinExpectedNumber() > 0:
        traci.simulationStep()
        time_in_phase += 1
        
        current_time = traci.simulation.getTime()
        for veh_id in traci.vehicle.getIDList():
            lane_id = traci.vehicle.getLaneID(veh_id)
            if not lane_id:
                continue
                
            speed_ms = traci.vehicle.getSpeed(veh_id)
            speed_kmh = speed_ms * 3.6
            
            route = traci.vehicle.getRoute(veh_id)
            if len(route) >= 2:
                origin = route[0]
                destination = route[-1]
                turn_direction = TURN_DIRECTIONS.get((origin, destination), 'Không xác định')
            else:
                turn_direction = 'Không xác định'
                
            csv_writer.writerow([f"{current_time:.1f}", veh_id, lane_id, f"{speed_kmh:.2f}", turn_direction])
        
        if is_yellow:
            if time_in_phase >= yellow_duration:
                current_phase_name = target_phase_name
                traci.trafficlight.setRedYellowGreenState(tls_id, MAIN_PHASES[current_phase_name])
                is_yellow = False
                time_in_phase = 0
            continue

        if time_in_phase < min_green:
            continue
            
            
        current_flow = get_demand(current_phase_name)

        other_demand_exists = False
        for p in PHASE_SEQUENCE:
            if p != current_phase_name and get_demand(p) > 0:
                other_demand_exists = True
                break
                
        should_switch = False
        reason = ""
        
        if other_demand_exists:
            if current_flow == 0:
                should_switch = True
                reason = "Đường đã vắng xe! Lập tức cắt đèn xanh để nhường đường cho bên đang kẹt."
            elif time_in_phase >= max_green:
                should_switch = True
                reason = f"Đã quá thời gian tối đa ({max_green}s)! Ép buộc đổi hướng để chống ùn tắc dây chuyền."
        else:
            pass
            
        if should_switch:
            next_idx = phase_idx
            for _ in range(len(PHASE_SEQUENCE) - 1):
                next_idx = (next_idx + 1) % len(PHASE_SEQUENCE)
                if get_demand(PHASE_SEQUENCE[next_idx]) > 0:
                    break
            
            target_phase_name = PHASE_SEQUENCE[next_idx]
            
            print(f"\n[Thời gian: {traci.simulation.getTime():.1f}s] {reason}")
            if next_idx != (phase_idx + 1) % len(PHASE_SEQUENCE):
                print(f"   => Đã BỎ QUA các hướng vắng xe!")
            print(f"   => Chuyển đèn Xanh sang hướng: {VIETNAMESE_PHASE_NAMES[target_phase_name]}")
            
            yellow_state = calculate_yellow_state(MAIN_PHASES[current_phase_name], MAIN_PHASES[target_phase_name])
            traci.trafficlight.setRedYellowGreenState(tls_id, yellow_state)
            is_yellow = True
            time_in_phase = 0
            phase_idx = next_idx

    traci.close()
    csv_file.close()
    print("Mô phỏng kết thúc thành công!")

if __name__ == "__main__":
    run()
