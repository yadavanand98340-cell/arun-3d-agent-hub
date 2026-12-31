# Building shots

## 1. story.json
`{"title":"...","cast":{"you":{...},"mom":{...}},"sets":{"canteen":{...}},"music":[[1,"play"],[80,"tense"],[140,"sad"],[190,"warm"]],"tail":1.2}`
Music moods: play, warm, tense, sad, epic, none. Number = script line where it starts. Use "none" for the quiet before a big moment. Change mood 6-12 times in a video.

## 2. A shot
`{"l":12,"at":0.5,"set":"schoolyard","time":"day","cam":{"p":"low","a":-10,"move":"push"},"who":[...],"props":[...],"crowd":{...},"over":[...],"sfx":[...]}`
- `l` = script line number (from 1) it starts on. `at` = 0-1, how far into the line (for a 2nd or 3rd shot inside one line). Lengths are automatic.
- **All times inside a shot are 0-1 of the shot**, not seconds.
- World: x left(-)/right(+), z back(-)/front(+), in meters. The camera looks from the front. Rooms are about 6 wide, back wall near z=-2.4; act at z -1 to 0.6.

## 3. Actors
`{"c":"you","at":[-0.6,0],"f":"r","do":[["stand",0],["point",0.35]],"ex":[["smug",0],["shock",0.5]],"hold":"phone","talk":true}`
- `f` facing: r l c (camera) rc lc (three-quarter) b br bl (from behind). Use rc/lc most; c for big feelings.
- `do`: a pose, or a list of [pose, time]. The change is a wind-up, a fast snap, then a hold. `ex`: same for the face.
- `to`: [x,z] walks or runs there (`go`: [start,end] of the move, 0-1; `arc`: jump height). Speed picks walk or run.
- `hold`: an item or `{"k":"backpack","t":"50 KG","s":2.3,"from":0,"to":0.5}` (t text, s size, from/to when it is in the hands, dy moves it).
- `grip`: what the hands really hold in the place. **Every `pull` and `push` needs a `grip` or a `hold`; without it the figure pulls the air.** A point: `"grip":[-0.2,0.98,-2.2]` (x, height, z; this is the left handle of a `doubledoor` standing at 0,-2.32). Another person: `"grip":{"who":1,"y":0.3,"x":-0.1}` (the second person of the shot, by the waist). One hand: `{"at":[x,y,z],"hands":1}`, a knocking fist adds `"knock":1`. Something sticky or elastic: `{"at":[x,y,z],"stretch":"#ff8fc0"}`. Stand about 0.55 beside the point, facing it, at nearly the same z. The thing must be visible in the picture, so nobody has to ask "what is he pulling?". The hands let go when the next pose starts.
- Any other hand item: draw it once in story.json and use the name everywhere (hold, insert, grab): `"items":{"mop":{"parts":[["line",0,-330,0,190,14,"#c98a4a"],["poly","#f4efff",-26,180,26,180,74,285,-76,285],["box",-34,164,68,30,8,"#3f8fc0"]]}}`. Origin = the grip, up is negative, 100 = a hand's width. Parts: box x y w h round colour | oval x y rx ry colour | ring x y radius width colour | line x1 y1 x2 y2 width colour | poly colour x1 y1 x2 y2 ... | text x y size "T" colour; a last `{"rot":30}` turns a part. The things a story talks about (its key, its bell, its mitten) must be seen: make 5-15 of them. Small things: `"s":1.8` in the hand, or a `grab` close-up.
- `look`: c l r up down back. `land`: time of a landing squash. `y`: height (standing on something). `talk`: mouth moves while the narrator says this person's words. `loop`: extra motion (nod, no, shiver, bounce).

## 4. Camera
`p`: wide full medium close face low high top side two ots. `on`: actor index (default 0). `a`: angle -14 to 14. `zoom` `dx` `dy` small corrections.
`move`: creep push pull punch (fast, `when` 0-1) pan drift orbit tilt hold follow. Without `move` a small drift is added.
`full`, `medium`, `low` follow ONE person (`on`); a second one more than about 1.5 m away is cut off. Two or more who act together (throw and catch, give and take) = `two`, which frames everybody. `ots`: over the shoulder; needs two actors, `"on":0,"over":1,"side":1` (the second one is placed by itself).
`"shake":0.1` on the shot = a hit at that moment.
Rhythm: 30-38 shots a minute, median 1.4-1.9 s. Size changes at nearly every cut. A new place starts wide or full. A feeling is close or face. A joke = setup in medium, reaction in face with `"still":1`. Hold a big emotional shot 3-4 s; it works because the rest is fast.
A number: cut to it about half a second BEFORE the voice says it, so the eye is already there. A reaction: the eyes move first, then the head, then the hands. One gesture per shot, then hold it still; arms that never stop look nervous.

