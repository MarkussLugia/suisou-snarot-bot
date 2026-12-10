from typing import Literal

from khl.card.card import Card
from khl.card.card_message import CardMessage
from khl.card.element import Element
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


def part_card_effects(card: SnarotCard) -> list[str]:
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


def part_card_info_kmd(
    card: SnarotCard, index: int | None = None, usable: bool = False
) -> str:
    name = f"#{index} {card.name}" if index is not None else card.name
    title_line = (
        f"**{name}** *（可以打出）*" if usable else f"(font){name}(font)[secondary]"
    )
    effcts = part_card_effects(card)
    effect_line = " ".join(effcts)
    return f"> {title_line}\n{effect_line}"


def batch_split[T](source_list: list[T], batch_size: int) -> list[list[T]]:
    batch_list = []
    for i in range(0, len(source_list), batch_size):
        batch_list.append(source_list[i : i + batch_size])
    return batch_list


def part_card_list(
    cards: list[SnarotCard],
    usable: list[int] | None = None,
    sort_by_usable: bool = False,
    show_index: bool = False,
) -> list[Module.ImageGroup | Module.Section]:
    if usable is None:
        usable = []
    marked_list: list[tuple[SnarotCard, int, bool]] = []
    for index, card in enumerate(cards):
        marked_list.append((card, index, index in usable))
    if sort_by_usable:
        marked_list.sort(key=lambda c: c[2], reverse=True)
    splitted = batch_split(marked_list, 3)
    result: list[Module.ImageGroup | Module.Section] = []
    for batch in splitted:
        result.append(
            Module.ImageGroup(
                *[Element.Image(src=marked_card[0].img) for marked_card in batch]
            )
        )
        result.append(
            Module.Section(
                " \n\n ---\n".join(
                    [
                        part_card_info_kmd(
                            marked_card[0],
                            marked_card[1] if show_index else None,
                            marked_card[2],
                        )
                        for marked_card in batch
                    ]
                )
            )
        )
    return result


FIELD_COLOR_TEXT_MAP = {
    "r": "🔴红",
    "g": "🟢绿",
    "b": "🔵蓝",
    "y": "🟡黄",
}


def msg_turn_start(turn: TurnSnapshot) -> CardMessage:
    header = Module.Header("轮到你了！请出牌...")
    status = Module.Section(
        f"当前场地数字 **` {turn.field.field_number} `**，"
        + f"颜色 `{FIELD_COLOR_TEXT_MAP[turn.field.field_color]}`。\n"
        + (
            f"你身上有 **`+{turn.draw_hold} ◷{turn.draw_delay}`** 的抽卡预言。\n"
            if turn.draw_hold > 0
            else ""
        )
        + ("**巨塔正在崩塌！**\n" if turn.field.collapsing else "")
        + "---"
    )
    cards_header = Module.Header(f"手牌（共 {len(turn.hand)} 张）：")
    cards_lists = part_card_list(turn.hand, turn.usable, True, True)
    command_notice = Module.Section(
        "用 (font)/出牌 <序号>(font)[success] 来出牌。\n"
        + "用 (font)/出牌 <序号> <颜色>(font)[success] 可以便捷打出需要选色的卡牌。\n"
        + "用 (font)/过(font)[success] 过牌并放弃此回合。"
    )
    return CardMessage(Card(header, status, cards_header, *cards_lists, command_notice))


DRAW_REASON_TEXT_MAP = {
    "deal": "游戏开始！",
    "pass": "你没有出牌。",
    "collapse": "巨塔崩下碎片...",
    "attack": "预言攻击发动。",
    "self_draw": "强大的预言攻击反噬...",
}


def msg_draw(
    cards: list[SnarotCard],
    type: Literal["deal", "pass", "collapse", "attack", "self_draw"],
    is_timeout: bool = False,
) -> CardMessage:
    header = Module.Header(DRAW_REASON_TEXT_MAP[type])
    cards_header = Module.Header(f"{len(cards)} 张卡牌加入了你的手牌：")
    cards_lists = part_card_list(cards)
    if is_timeout:
        timeout_notice = Module.Section(
            "因为耗时已长，自动跳过了回合。\n请在时限内做出选择哦。"
        )
        return CardMessage(Card(header, cards_header, *cards_lists, timeout_notice))
    else:
        return CardMessage(Card(header, cards_header, *cards_lists))
