from dataclasses import dataclass


@dataclass
class Word:
    start: float
    end: float
    text: str  # raw from Whisper, leading space kept: " hola,"
