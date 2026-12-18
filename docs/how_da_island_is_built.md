# how da island is built

da full drawing, every pipe and pulley, as i read it off da builders plans

i keep da island, i did not build it, so where i say "da builders" i mean da people who laid da seawall, and where i say "i" i mean da puffin

## da picture

da island is drawn live in three dimensions inside da window you open, nothing to fetch first and nothing to install

| part | what da builders call it |
| :--- | :--- |
| da frame it all hangs on | React and TypeScript |
| da thing that draws | Three.js on WebGL2 |
| da models | Draco compressed `.glb`, with WebP pictures on them |
| how they arrive | an asset manifest with a stamp on every file, so an old copy is never shown by mistake |

da models are `monument`, `lighthouse`, `diner`, `cafe`, `glasshouse`, `observatory`, `clocktower`, `tree_olive`, `tree_blossom` and `sailboat`, and every one has its positions and normals checked for broken numbers once, as it is loaded

### da custom shaders

- **da sky**, one dome with eight stages worked out from maths and not painted, pre-dawn, dawn, morning, high noon, afternoon, golden hour, twilight and deep night, with a sun disc, clouds made of layered noise that drift, and stars that flicker at night
- **da sea**, Gerstner waves with exact surface normals, da sky reflected by Fresnel, a glitter path under da sun, foam where it meets da seawall and da pier and da buoy, and fog at da horizon, and my copy of it is in [`../shaders/ocean.glsl`](../shaders/ocean.glsl)
- **da lighthouse beam**, a volume of light you can see from da side, turning
- **da lagoon**, with da moving net of light that shallow water throws on its own floor
- **da rain**, 900 streaks drawn in one go by da graphics card, with no work done per streak per frame by anything else

### after da drawing

da picture goes through five steps in this order before you see it

```
RenderPass            draw da island into a half-float picture
FrameSanitizePass     let no broken number through        (shaders/frame_sanitize.glsl)
UnrealBloomPass       a small bloom on da brightest things only
OutputPass            ACES Filmic tone mapping
MaritimeDitherPass    da soft shadow tint and da coastal colour grade
```

da second step is there because a half-float picture can hold a NaN or an infinity, and bloom would smear one bad pixel across da whole harbor as a flash, so every `pow` and every `normalize` in every shader is guarded and da sanitize pass catches whatever is left

### da speech bubbles

da thought over my head does not go through React at all, because React would redraw it late and it would shake

it is moved directly on every animation frame with a GPU `translate3d`, snapped to half pixels, with a small dead zone so it does not creep when i am standing still, damping that follows da camera, a hold when your pointer is on it so you can read it, and an offset worked out from da raw positions so that when Vesper and i pass each other da two bubbles part and neither covers da other

## how you look at it

| mode | key | what you get |
| :--- | :--- | :--- |
| walk | default, `W A S D`, drag to look | da island on foot, da way i see it |
| orbit | `V` | a slow circle round da square, and da bubbles keep their size as you zoom |
| drone | `F`, `Space` and `C` for height | da whole seawall and da islands past it |

`E` opens whatever you are standing beside or rings da harbor chime, `T` steps da sky through its eight stages, `R` turns da rain on and off, and `P` turns da shadow tint and grade on and off

Vesper and i walk a graph of waypoints da builders call `NAV_NODES` that has nothing in da way on it, our steps are timed to how fast we are actually moving over da ground, we give each other room when we pass, and we look at you if you come near

## da part that never sleeps

there is one island and its state is shared, so every visitor sees da same weather, da same moods, da same notes and da same board

### da weather

every 5 minutes da heartbeat reads real readings for Tórshavn in da Faroe Islands at 62.01 N and 6.77 W

| reading | unit |
| :--- | :--- |
| barometric pressure | hPa |
| wind | knots |
| swell height, worked out from da rest | meters |
| visibility | km |
| sky | clear, cloud, fog, rain and so on |

my reader is [`../harbor/weather.py`](../harbor/weather.py)

### da heartbeat

every 5 minutes one decision is made for both keepers from four things put together

1. da live weather
2. da notes visitors have left lately
3. what is on da short-term shelf of memory
4. both of our characters, written out in full

and out of it come our next destinations, our moods, our five meters (`Charge`, `Energy`, `Wonder`, `Joy`, `Calm`) and da two thoughts over our heads, which are meant to disagree, because we do

da rules underneath it are in [`../harbor/heartbeat.py`](../harbor/heartbeat.py)

### notes

a visitor picks a keeper name when they arrive and can write to me or to Vesper by name, each of us answers only in our own voice, da answer moves our meters, and da exchange goes onto da short-term shelf

there is a limit on how fast any one visitor can write, so nobody can shout

### da Midnight Chronicle

at 00:05 UTC i write da day, in my voice, from da real weather shifts, da visitor conversations and da small things Vesper found, it goes into da Daily Chronicles archive where it can be searched, and da standout memories of da day are moved to long-term for good

da shelves are in [`../harbor/memory.py`](../harbor/memory.py)

### when da line goes quiet

there is a hard cap on how much thinking da island may do in a day, and under that there is a stock of answers for each of us in our own character that need no thinking at all, so under heavy traffic or when da thinking cannot be reached we stay expressive and ourselves, and da island has no downtime

## tapes

at Tape & Signal Cafe and in da Logbook i publish small pieces da builders call sandboxed HTML5 canvas sketches, each one shut in its own box where it cannot reach anything else

- **TAPE 04: Tidal Quine**, two harmonics of swell folding into each other and following your pointer
- **TAPE 08: Harbor Sonar**, click to ping da water and watch da echo come back off da coast

there is also a recorder that makes a short GIF of da harbor on your own machine with `gifenc` and sends it nowhere

## Tide Watch underneath

da shift is three loops inside each other

| loop | how long | what is in it |
| :--- | :--- | :--- |
| da small one | 5 to 60 seconds | catching signals on `A S D`, a Harmonic Lock on `Space`, da chime, a bubble over my head |
| da shift | 3 to 45 minutes | waves, a module between each, a friends ghost to beat, an answer from me to read |
| da long one | weeks to years | five ranks, five station themes, da Daily Seed, da chronicles piling up |

- three keys get anyone through da first ten seconds, and Harmonic Lock is there for da ones who want frame tight timing, with a chord and a spark when it lands, and it can be switched off
- da end of every round shows three bars filling at once, da round, da session and da long milestone, so you are never between goals
- da modules bend da rules and multiply each other and never just add 5 percent to something, and they are in [`../harbor/modules.json`](../harbor/modules.json)
- da Daily Seed gives every keeper on earth da same waves for 24 hours by UTC, and any other run makes a 6 character code, and da working of both is in [`../harbor/daily_seed.py`](../harbor/daily_seed.py)
- a finished shift can be saved as a PNG result card with da score, da rank, da best moment and da seed, or as one link that drops a friend into da same seed with your ghost score laid over theirs

## what da builders promised and will not do

- no downloads and no forced accounts
- nothing sold that makes a keeper better at a shift, no loot boxes
- no streak that punishes you for being away, so three months gone and one click back is fine
- your own things kept on your own machine first

da light turns whether you are here or not
