import os
import subprocess

def write_nodes():
    content = """<nodes>
    <node id="center" x="0.0" y="0.0" type="traffic_light"/>
    
    <!-- Outer nodes (100m) - Swapped -->
    <node id="N_outer" x="-115.0" y="53.0" type="dead_end"/>
    <node id="S_outer" x="127.0" y="-66.4" type="dead_end"/>
    <node id="E_outer" x="64.0" y="97.2" type="dead_end"/>
    <node id="W_outer" x="-69.2" y="-103.4" type="dead_end"/>

    <!-- Inner nodes (40m) - Swapped -->
    <node id="N_inner" x="-46.0" y="21.2" type="priority"/>
    <node id="S_inner" x="50.8" y="-26.56" type="priority"/>
    <node id="E_inner" x="25.6" y="38.88" type="priority"/>
    <node id="W_inner" x="-27.68" y="-41.36" type="priority"/>
</nodes>
"""
    with open("o_cho_dua.nod.xml", "w") as f:
        f.write(content)

def write_edges():
    content = """<edges>
    <!-- Outer to Inner (5 lanes) -->
    <edge id="N_O2I" from="N_outer" to="N_inner" numLanes="5" speed="13.89" width="3.5" name="Xa_Dan"/>
    <edge id="S_O2I" from="S_outer" to="S_inner" numLanes="5" speed="13.89" width="3.5" name="O_Cho_Dua"/>
    <edge id="E_O2I" from="E_outer" to="E_inner" numLanes="5" speed="13.89" width="3.5" name="Nguyen_Luong_Bang"/>
    <edge id="W_O2I" from="W_outer" to="W_inner" numLanes="5" speed="13.89" width="3.5" name="Ton_Duc_Thang"/>

    <!-- Inner to Outer (5 lanes) -->
    <edge id="N_I2O" from="N_inner" to="N_outer" numLanes="5" speed="13.89" width="3.5" name="Xa_Dan"/>
    <edge id="S_I2O" from="S_inner" to="S_outer" numLanes="5" speed="13.89" width="3.5" name="O_Cho_Dua"/>
    <edge id="E_I2O" from="E_inner" to="E_outer" numLanes="5" speed="13.89" width="3.5" name="Nguyen_Luong_Bang"/>
    <edge id="W_I2O" from="W_inner" to="W_outer" numLanes="5" speed="13.89" width="3.5" name="Ton_Duc_Thang"/>

    <!-- Inner to Center (4 lanes) -->
    <edge id="N_I2C" from="N_inner" to="center" numLanes="4" speed="13.89" width="3.5" name="Xa_Dan_inner"/>
    <edge id="S_I2C" from="S_inner" to="center" numLanes="4" speed="13.89" width="3.5" name="O_Cho_Dua_inner"/>
    <edge id="E_I2C" from="E_inner" to="center" numLanes="4" speed="13.89" width="3.5" name="Nguyen_Luong_Bang_inner"/>
    <edge id="W_I2C" from="W_inner" to="center" numLanes="4" speed="13.89" width="3.5" name="Ton_Duc_Thang_inner"/>

    <!-- Center to Inner (4 lanes) -->
    <edge id="N_C2I" from="center" to="N_inner" numLanes="4" speed="13.89" width="3.5" name="Xa_Dan_inner"/>
    <edge id="S_C2I" from="center" to="S_inner" numLanes="4" speed="13.89" width="3.5" name="O_Cho_Dua_inner"/>
    <edge id="E_C2I" from="center" to="E_inner" numLanes="4" speed="13.89" width="3.5" name="Nguyen_Luong_Bang_inner"/>
    <edge id="W_C2I" from="center" to="W_inner" numLanes="4" speed="13.89" width="3.5" name="Ton_Duc_Thang_inner"/>

    <!-- Bypass edges (1 lane) -->
    <edge id="N_bypass_W" from="N_inner" to="W_inner" numLanes="1" speed="13.89" width="3.5" name="Bypass_N2W"/>
    <edge id="W_bypass_S" from="W_inner" to="S_inner" numLanes="1" speed="13.89" width="3.5" name="Bypass_W2S"/>
    <edge id="S_bypass_E" from="S_inner" to="E_inner" numLanes="1" speed="13.89" width="3.5" name="Bypass_S2E"/>
    <edge id="E_bypass_N" from="E_inner" to="N_inner" numLanes="1" speed="13.89" width="3.5" name="Bypass_E2N"/>
</edges>
"""
    with open("o_cho_dua.edg.xml", "w") as f:
        f.write(content)

