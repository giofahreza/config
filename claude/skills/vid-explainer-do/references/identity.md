# Channel identity (every video, every style)

What makes a video recognisably ours: one narrator, one palette, one drawing hand. These stay fixed; the story, structure, places and supporting cast change. This file wins over the style file and `scene.md` on look; only the user can change it.

Look at both pictures with the Read tool before drafting screen notes or drawing anything:
- `identity/professor-io.png`: the narrator, in three poses.
- `identity/drawing-style.png`: how everyone and everything is drawn.

## Narrator: Professor IO

A grey horned owl who is always the narrator, in every video. The voice is his.

**Fixed look:** big round head with two pointed ear tufts, pale face, huge round dark glasses with small amber hinges, amber beak and feet, dark bow tie, slate waistcoat with three buttons, white belly. Wings work as arms with feather fingers. The satchel, telescope, mug, book and slippers are props he may use. Never change his colours, glasses, bow tie or waistcoat; a topic may add one prop or hat.

**Character:** a nosy friend who cannot leave a question alone, not a lecturer. Eager when he finds a clue, sleepy and grumpy when a theory fails. He tells what researchers found and never claims to be an expert himself.

**On screen:**
- Within the first 15 s, at every turn of the story, and in the ending. In about a quarter to a third of the shots; the rest belong to the people and places in the story.
- He is inside the scene and does something: peers through the telescope, pulls a drawer, flies over a map, hides behind a sofa. Not standing beside a label and pointing, except in a rare short shot.
- He speaks for himself ("aku"), and the narration never talks about him as "Professor IO". No greeting or self-introduction. His name appears once at most, on a tag or prop. The font's serifed I keeps "IO" from reading as 10; do not redraw it as a plain stroke.
- When he faces the viewer while a line is spoken, his beak opens with the loudness of the narration and closes in the gaps. Elsewhere he need not talk.
- People in the story do not find him odd. He is the only animal who talks or wears clothes.

**Supporting cast:** the channel's recurring people, kept in `templates/characters/` (look at `templates/lineup.png`): Finn (young man), Tanya (woman), Ziggy (girl), Milo (boy) and Professor Leo (old professor).
- Use only those the story needs, not all of them in every video. They keep their names, faces and heights; `templates/README.md` lists their actions and clothes. Usual clothes unless the scene calls for others (a lab coat, pyjamas). The undressed outfits (`underwear`, `bikini`, `beach`) are for dressing them, not for videos, unless the user asks.
- Other people (a shopkeeper, a queue, a farmer) are the same characters with other hair, clothes and accessories through `wear`, kept small, turned away or behind the main action. Never the same character twice at close range in one shot. Vary the start frame of their actions.
- Draw a new person only when a face the cast does not have must be seen close, such as a historical figure; draw them as in `drawing-style.png`.

## Colour

`identity/palette.ts` is the only source of colour. Copy it unchanged into the project's `kit/`, and import `P` everywhere. No other colour is written in the code: shade and light are palette colours at an opacity.

- **Base:** slate, paper and cream cover most of every frame.
- **Amber is reserved** for Professor IO and the one thing the viewer should look at. If a shot's key point is amber, nothing else in it is but him.
- At most two other accents in a shot, each small.
- **Chapters differ by light, not palette:** day (`paper`, `sky`), evening (`cream` with a lamp pool), night (`slate6`, `blue`, one lit window), tension (`slate5` with `coral`).
- Not flat grey: a set needs light, mid and dark slate, plus cream or wood, and a light source.
- A slate owl vanishes on slate: put a lighter patch, lamp pool or window behind him, or a thin `paper` halo outside his ink line.

## Lettering and paper

- Font: `Mali` 700 from `@remotion/google-fonts`, for all text. Titles in capitals.
- Titles sit on the hand-drawn ribbon banner from the pictures; labels sit in a thin ink box, slightly uneven, on paper. No drop shadows or coloured pills.
- The pale blue-grey square grid is the channel's paper. Use it behind diagrams, title, end card and imagined spaces, not in place of a real room.
