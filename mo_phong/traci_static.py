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
    
    print("\n[HỆ THỐNG] Đang chạy mô phỏng Đèn tĩnh (Static) theo đúng cấu hình của file o_cho_dua.tll.xml...")
    
    csv_file = open("vehicle_tracking_static.csv", mode='w', newline='', encoding='utf-8-sig')
    csv_writer = csv.writer(csv_file)
    csv_writer.writerow(["Thời_Gian_s", "ID_Xe", "Làn_Đường", "Tốc_Độ_kmh", "Hướng_Rẽ"])
    
    while traci.simulation.getMinExpectedNumber() > 0:
        traci.simulationStep()
        current_time = traci.simulation.getTime()
        
        # Ghi log dữ liệu từng xe ở mỗi bước thời gian
        for veh_id in traci.vehicle.getIDList():
            lane_id = traci.vehicle.getLaneID(veh_id)
            if not lane_id: continue
            
            speed_ms = traci.vehicle.getSpeed(veh_id)
            route = traci.vehicle.getRoute(veh_id)
            
            if len(route) >= 2:
                turn_direction = TURN_DIRECTIONS.get((route[0], route[-1]), 'Không xác định')
            else:
                turn_direction = 'Không xác định'
                
            csv_writer.writerow([round(current_time, 1), veh_id, lane_id, round(speed_ms * 3.6, 1), turn_direction])

    traci.close()
    csv_file.close()
    print("Mô phỏng Đèn tĩnh (Static) kết thúc thành công!")

if __name__ == "__main__":
    run()
