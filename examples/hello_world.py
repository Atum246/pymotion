"""PyMotion Example — Hello World video."""

from pymotion import Video, Text, Transition

# Create a 1080p video at 30fps
v = Video(1920, 1080, fps=30)

# Scene 1: Title with typewriter animation
s1 = v.add_scene(4, name="title")
s1.set_background((20, 20, 40, 255))
s1.add(
    Text("Hello PyMotion!", size=96, color="white", anchor="center")
    .set_position(960, 480)
    .set_animate("typewriter", duration=2)
)
s1.add(
    Text("Advanced Video Creation in Python", size=36, color=(200, 200, 200), anchor="center")
    .set_position(960, 600)
    .set_animate("fade_word", duration=1.5, delay=1.5)
)

# Scene 2: Features
s2 = v.add_scene(4, name="features", transition=Transition.DISSOLVE(0.8))
s2.set_background((30, 20, 50, 255))
s2.add(
    Text("Lightweight • Fast • Powerful", size=48, color="cyan", anchor="center")
    .set_position(960, 540)
    .set_animate("bounce", duration=1)
)

# Scene 3: CTA
s3 = v.add_scene(3, name="cta", transition=Transition.ZOOM_IN(1))
s3.set_background((40, 20, 60, 255))
s3.add(
    Text("pip install pymotion", size=64, color=(100, 255, 100), anchor="center")
    .set_position(960, 540)
    .set_animate("scale_up", duration=0.8)
)

# Render
output = v.render("hello_world.mp4", quality="high")
print(f"✅ Rendered: {output}")
