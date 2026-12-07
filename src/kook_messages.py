from khl.card.card import Card
from khl.card.card_message import CardMessage
from khl.card.module import Module

from game import SnarotCard, TurnSnapshot
from kook_username_cache import acquire_cache

un_cache = acquire_cache()


def tat() -> CardMessage:
    return CardMessage(
        Card(
            Module.Section(
                ""
                + "(font)醋(font)[warning]      (font)醋(font)[pink]\n"
                + "  (font)饭(font)[warning]      (font)饭(font)[pink]\n"
                + "    (font)！(font)[warning]      (font)！(font)[pink]"
            )
        )
    )


COLOR_TEXT_MAP = {
    "r": "红",
    "g": "绿",
    "b": "蓝",
    "y": "黄",
    "u": "",
    "s": "",
    "n": "",
}


def card_effects(card: SnarotCard) -> list[str]:
    effects: list[str] = []
    if card.number != 0:
        effects.append(f"**`数字{card.number}`**")
    if card.applyColor == card.updateColor:
        effects.append(f"**`{COLOR_TEXT_MAP[card.applyColor]}`**")
    if card.updateColor in ["r", "g", "b", "y"] and card.applyColor == "u":
        effects.append(f"**`转{COLOR_TEXT_MAP[card.applyColor]}`**")
    if card.updateColor == "s" and card.applyColor == "u":
        effects.append("**`选色`**")
    if card.attackDraw > 0:
        effects.append(f"**`+{card.attackDraw}`**")
    if card.attackDelay > 0:
        effects.append(f"**`延迟{card.attackDelay}`**")
    if card.selfDraw > 0:
        effects.append(f"**`自+{card.selfDraw}`**")
    if card.clearAttack:
        effects.append("**`反制`**")
    if card.reverse:
        effects.append("**`反转`**")
    if card.disable:
        effects.append("**`禁止`**")
    if card.collapse:
        effects.append("**`塔`**")
    if card.addToTower:
        effects.append("**`化塔`**")
    return effects


def card_info_kmd(
    card: SnarotCard, index: int | None = None, usable: bool = False
) -> str:
    name = f"#{index} {card.name}" if index is not None else card.name
    title_line = (
        f"**{name}** *（可以打出）*" if usable else f"(font){name}(font)[secondary]"
    )
    effcts = card_effects(card)
    effect_line = " ".join(effcts)
    return f"> {title_line}\n{effect_line}"


# def card_list(cards:list[SnarotCard],usable: list[int]=[],sort_by_usable:bool = False)->list[Module.Section|Module.ImageGroup]:


# def turn_start(turn: TurnSnapshot)-> CardMessage:
