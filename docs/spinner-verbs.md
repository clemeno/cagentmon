# Claude Code spinner verbs

While a turn runs, Claude Code shows a random "-ing" verb on its spinner line,
for example `· Cerebrating… (7m 25s · ↓ 20.9k tokens)`.
The verb is drawn in the terminal only: neither the transcript nor
`~/.claude/sessions/<pid>.json` (only `"status": "busy"`) records it.
The `spinnerVerbs` setting can append verbs to this list or replace it.

## The list, Claude Code 2.1.355 (187 verbs)

- **A**: Accomplishing, Actioning, Actualizing, Architecting
- **B**: Baking, Beaming, Beboppin', Befuddling, Billowing, Blanching, Bloviating, Boogieing, Boondoggling, Booping, Bootstrapping, Brewing, Bunning, Burrowing
- **C**: Calculating, Caramelizing, Cascading, Catapulting, Cerebrating, Channeling, Choreographing, Churning, Clauding, Coalescing, Cogitating, Combobulating, Composing, Computing, Concocting, Considering, Contemplating, Cooking, Crafting, Creating, Crunching, Crystallizing, Cultivating
- **D**: Deciphering, Deliberating, Determining, Dilly-dallying, Discombobulating, Doing, Doodling, Drizzling
- **E**: Ebbing, Effecting, Elucidating, Embellishing, Enchanting, Envisioning
- **F**: Fermenting, Fiddle-faddling, Finagling, Flambéing, Flibbertigibbeting, Flowing, Flummoxing, Fluttering, Forging, Forming, Frolicking, Frosting
- **G**: Gallivanting, Galloping, Garnishing, Generating, Germinating, Gesticulating, Gitifying, Grooving, Gusting
- **H**: Harmonizing, Hashing, Hatching, Herding, Honking, Hullaballooing, Hyperspacing
- **I**: Ideating, Imagining, Improvising, Incubating, Inferring, Infusing, Ionizing
- **J**: Jitterbugging, Julienning
- **K**: Kerfuffling, Kneading
- **L**: Leavening, Levitating, Lollygagging
- **M**: Manifesting, Marinating, Meandering, Metamorphosing, Misting, Moonwalking, Moseying, Mulling, Mustering
- **N**: Nebulizing, Nesting, Newspapering, Noodling, Nucleating
- **O**: Onioning, Orbiting, Orchestrating, Osmosing
- **P**: Perambulating, Percolating, Perusing, Philosophizing, Photosynthesizing, Polishing, Pollinating, Pondering, Pontificating, Pouncing, Precipitating, Prestidigitating, Processing, Proofing, Propagating, Puttering, Puzzling
- **Q**: Quantumizing
- **R**: Razzle-dazzling, Razzmatazzing, Recombobulating, Reticulating, Roosting, Ruminating
- **S**: Sautéing, Scampering, Schlepping, Scurrying, Seasoning, Shenaniganing, Shimmying, Simmering, Skedaddling, Sketching, Slithering, Smooshing, Sock-hopping, Spelunking, Spinning, Sprouting, Stewing, Sublimating, Swirling, Swooping, Symbioting, Synthesizing
- **T**: Tempering, Thinking, Thundering, Tinkering, Tomfoolering, Topsy-turvying, Transfiguring, Transmogrifying, Transmuting, Twisting
- **U**: Undulating, Unfurling, Unraveling
- **V**: Vibing
- **W**: Waddling, Wandering, Warping, Whatchamacalliting, Whirlpooling, Whirring, Whisking, Wibbling, Working, Wrangling
- **Z**: Zesting, Zigzagging

Not verbs, but illustrated like them: the statuses shown while the API does not answer and while the conversation
compacts by itself, and `/compact`, where the spinner says "Compacting conversation" too.

- **Status**: Waiting for API response, Compacting conversation, /compact

While a verb shows, the end of the spinner's parentheses can say what Claude is at, as in
`(1m 8s · ↓ 4.7k tokens · still thinking with xhigh effort)`. Each of these states is a badge over the verb's scene.

- **State**: thinking, still thinking, thinking more, thinking some more, deep in thought, thought for, picking the thought back up, running tool for, ran tool for

The first five follow one another in one stretch of thinking, at about 0, 10, 20, 30 and 45 seconds, then "thought for
46s": all six were seen on a 2.1.355 spinner. The last three are only known from the binary's string table.

Not on the spinner at all, but illustrated with it: what a session is at by its status and its transcript, shown in place
of the verb by the graph's **Animations: Activity**.

- **Activity**: reading, searching, editing, running, browsing, delegating, using, receiving, asking, waiting, idle

"Using" is any tool without a scene of its own, "receiving" a tool's result, "asking" a wait on the user, "waiting" a
wait on a command left in the background.

Once a turn is over, the spinner's line sums it up with one of 8 verbs in the past, picked whatever the spinner said, as
in `✻ Worked for 8m 58s · done 16:03 · 1 shell still running`: Baked, Brewed, Churned, Cogitated, Cooked, Crunched,
Sautéed, Worked. While that shell runs, the session's file says `"status": "shell"`, and the graph shows the scene of the
same verb in -ing.

## How it was found

Since 2.1.113 Claude Code ships as a Bun-compiled `claude.exe` without its
JavaScript source, so the list was read from the binary's string table, where
the verbs sit together, and checked against the plain array of the last npm
release with a `cli.js`, 2.1.110 (187 verbs).

- Added since 2.1.110: Kerfuffling, Onioning, Philosophizing, Polishing, Transmogrifying, Unraveling.
- Gone from the binary, so dropped: Canoodling, Channelling, Evaporating, Musing, Philosophising, Unravelling.
- Not in the verb block, listed all the same: Clauding, Coalescing, Computing, Creating, Doing, Flowing, Hashing, Nesting, Processing, Propagating, Thinking, Working.
  The table seems to store a string found inside a longer one as a piece of it ("Learn by Doing", "Multi-Clauding"),
  so the block lacks them. "Doing" was seen on a 2.1.355 spinner; the other 11 are inferred: each still occurs
  inside other strings, while the 6 verbs gone occur nowhere, and with them the count is 187, as in 2.1.110.

To redo it on a new release, search `claude.exe` for `OsmosingMarinating`
and split the run on capitals; the order and neighbors may change.