## 5. Places
Ready places, by name. Another place: change one, `{"base":"kitchen","room":{"wall":"#cfe0ee"},"add":[{"k":"tv","at":[1,-2]}],"remove":["rug"]}`, or make one:
`{"room":{"w":6,"d":5,"wall":"#efe3c8","pat":"dots","low":"#5aa98c","side":"#8fb5a6","floor":"wood","fc":["#c98a56","#b97a48"],"windows":[0.2],"curtain":"#f0b23e"},"items":[{"k":"sofa","at":[0,-1.6],"rot":0,"c":"#3f7f86"}]}`
`pat`: plain dots stripes leaf tiles bricks planks panel. `floor`: tile smalltile checker wood terrazzo carpet rubber concrete court. `gloss`:1 shiny floor. `windows`: z positions on the left wall (the sun comes from there).
`{"outdoor":{"ground":"paving","road":1,"back":"houses","sky":"day"},"items":[...]}` ground: paving grass sand snow concrete asphalt track. back: houses city park hills forest school sea dunes snowhills mountains stands none.
`time`: day sunset night grey. Items take `at` [x,z], `y`, `rot`, `s`, `c` colour, `t` text, `w` width. 10-18 items; furniture along the walls, the middle free for acting.
**Every story gets its own places.** Read the script, list every place it needs, then build them in story.json `"sets"` BEFORE the first shot: 10-16 places in a full video, at least 6 of them your own, not ready ones. A ready place is a start: change walls, floor, windows, colours and 5+ items so it is THIS school and not every school. Two videos never share the same set of places (`history.json`).
Nothing fits? Make the object: `{"k":"build","at":[1,-2],"parts":[["box",0,0,0,1.2,0.8,0.5,"#c94b3f"],["cyl",0.4,0.8,0,0.1,0.5,"#cfc7d4"],["ball",-0.3,0.8,0,0.16,"#ffd34d"],["sign",0,1.5,0.1,0.9,0.3,"TICKETS"]]}`. Parts: box x y z w h d colour | cyl x y z radius height colour (top radius) | ball x y z radius colour | ring x y z radius thickness colour | sign x y z w h text (ink, paper) | glow (a shining box) | glass (a see-through box; for a window with sky use glow in light blue). y = the bottom of the part; a last `{"rx":0,"ry":0,"rz":45}` turns it. 4-12 parts are enough: big clear shapes, 2-3 colours, one funny detail. Real sizes in meters (door 2.1, table 0.74, child 1.3).
Test all places first: one `wide` shot in each with the hero in it, `render.py <project> --sheet`, look, fix. Good place = you know in one second where you are, one main colour, one contrast colour, light on the hero, nothing grey and empty.
**Living background.** Public places fill themselves: people chat, wait and walk past, and never walk through furniture. `"extras":0` on a shot = nobody (night, secret, lonely moments); `"extras":3` or `{"walk":2,"n":2,"kind":"adults"}` = your choice. An own place gets people with `"people":[walkers, standing, 1 for adults]` in its set.
`props`: the same 3D items, but moving: `{"k":"car","at":[-5,2],"to":[4,2],"rot":0}` (also toy = end height, spin, arc).
A `crowd` lives by itself (looks around, chats, changes pose); give `do` only when all must do the same. `crowd`: `{"n":5,"area":[x0,x1,z0,z1],"f":"c","do":["stand","laugh"],"ex":["shock","grin"],"kind":"adults"}`.

## 6. Inserts and overlays
Insert = one big thing fills the screen; about 1 shot in 10, always when a number or an object matters: `{"l":5,"insert":{"k":"dial","from":12,"to":50,"max":100,"suf":" KG","t":"YOUR BAG"}}`
object {item,t,c,s,y} | bag {n,each,t} | phone {name,msgs:["text",{"t":"reply","me":1}]} | note {lines} | calendar {from,to,t} | clock {from,to hours} | dial {from,to,max,suf} | choice {options,pick,t} | photo {who,t} | list {t,items} | bars {items:[["You",9],["Dad",3]]}. grab {item,t,s} (a huge hand brings the thing in) | press {t,c,when} (a finger pushes a big button) | letgo {c,when} (a fist opens and drops a strap). These three take the hero's own sleeve; `who`:"mom" for somebody else. Use a big hand 2-5 times a video, when touching, taking or letting go IS the story.
`bgc`: two background colours, change them with the mood.
Overlay `over`: `{"k":"label","t":"50 KG","on":0,"at":0.4}`. Text on screen only for numbers, names on objects and very short words; keep it off faces and hats (on people use `label`; `text` at y 930-985 is free under an insert). text {t,x,y,s,c or counter:[a,b],suf} label hit papers speed focus mark {t:"!"} bubble {t|item,think:1} arrow {x,y,a} money confetti hearts notes sparkle dust rain snow zzz dark flash fade cta {v:0 comment,1 like,2 subscribe}. Screen = 1920x1080.

