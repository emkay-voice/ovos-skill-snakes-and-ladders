# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Snakes and ladders with Emkay, by voice - for the whole family.

"Play snakes and ladders with Sonia and dad" - everyone gets a piece, and
Emkay plays too. Say roll (Emkay rolls for you on the screen) or the number
you rolled on a real die. Emkay moves the pieces on its board, up the
ladders and down the snakes, and says whose turn it is. On your own board,
tell Emkay where each piece ends. The game is saved as you go - also for
your other devices with My Emkay. Made for Emkay, works on any
OpenVoiceOS."""
from .boardgame import BoardGameSkill, normalize
from .engine import EMKAY, Game, new_game, players_in
from .picture import compose


class SnakesAndLaddersSkill(BoardGameSkill):
    WORDS = "snakes_and_ladders.json"
    VOC = "snakes_and_ladders_skill"
    BUS = "snakesandladders"
    URI = "snakesandladders:game"
    ICON = "https://raw.githubusercontent.com/emkay-voice/ovos-skill-snakes-and-ladders/main/icon.png"
    BACKGROUND = "#12161c"
    DEFAULTS = {"pictures": True, "layout": "auto", "board": "screen", "players": ""}

    def _said(self, utterance, key):
        said = f" {normalize(utterance)} "
        return any(f" {normalize(w)} " in said for w in self._words().get(key, []))

    def wants_new(self, utterance):
        return bool(utterance) and bool(players_in(utterance, self._words()) or self._said(utterance, "own_board")
                                         or self._said(utterance, "screen_board"))

    def new_game(self, utterance=""):
        words = self._words()
        names = players_in(utterance, words) if utterance else []
        if names:
            self.settings["players"] = ", ".join(names)  # the family is remembered for next time
        else:
            names = [n.strip() for n in str(self.setting("players") or "").split(",") if n.strip()]
        own = self.setting("board") == "own"
        if utterance and self._said(utterance, "own_board"):
            own = True
        if utterance and self._said(utterance, "screen_board"):
            own = False
        return new_game(names, own)

    def make_game(self, g):
        return Game(g, self._words())

    def picture(self, game, portrait):
        return compose(game.g, game.words, game.words["title"], portrait=portrait)

    def panel_status(self, g):
        words = self._words()
        you = words.get("panel", {}).get("you", "You")
        return {"where": ", ".join(f'{"Emkay" if p["name"] == EMKAY else (p["name"] or you)} {p["pos"]}' for p in g["players"]),
                "board_kind": words.get("cp_board", {}).get("own" if g.get("own") else "screen", "")}
