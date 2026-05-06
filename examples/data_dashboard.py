"""PyMotion Example — Data visualization dashboard."""

from pymotion import Video, BarChart, PieChart, LineChart, Text, Transition
from pymotion.components.background import GradientBackground

v = Video(1920, 1080, fps=30)

# Scene 1: Bar chart
s1 = v.add_scene(5, name="bar_chart")
s1.set_background(GradientBackground([(20, 20, 40, 255), (40, 30, 60, 255)], "vertical"))
s1.add(Text("Sales Report Q1", size=48, color="white", anchor="center").set_position(960, 60))
s1.add(BarChart(
    labels=["Jan", "Feb", "Mar", "Apr", "May"],
    values=[120, 150, 180, 200, 170],
    width=1400, height=700,
    title="Monthly Revenue ($K)",
    colors=[(66, 133, 244, 255), (234, 67, 53, 255), (251, 188, 4, 255)],
    animate=True,
).set_position(260, 150))

# Scene 2: Pie chart
s2 = v.add_scene(5, name="pie_chart", transition=Transition.DISSOLVE())
s2.set_background(GradientBackground([(20, 20, 40, 255), (40, 30, 60, 255)], "vertical"))
s2.add(Text("Market Share", size=48, color="white", anchor="center").set_position(960, 60))
s2.add(PieChart(
    labels=["Product A", "Product B", "Product C", "Product D"],
    values=[35, 25, 20, 20],
    width=800, height=700,
    title="Market Distribution",
    animate=True,
).set_position(560, 150))

# Scene 3: Line chart
s3 = v.add_scene(5, name="line_chart", transition=Transition.WIPE_LEFT())
s3.set_background(GradientBackground([(20, 20, 40, 255), (40, 30, 60, 255)], "vertical"))
s3.add(Text("Growth Trend", size=48, color="white", anchor="center").set_position(960, 60))
chart = LineChart(
    labels=["Week 1", "Week 2", "Week 3", "Week 4", "Week 5", "Week 6"],
    values=[100, 150, 130, 200, 180, 250],
    width=1400, height=700,
    fill_area=True,
    animate=True,
)
chart.set_position(260, 150)
s3.add(chart)

output = v.render("dashboard.mp4", quality="high")
print(f"✅ Rendered: {output}")
