# Ideas and script

## A. Ten ideas (the most important step: a weak idea cannot be saved later)
What the viewers of this style chose. All 39 videos of the biggest channel of the style (@toi-histoire, 0 to 648,000 subscribers in seven weeks), read on 28 Dec 2026. "x normal" = views compared with what the channel normally got at that moment, so late videos do not win only because the channel had grown.

| Family | What hit | What it tells you |
|---|---|---|
| **Everyday act, new rule** | choose your speed every morning 25.6M (32x normal), understand every language 13.1M (4x), breathe under water 8.7M (9x), talk to animals 8.3M | Something every viewer does every day. He starts to play the game in his head before he clicks. |
| **City with one absurd law** | nobody may touch the ground 6.5M (12x), pay to breathe 4.6M (7x, when the channel was tiny), nobody can stop walking 5.5M (5x), eating forbidden 7.3M, sleeping forbidden 7.2M | A need of the body, taken away. Everybody suffers, so everybody is funny. Somebody profits. |
| **Secret of somebody at home** | grandmother trained you for 10 years 41.6M (7x, the biggest of all), mother 11.5M (2x) | Your normal childhood was something else. Love told as a secret. |
| **Hidden identity** | weakest in school is really the strongest 10.5M in 3 days, mafia boss as a student 9.2M in 2 days | The viewer knows, the others do not. Together with "the only one who understands babies" (4.4M in one day) they get the most likes per view. |
| **Swapped or restarted life** | same body as a hard father 7.7M, nobody ever saw your face 7.6M, born again with all memories 4.5M | You learn to like somebody you judged. |
| **Weak: do not offer** | nine videos about a crush 0.2-0.9M, anime powers 0.8M, turn into anything 0.8M, see everybody's future money 0.8M | One situation in one room, no growing rule; "you can do anything" has no limit; foreign characters are not yours. |

**1. Look again, live.** The table gets old. Open the channel's newest and most popular videos and search YouTube ("what if you", "what if your", "in this city", "everyone thinks you", "et si tu") with your web or browser tool. Note what came out in the last 2-3 weeks, title, views, date, length. If a page does not open, say so and work with the table; never invent numbers.
**2. Get sparks.** Run `python SKILL/scripts/idea_seeds.py`. It mixes acts, people, places and wants at random, new every time. Without it you would offer everybody the same ten.
**3. Make 25 ideas, keep 10.** Every one must pass all of these; throw it away if you hesitate:
   - **One breath.** A ten-year-old repeats the rule after hearing it once. No "and also".
   - **Own questions.** Say the title and count: can you call out 8 "but what if I..." questions in ten seconds? This is what carries 20 minutes. Fewer than 8: out.
   - **Every home.** It touches something every viewer did today, or somebody he has at home or at school.
   - **A limit and a price.** One strict limit, and something the hero slowly loses without noticing.
   - **Somebody to love.** You can already say who the story is really about, and which harmless habit will mean something else at the end. No person, no idea.
   - **One picture.** The thumbnail is clear in half a second without words.
   - **20 minutes of new places.** At least 10 different places come to mind without effort.
   - **New.** It is not in your search, not in history.json, and not a found title with one word changed (steps to jumps, mother to father).
**3b. Is it taken? Search YouTube for EVERY one of the ten, one by one, by its rule and not by its title ("city laughing forbidden").** Hundreds of small channels copy this style every day, and they all make the first idea that comes to mind. Example, 28 Dec 2026: "in this city it is forbidden to laugh" came out on six small channels within five days; best result 307 views. The same goes for: every word costs money, dad is a superhero, king or god as a normal student, stop time but one person does not freeze, brother or grandfather trained you in secret, shadow does the opposite, 100% luck, a dollar per step. Rule: two or more videos with the same rule in the last 60 days = out, make another. What still breaks out for tiny channels is a PROVEN family with an UNSEEN corner: "trained in a prison for supervillains for 10 years" 305,000 views in two days with 501 subscribers; "the last human pretending to be a robot" 149,000 with 29,500.
So turn the first thought once more: change WHO has the secret, WHY it is done, or let the rule hit the least expected person. Not "your brother trained you" but "your brother has been losing to you on purpose for ten years".
If the search does not work today, say it openly: "I could not check if these are taken."
**4. Mix.** 3 everyday acts, 2 cities, 2 secrets at home, 2 hidden identities, 1 swapped life (one more or less is fine). No two ideas with the same wish or the same person. At least two that nobody has made in any form.
**5. Score** honestly out of 100: own questions 30, somebody to love 25, one picture 20, new 15, places 10. Ten times 90 is a lie. Sort by score.
Show each in this form, short:
`3. What If Every Door You Open Leads to Yesterday? - 84/100`
`   Rule and limit in one line. | You will ask: <the 3 best viewer questions> | Really about: <person>, in half a line, WITHOUT giving the ending away | Taken? <nothing found, or the closest real title, views, date>`
Then: which one you would take and why (one line), "Which number? Or say 'more' and I make ten new ones." On "more": run the seeds again, no idea twice.

