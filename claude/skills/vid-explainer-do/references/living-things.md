# Living things and what they hold

For every body, hand, paw or animal drawn new, and everything held or worn. These are the faults that reached a finished video: claws under the fingers, a tongue beside the mouth, a stamp floating next to a closed wing, a monkey walking backwards on the spot, a grown scientist with a teenager's face.

## Before drawing
Look at a real picture or skeleton diagram of the animal or hand, in the view the shot needs. Write down, as a comment above the component: how many digits, which way each joint folds, what lies over what, where each attached part has its root. Do not draw it from memory. `kit/hand.tsx` and `kit/cat.tsx` in the templates already hold close-up hands, paws and a cat: use them first.
- One view per creature: a paw or hand seen from above is never laid on a body seen from the side. A moving limb is one chain from the shoulder (shoulder, elbow, wrist, paw), not a paw that slides.
- A cut-off arm shows no end of its own: the edge of the photo or page cuts it.

## Attached parts
- Draw a part inside the group of what it grows from, with its root at 0, 0. Never at page coordinates: they come loose as soon as the parent moves. Make it a prop of the parent (`tongue={0.6}`), not a path in the scene.
- Order: nail and claw over the finger, rooted on its top side; moustache over the mouth, its middle on the middle of the lip (`lip` in the templates); tongue out of the mouth, over the lower lip; glasses under a big nose; near limbs over the body, far limbs behind it.
- Mark it with `data-on` (see `templates/README.md`), so that the audit measures it.

## Held things
- The point where it is gripped is 0, 0 of its group, and that point is where the hand is. A closed fist ends nearer the wrist than open fingertips.
- An arm has a length. A helper that aims a hand at a point throws when the point is out of reach; then move the figure, not the prop. Professor IO's wings are very short.

## Movement
- Legs are driven by the distance covered, never by time: `gait(x / scale, stride)` from `kit/gait.ts`. A foot on the ground stays where it is while the body passes over it; it is lifted only while it swings forward.
- Four legs, seen from the side: the hind knee points forward, the elbow points back. Most mammals step hind left, fore left, hind right, fore right (`WALK.other`); most primates pair hind left with fore right (`WALK.primate`).
- An animal that moves sideways has its head in profile. Climbing is a gait along the trunk with three limbs holding on.
- Feet take their height from what they stand on (a function of x for a sloping branch), not from a typed number.
- Leave room for tails and long parts between figures that follow each other.

## Extras
- Tanya and Finn are young. A researcher, parent or teacher made from them needs a grown face (lines beside the mouth and under the eyes), grown-up hair and clothes with folds and a waist. A grown woman also gets an adult build, clearly readable but in proportion, under ordinary closed clothes: `grown()` from `characters/tanya/grown.tsx`. Tanya herself, teenagers and children keep their bodies.
- A new combination of clothes is looked at in close-up while the character talks, not on the wardrobe sheet.

## Effects
Anything that stretches, drips, sprays or glows must be recognisable in a still by someone who has not heard the narration: right colour, thick where it holds on and thin where it is stretched, close to its source. Before rendering, a reviewer who does not know the story names every such thing from a still; a wrong or missing answer means redraw it.
