# Skins of Power Llama

Official skins of [Power Llama](https://github.com/power-llama/power-llama), an audio player that loads classic
Winamp skins. This project is not affiliated with Winamp.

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

## Files

Each skin has a folder, with its `.wsz` file and what it is made from. They are drawn by
programs in Python; that of Llamelody 98 takes its shapes from the first one, and needs
[Pillow](https://python-pillow.org) to read the picture. After a change, write the `.wsz` files again:

```bash
python3 llamelody/build.py
python3 llamelody-98/build.py
```

## Rules

Only original works: never the skin of someone else, nor a part of one, without the agreement of its author.

## License

[MIT](LICENSE)
