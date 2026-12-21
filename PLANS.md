# Hollow: saved plans for later

## 1. In-game computer in the stump (build when asked)

- An old computer on a wooden desk inside the spawn stump: a chunky, flickering green-on-black screen and a big keyboard in front of it. Our own design, not a copy of Gorilla Tag's.
- In VR you poke the keys with your hands. Each key clicks down with a sound and a buzz in the controller. On screen and phone you walk up to it and type on your real keyboard.
- Pages, switched with keys along the side:
  - **ROOM:** type a code and press ENTER to join, or press CREATE for a new room with a random code. The screen shows the code so you can read it out to friends.
  - **NAME:** the name other players see above your head.
  - **COLOUR:** body and hand colour.
  - **MODE:** Story, Survival or Nightmare, plus the Survival map. In multiplayer, the room creator picks.
  - **TURN:** snap or smooth turning, and the snap angle.
  - **QUICK PLAY:** join any open room.
- Useful before multiplayer: a VR player could pick a mode and map, change turning and start a run without taking the headset off. ROOM, NAME and COLOUR sit there ready and start working once multiplayer is added.

## 2. Multiplayer (after the game is finished)

- **Ways in:** Quick play (any open public room), room codes like `HOLLOW-4821` (public or private) and invite links (`...?room=4821`).
- **Menu:** a fourth card, Multiplayer, with Quick play, Create room and Join with code. You also pick the mode (Story co-op, Survival co-op, or a monster tag mode) and the player limit (4–8).
- **Lobby:** everyone spawns in the stump as hooded bodies with floating hands. The room creator slaps a START board to begin.
- **Monsters:** the room creator's game runs the monsters and sends their positions to everyone. If they leave, the next player takes over.
- **Server:** a hosted realtime service, such as Supabase or Firebase on the free tier, is the recommended option. The other options are a free peer-to-peer matchmaker (PeerJS) or our own server.
- **What's already done:** the game can already package each player's head, hand and velocity data (`moveState()`), and it can smoothly replay another player's movement (`RemoteBody`).
- **Order:**
  1. Host the game on its own page, such as GitHub Pages. The claude.ai link may block live connections and VR for friends.
  2. Set up the realtime account.
  3. Add room codes and invite links, with players seeing each other in the stump.
  4. Add Quick play.
  5. Sync the monsters, collectibles and endings.
  6. Optional: proximity voice chat, where Subject 9 can hear your mic.


## Multiplayer status (added)
- Done: room codes over PeerJS (free public server, no account), host keeps the room, another player takes over if the host leaves, up to 10 players, players see each other's creature, hands, name and cosmetics, version check, lab computer with pokeable keys, Multiplayer panel on screen.
- Each update: bump GAME_VER in index.html (a hash also blocks mismatched games automatically).
- Done: shared monsters (the host's game runs them, others follow; anyone looking at the beast freezes it), owner badge (turned on by opening the owner's private link once per device; only a hash of the code is in the game).
- Next: monsters hunting the nearest player instead of only the host, shared presents/fuses/cogs/doors, Quick play, proximity voice chat.
