# Hero and cast
The look (round white head, ink outline, clothes) is the style. The PERSON must be the channel's own: hair, clothes and colours nobody else uses.

## The main hero
Show `style/hero.jpg` and ask one question: "Start with our main hero, or make your own?"
- **Main hero** (also when they say "just start" or do not answer): copy `style/hero_default.json` to `~/CartoonStory/hero.json`. Say once: other people use this hero too; an own hero is what viewers remember, and it can be changed any time before the second video.
- **Own hero:** ask what they imagine (or "surprise me"), then make three.

## Three own heroes to choose from
Make three that differ in hair shape, outfit AND main colour, and do not look like the main hero. Rules: strong hair or hat silhouette; one bright main colour for the top; one accent (scarf, glasses, hat); trousers dark. **Not allowed: a bald or hairless hero in a blue hoodie.** That is the character of an existing channel; a copy gets confused with it. If the user asks for it, say so in one sentence and offer their own hero.
Put them in a tiny project: `script.json` with one line, `story.json` with the three as cast (`you` = the first), one shot `{"l":1,"set":"street","cam":{"p":"two"},"who":[{"c":"you","at":[-1.2,0],"f":"rc"},{"c":"b","at":[0,0],"f":"c"},{"c":"d","at":[1.2,0],"f":"lc"}]}`, then `build.py` and `render.py <project> --still 1`. Show the picture.
Save the winner as `~/CartoonStory/hero.json` and copy it into every story.json as `"you"`.

## A person
`{"h":1.3,"hair":"#f0662a","brow":"#7a2a14","style":"spike","top":"#f6b81f","coat":1,"hood":1,"scarf":"#22a594","pants":"#4b3a8c","shoes":"#e2473f","freckles":1}`
- `h` height in meters: small child 1.0, child 1.2-1.3, adult 1.55-1.7. `w` body width 108-150 (128 normal).
- `style`: spike bob bun crop side long curly afro buzz mohawk pigtails pony bald none. `hair`, `brow` colours; `thick` eyebrow 10-22.
- Top: `top` colour plus one of `coat` (raincoat), `shirt` (open jacket, give the shirt colour), `apron`+`trim`, `hoodie`+`cord`, `stripes`. `hood`, `sleeve`, `cuff`, `tie`, `scarf`, `skirt`, `pack` (backpack), `badge` (text), `pocketbadge`.
- Face: `lash`, `blush`, `freckles`, `glasses` (colour), `old` (wrinkles), `beard`, `moustache` (colours), `ring`.
- Hat: `hat`: cap beanie hardhat police crown chef party santa, with `hatc` colour.
- `skin`: heads are near white in this style; keep `#ffffff` or a very light tint.
- Animal: `{"animal":"dog","h":1.0,"fur":"#e0a45a","belly":"#fff1da","patch":"#a8623a","ear":"#a8623a","collar":"#e2473f"}` or `"cat"` with `stripe`. Poses: stand, sit, walk, run, sleep.
Each side character: one detail that tells who they are (cap + moustache = driver) and one colour that is not the hero's. Extras need no cast: use `kid1`, `kid2`... or a `crowd`.
