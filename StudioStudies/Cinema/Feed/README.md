# World Shift • Feed

Open Review.html in this folder to compare the change with Focus or play the Feed.mp4 export. In the Resolve project AURA - Five Studies, use World Shift • Feed. The backup Feed.drp requires the same linked media as Focus plus plates/ScrollPost.mp4.

The take starts at frame 480 of Video.mp4. The original framing and push occupy frames 0–30 of this cut. The camera pulls back on frames 32–42 and the post slides up from frame 38. The action row, caption, two comments and a glimpse of the Ice watch move together. The die takes over at frame 60. From frame 74 on, the timeline reuses the Focus shots. All times are at 30 fps.

The account labels, comments, heart and engagement metrics are fictional editorial elements. This is a private review. The UI controls come from the earlier Focus reference. See the Focus source notes for platform permission limits. The second post uses the existing AURA watch animation.

## Rebuild

Use the same local dependencies as Focus, including its ui directory and the Continuum portrait textures. The second post requires Cinema/Ice/plates/IceTime.mp4. Run in a scratch copy from StudioStudies.

```sh
mkdir -p Cinema/Feed/{proof,plates,die}
PYTHONPATH=source:Cinema/src:Cinema/Continuum/src:Cinema/Focus/src python3 Cinema/Feed/src/feed.py
```

The script generates a 43-frame plate for frames 31–73. Edit the comment lines in section and the zoom and scroll timing in compose. The assembly in src/cut.lua expects the Focus media bin, a fresh timeline name and the project globals set up in source/run.sh. It starts a render. The review script adds the original audio to the silent picture. Private media and exports stay outside the repository.
