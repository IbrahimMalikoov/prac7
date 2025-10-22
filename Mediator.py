from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Dict, List, Set


class IUser(ABC):
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def send(self, channel: str, message: str): pass

    @abstractmethod
    def receive(self, sender: str, message: str): pass


class IMediator(ABC):
    @abstractmethod
    def send_message(self, channel: str, message: str, sender: IUser): pass

    @abstractmethod
    def join_channel(self, channel: str, user: IUser): pass


class User(IUser):
    def __init__(self, name: str, mediator: IMediator):
        super().__init__(name)
        self._mediator = mediator

    def send(self, channel: str, message: str):
        print(f"[{self.name} -> {channel}]: {message}")
        self._mediator.send_message(channel, message, self)

    def join(self, channel: str):
        self._mediator.join_channel(channel, self)

    def receive(self, sender: str, message: str):
        print(f"[{self.name} получил от {sender}]: {message}")


class AdminUser(User):
    def ban_user(self, channel: str, username: str):
        print(f"!!! [{self.name}] банит пользователя '{username}' в канале '{channel}'.")
        if hasattr(self._mediator, 'ban_user_in_channel'):
            self._mediator.ban_user_in_channel(channel, username, self)


class ChannelMediator(IMediator):
    def __init__(self):
        self._channels: Dict[str, List[IUser]] = {}
        self._banned_users: Dict[str, Set[str]] = {}

    def _ensure_channel_exists(self, channel: str):
        if channel not in self._channels:
            print(f"(Система: создан новый канал '{channel}')")
            self._channels[channel] = []
            self._banned_users[channel] = set()

    def join_channel(self, channel: str, user: IUser):
        self._ensure_channel_exists(channel)
        if user not in self._channels[channel]:
            notification = f"(Система: пользователь {user.name} присоединился к каналу)"
            self.send_message(channel, notification, user, notify_sender=True)
            self._channels[channel].append(user)
        else:
            user.receive("Система", f"Вы уже находитесь в канале {channel}.")

    def send_message(self, channel: str, message: str, sender: IUser, notify_sender=False):
        if channel not in self._channels:
            sender.receive("Система", f"Ошибка: канал '{channel}' не существует.")
            return
        if sender not in self._channels[channel]:
            sender.receive("Система", f"Ошибка: вы не состоите в канале '{channel}'.")
            return
        if sender.name in self._banned_users.get(channel, set()):
            sender.receive("Система", f"Вы заблокированы в канале '{channel}'.")
            return

        for u in self._channels[channel]:
            if u is not sender or notify_sender:
                u.receive(sender.name, message)

    def ban_user_in_channel(self, channel: str, username: str, admin: AdminUser):
        if not isinstance(admin, AdminUser):
            admin.receive("Система", "У вас нет прав для этого действия.")
            return
        if channel in self._banned_users:
            self._banned_users[channel].add(username)
            notification = f"(Система: пользователь {username} заблокирован администратором {admin.name})"
            self.send_message(channel, notification, admin, notify_sender=True)


if __name__ == "__main__":
    mediator = ChannelMediator()

    alice = User("Алиса", mediator)
    bob = User("Боб", mediator)
    charlie = User("Чарли", mediator)
    admin = AdminUser("Админ", mediator)

    print("--- Пользователи присоединяются к каналам ---")
    alice.join("#general")
    bob.join("#general")
    charlie.join("#fun")

    print("\n--- Общение в канале #general ---")
    alice.send("#general", "Всем привет в общем чате!")

    print("\n--- Тестирование обработки ошибок ---")
    charlie.send("#general", "Я тоже хочу сказать!")
    alice.send("#tech", "Есть кто в тех. чате?")

    print("\n--- Тестирование команд администратора ---")
    admin.join("#general")
    admin.ban_user("#general", "Боб")
    bob.send("#general", "Почему я не могу отправить сообщение?")