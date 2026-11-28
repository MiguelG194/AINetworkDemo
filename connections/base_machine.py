from abc import ABC, abstractmethod

class BaseMachine(ABC):

    @abstractmethod
    def execute_command(self, command: str) -> dict:
        pass

    @abstractmethod
    def connect(self):
        pass

    @abstractmethod
    def disconnect(self):
        pass

