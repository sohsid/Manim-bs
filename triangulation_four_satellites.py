from __future__ import annotations

from math import sqrt
from typing import List, Tuple

from manim import (
	BLUE,
	GREEN,
	RED,
	WHITE,
	YELLOW,
	Circle,
	Dot,
	FadeIn,
	FadeOut,
	Group,
	LaggedStart,
	Line,
	Scene,
	Text,
	VGroup,
	ValueTracker,
	always_redraw,
	UP,
	DOWN,
	LEFT,
	RIGHT,
)


def euclidean_distance(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
	dx = p1[0] - p2[0]
	dy = p1[1] - p2[1]
	return sqrt(dx * dx + dy * dy)


class TriangulationFourSatellites(Scene):
	"""Visualize 2D triangulation with four satellites and receiver clock bias.

	The animation demonstrates:
	- Distances from satellites define circles (2D simplification of spheres)
	- With a receiver clock bias, three circles generally do not intersect
	- A fourth satellite allows solving for the clock bias so all circles meet
	"""

	def construct(self) -> None:
		title = Text("Triangulation with 4 Satellites (2D demo)", weight="BOLD", font_size=46)
		subtitle = Text("4th satellite resolves receiver clock bias", font_size=28, color=YELLOW)
		subtitle.next_to(title, direction=DOWN, buff=0.25)

		self.play(FadeIn(title, shift=(0, 0.25, 0)))
		self.play(FadeIn(subtitle, shift=(0, 0.25, 0)))
		self.wait(0.8)

		self.play(LaggedStart(FadeOut(title), FadeOut(subtitle), lag_ratio=0.2))

		# Layout parameters
		receiver_position = (1.8, -0.6)  # Unknown to the receiver initially
		satellite_positions: List[Tuple[float, float]] = [
			(-4.0, 2.5),  # S1
			(4.2, 2.2),   # S2
			(-3.6, -2.4), # S3
			(4.3, -2.6),  # S4
		]

		satellites_group = VGroup()
		satellite_labels = VGroup()

		satellite_colors = [BLUE, GREEN, RED, YELLOW]
		for idx, pos in enumerate(satellite_positions, start=1):
			sat_dot = Dot(point=(pos[0], pos[1], 0), color=satellite_colors[idx - 1], radius=0.08)
			label = Text(f"S{idx}", font_size=28, color=satellite_colors[idx - 1])
			label.next_to(sat_dot, direction=UP, buff=0.10)
			satellites_group.add(sat_dot)
			satellite_labels.add(label)

		receiver_dot = Dot(point=(receiver_position[0], receiver_position[1], 0), color=WHITE, radius=0.09)
		receiver_label = Text("Receiver", font_size=26, color=WHITE)
		receiver_label.next_to(receiver_dot, direction=DOWN, buff=0.15)

		basemap = Group()
		# A simple crosshair style reference frame
		x_axis = Line(start=(-6, 0, 0), end=(6, 0, 0), stroke_opacity=0.25)
		y_axis = Line(start=(0, -3.6, 0), end=(0, 3.6, 0), stroke_opacity=0.25)
		basemap.add(x_axis, y_axis)

		self.play(FadeIn(basemap, shift=(0, 0.1, 0)))
		self.play(LaggedStart(*[FadeIn(mob, shift=(0, 0.2, 0)) for mob in satellites_group], lag_ratio=0.15))
		self.play(LaggedStart(*[FadeIn(mob, shift=(0, 0.05, 0)) for mob in satellite_labels], lag_ratio=0.10))
		self.play(FadeIn(receiver_dot, shift=(0, -0.2, 0)))
		self.play(FadeIn(receiver_label, shift=(0, -0.05, 0)))

		# Compute true geometric ranges (2D) and pseudoranges with a shared clock bias
		true_ranges: List[float] = [
			euclidean_distance(receiver_position, sat_pos) for sat_pos in satellite_positions
		]

		# Shared receiver clock bias (distance units). Any positive value works; choose moderate.
		clock_bias_distance = 0.9
		pseudoranges: List[float] = [r + clock_bias_distance for r in true_ranges]

		# Explanatory text
		expl1 = Text("Measured distances = true + receiver clock bias", font_size=28)
		expl1.to_edge(UP)
		self.play(FadeIn(expl1, shift=(0, 0.2, 0)))

		# Draw pseudorange circles that are too large due to bias
		# We'll connect each satellite to its circle center with a faint line for clarity
		center_spokes = VGroup()
		initial_circles = VGroup()
		for idx, (sat_pos, prange) in enumerate(zip(satellite_positions, pseudoranges)):
			spoke = Line(start=(sat_pos[0], sat_pos[1], 0), end=(receiver_position[0], receiver_position[1], 0), stroke_opacity=0.10)
			center_spokes.add(spoke)
			circ = Circle(radius=prange, color=satellite_colors[idx], stroke_opacity=0.7)
			circ.move_to((sat_pos[0], sat_pos[1], 0))
			initial_circles.add(circ)

		self.play(FadeIn(center_spokes, shift=(0, 0.05, 0)))
		self.play(LaggedStart(*[FadeIn(c) for c in initial_circles], lag_ratio=0.08))
		self.wait(0.8)

		expl2 = Text("With 3 sats + bias, circles rarely meet at a single point", font_size=26)
		expl2.next_to(expl1, direction=DOWN, buff=0.2)
		self.play(FadeIn(expl2, shift=(0, 0.1, 0)))
		self.wait(0.6)

		# Highlight that the current circles do not intersect exactly at the receiver
		not_intersection_cross = VGroup(
			Line(start=(receiver_position[0] - 0.20, receiver_position[1] - 0.20, 0), end=(receiver_position[0] + 0.20, receiver_position[1] + 0.20, 0), color=RED),
			Line(start=(receiver_position[0] - 0.20, receiver_position[1] + 0.20, 0), end=(receiver_position[0] + 0.20, receiver_position[1] - 0.20, 0), color=RED),
		)
		self.play(FadeIn(not_intersection_cross))
		self.wait(0.8)

		# Introduce bias variable and show that tuning it shrinks all circles equally
		expl3 = Text("Add 4th satellite to solve for receiver clock bias", font_size=26, color=YELLOW)
		expl3.next_to(expl2, direction=DOWN, buff=0.15)
		self.play(FadeIn(expl3, shift=(0, 0.1, 0)))

		# Animate correcting the bias: circles' radii tracked as (pseudorange - bias_tracker)
		bias_tracker = ValueTracker(0.0)

		animated_circles = VGroup()
		for idx, (sat_pos, prange) in enumerate(zip(satellite_positions, pseudoranges)):
			color = satellite_colors[idx]

			def make_circle(sp=sat_pos, pr=prange, col=color):
				radius = max(pr - bias_tracker.get_value(), 0.05)
				c = Circle(radius=radius, color=col, stroke_opacity=0.9)
				c.move_to((sp[0], sp[1], 0))
				return c

			animated_circles.add(always_redraw(make_circle))

		# Replace initial circles with animated ones
		self.play(*[FadeOut(c) for c in initial_circles])
		self.play(LaggedStart(*[FadeIn(c) for c in animated_circles], lag_ratio=0.08))

		# Animate bias correction to the true bias value so circles intersect at the receiver
		self.play(bias_tracker.animate.set_value(clock_bias_distance), run_time=2.6)

		# Show a checkmark at the receiver when circles meet
		checkmark = VGroup(
			Line(start=(receiver_position[0] - 0.22, receiver_position[1] + 0.02, 0), end=(receiver_position[0] - 0.04, receiver_position[1] - 0.22, 0), color=GREEN, stroke_width=6),
			Line(start=(receiver_position[0] - 0.02, receiver_position[1] - 0.22, 0), end=(receiver_position[0] + 0.30, receiver_position[1] + 0.24, 0), color=GREEN, stroke_width=6),
		)
		self.play(FadeOut(not_intersection_cross))
		self.play(FadeIn(checkmark, shift=(0.05, 0.05, 0)))
		self.wait(1.2)

		# Display a compact equation summary at the end
		summary = Text(
			"Solve x,y and bias b from 4 equations: |x - s_i| = ", font_size=26
		)
		summary2 = Text("pseudorange_i - b", font_size=26, color=YELLOW)
		summary_group = VGroup(summary, summary2).arrange(direction=RIGHT, buff=0.15)
		summary_group.to_edge(DOWN)

		self.play(FadeIn(summary_group, shift=(0, -0.2, 0)))
		self.wait(1.4)

		# Outro: fade non-essential elements
		self.play(
			LaggedStart(
				FadeOut(expl1),
				FadeOut(expl2),
				FadeOut(expl3),
				FadeOut(center_spokes),
				lag_ratio=0.08,
			)
		)
		self.wait(0.4)