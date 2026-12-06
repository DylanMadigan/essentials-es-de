# Essentials (ES-DE Version)

A clean, colour-led theme for [ES-DE](https://es-de.org/), built for 16:9 handhelds like the
AYN Odin 2 Portal, with layouts for 4:3 and 1:1 screens too. Every system gets its own colour, every game gets a blurred backdrop from its own
screenshot, and you choose how you move through it all: a list, one system at a time, or a carousel.

Built from [Art Book Next](https://github.com/anthonycaccese/art-book-next-es-de) and
[NSO Menu Interpreted](https://github.com/anthonycaccese/nso-menu-interpreted-es-de) by Anthony Caccese.

[![Download](https://img.shields.io/badge/Download-Theme%20ZIP-2ea44f?style=for-the-badge&logo=github)](https://github.com/DylanMadigan/essentials-es-de/releases/latest)

## Preview

<p>
  Any system view can be combined with any game view. Each pair below is one system view and one game
  view as they appear together under one colour scheme.
  <br>
  <br>
  <b>List with Box + Meta · Logo + Color || Blur</b>
  <br>
  <img src="resources/previews/01-Essentials_System_List_Logo-Color.png" width="100%">
  <img src="resources/previews/02-Essentials_Game_Box-Meta_Blur.png" width="100%">
  <br>
  <br>
  <b>Focus with Screen + Meta · Controller + Media || Color</b>
  <br>
  <img src="resources/previews/03-Essentials_System_Focus_Controller-Media.png" width="100%">
  <img src="resources/previews/04-Essentials_Game_Screen-Meta_Color.png" width="100%">
  <br>
  <br>
  <b>List with Box · Console + Media || Blur</b>
  <br>
  <img src="resources/previews/05-Essentials_System_List_Console-Media.png" width="100%">
  <img src="resources/previews/06-Essentials_Game_Box_Blur.png" width="100%">
  <br>
  <br>
  <b>Focus with Screen + Box · Logo + OLED</b>
  <br>
  <img src="resources/previews/07-Essentials_System_Focus_Logo-OLED.png" width="100%">
  <img src="resources/previews/08-Essentials_Game_Screen-Box_OLED.png" width="100%">
  <br>
  <br>
  <b>Carousel with Carousel · Console + Color || Color</b>
  <br>
  <img src="resources/previews/09-Essentials_System_Carousel_Console-Color.png" width="100%">
  <img src="resources/previews/10-Essentials_Game_Carousel_Color.png" width="100%">
  <br>
  <br>
  <b>4:3 screens: List with Screen + Meta · Logo + Color || Blur</b>
  <br>
  Tip! Regardless of your screen size, you can use 4:3 for a more immersive list-mode, or a centered carousel.
  <br>
  <img src="resources/previews/11-Essentials_System_List_Logo-Color_4x3.png" width="49%">
  <img src="resources/previews/12-Essentials_Game_Screen-Meta_Blur_4x3.png" width="49%">
  <img src="resources/previews/13-Essentials_System_Carousel_Logo-Color_4x3.png" width="49%">
  <img src="resources/previews/14-Essentials_Game_Carousel_Blur_4x3.png" width="49%">
  <br>
  <br>
  <b>Menu structure</b>
  <br>
  <img src="resources/previews/15-Essentials_Menu-Structure.png" width="100%">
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
- `Theme Font Size`: five sizes. List rows grow with the text.
  - `Extra Small` (0.8x), `Small` (the default, the size the layouts were drawn at), `Medium` (1.2x)
    and `Large` (1.5x) scale all the text.
  - `Extra Large` makes only the system and game titles 2x (list rows and the carousel name). The help
    prompts, metadata, description, clock and status stay at the Large size. On 16:9 the list moves to
    half the width so the bigger titles have room, as on 4:3.
  - The Bebas Neue name shown for systems without artwork keeps its size at every setting.
- `Theme Transitions`: leave on `Automatic`. List and Carousel switch between systems instantly;
  Focus fades the background while the artwork slides.
- `Theme Aspect Ratio`: `16:9`, `4:3` or `1:1`. ES-DE picks the closest one for your screen
  automatically, or you can set it here.
  - **16:9**: the list sits in a black bar on the left, the media beside it.
  - **4:3** and **1:1**: the list takes the left half of the screen and the background (system colour,
    random media, game tint, blur or black) spans the whole width. Screenshots and boxes are stacked above
    their metadata, and the carousels centre the selected item. Margins are 120 px on 4:3 and 60 px on 1:1.

### Status and help bars

- The clock sits at the top-left margin and the system status (Bluetooth, Wi-Fi, cellular, battery,
  whichever you've switched on) is right-aligned to the top-right margin.
- System view: Menu, Select, Choose and Random, from the left margin (centred in Focus).
- Game lists: Options, Menu, Select and Back on the left; View media, Favorites, System and Random on
  the right. The game carousel shows all eight in one bar.
- On 4:3 and 1:1 the help is centred, in two rows where one doesn't fit.
- Menus, including the on-screen keyboard, keep their own full set of prompts.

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