## 7. Sound
`"sfx":[["clank",0.1,0.8]]` = name, time 0-1, volume. Names: assets/sfx/README.md, plus thud ting clank pop whoosh riser beep boom. Only sounds the picture makes; 8-15 a minute; nothing on plain cuts. Ask for each one: would the viewer miss it? If not, take it out. Never two loud sounds within half a second, and one sound per shot is enough. The first 20 seconds have 4-6 sounds: the voice owns the opening. Before the biggest hit, leave a hole of silence. Steps and hits come by themselves. Sad lines stay silent.

## 8. Look at every sheet picture
- Hands: do they touch what they pull, push, knock on or carry (`grip`, `hold`)? Is that thing visible?
- Is somebody already in the picture in the first frame? An empty first frame reads as a mistake.
- Does it show exactly what this line says? With the sound off, is it still clear?
- Face readable and not covered by a hand, a label or furniture? Right expression for THIS line?
- Main object big, facing us, not cut, not hidden behind a leg?
- Two people look at each other? Left stays left inside one scene?
- Lying (`lie`, `sleep`, `knocked`): the body lies left-right, feet at `at`, head to the left with `f`:"r". Turn a bed with `"rot":90` and set `y` to its top (bed 0.6, hospitalbed 0.8, bench 0.5).
- Feet on the floor, sitting people really on the seat (stool 0.6, chair 0.44: set `y`, or show them closer)?
- Same view as the shot before? Change size or angle.
- Three neighbours in a row with the same pose or the same face? Change one.
The first 30 shots get a second look.

## 9. All names
poses (83): block bow brush call carry carryboth catch cheer climb crossed crouch cry dance dragbehind drink eat facepalm fallback fists float fly gasp give hammer hero hips hold hug hug_knees jump kick kneel knock knocked laugh lean lie lift listen look march offer phone pickup pockets point pointback pointdown pointself pointup pray pull punch push pushup reach reachup run salute scared shock shoulder shrug shy sit sitdesk sitfloor sleep sneak squatlift stand steer sweep swim think throw tired type walk wave whisper windup write
loops (26): bounce brush chew climb dance float hammer jerk knock laugh no nod pump run scribble shiver sleep sneak sob steer strain sweepy swim type walk wave
expressions (23): angry bored cry dead glare grin happy hurt laugh love neutral panic proud sad shock sleep smug sneer soft strain suspicious tired wow
hand items (46): apple backpack bag ball banana barbell book bottle box burger cake clipboard coin controller crown cup dumbbell envelope fish flower gift hammer icecream key magnifier mic money openbook pancakes paper pen phone phoneback plaque plate plate25 remote sack sign stopwatch suitcase sword toothbrush torch trophy umbrella
3D items (110): armchair balloons barrel bathsink bathtub bed bench benchpress bike bin blackboard bookshelf boxes build building bunkbed bunting bus bush cake campfire car cashier cauldron chair chest christmastree clock computer cone counter crate curtain desk dishes door doubledoor dresser drip dumpster elevator fence fireplace floorlamp flowers food fridge fruitbowl garbagebags gravestone hood hoop hospitalbed house lamp laptop lockers machine mailbox mirrorwall monitor nightstand palm pendant picture pine plant podium pool poster punchbag roadsign rock rocket roundtable rug schooldesk seesaw shelf shopfront shopshelf shower skyscrapers slide smallplant sofa stage stall statue stool stove streetlamp swing table tent throne toilet tower toys trafficlight treadmill tree truck tv vending wallcab wardrobe washer weights window
sets (38): basement bathroom beach bedroom bossoffice castle cityroad classroom desert farm forest garage graveyard gym hall hospital kitchen lab livingroom mountain office park parking plane playground pool prison restaurant rooftop schoolyard shop snow spaceship stadium stage street suburb weightroom
overlays (22): arrow bubble confetti cta dark dust fade flash focus hearts hit label mark money notes papers rain snow sparkle speed text zzz
inserts (14): bag bars calendar choice clock dial grab letgo list note object phone photo press
camera (11): close face full high low medium ots side top two wide
moves (10): creep drift follow hold orbit pan pull punch push tilt
