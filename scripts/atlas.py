"""Where every small picture sits in the detail sheet (2048 x 2048, from the top left): x, y, width, height. Used by details.py, details_pack.py and inside.py"""
SIZE = 2048
CELL = dict(sw1=(0, 0, 768, 512), sw2=(768, 0, 768, 512), unit=(1536, 0, 512, 512), btn=(0, 512, 768, 384), kbd=(768, 512, 640, 256), port=(768, 768, 640, 128), stick=(1408, 512, 384, 384), slats=(1792, 512, 256, 384),
            grille=(0, 896, 512, 384), hatch=(512, 896, 512, 384), breaker=(1024, 896, 384, 384), fan=(1408, 896, 384, 384), latch=(1792, 896, 256, 384),
            hazard=(0, 1280, 1024, 64), tri=(1024, 1280, 128, 128), sten=(1152, 1280, 128, 128), cross=(1280, 1280, 128, 128), screw=(1408, 1280, 64, 64), bolt=(1472, 1280, 64, 64), n1=(1536, 1280, 128, 128), n2=(1664, 1280, 128, 128), n3=(1792, 1280, 128, 128), n4=(1920, 1280, 128, 128),
            caution=(0, 1344, 384, 192), stop=(384, 1344, 384, 192), info=(768, 1344, 256, 192), chev=(1024, 1408, 512, 128), flow=(1536, 1408, 512, 128))
SIGNS = ['AIRLOCK', 'FLIGHT DECK', 'MEDICAL BAY', 'LABORATORY', 'GYM', 'LOUNGE', 'GARDEN', 'MESS HALL', 'CREW QUARTERS', 'ENGINE HALL', 'CARGO', 'LIFT', 'DOCKING POD', 'FIRE', 'FIRST AID', 'OXYGEN']
for i, s in enumerate(SIGNS): CELL['s_' + s.split()[0].lower() + ('_aid' if 'AID' in s else '')] = (i % 4 * 512, 1536 + i // 4 * 128, 512, 128)
MODELLED = ['sw1', 'sw2', 'unit', 'btn', 'kbd', 'port', 'stick', 'slats', 'grille', 'hatch', 'breaker', 'fan', 'latch', 'screw', 'bolt']