## B. How these stories work
Measured on ten hits of this style. Take the METHOD. Never take a scene, line, name, object or twist from somebody else's video.

**1. Answer these six on paper before you write a line.**
- **Wish**: the power, secret or rule, in one breath.
- **Want**: what the hero really misses. Always a PERSON, never the prize: a friend who likes you for you, time with a parent, someone who waits. The wish hides the want; the ending pays it.
- **Friend**: one person who knows the secret from the first minutes and talks all the time. He tests the rule, finds the silly idea, teases you, notices what you do not. Without a friend the narrator has nobody to talk to and the story turns into a list.
- **Hidden meaning**: one small harmless thing that comes back at least 3 times as a habit or a joke (how somebody walks, a sound, a cap turned upside down). Nobody explains it. Near the end ONE question opens it, and the viewer sees every earlier scene again with new eyes. This is the strongest tool of all. Choose it first and build the story backwards from it.
- **Closed box**: something visible in the first minute that nobody understands yet (a locked button, a number that makes no sense).
- **Last picture**: a tiny funny proof that the story goes on.

**2. The beats.** The order is fixed, the scenes are free.
| When | What happens |
|---|---|
| 0-5 s | You are already inside a moment. The rule works, or a secret is said and at once contradicted. The title has asked "What if", so the first line may simply start: a time, a mistake, a sound. |
| to 1:00 | You find the rule by DOING: one try, a bigger try, one silly try. It solves a real small problem. First laugh before 0:20. The closed box is shown. |
| 1:00-2:30 | The friend joins. The call to action comes once, somewhere between 8% and 30%, as a joke inside a scene. |
| to 45% | **The viewer's questions.** Write down the 10 questions a viewer shouts at the screen ("does it work asleep? on a plane? who pays for it?") and answer the best 6-8 on screen in 15-30 seconds each. They all watch to see if THEIR question comes. Close the logic holes here, with jokes. |
| 25-70% | **The price.** Two or three small scenes where the hero misses something with the person who matters. The narrator says NOTHING about it. No comment, next scene. |
| 45-70% | The world finds out, or it gets too big. The friend or a number shows that something is wrong. |
| 70-85% | **The big moment**, in front of people, against a clock or a rule. Choose ONE kind and not the kind of the last 3 videos: a countdown, the truth shown to everybody, a face to face, a chase, a rescue, a goodbye with a date, a public mistake that turns out right. |
| 85-96% | **The second ending.** The noise is over and the story is not. One question, one short honest answer, and the hidden meaning opens. Then the hero REPAIRS it with an action from an ordinary day, not with a speech. Slow, few jokes. This is what people write about in the comments. |
| last 20 s | Back to normal, the last picture, stop on the laugh. |

**3. Little scenes.** 35-45 scenes of 15-30 seconds. Come in late, leave on the laugh. Each one: a want, an obstacle, and an answer nobody expected. If a scene can be cut and nobody would miss it, cut it.

**4. Few things, often.** One rule and one growing number in the whole story. 5-7 small things that each come back 3-6 times, each time with another meaning: a threat becomes a joke, a joke becomes a gift. More than 7 and the viewer stops counting. No long list of things "learned for the finale".

**5. Call to action, inside the story.** Invent a new one: each new subscriber drops one more plate into the bag; each like is one more person pushing the bus. The hero notices, reacts, begs them to stop. 10-15 seconds, then straight back.

**First minute, test:** play only the first 60 seconds. A stranger must laugh once, tell you the rule in one sentence, and have one question.

