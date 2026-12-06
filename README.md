# Essentials (ES-DE Version)

A clean, colour-led theme for [ES-DE](https://es-de.org/), built for 16:9 handhelds like the
AYN Odin 2 Portal. Every system gets its own colour, every game gets a blurred backdrop from its own
screenshot, and you choose how you move through it all: a list, one system at a time, or a carousel.

Built from [Art Book Next](https://github.com/anthonycaccese/art-book-next-es-de) and
[NSO Menu Interpreted](https://github.com/anthonycaccese/nso-menu-interpreted-es-de) by Anthony Caccese.

[![Download](https://img.shields.io/badge/Download-Theme%20ZIP-2ea44f?style=for-the-badge&logo=github)](https://github.com/DylanMadigan/essentials-es-de/releases/latest)

## Preview

<p>
  Any System view can be combined with any game view.
  <br>
  <br>
  <img src="resources/previews/1-Essentials_List-Any_Logo-Colour-Any.png" width="100%">
  <img src="resources/previews/2-Essentials_Any-Screenshot%20%2B%20Box_Any-Any-Soft.png" width="100%">
  <br>
  <img src="resources/previews/3-Essentials_Carousel-Any_Console-Colour-Off.png" width="100%">
  <img src="resources/previews/4-Essentials_Any-Carousel_Any-Any-Off.png" width="100%">
  <br>
  <img src="resources/previews/5-Essentials_Focus-Any_Controller-Random%20media-Any.png" width="100%">
  <img src="resources/previews/6-Essentials_Any-Screenshot%20%2B%20Metadata_Any-Any-Soft.png" width="100%"><br>
</p>

## Configuration options

Everything is set from ES-DE's **UI Settings** menu.

Both menus use the same pattern: the part before `||` is the system view, the part after it is the game view.

- `Theme Variant`: how you navigate (15 in all), named `System view  ||  Game view`, for example `List  ||  Screen + Box`.
  - **System view**
    - `List`: a text list of systems beside the selected system's artwork
    - `Focus`: one system fills the screen; left and right slide to the next one
    - `Carousel`: a row of system tiles
  - **Game view**
    - `Screen + Box`: screenshot (plays the video after 2 seconds) with the box art in front
    - `Box + Meta`: box art with rating, release date, players, play time and description
    - `Box`: large box art with the rating
    - `Screen + Meta`: screenshot with rating, release date, players, play time and description
    - `Carousel`: a row of boxes with name, rating and release date
- `Theme Color Scheme`: the system artwork and the backgrounds (15 in all), named
  `Artwork + System background  ||  Game background`, for example `Logo + Color  ||  Blur`.
  - **Artwork**: `Logo`, `Controller` or `Console`
  - **System background**: `Color` (the system's own color; on the carousel, colored tiles on a dark
    shade of that color) or `Media` (a random screenshot from that system, tinted with its color; on the
    carousel, floating art over a blurred random screenshot)
  - **Game background**: `Blur` (the game's screenshot, zoomed and shaded behind everything) or
    `Color` (a dark shade of the system color)
  - **OLED** (`Logo + OLED`, `Controller + OLED`, `Console + OLED`): true black behind every system and
    game view, with floating art on the system carousel
- `Theme Font Size`: `Small` (the default), `Medium` or `Large`. List rows grow with the text.
- `Theme Transitions`: leave on `Automatic`. List and Carousel switch between systems instantly;
  Focus fades the background while the artwork slides.
- `Theme Aspect Ratio`: 16:9.

## Installation

1. Download the latest release (or **Code > Download ZIP**) and unzip it.
2. Copy the `essentials-es-de` folder into `ES-DE/themes/` (on Android, inside the ES-DE folder you
   chose during setup). If the download unzipped as `essentials-es-de-main`, rename it to `essentials-es-de`.
3. Restart ES-DE, then pick **Essentials** under **UI Settings > Theme**.

## Scraping

For the best results, scrape these media types:

- Screenshots, title screens and fan art (game backgrounds, in that order of preference)
- Box covers, 3D boxes and physical media (box art, in that order of preference)
- Videos (the screenshot layouts play them)

Layouts still work with missing media. If a whole system has no screenshots, the screenshot layouts
switch to their box counterpart, and box layouts switch to Screen + Meta when a system has no
box art. This uses ES-DE's *theme variant triggers*. If you notice slow scrolling or startup, turn off
**UI Settings > Enable theme variant triggers**.


### Navigation sounds

Essentials ships no sounds, so ES-DE plays its built-in ones. To use your own, put short `.wav` files in
`essentials-es-de/sounds/` and uncomment the matching lines in `sounds/sounds.xml`.

### System colours, years and artwork

Everything in `systems/` is generated from the files in `tools/`:

- `tools/colours.csv`: one colour per system
- `tools/years.csv`: production years shown under each system (`?` marks years worth double-checking)
- `tools/systems.csv`: display names and box shapes

After editing, run from the theme folder (Python 3 with Pillow and cairosvg):

```
python3 tools/build_assets.py \
    --logos       "<Art Book Next>/_inc/systems/logos" \
    --consoles    "<NSO Menu Interpreted console images>" \
    --controllers "<NSO Menu Interpreted controller images>"
python3 tools/validate_theme.py
```

`--skip-art` rewrites only the data files. `--only snes nes` limits the run to some systems.

## Additional notes

- Systems with no artwork of the chosen kind, collections, and custom systems show their name in
  Bebas Neue over their colour.
- Custom systems the theme doesn't know show the game count without production years.
- On box layouts the favourite and completed badges are placed from each system's typical box shape,
  so a box of an unusual shape can put them a little off its corner.

## Credits

Built from **Art Book Next (ES-DE Edition)** and **NSO Menu Interpreted (ES-DE Edition)** by
**Anthony Caccese**, both CC BY-NC-SA.

Art Book Next's attribution, in full:

- Most system logos were sourced and modified from the excellent work done by Dan Patrick here. I modified each to be compatible with EmulationStation's current SVG support.
- ChangaOne font is by Eduardo Tunni
- Auto-Collection Genre background art created by @nautipuss
- Metadata Icons sourced from Phosphor Icons
- The Noir System Artwork set was created and provided by tenlevels with help from f8less and inspired by the artwork from the Epic Noir theme by chicuelo
- The Outline System Artwork set was created and provided by Joppa Fallston, inspired by denizonm's work.
- Some System Artwork was created and provided by theUnBurn
- Thank you to GenoCL for the idea of the multi-artwork system view. It got me to think about ES themes in a different way when building it out and it came out awesome.

NSO Menu Interpreted's attribution for the system and controller images:

- Most system images were sourced from the excellent work done by "viking" and many other contributors to the [COLORFUL platform video set](https://forums.launchbox-app.com/files/file/1958-colorful-platform-video-set/).
- Some controller artwork was sourced from the excellent work by [Pineapple_Graphics](https://archive.org/details/full-color-pngs)
- Some controller artwork was sourced from the excellent work by [RickyRomero](https://dribbble.com/RickyRomero) via their work for OpenEmu
- The base folder icon that was used to create the All Games, Favorites, Last Played and Custom Collections images was sourced from [Rick Patrick](https://www.softicons.com/designers/rick-patrick)

Fonts: [Mulish](https://github.com/googlefonts/mulish) (The Mulish Project Authors) and Bebas Neue
(Dharma Type), both SIL Open Font License 1.1. More detail is in `CREDITS.md`.

## License

Creative Commons [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). You may share
and adapt this theme with attribution, you must share your changes under the same licence, and you may
not use it commercially. See `LICENSE.md`.


[![Download](https://img.shields.io/badge/Download-Theme%20ZIP-2ea44f?style=for-the-badge&logo=github)](https://github.com/DylanMadigan/essentials-es-de/releases/latest)