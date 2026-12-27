# WHITE CASINO — 3D prototype

This branch is the experimental replacement foundation for the previous 2D isometric prototype. The original `prototype/foundation` branch remains unchanged.

## Direction

- Godot 4.8, 3D scene architecture.
- Landscape Android target.
- Medium pixel-art presentation through a low-resolution 640x360 viewport scaled to the device.
- Low-poly geometry and flat, deliberately limited materials for the first blockout.
- 3D character and 3D environment are the intended final direction.

## Current vertical slice

- Procedural 3D room blockout: floor, three walls, carpet, columns, slot-machine placeholders, reception desk and elevator.
- Temporary primitive 3D player blockout with CharacterBody3D collision and movement.
- Orbit camera controlled by dragging the right half of the touch screen.
- Left virtual joystick for movement.
- Android export workflow also runs a headless Godot editor import and short runtime smoke test.

## Not final art

The player and room currently use primitive meshes and flat materials. They are technical placeholders to validate the 3D scale, camera, movement, touch input and Android rendering. They are not the approved final character or environment assets.

## Next milestones

1. Validate this branch on a real Android device.
2. Tune camera orbit, zoom, collision and movement.
3. Establish a reusable modular 3D room kit.
4. Create the first actual 3D pixel-art character model and animation rig.
5. Replace the primitive room props with approved art assets.
