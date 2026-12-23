# Hollow

A VR horror game that runs in the browser. It's a single `hollow.html` file built with Three.js and WebXR.

## How to play
- **VR (Quest Browser):** open the page over `https://`, press **Enter VR**, and move Gorilla Tag style: slap and push surfaces with your hands to run, jump and climb. The right stick turns (click it to switch between snap and smooth turning). The trigger is the flashlight.
- **Computer:** WASD to move, mouse to look, Shift to run, Space to jump, F for the flashlight, E to use things.
- **Phone:** drag on the left side to move and on the right side to look, with on-screen buttons.

## What's in it
- **Story:** the snowy forest with the five-armed beast, then Zone 14 (an underground lab with Subject 9), then Hollow Mine (the Miner and the hooded one). There are several endings.
- **Survival** and **Nightmare** modes.
- **The Facility:** a huge ruined complex through the dark doorway in the lab: labs, an overgrown atrium, ruins and a mine wing. All four monsters live in it. The mine wing is where you dig ore (coal up to void crystal) and bank it at the ore cart for coins. Get caught and you lose what's in your bag.
- **The Lab:** where you start. A big bright room with the shop door, the doorway into the facility, and a button for each mode (Story, Survival with a map choice, Nightmare). Press M, tap Lab, or hold Y in VR to come back.
- **Multiplayer:** type a room code (the Multiplayer button on the start screen, or the green computer in the lab in VR). Friends who type the same code are in the same room and see each other as creatures with their names and cosmetics. Works on the GitHub Pages link; everyone in the same place shares the host's monsters.
- **The Root Cellar:** the cosmetics shop, down the root tunnel in the lab wall, no doors. Hats, masks, hands, fur and flashlight colours, bought with coins, plus a mirror.
- **Coins:** earned from presents, fuses, cogs, endings, Survival time, ore and a daily gift. Nightmare pays double.

