"""Group editable Pittsburgh geometry by feature without changing world transforms."""
import bpy

def organize(scene):
    groups = {
        '10': 'Plaza and riverside',
        '11': 'Hall · entrance and roof',
        '12': 'Hall · doors and staircase',
        '13': 'Hall · upper windows',
        '14': 'Hall · wings',
        '15': 'Hall · tower and arcade',
        '16': 'Pipers',
        '17': 'Mall gardens',
        '18': 'Tree walk',
        '19': 'The Cut · lawn and chairs',
        '21': 'Shop sidewalk',
        '22': 'Mall gardens',
        '23': 'Mall gardens',
        '24': 'Kiin shade tree',
    }
    for obj in list(scene.objects):
        if obj.type != 'MESH':
            continue
        key, _, label = obj.name.partition(' · ')
        if key == '20':
            name = 'Shops · ' + label.split(' · ')[0]
        elif key == 'Lettering':
            shop = label.split('.')[0].replace('PARISIENNES','Crêpes').replace('KIIN','Kiin')
            name = 'Shops · ' + shop
        elif key in groups:
            name = groups[key]
        else:
            continue
        group = scene.collection.children.get(name)
        if group is None:
            group = bpy.data.collections.new(name)
            scene.collection.children.link(group)
        if obj.name not in group.objects:
            group.objects.link(obj)
        for old in list(obj.users_collection):
            if old != group:
                old.objects.unlink(obj)
