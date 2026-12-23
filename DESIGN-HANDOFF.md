# Rashi Kejriwal · interactive portfolio

This is the desktop design checkpoint before the next round of exploration. The working experience is in [world](world/). GitHub Pages serves the original root site from main. Keep this checkpoint available for comparison and branch from its commit for the next iteration.

## See it locally

From the repository root, run the following command and leave the terminal running.

```sh
python3 -m http.server 8741 --bind 127.0.0.1 --directory world
```

Open [the overview](http://127.0.0.1:8741/) in a WebGL browser. Toggle Night at the upper right. Hover the mailbox, move the pointer through the trees, and select a landmark or project. Escape or Overview returns to the full scene. If the browser reports connection refused, check that the local server is still running. The separate command `python3 dev.py` previews the older site on port 8000.

[Day study](modeling/day-preview.png) · [Night study](modeling/night-preview.png) · [Blender master](modeling/portfolio.blend) · [Build and review instructions](world/README.md)

The saved studies show intermediate versions. Use the running overview as the reference for current appearance and interaction. Download the whole branch to open the linked Blender scene.

## Design intent

The first glance should tell visitors that Rashi designs ASICs at NVIDIA. Closer inspection reveals the places and people behind that work. Keep selected projects visible without requiring a visitor to discover every interaction. The path is a way to connect memories. Visitors can enter at any point.

- **Composition.** One continuous miniature landscape with a fixed orthographic view. The eye travels from the lower left through Pittsburgh, climbs to SF and curves down to the chip. Protect the open space inside that loop. Keep the camera steady during pointer movement.
- **Type.** Small, crisp, monospaced HTML text in intentionally separated groups. Use weight, case, size and spacing to distinguish the name, role, numbered projects and place captions. White space is part of the layout. At night the background becomes deep ink (#060911) and the type turns white.
- **Modeling.** Ellicott City is the quality reference. Check the soft edge of the mailbox, flower silhouettes, depth of the porch and warm windows. Carry that softness into architecture, planting, signage and metalwork. Use rounded edges, distinct silhouettes, contact shadows and small details that reward a closer view. Avoid dense surface patterns that become visual noise at overview scale.
- **Color.** Cream masonry, muted olive foliage, warm interiors, restrained yellow steel, gently rosy paving and distinct colorful Victorian façades. Keep the chip black and the rails simple. Compare hue and brightness at each join before changing a whole section.
- **Motion.** Use small local gestures, pauses and independent timing. Preserve the still background, stationary river and reduced-motion behavior. Avoid global parallax, continuous synchronized swaying or exaggerated robot flips.

## What is built

| View | Current design and behavior |
| --- | --- |
| #md and #mail | Ellicott City house, porch, layered trees, Maryland postcard and red mailbox. Hover opens the mailbox. Seven black-eyed Susans have independent gestures. |
| #bridge | A single yellow Pittsburgh suspension bridge spans a matte Allegheny River. Check both landings and the piers when moving either shore. |
| #cm and #shops | Cream Hamerschlag Hall, the Cut with red chairs and a separate small street of Treat, Crêpes Parisiennes, Tina’s, Mercurio’s and Kiin Lao. The shops belong to the CMU chapter. Bagpipers were removed. |
| #ms, #intel and #apple | Lombard Street connects campus to SF. Microsoft and Intel sit among the planting. The standard tree carries one white Apple logo. Fruit and falling apples remain in studies only. The placements are visual storytelling, not a verified internship timeline. |
| #sf and #car | Painted Ladies, Transamerica Pyramid and cypress above the hill. Two curving rails emerge from behind the city. The cable car follows their centerline and pauses for inspection. |
| #nv | A black chip with a flat green NVIDIA symbol, gold leads and two animated Newton-inspired robots. The rails meet the package here. |
| #work and #p0 through #p3 | Riptide-1 Tapeout, Network on Chip, SRAM Design and Layout, and Superscalar RISC-V Core. Project copy and internship descriptions are preliminary. Verify details and public disclosure before publishing. |

## How the pieces fit

1. **Modeling.** Blender 5.3 source scenes sit together in [modeling](modeling/). The master links seven regional files. The Python builders regenerate them and can overwrite manual edits. Save any hand edits separately. Shared primitives, materials, lighting and planting live in cottage.py, portfolio_materials.py, miniatures.py and gardens.py.
2. **Export.** ellicott.py builds the house. build.py generates bridge, pittsburgh, hill, sf, car and nvidia. assemble.py links the master for placement checks. Moving an object only in that master will not change the browser. Keep the generated meshes, lighting passes and path data in sync. Refresh motion-light.py after mailbox or robot changes.
3. **Browser.** [scene.js](world/scene.js) handles projection and materials. places.js and cable-car.js place the geometry. Blender Cycles renders are projected onto real meshes from the designed camera. Embedded vertex colors provide a fallback if light maps are late or unavailable. Clean background passes prevent ghosts behind moving parts. A freely rotating camera would expose surfaces these passes cannot cover.
4. **Interaction.** [tour.js](world/tour.js) holds chapters, captions, project text, selection and framing. motion.js controls timing, the mailbox, car and robots. ellicott.js handles the individual Susans. Check hover targets and close views whenever geometry moves.
5. **Night.** [lighting.js](world/lighting.js) and finish.js handle local illumination and glow in the browser. Current accents include warm windows, bridge lights, one uplight per tree, backlit company signs, the pyramid, cable car cabin and headlight, and chip logo and pins. Lombard has no continuous light strip. A separate fully baked nighttime scene remains a proposal.

## Review before replacing this direction

- Compare at 1586 × 992 in both modes, then inspect each chapter. Trace all connections from house to chip. Check the mailbox open and closed, both ends of the cable route, the Apple emblem during movement and the robots against the logo. Inspect reduced motion and keyboard navigation.
- Run `python3 modeling/review.py --check` from the root. This refreshes preview cache keys and validates six regional mesh packages, paint coverage, light-map bounds and hill endpoints. It does not judge visual quality or validate the house. Review the resulting HTML changes with the exported files.
- The overview references about 69 MB of local scripts and styles before compression. Measure cold loading, memory and first render before expanding. Consider compressed geometry, smaller light maps and deferred close-up detail. Mobile layout and interaction still need a dedicated pass.
- For a lighting study, try warm light spilling onto steps, cool edges on roofs, a short moving highlight on the rails and green reflected light on the robots. Preserve dark areas and sharp text. Test one region before committing to a second set of baked maps.
- Future personal additions discussed include SF coffee shops and an espresso machine, Baltimore favorites, and We Engineer with a possible boat toward Sausalito. These are ideas. Protect the professional focus and leave room for discovery.

## Earlier explorations

The root world-study.html and duck-study.html, modeling/studies, and the garden, palette, rail and apple pages in world preserve alternatives. The layered garden B approach informed the current planting. The separate tree A/B experiments are historical. The original root homepage, assets, fonts, textures and CNAME remain separate from this prototype. No deployment or merge is part of this checkpoint.
