from abc import ABC, abstractmethod
from typing import List, Optional


class ICommand(ABC):
    @abstractmethod
    def execute(self) -> None:
        pass

    @abstractmethod
    def undo(self) -> None:
        pass


class Light:
    def on(self): print("Свет включен")

    def off(self): print("Свет выключен")


class Television:
    def on(self): print("Телевизор включен")

    def off(self): print("Телевизор выключен")


class AirConditioner:
    def on(self): print("Кондиционер включен")

    def off(self): print("Кондиционер выключен")


class SmartBlinds:
    def open(self): print("Умные шторы открыты")

    def close(self): print("Умные шторы закрыты")


class MusicPlayer:
    def play(self): print("Музыкальный плеер: воспроизведение началось")

    def stop(self): print("Музыкальный плетер: воспроизведение остановлено")


class LightOnCommand(ICommand):
    def __init__(self, light: Light): self._light = light

    def execute(self): self._light.on()

    def undo(self): self._light.off()


class LightOffCommand(ICommand):
    def __init__(self, light: Light): self._light = light

    def execute(self): self._light.off()

    def undo(self): self._light.on()


class BlindsOpenCommand(ICommand):
    def __init__(self, blinds: SmartBlinds): self._blinds = blinds

    def execute(self): self._blinds.open()

    def undo(self): self._blinds.close()


class BlindsCloseCommand(ICommand):
    def __init__(self, blinds: SmartBlinds): self._blinds = blinds

    def execute(self): self._blinds.close()

    def undo(self): self._blinds.open()


class MusicPlayCommand(ICommand):
    def __init__(self, player: MusicPlayer): self._player = player

    def execute(self): self._player.play()

    def undo(self): self._player.stop()


class NoCommand(ICommand):
    def execute(self): print("Команда не назначена для этой кнопки.")

    def undo(self): print("Нет действия для отмены.")


class MacroCommand(ICommand):
    def __init__(self, commands: List[ICommand]):
        self._commands = commands

    def execute(self) -> None:
        print("--- [Макро] Выполнение ---")
        for command in self._commands:
            command.execute()
        print("--- [Макро] Завершено ---")

    def undo(self) -> None:
        print("--- [Макро] Отмена ---")
        for command in reversed(self._commands):
            command.undo()
        print("--- [Макро] Отмена завершена ---")


class RemoteControl:
    def __init__(self, num_slots: int = 4):
        self._slots: List[ICommand] = [NoCommand()] * num_slots
        self._history: List[ICommand] = []
        self._undo_history: List[ICommand] = []
        self._is_recording = False
        self._recorded_commands: List[ICommand] = []

    def set_command(self, slot: int, command: ICommand):
        if 0 <= slot < len(self._slots):
            self._slots[slot] = command

    def press_button(self, slot: int):
        command = self._slots[slot]
        command.execute()
        self._history.append(command)
        self._undo_history.clear()
        if self._is_recording:
            self._recorded_commands.append(command)
            print(f"(Режим записи: команда '{command.__class__.__name__}' добавлена)")

    def press_undo(self):
        if not self._history:
            print("Нечего отменять.")
            return
        last_command = self._history.pop()
        last_command.undo()
        self._undo_history.append(last_command)
        print(f"(Отменена команда: {last_command.__class__.__name__})")

    def press_redo(self):
        if not self._undo_history:
            print("Нечего повторять.")
            return
        last_undone_command = self._undo_history.pop()
        last_undone_command.execute()
        self._history.append(last_undone_command)
        print(f"(Повторена команда: {last_undone_command.__class__.__name__})")

    def start_recording(self):
        print("\n*** Начата запись макрокоманды ***")
        self._is_recording = True
        self._recorded_commands = []

    def stop_recording(self) -> MacroCommand:
        print("*** Запись макрокоманды остановлена ***")
        self._is_recording = False
        return MacroCommand(self._recorded_commands)


if __name__ == "__main__":
    remote = RemoteControl()
    light = Light()
    blinds = SmartBlinds()
    music = MusicPlayer()

    remote.set_command(0, LightOnCommand(light))
    remote.set_command(1, BlindsOpenCommand(blinds))
    remote.set_command(2, MusicPlayCommand(music))

    print("--- Тест отмены и повтора ---")
    remote.press_button(0)
    remote.press_button(1)
    remote.press_undo()
    remote.press_undo()
    remote.press_redo()

    print("\n--- Тест обработки ошибок ---")
    remote.press_button(3)

    remote.start_recording()
    remote.press_button(0)
    remote.press_button(1)
    remote.press_button(2)
    good_morning_macro = remote.stop_recording()

    print("\n--- Тестирование записанной макрокоманды 'Доброе утро' ---")
    remote.set_command(3, good_morning_macro)
    remote.press_button(3)

    print("\n--- Отмена макрокоманды 'Доброе утро' ---")
    remote.press_undo()