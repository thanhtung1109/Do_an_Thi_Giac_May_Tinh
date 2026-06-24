import csv
import random
import os

def generate_routes_from_csv(csv_path, output_xml_path):
    # Define vehicle types
    vtypes = """    <vType id="motorcycle" vClass="motorcycle" length="2.0" width="0.8" minGap="0.8" maxSpeed="20.0" accel="3.5" decel="4.5" sigma="0.7" tau="1.0" guiShape="motorcycle" latAlignment="arbitrary"/>
    <vType id="car" vClass="passenger" length="4.5" width="1.8" minGap="1.5" maxSpeed="13.89" accel="2.6" decel="4.5" sigma="0.5" tau="1.0" guiShape="passenger"/>
    <vType id="bus" vClass="bus" length="12.0" maxSpeed="13.89" accel="1.2" decel="3.0" sigma="0.5" guiShape="bus"/>
    <vType id="truck" vClass="truck" length="8.0" maxSpeed="13.89" accel="1.5" decel="3.5" sigma="0.5" guiShape="truck"/>
"""
    
    origins = {
        'N': 'N_O2I',
        'S': 'S_O2I',
        'E': 'E_O2I',
        'W': 'W_O2I'
    }
    
    right_destinations = {
        'N': 'W_I2O',
        'S': 'E_I2O',
        'E': 'N_I2O',
        'W': 'S_I2O'
    }
    
    dest_prob = {
        'N': {'E_I2O': 0.17, 'S_I2O': 0.83},   
        'W': {'N_I2O': 0.21, 'E_I2O': 0.79}, 
        'S': {'W_I2O': 0.0, 'N_I2O': 1.0},   
        'E': {'S_I2O': 0.0, 'W_I2O': 1.0}
    }

    def pick_destination(origin):
        probs = dest_prob[origin]
        choices = list(probs.keys())
        weights = list(probs.values())
        return random.choices(choices, weights=weights, k=1)[0]

    xml_content = ["<routes>"]
    xml_content.append(vtypes)
    
    vehicle_id_counter = 0
    trips = []

    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            time_sec = int(row['Giay'])
            
            for orig in ['N', 'S', 'E', 'W']:
                orig_edge = origins[orig]
                for v_type in ['Motorcycle', 'Car', 'Bus', 'Truck']:
                    v_type_lower = v_type.lower()
                    col_in = f"{v_type}_{orig}_In"
                    col_right = f"{v_type}_{orig}_Right"
                    count_in = int(row.get(col_in, 0))
                    count_right = int(row.get(col_right, 0))
                    for _ in range(count_in):
                        dest_edge = pick_destination(orig)
                        depart_time = time_sec + random.random()
                        trips.append((depart_time, v_type_lower, orig_edge, dest_edge))
                    for _ in range(count_right):
                        dest_edge = right_destinations[orig]
                        depart_time = time_sec + random.random()
                        trips.append((depart_time, v_type_lower, orig_edge, dest_edge))
   
    trips.sort(key=lambda x: x[0])
    
    for i, (depart_time, v_type_str, orig_edge, dest_edge) in enumerate(trips):
        xml_content.append(f'    <trip id="{v_type_str}_{i}" type="{v_type_str}" depart="{depart_time:.2f}" from="{orig_edge}" to="{dest_edge}" departPos="last" departLane="best" departSpeed="max"/>')
        vehicle_id_counter += 1

    xml_content.append("</routes>")
    
    with open(output_xml_path, 'w') as f:
        f.write("\n".join(xml_content))
    print(f"Generated {vehicle_id_counter} vehicles from CSV.")

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(current_dir, "dem_xe_9186.csv")
    out_path = os.path.join(current_dir, "routes.rou.xml")
    generate_routes_from_csv(csv_path, out_path)

