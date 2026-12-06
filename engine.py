"""Snakes and ladders: the board, the dice and the game by voice. Plain
Python, no OVOS.

The board has the squares 1 to 100. Players - the family by name, and Emkay -
take turns to roll one die: up a ladder, down a snake, and the first on 100
wins. A six gives another roll; too far bounces back from 100. On your own
board, whose snakes and ladders Emkay does not know, you tell Emkay where
each piece ends."""
import random
import re

LADDERS = {3: 22, 8: 30, 28: 55, 36: 44, 51: 72, 58: 77, 71: 92, 80: 99}
SNAKES = {21: 5, 32: 10, 48: 26, 62: 18, 74: 53, 88: 67, 95: 56, 97: 78}
GOAL = 100
EMKAY = "emkay"


def step(pos, n):
    """Where a roll of n from pos ends, and what happened on the way."""
    to = pos + n
    events = []
    if to > GOAL:
        to = GOAL - (to - GOAL)
        events.append(("bounce", to))
    if to in LADDERS:
        to = LADDERS[to]
        events.append(("ladder", to))
    elif to in SNAKES:
        to = SNAKES[to]
        events.append(("snake", to))
    return to, events


def new_game(names=(), own_board=False, seed=None):
    players = [{"name": n, "pos": 0} for n in names] or [{"name": "", "pos": 0}]
    players.append({"name": EMKAY, "pos": 0})
    return {"players": players, "turn": 0, "own": own_board, "await": None, "moves": 0, "last": None,
            "over": None, "winner": None, "seed": random.randrange(10 ** 6) if seed is None else seed}


def players_in(utterance, words):
    """The names after "with": "with Sonia and dad" -> ["Sonia", "Dad"]."""
    from .spoken_numbers import _normalize
    said = f" {_normalize(utterance)} "
    for w in sorted(words.get("with", []), key=len, reverse=True):
        mark = f" {_normalize(w)} "
        if mark in said:
            rest = said.split(mark, 1)[1]
            for stop in words.get("names_end", []):
                rest = rest.split(f" {_normalize(stop)} ", 1)[0]
            parts = re.split(r"\s*,\s*|" + "|".join(rf"\s+{re.escape(_normalize(a))}\s+" for a in words.get("and", ["and"])), rest.strip())
            names = []
            for p in parts:
                p = p.strip()
                if p and p not in ("emkay", "dig", "you", "mig", "me") and len(p) < 24:
                    names.append(p[:1].upper() + p[1:])
            return names[:5]
    return []


