from aiohttp import ClientError
from khl.bot.bot import Bot
from khl.message import Message


class KookUsernameCache:
    bot: Bot | None = None

    def __init__(self):
        self.__cache: dict[str, str] = {}

    def set_bot(self, bot: Bot):
        self.bot = bot

    async def query(self, user_id: str) -> str:
        if user_id in self.__cache:
            return self.__cache[user_id]
        if not self.bot:
            print(
                "在指定 Kook Bot 之前请求了用户名。请确保先为 KookUsernameCache 指定一个 Bot 实例。"
            )
            return user_id
        if len(user_id) <= 4:
            print("长度过短的 user_id。如果是自动玩家，请先缓存用户名。")
            return user_id
        try:
            user = await self.bot.client.fetch_user(user_id)
            name = user.nickname if user.nickname else user.username
            self.set(user_id, name)
            return name
        except (ClientError, ValueError, AttributeError) as e:
            print(f"获取用户 {user_id} 的用户名失败: {e}")
            return user_id

    def set(self, user_id: str, username: str):
        self.__cache[user_id] = username

    async def message_update(self, msg: Message):
        try:
            user = msg.author
            name = user.nickname if user.nickname else user.username
            self.set(user.id, name)
        except AttributeError:
            return


CACHE_SINGLETON = KookUsernameCache()


def acquire_cache() -> KookUsernameCache:
    return CACHE_SINGLETON
