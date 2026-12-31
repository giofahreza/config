// The shape of post.json for each layout.
export type Compare = {
  layout: "compare";
  headline: string;
  subheadline: string;
  tagline: string;
  code: string[];
  tree: { top: string[]; columns: (string | number)[][][] };
  old: { title: string; body: string };
  new: { title: string; body: string };
  footer: string;
};

export type List = {
  layout: "list";
  title: string[];
  subtitle: string;
  items: {
    name: string;
    meta: string;
    note: string;
    // Real measured numbers only. Leave both out for an unmeasured ranking.
    value?: number;
    label?: string;
  }[];
  source: string;
  footer: string;
};

export type Slides = {
  layout: "slides";
  slide?: number;
  brand: string;
  theme: {
    ground: string;
    text: string;
    muted: string;
    button: string;
    accent: string;
    edge: string;
  };
  slides: {
    title: string;
    body: string;
    shot?: string;
    crop?: number[];
    width?: number;
    fan?: string[];
    link?: string;
  }[];
};

export type Post = Compare | List | Slides;
