# Dataset

Training images are not committed to this repository. Collect them inside the
actual inspection chamber so the model learns the real camera angle, lighting,
and background.

## Layout

```text
data/raw/
├── organic/
├── paper/
├── plastic/
├── metal/
├── glass/
└── e_waste/
```

Put labelled `.jpg` or `.png` images in the matching folder.

## Collection guidance

- Aim for at least 200–300 varied images per category for a first model.
- Photograph items clean and dirty, whole and crushed, from the fixed camera.
- Include common local brands and packaging, not only stock photos.
- Keep one item per image, centred on the inspection tray.
- Photograph empty-tray and hand-in-frame examples separately; do not label
  them as a waste category.
- Hold out images from a different day for final testing so near-duplicate
  photos do not inflate the accuracy estimate.
- Remove images containing faces, documents, or other personal information
  before sharing a dataset.
