# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-snakes-and-ladders/main/icon.png' card_color='#B45309' width='50' height='50' style='vertical-align:bottom'/> Snakes and Ladders

**Snakes and ladders with Emkay, by voice – for the whole family.** *"Play snakes and ladders with
Sonia and dad"*: everyone gets a piece, and Emkay plays too. Say *roll* and Emkay rolls for you on
the screen – or roll a real die and say the number. Emkay moves the pieces, up the ladders and down
the snakes, and says whose turn it is: *"Now it is dad's turn."* Playing on your own board? Then
tell Emkay where each piece ends. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

<img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-snakes-and-ladders/main/screenshot.png' alt='Snakes and ladders on a lying screen' height='300'/> <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-snakes-and-ladders/main/screenshot-portrait.png' alt='Snakes and ladders on a standing screen' height='300'/>

## Examples

```
"play snakes and ladders"       "play snakes and ladders with Sonia and dad"
"roll"    "I rolled 4"    "six"
"where are we?"                 "whose turn is it?"
"play snakes and ladders on our own board"
"show the rules"                "help"                         "stop playing"

"spil stigespil med Sonia og far", "slå", "jeg slog 4", "hvor er vi",
"hvis tur er det", "spil stigespil på vores eget bræt", "vis reglerne"         (Danish)
```

The names are remembered: next time, *play snakes and ladders* starts with the same family. Say
*with ...* again to change it – up to five players, and Emkay.

While you play, everything you say goes to the game first – before any other skill – until you
say *stop* or *stop playing* (the game is saved), or a few minutes pass in silence.

## The rules

*"Show the rules"* puts them on the screen as a page of their own, and Emkay reads them. They are on
the skill's page in the control panel too.

- Everyone has a piece before square 1; Emkay plays too. Take turns to roll one die and move that
  many squares.
- Land at the foot of a ladder: climb it. Land on a snake's head: slide down to its tail.
- A six gives another roll. The first to land on 100 wins – roll too much, and you bounce back from
  100.

## On your own board

Every snakes and ladders board has its snakes and ladders in other places, so on your own board
Emkay does not move the pieces – you do. After each roll, say where the piece ended – *"26"* – and
when Emkay rolls, it asks you to move its piece and tell it where it ended. Emkay keeps track of
everyone and whose turn it is. Choose it in the settings, or say *on our own board* when you start.

## "Play ..." and OCP

OpenVoiceOS lets its media player (OCP) answer every *play ...*. So Snakes and Ladders is a common
play skill too: when OCP searches for "snakes and ladders", the skill answers with the game
(`MediaType.GAME`), and OCP hands it over. When the game ends, OCP is told, so *pause*, *next* and
*play* are the music's again.

## Saved as you go

After every turn the game is saved – on the device, and with My Emkay for your other devices too.
*Stop playing*, and *play snakes and ladders* goes on where you were. *Start snakes and ladders
over* starts again.

## Pictures

Emkay's own board – squares 1 to 100 winding up from the bottom left, eight ladders and eight
snakes – with every player's piece marked by its initial, and beside it who plays, where each one
is, and whose turn it is. On your own board only the pieces and the list are shown. One plain SVG,
so it shows on every screen, the Mark II's too. On a standing screen – Emkay on a phone – the list
goes under the board. No background music.

## Settings

In the control panel (*Snakes and Ladders*, under Everyday): the game on now or the saved one,
start it on the device, start over, stop – and **Board** (Emkay's on the screen, or your own),
**Show pictures** and **Layout**.

Your move is heard without the wake word,
however long you think – the listener's hybrid mode, through [ovos-patient-listening](https://github.com/emkay-voice/ovos-patient-listening). After a quiet while it says "take your time", then "are you
still there?", and then the game waits, saved, for the wake word.

## Without the control panel

The settings are in `~/.config/mycroft/skills/ovos-skill-snakes-and-ladders.emkay-voice/settings.json`:

| Setting | Default | What it does |
|---|---|---|
| `pictures` | `true` | Show pictures on the screen |
| `layout` | `"auto"` | `"auto"` (as the screen stands), `"portrait"` or `"landscape"` |
| `board` | `"screen"` | `"screen"`: Emkay's board on the screen. `"own"`: your own board, and you tell Emkay where the pieces end |
| `answer_seconds` | `60` | How long it waits for your move before it says "take your time" |
| `break_seconds` | `600` | After "I need a break": how long it listens for "ready" before it wants the wake word |
| `calm` | not set | `true` gives half as long again to answer. Not set, it follows the learner in [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core), if you have it |

For example, to play on your own board:

```json
{
  "board": "own"
}
```

OpenVoiceOS makes the file the first time the skill runs: add your line inside its `{ }` and keep
the rest. Changes work from the next game.

The skill keeps `players` here too; leave it be.

## For developers

The board and the turns (`engine.py`) are plain Python with no OVOS in it:
`Game(new_game(["Sonia"]), words).handle("roll")`. The game is a small dict that is saved as JSON.
The words of each language are in `locale/<lang>/snakes_and_ladders.json`; spoken numbers are in
`spoken_numbers.py`. `boardgame.py` is what every board game of emkay-voice does the same way.

## Languages

Catalan, Danish, Dutch, English, French, Galician, German, Italian, Norwegian (bokmål), Portuguese
(Brazil and Portugal), Spanish, Swedish and Basque. Everything except English and Danish is machine
translated and only loosely read through by a native Dane – corrections are very welcome. In Basque
the players are named after *jokalariak*: *"jokatu sugeak eta eskailerak jokalariak Sonia eta aita"*.

## Category

**Entertainment**

## Tags

#game #boardgame #family #dice #emkay

## Questions and ideas

Ask, share an idea or show what you made in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-snakes-and-ladders/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
