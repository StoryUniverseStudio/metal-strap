# Metal strap: notes for AI agents

One adjustable metal strap that can be flat, L-shaped or U-shaped. It nests one `Metal sheet` node group, which makes the outline, holes and surface, and only adds the bends. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Metal strap.blend` | The adjustable model. The node group is called `Metal strap` |
| `asset.json` | The version, the common sizes, and which other repositories the file links to |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Metal strap.blend", link=False) as (src, dst):
    dst.node_groups = ["Metal strap"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Metal strap", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Length": 0.28, "Arm 1": 0.19, "Arm 2": 0.19, "Holes per arm": 3}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres, and angles are radians.

## What to rely on

- **Origin:** under the centre of the middle section. The wood is at Z = 0, and the arms fold down along -Z. Arm 1 is on the -X side and Arm 2 on the +X side.
- **Materials:** one slot, `Metal`. The files hold plain placeholders on purpose. The shape never includes a finish. [Forged iron](https://github.com/StoryUniverseStudio/forged-iron) is made to go with it.
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.
- **Attributes:** `wear` for rubbed edges and `cavity` for rust pits, both on points.
- **Length and arms** are measured on the inside, against the wood. To wrap a box, use the box's own outside sizes.
- **A Rolled End 1** puts the middle of the eye at X = -Length / 2, and at Z = Pin width x 0.535 + Thickness. Arm 1 is ignored.
- **Other repositories reuse this node group.** [Metal hinge](https://github.com/StoryUniverseStudio/metal-hinge) and [Metal handle](https://github.com/StoryUniverseStudio/metal-handle) link to it, so look at those after any change here.
- **A corner iron** is a strap with one arm. Don't make a separate model for it.
- **Holes** are always evenly spaced, in one or more rows. Rust pits only show at Hero, and Background has no holes.
- **The parts inside are linked, not copied.** `Metal strap.blend` links to [Metal sheet](https://github.com/StoryUniverseStudio/metal-sheet), so keep its folder beside this one. A file that appends it gets the same links.

## Change it

The script is `metal-strap/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.
