"""Snakes and ladders: the board, the turns and the game by voice in every language."""
import xml.etree.ElementTree as ET

import pytest

from conftest import LANGS, words_for
from ovos_skill_snakes_and_ladders import engine as E
from ovos_skill_snakes_and_ladders.picture import compose


def test_board_is_sound():
    assert all(a < b for a, b in E.LADDERS.items()) and all(a > b for a, b in E.SNAKES.items())
    assert not set(E.LADDERS) & set(E.SNAKES) and E.GOAL not in E.SNAKES
    assert not set(E.LADDERS.values()) & set(E.SNAKES) and not set(E.SNAKES.values()) & set(E.LADDERS)


def test_steps():
    assert E.step(0, 3) == (22, [("ladder", 22)])
    assert E.step(18, 3) == (5, [("snake", 5)])
    assert E.step(98, 4) == (98, [("bounce", 98)])
    assert E.step(97, 6) == (78, [("bounce", 97), ("snake", 78)])  # bounced onto a snake
    assert E.step(94, 6) == (100, [])


def test_players_in():
    w = words_for("en-US")
    assert E.players_in("play snakes and ladders with Sonia and dad", w) == ["Sonia", "Dad"]
    assert E.players_in("play snakes and ladders with mum and Ida and Bo on our own board", w) == ["Mum", "Ida", "Bo"]
    assert E.players_in("play snakes and ladders", w) == []
    assert E.players_in("spil stigespil med Sonia og far", words_for("da-DK")) == ["Sonia", "Far"]


def game(names=(), own=False, lang="en-US"):
    g = E.new_game(names, own, seed=2)
    return g, E.Game(g, words_for(lang))


def test_solo_roll_and_emkay_answers():
    g, play = game()
    said = play.describe()
    assert said.endswith("Your turn - say roll.")
    said = play.handle("I rolled 2")
    assert said.startswith("You rolled 2 and go from the start to 2.") and "I roll" in said
    assert g["players"][0]["pos"] == 2 and g["turn"] == 0


def test_ladder_and_six():
    g, play = game()
    said = play.handle("I rolled 3")
    assert "ladder - up to 22" in said and g["players"][0]["pos"] == 22
    g, play = game()
    said = play.handle("six")
    assert "roll again" in said and g["turn"] == 0 and g["players"][1]["pos"] == 0


def test_family_turns():
    g, play = game(["Sonia", "Dad"])
    assert "Sonia's turn" in play.describe()
    said = play.handle("4")
    assert said.startswith("Sonia rolled 4") and "Dad's turn" in said
    said = play.handle("roll")
    assert said.startswith("Dad rolled") and ("I roll" in said or "roll again" in said)


def test_danish_names_turn():
    g, play = game(["Far", "Sonia"], lang="da-DK")
    assert "Nu er det Fars tur" in play.describe()


def test_winning():
    g, play = game()
    g["players"][0]["pos"] = 96
    said = play.handle("4")
    assert "you win" in said and g["over"] == "won"


def test_own_board():
    g, play = game(["Sonia"], own=True)
    play.describe()
    said = play.handle("I rolled 5")
    assert "where does the piece end" in said and g["await"]
    said = play.handle("26")
    assert said.startswith("Sonia on 26.") and "I roll" in said and g["await"]["who"] == E.EMKAY
    said = play.handle("40")
    assert said.startswith("Me on 40.") or said.startswith("me on 40.") or "40" in said
    assert g["players"][1]["pos"] == 40 and not g["await"] or g["await"] and g["await"]["who"] == E.EMKAY


def test_status():
    g, play = game(["Sonia"])
    play.handle("2")
    assert "Sonia on 2" in play.handle("where are we")


def test_pictures_draw():
    g, play = game(["Sonia", "Dad", "Ida"])
    play.handle("3")
    for own in (False, True):
        g["own"] = own
        for portrait in (False, True):
            ET.fromstring(compose(g, words_for("en-US"), "Snakes and Ladders", portrait=portrait))


@pytest.mark.parametrize("lang", LANGS)
def test_every_language(lang):
    w = words_for(lang)
    ex = w["store"]["examples"]
    assert len(E.players_in(ex[0], w)) == 2, (lang, ex[0])
    g, play = game(lang=lang)
    play.handle(ex[1])
    assert g["moves"] >= 2, (lang, ex[1])
    g, play = game(lang=lang)
    play.handle(ex[2])
    assert g["players"][0]["pos"] == 4, (lang, ex[2])
    values = dict(items="a", last="b", names="x", name="N", n=3, frm=1, to=4, pos=9)
    for text in w["say"].values():
        text.format(**values)