## C. The shape of the story: a new one every time
Take one that is not in history.json for the last 5 videos. Bend it; never fill it in like a form.
1. **Secret training**: a small daily habit was training you all along. You find out when it saves someone. Then: who trained the trainer?
2. **The rule**: a power with one strict rule. You bend it, you bend it more, you break it, you pay.
3. **The dial**: every day you choose a level. Low, silly, too much, and the day you must choose for somebody else.
4. **Underdog**: everyone thinks you are weak. You have a reason to hide it. Hiding costs more each time. One moment in front of everybody.
5. **Borrowed time**: something counts down. You waste it, you share it, you give the last part away.
6. **The trade**: each gain takes something small you did not notice. List what is missing. Get one thing back.
7. **Two sides**: first half your view. Second half shows the same scenes from the other person's view. Everything changes meaning.
8. **The exchange**: you live one day as somebody you judged.
9. **The lie that grows**: one small lie needs a bigger one. The top is as high as it is funny. The fall is honest.
10. **The collection**: 7 strange things to find, each with its own little story and one shared secret.
11. **Backwards**: start at the disaster. Go back. The viewer knows the end but not the why.
12. **The team**: nobody has the full power; four people have a quarter each.

**Length: 17-22 minutes, usually about 20.** The newest twelve videos of the channel above are 20-22 minutes long (one has 26); the older ones had 12-17. With the free voice (it reads about 235 words a minute) that is 4,100-5,150 words, aim at 4,500-4,900; with a slower ElevenLabs voice (about 180 words a minute) 3,200-3,900. `script_check.py` counts. Too short? Never stretch sentences or add talk: add a new viewer question with its own place and joke, or one more scene with the person it is all about. Too long? Cut the weakest scene whole.

**Pace.** Middle sentence 6-8 words. Of the narrator's own sentences about a third have 5 words or fewer (what people say may be shorter), one in seven is long (15+). At least one sentence in eleven is a question. A new place every 40-60 seconds.

## D. Voice
- Do not write a row of 3-word sentences; it sounds like a machine. Join them: "You lift the handle, you kick the bottom left corner, and you breathe on the lock." Then one short line for the punch: "Click."
- "You", present tense. The viewer is the hero. One narrator says everything, also what people say.
- **People talk in ping-pong, without "he says".** Question, answer, punchline: `"You bought a game?" "I walked to the bathroom."` It must be clear who talks from WHAT is said; put a name or an action in front when it is not (`Your mother puts down her fork. "Again?"`). At most 20 "he says / she asks" in the whole script; six hits have 5-12 each. A flat free voice needs a few more than an actor. One in three scenes is mostly talk.
- Short lines. Most have 3-9 words. One line = one picture. Then sometimes one longer line, so it breathes.
- No wise sentences ("Cold gum gives up", "I taught you to notice"). At most ONE in the whole script, near the end, in plain words of a real person. A parent says "Because you were hungry", not a proverb.
- Show, do not explain. Not "you are strong" but "The door handle stays in your hand."
- Exact things: 25 kilos, floor 18, 6:04 in the morning, a banana peel.
- A joke every 20 seconds: a dry reaction, a wrong conclusion, an animal that knows, someone who sees it at the worst moment.
- 4-6 people with a name and one habit (the driver who always honks twice). Bring the habit back at least 3 times; the last time it should move the viewer.
- The number grows on a ladder: 1, 2, 11, 50, 150. Say it, show it.
- Talk to the viewer once more in the middle, as a real question about the rule: "How much would your bag weigh tonight? Tell me in the comments."
- Kind heart, no blood, no hate, nobody is ugly or stupid by nature. Bullies get a reason, not a beating.
- Easy English. No "little did you know", "buckle up", "but here's the thing", "suddenly" more than once.

## E. Retention check (do it, then fix the script)
1. Write the times of the beats next to your script. Is every beat there? Is the first laugh before 0:20?
2. Table: small thing -> where it comes back (3-6 times) -> what it means the last time. The hidden meaning is in it and nobody explains it early. Tell the ending to yourself: could the viewer have guessed it from what he saw? He must be able to, and must not.
3. Is the question "what about...?" that you shouted yourself while reading answered on screen?
4. Mark every 150-200 words: is something open right there? If all is answered, open one before you close the last.
5. Read only the talking. Is it funny without the narrator? Do two people sound different?
6. Cut every line that repeats what we saw, explains a joke or tells the viewer what to feel.
7. After the big moment: at least 8% of the script left, and it is the best part.
8. Read it next to the last script in history.json. Same opening move, same kind of big moment, same kind of hidden meaning, same last line? Change it.
Show the user the script, and under it 3 lines: the wish and the want, the kind of big moment, the hidden meaning.

## F. script.json
`{"title": "...", "lines": ["First line.", {"text": "Second line.", "gap": 0.4}]}` - one or two short sentences per line, up to about 18 words. `gap` = silence after the line (default 0.16; 0.3-0.6 after a joke or a shock).
Write numbers so they are easy to say: "fifty kilos". `history.json`: `[{"title", "family", "minutes", "structure", "opening", "big_moment", "hidden_meaning", "last_line", "places"}]`.
