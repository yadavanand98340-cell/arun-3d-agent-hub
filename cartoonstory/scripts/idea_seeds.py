#!/usr/bin/env python3
"""Random starting points for ideas, so that two people (or two videos) never get the same ten.

  python idea_seeds.py [--n 24] [--seed 7]      prints seeds: family + things that must somehow be in the story
A seed is a spark, not an idea. Bend it, join two, throw most of them away. It skips families and big moments of the last videos in ~/CartoonStory/history.json."""
import argparse, json, os, random
ap = argparse.ArgumentParser(); ap.add_argument('--n', type=int, default=24); ap.add_argument('--seed', type=int); a = ap.parse_args(); R = random.Random(a.seed) if a.seed is not None else random.SystemRandom()
# weight = how many of the ten ideas should come from here (see STORY.md part A)
FAM = {'everyday act, new rule': 3, 'city with one absurd law': 2, 'secret of somebody at home': 2, 'hidden identity': 2, 'swapped or restarted life': 1}
ACT = 'walking,sleeping,eating,breathing,talking,laughing,crying,sneezing,yawning,blinking,whistling,singing,dancing,jumping,climbing stairs,swimming,falling,waiting in line,saying sorry,saying thank you,saying no,telling a lie,keeping a promise,forgetting,remembering,reading,writing by hand,drawing,cooking,washing dishes,cleaning a room,tying shoes,opening doors,knocking,hugging,shaking hands,waving,being late,being on time,losing things,finding things,counting,guessing,listening,looking in a mirror,taking a photo,answering the phone,sending a message,riding a bike,driving,throwing,catching,carrying bags,fixing broken things,growing plants,feeding animals,giving presents,sharing food,asking questions,winning,losing,getting older,being bored,dreaming,smelling,tasting,feeling cold,feeling pain,being afraid,sitting down,standing still'.split(',')
WHO = 'little sister,big brother,father who works nights,mother with two jobs,grandfather who says little,grandmother who talks to everybody,new stepfather,twin,cousin from far away,aunt nobody invites,neighbour across the hall,bus driver,school cook,strict teacher,crossing guard,baker,postman,shopkeeper,best friend who is moving away,old rival,new kid who speaks another language,dog,cat,parrot,baker\'s daughter,uncle who tells tall stories,coach,librarian,piano teacher,taxi driver,nurse,firefighter,lonely man on the bench,kid nobody picks'.split(',')
PLACE = 'laundromat,swimming pool,airport,train,ferry,supermarket,bakery,cinema,museum,library,zoo,amusement park,football stadium,ski lift,campsite,farm,harbour,lighthouse,fire station,hospital corridor,post office,bank,town hall,market,rooftop,basement,elevator,parking garage,wedding,birthday party,school play,bus stop,barber shop,hotel,ice rink,theatre,TV studio,space museum,car wash,restaurant kitchen,flower shop,lost luggage office,mountain hut,radio station'.split(',')
THING = 'key,umbrella,old phone,left shoe,backpack,red scarf,spoon,lunch box,bicycle bell,coat with too many pockets,photo with a missing corner,jar of coins,toy car,ladder,suitcase,broken radio,music box,calendar,notebook,button,balloon,flashlight,alarm clock,cassette,recipe card,ticket stub,glove,hat,magnet,chess piece,kite,chair with three legs,doorbell,map,mug,teddy bear,thermos,whistle,yo-yo,remote control'.split(',')
NUM = 'seconds,minutes,days,years,meters,floors,kilos,degrees,steps,words,people,cities,dollars,doors,letters,songs,birthdays,centimeters,decibels,questions,colors,lives'.split(',')
SEC = 'does something every day at the same time and never says why,always takes the longer way,keeps one thing nobody may touch,always leaves the last piece,pretends to be bad at something,knows your day before you tell it,never sits in one particular chair,always laughs at the wrong moment,writes the same name on every list,says goodbye twice,always carries two of everything,hums the same tune,never talks about one summer,always waits until the light is off,counts something under the breath'.split(',')
BIG = ['a countdown everybody counts', 'the truth shown to the whole town', 'a face to face', 'a chase', 'a rescue', 'a goodbye with a known date', 'a public mistake that turns out right']
WANT = ['a friend who likes you without the power', 'time with a parent', 'to be asked instead of told', 'somebody who waits for you', 'to say sorry in time', 'to be seen by a sibling', 'to belong at one table', 'to make somebody at home laugh again', 'to give back what somebody gave up for you', 'to be allowed to be ordinary']
hist = []
try: hist = json.load(open(os.path.join(os.path.expanduser('~'), 'CartoonStory', 'history.json'), encoding='utf-8'))[-4:]
except (OSError, ValueError): pass
old = json.dumps(hist).lower(); big = [b for b in BIG if b.split()[1] not in old] or BIG; last = str((hist[-1] if hist else {}).get('family', ''))
fam = [f for f, w in FAM.items() if f != last for _ in range(w)]; k = lambda L: R.choice(L)
order = []
while len(order) < a.n: R.shuffle(fam); order += fam
for i, f in enumerate(order[:a.n], 1):
    base = {'everyday act, new rule': lambda: f'{k(ACT)} (or {k(ACT)}) + what grows: {k(NUM)}', 'city with one absurd law': lambda: f'a town where {k(ACT)} is forbidden, costs something, or never stops; who profits? + place: {k(PLACE)}',
            'secret of somebody at home': lambda: f'{k(WHO)} {k(SEC)} + object: {k(THING)}', 'hidden identity': lambda: f'at the {k(PLACE)} everybody takes you for a nobody; really you are ... + who finds out first: {k(WHO)}', 'swapped or restarted life': lambda: f'you live as / start again as: {k(WHO)} + place: {k(PLACE)}'}[f]()
    print(f'{i:2}. [{f}] {base} | want: {k(WANT)} | big moment: {k(big)}')
print(f'\nLength for this video: about {R.choice([17, 18, 19, 19, 20, 20, 20, 21, 21, 22])} minutes (change it if the story wants it, but stay between 17 and 22).')
