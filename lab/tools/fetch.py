import json,os,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor as TP
O=sys.argv[1]
# for the sandbox (sandbox.py)
NATURE='leafy_grass grass_path_2 rock_face_03 bark_brown_02 brown_planks_03 roof_planks'
M='Barrel_01 Barrel_02 barrel_03 wooden_crate_01 wooden_crate_02 steel_frame_shelves_01 steel_frame_shelves_02 cardboard_box_01 Television_01 metal_office_desk mounted_fluorescent_lights industrial_wall_lamp modular_industrial_pipes_01 modular_airduct_rectangular_01 modular_electric_cables power_box_01 utility_box_01 utility_box_02 old_military_crate industrial_storage_cart hand_truck propane_tank small_lpg_tank security_camera_01 WetFloorSign_01 metal_trash_can worn_metal_rack plastic_crate_02 industrial_pastic_container fire_alarm korean_fire_extinguisher_01 drawer_cabinet metal_stool_02 clipboard industrial_microscope SchoolDesk_01 wooden_military_crate old_military_compressor trashbag metal_tool_chest rollershutter_door wall_clock old_gas_mask metal_toolbox plastic_crate_03 metal_jerrycan sledgehammer_01 chemistry_set bunsen_burner old_tyre cement_bag old_bed_frame wooden_bookshelf_worn wooden_ladder desk_lamp_arm_01 vintage_telephone_wall_clock hanging_industrial_lamp crowbar_01 classic_laptop boombox'.split()
TX='painted_concrete painted_concrete_02 concrete_floor_02 large_floor_tiles_02 grey_tiles concrete_tiles_02 concrete_wall_006 white_plaster_02 worn_plaster_wall square_tiles rubber_tiles concrete_wall_008 rusty_painted_metal metal_plate concrete_floor_worn_001 interior_tiles slab_tiles large_grey_tiles blue_metal_plate worn_tile_floor'.split()
H={'User-Agent':'asset-fetch/1.0'}
def get(u):
    for i in range(4):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read()
        except Exception as e:err=e
    print('FAIL',u,err);return b''
def save(p,u):
    p=os.path.realpath(p);assert p.startswith(os.path.realpath(O))
    if os.path.exists(p):return
    os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(get(u))
def model(n):
    d=json.loads(get('https://api.polyhaven.com/files/'+n) or '{}').get('gltf')
    if not d:print('none',n);return
    g=d['1k']['gltf'];save(f'{O}/m/{n}/{n}.gltf',g['url'])
    for k,v in g['include'].items():save(f'{O}/m/{n}/{k}',v['url'])
def tex(n):
    d=json.loads(get('https://api.polyhaven.com/files/'+n) or '{}')
    for k,s in(('Diffuse','d'),('nor_gl','n'),('Rough','r')):
        if k in d:save(f'{O}/t/{n}_{s}.jpg',d[k]['1k']['jpg']['url'])
        else:print('no',n,k)
with TP(12) as p:
    list(p.map(model,M));list(p.map(tex,TX+NATURE.split()))