class Game:
    """A game and the words of the language it is played in."""

    def __init__(self, g, words):
        self.g = g
        self.words = words

    def say(self, key, capital=True, **values):
        text = self.words["say"][key]
        if isinstance(text, list):
            text = random.Random(self.g["moves"]).choice(text)
        text = text.format(**values)
        return text[:1].upper() + text[1:] if capital else text

    def _said(self, utterance, key):
        from .spoken_numbers import _normalize
        said = f" {_normalize(utterance)} "
        return any(f" {_normalize(w)} " in said for w in self.words.get(key, []))

    def numbers(self, utterance, top):
        from .spoken_numbers import numbers_in
        return [n for n in numbers_in(utterance, self.words.get("lang", "en"), top=top) if 1 <= n <= top]

    def listing(self, items):
        items = [str(i) for i in items]
        if not items:
            return self.say("none", capital=False)
        if len(items) == 1:
            return items[0]
        return self.say("list", capital=False, items=", ".join(items[:-1]), last=items[-1])

    def player(self):
        return self.g["players"][self.g["turn"]]

    def solo(self):
        return len(self.g["players"]) == 2 and not self.g["players"][0]["name"]

    def who(self, p):
        """How a player is named in a sentence."""
        if p["name"] == EMKAY:
            return "Emkay"
        return p["name"] or self.words["panel"]["you"]

    def turn_text(self):
        p = self.player()
        if self.solo():
            return self.say("turn_you_own" if self.g["own"] else "turn_you")
        return self.say("turn_name_own" if self.g["own"] else "turn_name", name=self.who(p))

    def status(self):
        items = [self.say("on", capital=False, name=self.who(p) if p["name"] != EMKAY else self.say("me", capital=False),
                          pos=p["pos"] or self.say("start", capital=False)) for p in self.g["players"]]
        return self.say("positions", items=self.listing(items))

    def _events(self, events):
        return " ".join(self.say(kind, to=to) for kind, to in events)

    def _move(self, p, n):
        """Move a player by a roll on Emkay's board; the words for it."""
        g = self.g
        frm = p["pos"]
        to, events = step(frm, n)
        p["pos"] = to
        g["moves"] += 1
        g["last"] = {"name": p["name"], "roll": n, "frm": frm, "to": to, "events": events}
        start = frm or self.say("start", capital=False)
        land = min(frm + n, GOAL)  # where the piece comes to before a bounce, ladder or snake
        if p["name"] == EMKAY:
            text = self.say("i_roll", n=n, frm=start, to=land)
        elif self.solo():
            text = self.say("you_roll", n=n, frm=start, to=land)
        else:
            text = self.say("name_rolls", name=self.who(p), n=n, frm=start, to=land)
        if events:
            text += " " + self._events(events)
        return text

    def _won(self, p):
        g = self.g
        g["over"] = "lost" if p["name"] == EMKAY else "won"
        g["winner"] = p["name"]
        if p["name"] == EMKAY:
            return self.say("i_win")
        if self.solo():
            return self.say("you_win")
        return self.say("name_wins", name=self.who(p))

    def _next(self, six):
        g = self.g
        if not six:
            g["turn"] = (g["turn"] + 1) % len(g["players"])

    def _rng(self):
        return random.Random(self.g["seed"] * 1000 + self.g["moves"])

    def play_roll(self, n):
        """A roll for the player whose turn it is, on Emkay's board; then Emkay's own turns."""
        g = self.g
        p = self.player()
        text = self._move(p, n)
        if p["pos"] == GOAL:
            return text + " " + self._won(p)
        if n == 6:
            text += " " + self.say("six")
        self._next(n == 6)
        return text + " " + self.emkay_turns()

    def emkay_turns(self):
        """Emkay plays while it is its turn; then whose turn it is."""
        g = self.g
        parts = []
        while not g["over"] and self.player()["name"] == EMKAY:
            n = self._rng().randint(1, 6)
            if g["own"]:
                g["await"] = {"who": EMKAY, "roll": n, "frm": self.player()["pos"]}
                g["moves"] += 1
                parts.append(self.say("i_roll_own", n=n))
                return " ".join(parts)
            p = self.player()
            parts.append(self._move(p, n))
            if p["pos"] == GOAL:
                parts.append(self._won(p))
                return " ".join(parts)
            if n == 6:
                parts.append(self.say("i_six"))
            self._next(n == 6)
        parts.append(self.turn_text())
        return " ".join(parts)

    def describe(self):
        g = self.g
        if g["over"]:
            return self.status()
        if g["moves"] == 0:
            names = [self.who(p) for p in g["players"] if p["name"] != EMKAY and p["name"]]
            intro = self.say("intro_own" if g["own"] else "intro_rules")
            if names:
                intro += " " + self.say("players", names=self.listing(names + ["Emkay"]))
            return intro + " " + self.emkay_turns()
        if g["await"]:
            a = g["await"]
            if a["who"] == EMKAY:
                return self.say("i_roll_own", n=a["roll"])
            return self.say("where_did_you_end", n=a["roll"])
        return self.status() + " " + self.emkay_turns()

    def _reported(self, pos):
        """A position told on your own board, for whoever is awaited."""
        g = self.g
        a = g["await"]
        p = self.player()
        g["await"] = None
        frm = p["pos"]
        p["pos"] = pos
        g["moves"] += 1
        g["last"] = {"name": p["name"], "roll": a["roll"], "frm": frm, "to": pos, "events": []}
        text = self.say("noted", name=self.who(p) if p["name"] != EMKAY else self.say("me", capital=False), pos=pos)
        if pos == GOAL:
            return text + " " + self._won(p)
        if a["roll"] == 6:
            text += " " + self.say("i_six" if p["name"] == EMKAY else "six")
        self._next(a["roll"] == 6)
        return text + " " + self.emkay_turns()

    def handle(self, utterance):
        g = self.g
        if self._said(utterance, "help"):
            return self.say("help_own" if g["own"] else "help")
        if self._said(utterance, "status_q"):
            return self.status() + " " + (self.turn_text() if not g["await"] else "")
        if self._said(utterance, "repeat"):
            return self.describe()
        if g["await"]:
            pos = self.numbers(utterance, GOAL)
            if not pos:
                return self.say("say_where")
            return self._reported(pos[-1])
        n = self.numbers(utterance, 6)  # a real die: "I rolled 4"
        if self._said(utterance, "roll") and not n:
            n = [self._rng().randint(1, 6)]  # or Emkay rolls it on the screen
        if not n:
            return self.say("say_roll")
        n = n[-1]
        if g["own"]:
            g["await"] = {"who": self.player()["name"], "roll": n, "frm": self.player()["pos"]}
            g["moves"] += 1
            return self.say("where_did_you_end", n=n)
        return self.play_roll(n)
