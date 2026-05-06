"""Particle system effects — fire, smoke, rain, snow, confetti, sparks, starfield, bubbles."""

from __future__ import annotations

# ParticleSystem is imported from components.particle_emitter
from pymotion.components.particle_emitter import ParticleEmitter as ParticleSystem

# Preset aliases
def Fire(**kwargs):
    return ParticleSystem(preset="fire", **kwargs)

def Smoke(**kwargs):
    return ParticleSystem(preset="smoke", **kwargs)

def Rain(**kwargs):
    return ParticleSystem(preset="rain", **kwargs)

def Snow(**kwargs):
    return ParticleSystem(preset="snow", **kwargs)

def Confetti(**kwargs):
    return ParticleSystem(preset="confetti", **kwargs)

def Sparks(**kwargs):
    return ParticleSystem(preset="sparks", **kwargs)

def StarField(**kwargs):
    return ParticleSystem(preset="stars", **kwargs)

def Bubbles(**kwargs):
    return ParticleSystem(preset="bubbles", **kwargs)

__all__ = ["ParticleSystem", "Fire", "Smoke", "Rain", "Snow", "Confetti", "Sparks", "StarField", "Bubbles"]
