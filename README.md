# Skins of Power Llama

Official skins of [Power Llama](https://github.com/power-llama/power-llama), an audio player that loads classic
Winamp skins, and themes of its modern view. This project is not affiliated with Winamp.

## Llamelody

Llamelody is the mascot of Power Llama: a llama who laughs with her headphones on. The windows wear her poncho,
and the sliders its pompoms.

![The player, the equalizer and the playlist with the skin Llamelody](llamelody/screenshot.png)

Download [`llamelody.wsz`](https://github.com/power-llama/skins/raw/refs/heads/main/llamelody/llamelody.wsz), and open it with
Power Llama.

## Llamelody 98

The same llama as skins were in the nineties: her picture behind everything, few colors, chrome, and a display in
bright green.

![The player, the equalizer and the playlist with the skin Llamelody 98](llamelody-98/screenshot.png)

Download [`llamelody-98.wsz`](https://github.com/power-llama/skins/raw/refs/heads/main/llamelody-98/llamelody-98.wsz), and
open it with Power Llama.

## Themes of the modern view

`.poncho` files, for Power Llama 1.0 or later. [How themes are written](https://github.com/power-llama/power-llama/blob/develop/docs/themes.md)
explains how to make one.

### Llamelody

Her poncho again: its band is the slide of the position, its clasp the main button, and its fringe the edge of the window.

![The large and the small players with the theme Llamelody](modern/llamelody/screenshot.png)

Download [`llamelody.poncho`](https://github.com/power-llama/skins/raw/refs/heads/main/modern/llamelody/llamelody.poncho), and open it with Power Llama.

### Light

For those who prefer dark texts on a light background.

![The large and the small players with the theme Light](modern/light/screenshot.png)

Download [`light.poncho`](https://github.com/power-llama/skins/raw/refs/heads/main/modern/light/light.poncho), and open it with Power Llama.

## Files

Each skin has a folder, with its `.wsz` file and what it is made from. They are drawn by
programs in Python; that of Llamelody 98 takes its shapes from the first one, and needs
[Pillow](https://python-pillow.org) to read the picture. After a change, write the `.wsz` files again:

```bash
python3 llamelody/build.py
python3 llamelody-98/build.py
python3 modern/build.py
```

The last one packs the themes of the modern view, whose folders have a `theme.toml` and its pictures.

## Rules

Only original works: never the skin or the theme of someone else, nor a part of one, without the agreement of its author.

## License

[MIT](LICENSE)
