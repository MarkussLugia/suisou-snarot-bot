import random

POKEMON_TYPES = [
    "一般",
    "火",
    "水",
    "电",
    "草",
    "冰",
    "格斗",
    "毒",
    "地面",
    "飞行",
    "超能力",
    "虫",
    "岩石",
    "幽灵",
    "龙",
    "恶",
    "钢",
    "妖精",
]


class PokemonTypeMap[T]:
    __data: list[list[T | None]]
    size: int

    def __init__(self):
        size = 18
        self.size = size
        self.__data = [[None for _ in range(size)] for _ in range(size)]

    def get(self, row: int, col: int) -> T | None:
        return self.__data[row][col]

    def set(self, row: int, col: int, value: T):
        self.__data[row][col] = value

    @staticmethod
    def decode_types(text: str) -> tuple[int, int]:
        matches = sorted(
            [
                (text.find(name), index)
                for index, name in enumerate(POKEMON_TYPES)
                if name in text
            ],
            key=lambda item: item[0],
        )

        if not len(matches):
            raise ValueError
        elif len(matches) == 1:
            return matches[0][1], matches[0][1]
        else:
            return matches[0][1], matches[1][1]

    @staticmethod
    def encode_types(type1: int, type2: int) -> str:
        if type1 == type2:
            return POKEMON_TYPES[type1]
        else:
            return f"{POKEMON_TYPES[type1]}-{POKEMON_TYPES[type2]}"

    def get_by_type(self, text: str) -> T | None:
        type1, type2 = self.decode_types(text)
        return self.get(type1, type2)

    def random_insert(self, value: T) -> str:
        empty_slots = [
            (row, col)
            for row in range(self.size)
            for col in range(self.size)
            if self.__data[row][col] is None
        ]
        if not empty_slots:
            raise ValueError("此 PokemonTypeMap 已满。")
        row, col = random.choice(empty_slots)
        self.set(row, col, value)
        return self.encode_types(row, col)

    def delete(self, value: T) -> str | None:
        for row in range(self.size):
            for col in range(self.size):
                if self.__data[row][col] == value:
                    self.__data[row][col] = None
                    return self.encode_types(row, col)
        return None
