import xml.etree.ElementTree as ET
tree = ET.parse('o_cho_dua.net.xml')
root = tree.getroot()
for conn in root.findall('connection'):
    if conn.get('tl') == 'center':
        print(f"From {conn.get('from')} (Lane {conn.get('fromLane')}) To {conn.get('to')} : index {conn.get('linkIndex')}")
