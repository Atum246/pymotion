"""PyMotion Example — Social media promo video."""

from pymotion import Video, Text, Image, Transition, ParticleEmitter
from pymotion.components.background import GradientBackground
from pymotion.effects.glow import Glow

v = Video(1080, 1920, fps=30)  # TikTok/Reels vertical

# Scene 1: Hook
s1 = v.add_scene(3, name="hook")
s1.set_background(GradientBackground([(255, 50, 100, 255), (255, 150, 50, 255)], "vertical"))
s1.add(Text("🔥 HOT DEAL 🔥", size=80, color="white", anchor="center")
       .set_position(540, 800)
       .set_animate("bounce", duration=0.8))
s1.add(ParticleEmitter(preset="confetti", x=540, y=400, width=1080, height=800))

# Scene 2: Product
s2 = v.add_scene(4, name="product", transition=Transition.ZOOM_IN(0.5))
s2.set_background((20, 20, 30, 255))
s2.add(Text("50% OFF", size=120, color=(255, 255, 0, 255), anchor="center")
       .set_position(540, 700)
       .set_animate("scale_up", duration=0.6))
s2.add(Text("Limited Time Only", size=40, color="white", anchor="center")
       .set_position(540, 900)
       .set_animate("fade_char", duration=1, delay=0.5))

# Scene 3: CTA
s3 = v.add_scene(3, name="cta", transition=Transition.GLITCH(0.5))
s3.set_background(GradientBackground([(0, 0, 0, 255), (50, 0, 100, 255)], "diagonal"))
s3.add(Text("SHOP NOW", size=72, color=(0, 255, 200, 255), anchor="center")
       .set_position(540, 800)
       .set_animate("typewriter", duration=1)
       .set_glow((0, 255, 200, 100), radius=20))
s3.add(Text("Link in Bio 👆", size=36, color=(200, 200, 200), anchor="center")
       .set_position(540, 950)
       .set_animate("fade_word", duration=0.8, delay=1))

output = v.render("promo.mp4", quality="high")
print(f"✅ Rendered: {output}")
