# Rashi’s world

Open index.html in a WebGL browser. Three.js is bundled locally. This preview is separate from the production homepage.

- scene.js defines projection and contact shadow helpers.
- places.js positions the cottage and contact shadows in 1586 × 992 reference coordinates.
- finish.js shades recessed details using orthographic depth on WebGL 2.
- tour.js batches stationary meshes and draws on resize and chapter selection. motion.js animates the mailbox, car, robots and planting, and respects reduced motion.
- cable-car.js loads the evaluated Blender meshes for the bridge, Pittsburgh, hill, SF, cable car, track and NVIDIA.
- style.css controls captions and mobile layout.

The project captions and internship entries are preliminary.

## Ellicott City

The scene at index.html#md uses Blender geometry. Navigate directly to index.html#mail for the mailbox. The stills share the same geometry and differ only in framing.

From the project root, run `blender -b --factory-startup --python-exit-code 1 --python modeling/ellicott.py` to regenerate the source scene, glTF binary, offline web mesh package and render. This overwrites modeling/ellicott.blend, modeling/ellicott.glb, modeling/ellicott.png world/ellicott-data.js and world/ellicott-light.js. Save manual edits under a separate filename before rebuilding.

The web package preserves the named assemblies. It uses indexed geometry with quantized positions, normals and vertex colors. The browser projects the Cycles render onto the model from the fixed Blender camera. The lighting remains correct for the current still views and zooms. For a moving object or free camera, switch to independent materials and lighting for the affected meshes.

Run `python3 modeling/pack-light.py` to repackage the main PNG alone. After changing the cottage or chip, run `blender -b --python-exit-code 1 --python modeling/motion-light.py` to refresh the unobstructed lighting behind the mailbox and robots in world/motion-light.js.

## Planting

Option B in garden.html is the reference for the portfolio. modeling/gardens.py defines the layered canopy, paired tulip petals and two-part shrubs. Use layered_tree, shrub and tulip there when adding a new planting. The cypress has a flatter custom silhouette. Its branches use the same tree motion.

The scene.js gardenMaterials helper uses local vertex positions to animate the tips of named trees and the stems of Tulip meshes. The Apple emblem follows the canopy. The portfolio uses the standard layered tree and one white emblem. The fruit and drop behavior are confined to the archived apple studies. The night switch sets a shared shader uniform. The bridge lenses and garden spots use Blender paint ffdfa1, with light falloff in lighting.js and the soft glow in finish.js. Leave the seven black-eyed Susan gestures in ellicott.js independent of the tulips. Use garden.html#b to check the original study. Rebuild study files with `blender -b --python modeling/garden-study.py` after editing the shared shapes.

## Linked scenery

Use Blender 5.3 from the project root. Rebuild only changed regions by replacing bridge with pittsburgh, hill, sf, car or nvidia. Save any manual edits under separate names before regenerating.

```sh
blender -b --factory-startup --python-exit-code 1 --python modeling/build.py -- bridge
blender -b --factory-startup --python-exit-code 1 --python modeling/assemble.py
python3 modeling/review.py --check
```

portfolio_materials.py defines the shared Blender paints and surface finishes. cottage.py contains the shared mesh primitives and edge treatments. miniatures.py contains the enamel parts, lettering, tram, markers and studio lighting. build.py builds the named Blender objects, renders the local camera, evaluates modifiers, then exports indexed triangle meshes and a Cycles lighting pass per region. Rebuild both neighboring regions when changing a shared landing, station or socket. The former Three.js generator under legacy is retired.

All seven sets use the Ellicott studio lights, AgX settings and browser palette. web_mesh.py reads the final Blender base color. Ellicott stores RGB alongside its normals. The other six sets store alternating vertex counts and RGB integers in the fourth field of each part. Keep these runs aligned with the positions when editing an exporter.

The browser waits for nine maps, including the clean backgrounds behind the mailbox and robots. It draws the scene once before revealing it. On decode failure or after eight seconds of waiting for maps, affected models use their embedded paint under Three.js lighting. Late maps still apply. To test this, delay or reject TextureLoader.loadAsync before DOMContentLoaded and check that every mesh has a color for each vertex.

Rebuilding the hill also exports the Blender path centerline to walk.js. The browser uses it to draw the ground shadow beneath the curved path. Keep walk.js with hill-parts.js and hill-light.js when updating a preview.

Open portfolio.blend with all seven linked files together. The master uses one studio rig for placement checks. The website uses local Cycles passes, an opaque matte river with a modeled shoreline, contact shadows and HTML text. The orthographic composition uses depth to suggest uphill movement. The road is laid out for this camera. Moving a collection in the master does not update the site. The cable and tram share a centerline in build.py. Rebuild car and nvidia after moving the package.

Review #bridge, #cm, #shops, #ms, #intel, #apple, #sf, #car and #nv. Escape returns to the overview.

## Checking a revision

1. Render each changed region with the command above. Run `python3 modeling/review.py --check` after the last render. It checks every projected vertex against its light map and updates the asset versions in the preview. A passing bounds check alone cannot establish that the model matches the artwork.
2. Compare the loaded browser overview at 1586 × 992 with the approved artboard. Check the silhouettes and spacing before tuning color. The bridge should join the cottage path and the campus, with both piers in the still water. Keep the shops small, visible and beside the hall. Follow the inside of each switchback, looking for gaps and overlapping pavers. Check that the skyline sits above the houses and the marching and seated robots are both on the chip with the logo clear.
3. Inspect the individual views at browser scale. Check shadow contact, framing, signage, tree emblem, paving joints, and the curve of the cable. Compare the warmth, edge softness and small features with Ellicott City. Revise geometry or materials at the source and repeat the render and browser comparison when a mismatch is visible.
4. Follow both black curves from behind the cypress, under the Powell car and into separate gold leads. Check the final bend for crossings.
