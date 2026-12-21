# Claude Code spinner verbs

While a turn runs, Claude Code shows a random "-ing" verb on its spinner line,
for example `· Cerebrating… (7m 25s · ↓ 20.9k tokens)`.
The verb is drawn in the terminal only: neither the transcript nor
`~/.claude/sessions/<pid>.json` (only `"status": "busy"`) records it.
The `spinnerVerbs` setting can append verbs to this list or replace it.

## The list, Claude Code 2.1.353 (175 verbs)

- **A**: Accomplishing, Actioning, Actualizing, Architecting
- **B**: Baking, Beaming, Beboppin', Befuddling, Billowing, Blanching, Bloviating, Boogieing, Boondoggling, Booping, Bootstrapping, Brewing, Bunning, Burrowing
- **C**: Calculating, Caramelizing, Cascading, Catapulting, Cerebrating, Channeling, Choreographing, Churning, Cogitating, Combobulating, Composing, Concocting, Considering, Contemplating, Cooking, Crafting, Crunching, Crystallizing, Cultivating
- **D**: Deciphering, Deliberating, Determining, Dilly-dallying, Discombobulating, Doodling, Drizzling
- **E**: Ebbing, Effecting, Elucidating, Embellishing, Enchanting, Envisioning
- **F**: Fermenting, Fiddle-faddling, Finagling, Flambéing, Flibbertigibbeting, Flummoxing, Fluttering, Forging, Forming, Frolicking, Frosting
- **G**: Gallivanting, Galloping, Garnishing, Generating, Germinating, Gesticulating, Gitifying, Grooving, Gusting
- **H**: Harmonizing, Hatching, Herding, Honking, Hullaballooing, Hyperspacing
- **I**: Ideating, Imagining, Improvising, Incubating, Inferring, Infusing, Ionizing
- **J**: Jitterbugging, Julienning
- **K**: Kerfuffling, Kneading
- **L**: Leavening, Levitating, Lollygagging
- **M**: Manifesting, Marinating, Meandering, Metamorphosing, Misting, Moonwalking, Moseying, Mulling, Mustering
- **N**: Nebulizing, Newspapering, Noodling, Nucleating
- **O**: Onioning, Orbiting, Orchestrating, Osmosing
- **P**: Perambulating, Percolating, Perusing, Philosophizing, Photosynthesizing, Polishing, Pollinating, Pondering, Pontificating, Pouncing, Precipitating, Prestidigitating, Proofing, Puttering, Puzzling
- **Q**: Quantumizing
- **R**: Razzle-dazzling, Razzmatazzing, Recombobulating, Reticulating, Roosting, Ruminating
- **S**: Sautéing, Scampering, Schlepping, Scurrying, Seasoning, Shenaniganing, Shimmying, Simmering, Skedaddling, Sketching, Slithering, Smooshing, Sock-hopping, Spelunking, Spinning, Sprouting, Stewing, Sublimating, Swirling, Swooping, Symbioting, Synthesizing
- **T**: Tempering, Thundering, Tinkering, Tomfoolering, Topsy-turvying, Transfiguring, Transmogrifying, Transmuting, Twisting
- **U**: Undulating, Unfurling, Unraveling
- **V**: Vibing
- **W**: Waddling, Wandering, Warping, Whatchamacalliting, Whirlpooling, Whirring, Whisking, Wibbling, Wrangling
- **Z**: Zesting, Zigzagging

## How it was found

Since 2.1.113 Claude Code ships as a Bun-compiled `claude.exe` without its
JavaScript source, so the list was read from the binary's string table, where
the verbs sit together, and checked against the plain array of the last npm
release with a `cli.js`, 2.1.110 (187 verbs).

- Added since 2.1.110: Kerfuffling, Onioning, Philosophizing, Polishing, Transmogrifying, Unraveling.
- Gone from the binary, so dropped: Canoodling, Channelling, Evaporating, Musing, Philosophising, Unravelling.
- Unconfirmed: Clauding, Coalescing, Computing, Creating, Doing, Flowing, Hashing, Nesting, Processing, Propagating, Thinking, Working.
  They were in 2.1.110 and are not in the verb block.
  The string table stores each string once, so a verb that other code also
  uses may sit elsewhere; none was found standalone, so they are most likely
  dropped too.

To redo it on a new release, search `claude.exe` for `OsmosingMarinating`
and split the run on capitals; the order and neighbors may change.