## Files
- `hollow.html`: the whole game (the site's main page, `index.html`, opens The Ravine)
- `pics/`: screenshots and a short video
- `PLANS.md`: plans for later (the in-world computer and multiplayer)

# The Ravine

**This is what the site's main link opens.** Hollow is at `/hollow.html`.

A separate game in `ravine/`: a realistic night forest in a rock canyon, played Gorilla Tag style. It has a tutorial map, a lab and an endless forest with a monster. It shares no code with Hollow.

- **Play:** open `ravine/` over `https://` (Quest Browser for VR). It can't be opened straight from a folder, because the map file has to be loaded by a web server.
- **The map:** a giant hollow stump with a missing ranger's hideout inside (spawn: desk and radio, map, glowing mushrooms, a chained cellar hatch that does not open yet) and steps up to a second door, six tree platforms joined by plank bridges, two ramps, a picnic shelter, an empty camp, a fallen trunk, and a cave that loops from the ground up to a ledge in the cliff.
- **`ravine/ravine.glb`:** the whole map with its textures. It also imports into Blender and Unity (use a glTF importer such as glTFast).
- **Rebuild it:** `cd ravine/tools && npm install && npm run build`. `make_textures.py` paints the textures in `tools/tex/`, then `photo_textures.py` replaces rock, ground, bark, wood and concrete with photo scans from [Poly Haven](https://polyhaven.com) (CC0).
- **Walkie-talkies:** four in a rack on the ranger's desk, push-to-talk. With no multiplayer yet, your message plays back to you. When multiplayer is added it connects through `walkie.onTalk`, `walkie.hear`, `walkie.talking` and `walkie.leave` (explained above the walkie-talkie code in `ravine/index.html`). Voices get more static with distance and in the cave. The mic is only on while you hold talk.
- **Tutorial:** Moss the monkey teaches you the game over the walkie-talkie. His words are in the `lines` block of `ravine/index.html`; after changing them, record them again with `ravine/tools/make_voice.mjs` (Kokoro voice model, Apache-2.0). To skip it, use **Skip tutorial** on the menu, or hold B or Y in VR.
- **Campfire:** each stick burns for a minute. If the fire goes out, the monsters come (only their eyes show on this map). They can't reach you up high or in the stump.
- **The lab:** your spawn once the tutorial is done (`ravine/lab.glb`, built by `ravine/tools/build_lab.mjs`; its textures come from `lab_textures.py`). Step into the ring to play a night. Two sealed doors are there for later maps.
- **The endless forest:** the real game. You start in a cabin with the campfire outside. Keep the fire alive from midnight to 6 AM, about 8 minutes. The clock only moves while the fire burns, and each night the fire burns faster. The forest is made as you walk and is different every night. The farther out you go, the more places there are (camps, graves, lookout towers, stone rings, crashed planes, bunkers) and the better the fuel. The pieces are in `ravine/woods.glb`, built by `ravine/tools/build_woods.mjs` (the plants, bark, leaf litter, mossy rocks, stumps, stove, barrel, bucket and axe are CC0 scans from Poly Haven, prepared by `nature_scans.py` and `simplify_scans.mjs`); the `woods` part of `ravine/index.html` puts them together.
- **Crows (`crows` in `ravine/index.html`):** small flocks sit round old places in the endless forest. Get close, or run near them, and they fly up and the monster hears it.
- **Blood moon (`blood`):** every fifth night the sky and moon turn red and the monster is out more.
- **Looks:** `bloom` (soft glow, computers only), `labEnv` (reflections in the lab), `lab.tank` (the creature in the tank, which turns to watch you), `brush` (plants in the first forest) and `flies` (fireflies in Sector 2). None of these can be bumped into. In the endless forest, `homely` draws the cabin's rug and wall papers, `DAMP` and `SHROOM` are the bunker concrete and mushrooms, and `beam` softens the flashlight near walls.
- **Crashed plane, graves and tents:** built in `ravine/tools/places.mjs`. Their surfaces, carved words and scanned props come from `place_scans.py` (CC0 scans from Poly Haven), slimmed by `simplify_scans.mjs`. The tutorial camp uses the same tent.
- **Animals, hunting and food (`beasts` in `ravine/index.html`):** deer, boars and rabbits, only in the endless forest (`ravine/beasts.glb`, sculpted in code by `ravine/tools/build_beasts.mjs`; phones and Quest get `beasts_lite.glb`, made with `node build_beasts.mjs lite`). Sneak up, or dazzle them with the flashlight, then use the axe. Hurt animals bleed and leave a trail; three more chops cut a dead one open for raw meat, which cooks on the campfire. The food bar runs out in under 6 minutes. When it is empty you slow down and the health bar drains; after about a minute you die and lose the run, as if the monster had got you. Eating stops it, and health comes back while food is above 20. The noise brings the monster. **Blood and gore** in the menu turns the blood and insides off.
- **The monster:** about 5 m tall and only in the endless forest (`ravine/monster.glb`, sculpted in code by `ravine/tools/build_monster.mjs`; phones and Quest get the lighter `monster_lite.glb`; its skin comes from `skin_textures.py`, which uses the CC0 `brown_leather` scan from Poly Haven; its behaviour is the `monster` part of `ravine/index.html`). It prowls the trees looking for you, copies Moss's voice, and creeps up when you look away. If it sees you it charges and keeps chasing until it loses sight of you, then searches where it last saw you. It sees further when your flashlight is on, and hears you running. While the fire burns it stays away from it, and holding the flashlight on it drives it off. When the fire is out it hunts you and light only slows it. The cabin and the lookout towers are safe. Whispers, a screech when you first notice it, sudden spasms and a flashlight that dips when it is close are all in the `monster` module; the dips are only for show and do not make the light any weaker against it. Its chest and belly are torn open: ribs, lungs, a beating heart (`heart` bone), guts that swing as it walks (`gut` bone), a bare spine, forearm and thigh bones, and half its face is skull. `GORE` in `index.html` follows the **Blood and gore** switch and turns all of that grey.
- **Darkness:** the `DARK` table in `ravine/index.html` sets how dark each place is (moon, sky light, fog, stars and mist).
- **Walkie-talkie in the forest:** one waits on the cabin table every time you come through the ring. You leave it behind when you go back to the lab. With friends in the room, holding talk reaches everyone in the forest who has picked theirs up. Enter VR asks for the mic first, because the question cannot be answered inside the headset.
- **The lab computer:** four tabs, typed with your hands (VR), the keyboard (E) or a text box (phone). ROOM makes or joins a room code. NAME sets the name friends see. COLOR takes three digits, 0 to 9, for red, green and blue, and colours your hands, fur, scarf and name tag. STORY has eight pages that unlock as you survive more nights. It is the `pc` module.
- **Sector 2:** the open door in the lab leads to the first forest in a peaceful mode (`roam()`): no monster, nights, axe, building or things to pick up, and the fire never goes out. The portal in the stump (`back`) returns to the lab.
- **The shop:** in Sector 2 the hatch in the stump floor is open, and a tunnel goes down to a two-room shop with 41 things to wear (hats, masks, back and body, hands) and a mirror in each room. Everything is free for now: each thing in `shop` in `ravine/index.html` has `price: 0`, and `W.buy` is where coins would be taken. What you wear is saved on your device and friends see it. `node ravine/tools/build_shop.mjs` makes `ravine/shop.glb`.
- **Story:** Moss tells it a piece at a time in the lab, one after each night survived (`story0` to `story4` in the `lines` block), and the STORY tab fills in the rest.
- **Multiplayer:** up to 8 friends share one forest, fire, night and monster. `ravine/net.js` moves the messages: players connect to each other with PeerJS (its free public server only introduces them), and somebody else takes over if a player leaves. `party` in `ravine/index.html` is the game side. It works on the GitHub site and localhost only.
- **The apes:** `node build_ape.mjs` and `node build_ape.mjs lite` in `ravine/tools` sculpt what friends look like.
- **Hands (VR):** the trigger bends the index finger, grip bends the middle one (three thick fingers with the thumb), and the thumb goes down when it rests on a button. Friends see it too, and you can type on the lab computer with a fingertip. The same script sculpts them (`hand.glb`, `hand_lite.glb`), and `GRIPQ` in `ravine/index.html` sets the angle of the hand on the controller.
- **Chopping and building:** the `work` module in `ravine/index.html`, only in the endless forest. A felled tree leaves a stump and three log piles (2 wood each). The `KIND` table has 18 pieces and sets each one's cost in wood, stone and scrap metal and how many hits it takes. Pieces snap together, and breaking one brings down whatever stands on it. The monster smashes walls, and noise brings it sooner.  Stone lies by the big rocks; scrap is in crates and at towers, planes and bunkers. The axe is a CC0 scan, found in the stump by the cabin, and always behind your shoulder in VR.
- **Your run:** the `keep` module. The forest, felled trees and everything built stay from night to night (`ravine-runs` on your device, one run for playing alone and one per room code). If the monster gets you, the run is wiped and you start at night 1 in a new forest; in a room that only happens once it has got everyone. Each night the fire burns faster and the monster is faster, sees further, comes sooner, smashes walls quicker and takes more light to scare off (`hard()` in the `monster` module, up to night 11).
- **Bell games (Sector 2):** the `game` module. Ring the bell by the stump door: tag with friends (from 4 players, everyone tagged joins in), or a timed race through six rings when you are alone.
- **Storms:** the `storm` module. From night 2, about 4 nights in 10 are rainy, the same for everyone in the room. Rain burns the fire up to 30% faster.
- **Menu in VR:** the `wrist` module. B or Y opens it: go back, volume, smooth turning, mute. In the tutorial those buttons still skip it when held.
- **Camper and well:** in `build_woods.mjs`. The monster cannot see you inside the camper while your flashlight is off (`woods.hid`), but it still comes for you when the fire is out.
- **Slow devices:** the `perf` module draws less when the picture stutters. If the graphics crash, the game saves and reloads.

# Ravine Radio

A private chat for friends in `chat/`: open `chat/`, pick a nickname, make a room and send the invite link. Typing, live voice, blocking, and up to 10 people.

- **How it connects:** straight between devices with PeerJS (`chat/lib/`, MIT), using its free public server only to find each other. One person's device passes the messages on, and somebody else takes over if they leave.
- **Messages:** the last 300 per room are kept on each person's own device. If nobody with a copy is in the room, newcomers don't see older ones. There is no public list of rooms.
