# WHITE CASINO — prototype foundation

## Current slice

The first prototype is a single isometric casino lobby with:
- a diamond-grid marble floor;
- partial back and side walls with open sight lines;
- a decorative elevator entrance;
- columns, reception counter, lounge furniture and placeholder slot machines;
- a controllable placeholder player;
- a follow camera with 90-degree rotation;
- touch controls on touchscreen devices.

## Controls

Desktop:
- WASD or arrow keys — move;
- Q / E — rotate camera by 90 degrees;
- Space — placeholder interaction.

Android:
- on-screen directional pad — move;
- ↶ / ↷ — rotate camera;
- E — placeholder interaction.

## Visual implementation note

The room and character are currently drawn from simple Godot primitives. These are scale and gameplay placeholders, not final pixel-art assets. The next art pass should replace them with a consistent modular tileset and animated character sprites while preserving the logical grid and interaction points.

## Current prototype boundaries

This commit does not yet include:
- the complete seven-zone floor;
- roulette or card mini-games;
- NPC dialogue;
- combat or the Dealer boss;
- save data;
- Android export preset or APK workflow.

Those systems will be added after the room scale, movement, camera and touch controls have been tested in an actual build.
