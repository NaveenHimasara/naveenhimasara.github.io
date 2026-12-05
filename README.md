# Naveen Himasara: Project Portfolio

Live site: **https://naveenhimasara.github.io**

Every project has its own folder in `projects/<project-name>/`:

```
projects/oil-detector/
  project.json   <- all the text (the 7 answers, numbers, captions)
  images/        <- pictures (shown in name order: 01-..., 02-...)
  videos/        <- videos (.mp4 H.264 or .webm). A picture with the same name = video poster
  index.html     <- made by the build script, do not edit by hand
```

## Add a picture or a video
1. Put the file into the project's `images/` or `videos/` folder.
2. (Optional) add a caption in `project.json` -> `"captions": {"file-name.mp4": "My caption"}`.
3. Run `python tools/build.py`
4. Commit and push. GitHub Pages updates in about a minute.

Keep each file under 100 MB (GitHub limit). For phone videos, H.264 MP4 plays everywhere.

## Add a new project
Copy any project folder, rename it, edit `project.json`, add pictures, run `python tools/build.py`.
Categories: `robotics`, `vision`, `agents`, `embedded`, `tools`.

## Contact details
Edit `site.json` (`email`, `phone`, `linkedin`, `github`). An empty value hides that button.

Note: `tools/content.py` holds the first version of all texts. Running it again overwrites every
`project.json`, so after the first build edit the `project.json` files directly.

© 2026 Naveen Himasara. The pictures, videos and texts are my own work and may not be reused without permission.

## Drawings (SolidWorks PDFs)

The PDF is never uploaded. Turn it into protected sheet pictures, then build:

    python tools/prep_drawings.py <slug> "path/to/drawing.pdf"
    python tools/build.py

Then create `drawings/<slug>/drawing.json` (copy an existing one: title, tagline, org, date, summary,
contents, stats, order). Sheets are watermarked and stored shuffled; the viewer rebuilds them on a canvas
with right-click, save and print turned off. No web page can fully block screenshots or a phone camera.