def write_connections():
    content = """<connections>
    <!-- Connections at N_inner -->
    <connection from="N_O2I" to="N_bypass_W" fromLane="0" toLane="0"/>
    <connection from="N_O2I" to="N_I2C" fromLane="1" toLane="0"/>
    <connection from="N_O2I" to="N_I2C" fromLane="2" toLane="1"/>
    <connection from="N_O2I" to="N_I2C" fromLane="3" toLane="2"/>
    <connection from="N_O2I" to="N_I2C" fromLane="4" toLane="3"/>
    <connection from="E_bypass_N" to="N_I2O" fromLane="0" toLane="0"/>
    <connection from="N_C2I" to="N_I2O" fromLane="0" toLane="1"/>
    <connection from="N_C2I" to="N_I2O" fromLane="1" toLane="2"/>
    <connection from="N_C2I" to="N_I2O" fromLane="2" toLane="3"/>
    <connection from="N_C2I" to="N_I2O" fromLane="3" toLane="4"/>

    <!-- Connections at W_inner -->
    <connection from="W_O2I" to="W_bypass_S" fromLane="0" toLane="0"/>
    <connection from="W_O2I" to="W_I2C" fromLane="1" toLane="0"/>
    <connection from="W_O2I" to="W_I2C" fromLane="2" toLane="1"/>
    <connection from="W_O2I" to="W_I2C" fromLane="3" toLane="2"/>
    <connection from="W_O2I" to="W_I2C" fromLane="4" toLane="3"/>
    <connection from="N_bypass_W" to="W_I2O" fromLane="0" toLane="0"/>
    <connection from="W_C2I" to="W_I2O" fromLane="0" toLane="1"/>
    <connection from="W_C2I" to="W_I2O" fromLane="1" toLane="2"/>
    <connection from="W_C2I" to="W_I2O" fromLane="2" toLane="3"/>
    <connection from="W_C2I" to="W_I2O" fromLane="3" toLane="4"/>

    <!-- Connections at S_inner -->
    <connection from="S_O2I" to="S_bypass_E" fromLane="0" toLane="0"/>
    <connection from="S_O2I" to="S_I2C" fromLane="1" toLane="0"/>
    <connection from="S_O2I" to="S_I2C" fromLane="2" toLane="1"/>
    <connection from="S_O2I" to="S_I2C" fromLane="3" toLane="2"/>
    <connection from="S_O2I" to="S_I2C" fromLane="4" toLane="3"/>
    <connection from="W_bypass_S" to="S_I2O" fromLane="0" toLane="0"/>
    <connection from="S_C2I" to="S_I2O" fromLane="0" toLane="1"/>
    <connection from="S_C2I" to="S_I2O" fromLane="1" toLane="2"/>
    <connection from="S_C2I" to="S_I2O" fromLane="2" toLane="3"/>
    <connection from="S_C2I" to="S_I2O" fromLane="3" toLane="4"/>

    <!-- Connections at E_inner -->
    <connection from="E_O2I" to="E_bypass_N" fromLane="0" toLane="0"/>
    <connection from="E_O2I" to="E_I2C" fromLane="1" toLane="0"/>
    <connection from="E_O2I" to="E_I2C" fromLane="2" toLane="1"/>
    <connection from="E_O2I" to="E_I2C" fromLane="3" toLane="2"/>
    <connection from="E_O2I" to="E_I2C" fromLane="4" toLane="3"/>
    <connection from="S_bypass_E" to="E_I2O" fromLane="0" toLane="0"/>
    <connection from="E_C2I" to="E_I2O" fromLane="0" toLane="1"/>
    <connection from="E_C2I" to="E_I2O" fromLane="1" toLane="2"/>
    <connection from="E_C2I" to="E_I2O" fromLane="2" toLane="3"/>
    <connection from="E_C2I" to="E_I2O" fromLane="3" toLane="4"/>

    <!-- Connections at center traffic light -->
    <!-- From N -->
    <connection from="N_I2C" to="S_C2I" fromLane="0" toLane="0"/>
    <connection from="N_I2C" to="S_C2I" fromLane="1" toLane="1"/>
    <connection from="N_I2C" to="S_C2I" fromLane="2" toLane="2"/>
    <connection from="N_I2C" to="E_C2I" fromLane="3" toLane="3"/> <!-- Left turn -->
    
    <!-- From W -->
    <connection from="W_I2C" to="E_C2I" fromLane="0" toLane="0"/>
    <connection from="W_I2C" to="E_C2I" fromLane="1" toLane="1"/>
    <connection from="W_I2C" to="E_C2I" fromLane="2" toLane="2"/>
    <connection from="W_I2C" to="N_C2I" fromLane="3" toLane="3"/> <!-- Left turn -->

    <!-- From S -->
    <connection from="S_I2C" to="N_C2I" fromLane="0" toLane="0"/>
    <connection from="S_I2C" to="N_C2I" fromLane="1" toLane="1"/>
    <connection from="S_I2C" to="N_C2I" fromLane="2" toLane="2"/>
    <connection from="S_I2C" to="N_C2I" fromLane="3" toLane="3"/> <!-- Straight only -->

    <!-- From E -->
    <connection from="E_I2C" to="W_C2I" fromLane="0" toLane="0"/>
    <connection from="E_I2C" to="W_C2I" fromLane="1" toLane="1"/>
    <connection from="E_I2C" to="W_C2I" fromLane="2" toLane="2"/>
    <connection from="E_I2C" to="W_C2I" fromLane="3" toLane="3"/> <!-- Straight only -->
</connections>
"""
    with open("o_cho_dua.con.xml", "w") as f:
        f.write(content)

if __name__ == "__main__":
    write_nodes()
    write_edges()
    write_connections()
    
    print("Running netconvert...")
    cmd = [
        "netconvert",
        "--node-files", "o_cho_dua.nod.xml",
        "--edge-files", "o_cho_dua.edg.xml",
        "--connection-files", "o_cho_dua.con.xml",
        "--tls.guess", "true",
        "--offset.disable-normalization", "true",
        "--lefthand", "false",
        "--junctions.corner-detail", "5",
        "--no-turnarounds", "true",
        "-o", "o_cho_dua.net.xml"
    ]
    try:
        subprocess.run(cmd, check=True)
        print("Successfully generated o_cho_dua.net.xml!")
    except subprocess.CalledProcessError as e:
        print(f"Error running netconvert: {e}")
