"""PyMotion Example — Animated lower third presentation."""

from pymotion import Video, Text, LowerThird, Countdown, ProgressBar, Transition
from pymotion.components.background import GradientBackground

v = Video(1920, 1080, fps=30)

# Scene 1: Title
s1 = v.add_scene(4, name="title")
s1.set_background(GradientBackground([(10, 10, 30, 255), (30, 20, 50, 255)], "radial"))
s1.add(Text("PyMotion Demo", size=72, color="white", anchor="center")
       .set_position(960, 400)
       .set_animate("typewriter", duration=2))
s1.add(Text("Component Showcase", size=36, color=(180, 180, 200), anchor="center")
       .set_position(960, 500)
       .set_animate("fade_word", duration=1, delay=1.5))

# Scene 2: Lower Thirds
s2 = v.add_scene(5, name="lower_thirds", transition=Transition.DISSOLVE())
s2.set_background((20, 20, 30, 255))
s2.add(LowerThird(name="Alice Johnson", title="Lead Developer", subtitle="PyMotion Team", style="modern"))
s2.add(LowerThird(name="Bob Smith", title="Designer", style="news", y=900))

# Scene 3: Countdown & Progress
s3 = v.add_scene(8, name="countdown", transition=Transition.WIPE_LEFT())
s3.set_background((15, 15, 25, 255))
s3.add(Countdown(from_time=8, style="circular", size=300).set_position(960, 400))
s3.add(ProgressBar(value=0.6, width=600, height=40, color=(0, 200, 100, 255))
       .set_position(660, 700))
s3.add(Text("Loading...", size=32, color="white", anchor="center")
       .set_position(960, 780))

output = v.render("components_demo.mp4", quality="high")
print(f"✅ Rendered: {output}")
