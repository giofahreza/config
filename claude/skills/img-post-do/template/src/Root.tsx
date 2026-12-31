import { useEffect, useState } from "react";
import { staticFile, Still, useDelayRender } from "remotion";
import { Card } from "./Card";
import { Carousel } from "./Carousel";
import { News } from "./News";
import type { Post } from "./types";

const FONTS = [
  ["CardSans", "InterVariable.woff2"],
  ["CardMono", "mono.ttf"],
  ["CardRoboto", "roboto.ttf"],
];

// The layouts measure their text, so they are drawn only once the fonts are in.
const useFonts = () => {
  const { delayRender, continueRender, cancelRender } = useDelayRender();
  const [handle] = useState(() => delayRender("fonts"));
  const [ready, setReady] = useState(false);

  useEffect(() => {
    Promise.all(
      FONTS.map(async ([family, file]) => {
        const font = new FontFace(family, `url(${staticFile(file)})`, {
          weight: "100 900",
        });
        document.fonts.add(await font.load());
      }),
    )
      .then(() => {
        setReady(true);
        continueRender(handle);
      })
      .catch(cancelRender);
  }, [handle, continueRender, cancelRender]);

  return ready;
};

const PostImage = ({ post }: { post: Post }) => {
  if (!useFonts()) return null;
  if (post.layout === "compare") return <Card {...post} />;
  if (post.layout === "list") return <News {...post} />;
  return <Carousel {...post} />;
};

export const RemotionRoot = () => (
  <Still
    id="Post"
    component={PostImage}
    width={1080}
    height={1350}
    defaultProps={{ post: null as unknown as Post }}
    calculateMetadata={({ props }) =>
      props.post?.layout === "compare" ? { width: 1200, height: 1200 } : {}
    }
  />
);
