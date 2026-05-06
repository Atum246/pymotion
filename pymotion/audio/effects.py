"""Audio effects — reverb, echo, EQ, compressor."""

from __future__ import annotations


class AudioEffects:
    """Audio effects that can be applied to audio tracks.

    These generate FFmpeg filter strings.
    """

    @staticmethod
    def reverb(room_size: float = 0.5, damping: float = 0.5) -> str:
        return f"aecho=0.8:0.88:{int(room_size * 100)}:{damping * 100}"

    @staticmethod
    def echo(delay: float = 0.3, decay: float = 0.5) -> str:
        return f"aecho=0.8:0.7:{int(delay * 1000)}:{int(decay * 1000)}"

    @staticmethod
    def eq(low: float = 0, mid: float = 0, high: float = 0) -> str:
        return f"equalizer=f=100:width_type=o:width=2:g={low},equalizer=f=1000:width_type=o:width=2:g={mid},equalizer=f=5000:width_type=o:width=2:g={high}"

    @staticmethod
    def compressor(threshold: float = -20, ratio: float = 4) -> str:
        return f"acompressor=threshold={threshold}dB:ratio={ratio}"

    @staticmethod
    def noise_gate(threshold: float = -40) -> str:
        return f"agate=threshold={threshold}dB"

    @staticmethod
    def speed(rate: float = 1.0) -> str:
        return f"atempo={rate}"

    @staticmethod
    def pitch(semitones: float = 0) -> str:
        factor = 2 ** (semitones / 12)
        return f"asetrate=44100*{factor},aresample=44100"

    @staticmethod
    def bass_boost(boost: float = 5) -> str:
        return f"bass=g={boost}"

    @staticmethod
    def treble_boost(boost: float = 5) -> str:
        return f"treble=g={boost}"

    @staticmethod
    def normalize() -> str:
        return "loudnorm"
