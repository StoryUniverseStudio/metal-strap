# Metal strap

One adjustable metal strap for Blender: flat, L-shaped or U-shaped. Use it for chest bands, corner irons, brackets and door furniture.

![Two straps wrapped over an oak block, and one lying in front](images/preview.jpg)

- **Real geometry:** nail holes, bends, hammer marks, worn edges and rust pits are modelled, not painted on
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **Endless variations:** every Seed number gives a different strap
- **Built from [Metal sheet](https://github.com/StoryUniverseStudio/metal-sheet):** a flat sheet, bent. The adjustable file links to it, so it needs its folder beside this one. The finished shapes work on their own
- **CC0:** free for anything, with no credit needed

## Quick start

The adjustable file links to [Metal sheet](https://github.com/StoryUniverseStudio/metal-sheet). This gets everything, at the right versions:

```
git clone https://github.com/StoryUniverseStudio/asset-format
git clone https://github.com/StoryUniverseStudio/metal-strap
python3 asset-format/asset_tool.py fetch metal-strap
```

1. **For an adjustable strap,** open `Metal strap.blend`, or append the **Metal strap** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. Replace the placeholder **Metal** material with [Forged iron](https://github.com/StoryUniverseStudio/forged-iron), which is what the pictures here show, or with your own.

The strap sits on the surface at Z = 0, and its arms fold down over the edges. The origin is under the centre of the middle section. Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Length | The middle section, measured along the face that touches the wood |
| Width, Thickness, Edge radius | The size of the bar |
| Arm 1, Arm 2 | Length past each bend. 0 for no bend |
| Angle 1, Angle 2 | How far each arm bends, up to 135° |
| Bend radius | The inside of the bend |
| Taper | How much narrower it gets towards End 2 |
| End 1, End 2 | Square, Rounded, Pointed or Leaf. End 1 can also be Rolled |
| Tip length | The size of pointed and leaf ends |
| Holes in the middle, Holes per arm | How many nail holes, evenly spaced |
| Hole rows | Rows side by side, across the strap |
| Hole size, Hole margin | Diameter, and the distance from an end or bend to the first hole |
| Pin width, Knuckles, Other half | For a Rolled end. See below |
| Seed | A different strap for each number |
| Unevenness | Wavy edges and thickness, from being forged by hand |
| Hammer marks | Shallow, overlapping dents |
| Edge wear | Rubbed, softened edges |
| Pitting | Small rust pits. Hero only |
| Metal | The material |
| Detail | Hero, Standard or Background |

**To fit a box,** set Length to the box's outside width and each arm to how far down it should reach.

![Leaf, pointed, rounded and bent straps](images/shapes.jpg)

![A strap shaped to wrap over a box](images/box-strap.jpg)

### Rolled ends

![A strap with a rolled eye, a tapered strap with one knuckle, and a plate with two rows of holes](images/rolled-ends.jpg)

Set End 1 to **Rolled** to curl it into an eye for a pin. Length is then measured from the middle of the eye.

- **Pin width** sets the size of the eye.
- **Knuckles** splits the eye into loops, so two straps can share a pin. Turn on **Other half** for the second strap.

[Metal hinge](https://github.com/StoryUniverseStudio/metal-hinge) uses this to make complete hinges.

### From machine-made to hand-forged

![A rough, hammered strap behind a clean one](images/finish.jpg)

At the back, Unevenness, Hammer marks and Pitting are at 1. At the front, they're at 0.

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "leaf-strap-300:Hero"
```

| Strap | Width × thickness | Ends |
|---|---|---|
| Leaf strap 300 | 28 × 3 mm | Leaf |
| Leaf strap 600 | 40 × 4 mm | Leaf |
| Plain strap 300 | 28 × 3 mm | Square |
| Rounded strap 150 | 28 × 3 mm | Rounded |
| Corner strap 64 x 64 | 24 × 2.4 mm | Leaf |
| Corner strap 150 x 150 | 35 × 4 mm | Leaf |
| Box strap 280 x 190 | 28 × 3 mm | Leaf |
| Eye strap 110 | 28 × 3 mm | Rolled and leaf |

Names, sizes and origins match at every level, so you can swap one level for another. Nails aren't included.

## Detail levels

![Hero on the left, Standard in the middle, Background on the right](images/detail-levels.jpg)

| Level | Faces on Leaf strap 300 | Shows |
||---|---|---|
| Hero | About 26,000 | Everything |
| Standard | About 1,900 | Everything except rust pits |
| Background | 30 | Shape only, with no holes |

![Close-up at Hero detail](images/close-up.jpg)

## Using your own metal

- The UV map is called `UVMap`. One UV unit is 1 metre, and U runs along the strap.
- Two point attributes, from 0 to 1, are there for your material to use: `wear` for rubbed edges and `cavity` for rust pits.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pictures use [Forged iron](https://github.com/StoryUniverseStudio/forged-iron) and [Oak wood](https://github.com/StoryUniverseStudio/wood-oak), made from the textures below with their colours adjusted. The block is a [Wooden board](https://github.com/StoryUniverseStudio/wooden-board).

All textures were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Iron, in the pictures | Metal 021 | [ambientCG](https://ambientcg.com/a/Metal021) | [CC0 Textures](https://cc0-textures.com/t/cc0t-metal-021) | [8K JPG](https://ambientcg.com/get?file=Metal021_8K-JPG.zip) |
| Oak, in the first picture | Wood 049 | [ambientCG](https://ambientcg.com/a/Wood049) | [CC0 Textures](https://cc0-textures.com/t/cc0t-wood-049) | [8K JPG](https://ambientcg.com/get?file=Wood049_8K-JPG.zip) |
| Oak ends, in the first picture | Tree End 003 | [ambientCG](https://ambientcg.com/a/TreeEnd003) | [CC0 Textures](https://cc0-textures.com/t/cc0t-tree-end-003) | [4K JPG](https://ambientcg.com/get?file=TreeEnd003_4K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.4.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.3.0:** the adjustable file links to its part instead of holding a copy, so it needs its folder beside it. The shapes and settings are the same
- **1.2.2:** adds tags and a thumbnail to asset.json. The Blender files are the same
- **1.2.1:** adds asset.json, which lists the version and what this needs
- **1.2.0:** now built from metal-sheet. Fixes nail holes that were missing from many Standard straps
- **1.1.0:** rolled ends, taper and rows of holes. Existing straps look the same
- **1.0.1:** build scripts and notes for AI agents
- **1.0.0:** first version
