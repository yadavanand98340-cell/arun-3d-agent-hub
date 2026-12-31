# YouTube package
Order: title, description, thumbnail. Show each and ask for changes before the next.

## Title
Give 3, say which is best and why in one line. Under 70 characters if possible.
Shapes that work in this niche: `What If Your [person] Secretly [did X] for [N] Years?` | `What If You Could Choose Your [X] Every Morning?` | `Everyone Thinks You're [weak], But You're the [strongest] in School` | `What If Every [small act] Made [object] [bigger]?`
"You" or "Your" is in it. ONE word in capitals. It names the rule, never the ending. The thumbnail shows the number, so the title does not repeat it.

## Description
1. Two sentences in the story's voice that raise the question.
2. Chapters: from `data/lines.json` (times) and your chapters; first is 0:00, 6-10 of them, each name a small tease.
3. `💬` the comment question from the story.
4. One line: this is a fictional cartoon story. If the free voice was used: the voice is computer-made.
5. Three hashtags.

## Thumbnail: ONE, made in Google Flow (16:9)
**Model: Nano Banana 2.1**, 2 versions. It gives the glossy anime-comic look, white rim lines and deep blacks of this niche better than Nano Banana 3, which came out flatter and has a small daily limit. Start a NEW Flow project for every thumbnail: the agent remembers the last picture and mixes them.
You write the prompt; the picture is made in Flow. Show the prompt in a copy box. If you have a browser tool and the user is signed in to Flow, offer to run it there.

Before writing the prompt, think of three moments of the story and take the one a stranger understands without the title: the impossible thing AND the reaction in one look. Leave the outcome open.

What 18 thumbnails of the biggest channel of the style have in common, and how to get it:
- **FULL picture.** 3-5 people or animals, overlapping, cut off by the edges, camera very near. Each one has its OWN small joke (a goat eats the blanket, a grandmother rides on the fridge). No empty grass, wall or sky.
- **Hero's head = half of the picture height**, in the centre or a third. The EMOTION is extreme: two huge round eyes touching each other, tiny pupils, crooked brows, wide open or clenched mouth, sweat drops, pink hatched blush, bags under the eyes. Or the opposite: totally calm while everybody else explodes. Never a normal smile.
- **Side people are rich comic people**: warm skin, giant hair with many glossy strands, strong clothes, a mean smirk, a laugh, tears. Only the hero is simple and white.
- **Text: 0-3 words**, ultra-fat capitals, white + one yellow word (red only in a speech bubble), thick black outline. Or no words at all: one big round prohibition sign, a number on an object. No arrows.
- **Colour**: saturation around 53%, 14% of the picture almost black. Pure blue, turquoise, yellow, hot pink, red, green against each other; no brown, beige, grey, haze or colour filter. The main thing stands on its opposite colour.
```
Use the model Nano Banana 2.1, 2 versions, 16:9. STYLE: explosive glossy anime-comic YouTube thumbnail, hyper-saturated pure colours, extreme contrast, thick PURE BLACK ink outlines, a thin white rim light around every figure, hard-edged cel shading where the shadow side of clothes and hair is almost BLACK. RICH RENDERING: hair drawn with many separate glossy strands and white shine streaks, clothes with many sharp folds, wet highlights on eyes, sharp small details in every corner. Clean neutral daylight. NO brown filter, NO beige, NO grey, NO pastel, NO haze, NO flat simple shapes. CLOSE-UP composition, camera very near, the frame is completely filled, figures overlap and are cut off by the edges. SCENE: [one sentence: who, where, what is wrong]. HERO in the centre, his giant head alone takes half of the picture height: perfectly round pure white head with lilac shading, [hat or hair + pure colour], [clothes + pure colour], white cartoon hands [doing what]. [EXTREME EMOTION: eyes, pupils, eyebrows, mouth, blush lines, sweat drops]. RIGHT, huge, cut by the edge: [person 1, look, hair, clothes, face, what he does to the hero]. LEFT, cut by the edge: [person 2, the same]. BOTTOM LEFT: [an animal or a child with its own joke]. BEHIND: [a small extra joke]. BACKGROUND: [2-4 things, each with a pure colour, deep blue sky if possible]. TEXT at the top, huge, ultra-heavy fat rounded capital letters, slightly slanted, thick black outline and black drop shadow: "[WORDS]" in pure white and "[ONE WORD]" in bright yellow. No other text, no arrows, no logo, no watermark.
```
(With a sign instead of text: `a very big round red-and-white prohibition sign with [picture or word] in ultra-heavy black under the red bar, yellow shock lines around it`.)
Invent the scene, the jokes and the words new for each story, never the examples above.
Check at 160 pixels wide next to other videos of the niche: is it fuller or emptier, stronger or paler, is the hero's feeling clear in half a second? Pale or empty: write the prompt again and start fresh, do not edit. A small mistake (one face, one word): ask for ONE change and "keep everything else exactly".
Fill it from the story: the hero must be THIS channel's hero (same hair, clothes, colours). Offer to render a clean picture of the hero (`render.py --still`) to attach in Flow as a reference.
When the picture comes back, look at it at phone size (make a copy 160 pixels wide) and say at once what will hurt it: small face, unreadable or misspelled text, more than one idea, dark colours, something in the bottom-right corner, a hero that looks like another channel's.
