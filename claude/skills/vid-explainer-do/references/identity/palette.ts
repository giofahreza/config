// The channel palette. Copy unchanged into <folder>/remotion/src/kit/palette.ts.
// Every colour in a video comes from here; see references/identity.md for how to use it.
export const P = {
  ink: "#0f1319", // outlines, lettering
  paper: "#f1f5f9", // page, light walls, the owl's halo
  grid: "#ccd4da", // grid lines, far outlines
  cream: "#f1e8d4", // cloth, books, warm paper

  // Slate: the base of every set, garment and prop, light to dark
  slate1: "#d6e0e8",
  slate2: "#acbac8",
  slate3: "#818e9d",
  slate4: "#596575",
  slate5: "#434b57",
  slate6: "#2b323a",

  // Accents
  amber: "#eaae4e", // Professor IO's beak and feet, and the key point of a shot. Nothing else.
  coral: "#ea6666", // warnings, wrong answers, organs, one detail on clothing
  teal: "#5abac6", // right answers, one detail on clothing
  sky: "#aedef6", // glass, screens, sparks, daylight
  blue: "#5a7e96", // books, water, night windows

  // The world: only for things that would be unrecognisable in slate
  wood: "#98887b",
  leaf: "#7f9a86",
  blush: "#f6ae96",

  // People
  skin1: "#f6d2ae",
  skin2: "#e0ac80",
  skin3: "#c68a5a",
  skin4: "#8a5a3c",
  hairBlack: "#2a3642",
  hairBrown: "#4a342c",
  hairGrey: "#d8dcdf",
} as const;
