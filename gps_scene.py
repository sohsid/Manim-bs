from manim import *
import numpy as np


class GPS(ThreeDScene):
    def construct(self):
        # Camera setup
        self.set_camera_orientation(phi=70 * DEGREES, theta=40 * DEGREES, zoom=0.8)

        # --- Earth (center reference) ---
        earth = Sphere(radius=1.0, color=BLUE_E, fill_opacity=0.4)
        self.play(FadeIn(earth), run_time=2)

        # --- Receiver (on surface) ---
        receiver_pos = np.array([0.0, 1.0, 0.0])
        receiver = Dot3D(point=receiver_pos, radius=0.07, color=RED)
        self.play(FadeIn(receiver, scale=0.5), run_time=1)

        # --- Satellites (in orbit positions) ---
        sat_positions = [
            np.array([3.0, 3.0, 2.0]),
            np.array([-3.0, 2.0, -2.0]),
            np.array([4.0, -3.0, 1.0]),
            np.array([-3.0, -3.0, 3.0]),
        ]
        sat_colors = [YELLOW, GREEN, ORANGE, PURPLE]

        sats = VGroup()
        for pos, col in zip(sat_positions, sat_colors):
            sat = Sphere(radius=0.15, color=col, fill_opacity=1.0).move_to(pos)
            sats.add(sat)
        self.play(LaggedStartMap(FadeIn, sats, scale=0.7, lag_ratio=0.4))
        self.wait(0.5)

        # --- Camera-facing labels (satellites + receiver) ---
        labels = VGroup()
        sat_labels = VGroup()
        for i, (pos, col) in enumerate(zip(sat_positions, sat_colors), start=1):
            label = Text(f"S{i}", font_size=28, color=col)
            label.move_to(pos + np.array([0.0, 0.0, 0.35]))
            self.add_fixed_orientation_mobjects(label)
            sat_labels.add(label)
        labels.add(sat_labels)

        rx_label = Text("Receiver", font_size=28, color=RED)
        rx_label.move_to(receiver_pos + np.array([0.0, 0.0, 0.35]))
        self.add_fixed_orientation_mobjects(rx_label)
        labels.add(rx_label)

        self.play(LaggedStartMap(FadeIn, labels, lag_ratio=0.2), run_time=1.2)

        # --- Low-opacity signal rings traveling from satellites to receiver ---
        # Create small camera-facing circles that travel along straight-line paths from each satellite to the receiver.
        signal_groups = []
        num_pulses_per_satellite = 3
        pulse_duration = 2.0
        pulse_lag = 0.28
        for pos, col in zip(sat_positions, sat_colors):
            path = Line(pos, receiver_pos)
            sat_pulses = []
            for _ in range(num_pulses_per_satellite):
                pulse = Circle(radius=0.22, stroke_color=col, stroke_opacity=0.35, stroke_width=2)
                pulse.set_fill(opacity=0.0)
                pulse.move_to(pos)
                self.add(pulse)
                # Keep pulse circles facing the camera while they move in 3D space (billboard effect)
                self.add_fixed_orientation_mobjects(pulse)
                sat_pulses.append(
                    Succession(
                        MoveAlongPath(pulse, path, run_time=pulse_duration, rate_func=linear),
                        FadeOut(pulse, run_time=0.2),
                    )
                )
            signal_groups.append(LaggedStart(*sat_pulses, lag_ratio=pulse_lag))

        self.play(AnimationGroup(*signal_groups, lag_ratio=0.0))

        # --- Range spheres expanding from satellites (visualizes distances to receiver) ---
        range_spheres = VGroup()
        for pos, col in zip(sat_positions, sat_colors):
            sphere = Sphere(radius=0.01, color=col, fill_opacity=0.1, stroke_width=0.5).move_to(pos)
            range_spheres.add(sphere)
            self.add(sphere)

        # Animate the expansion to match receiver’s distance
        for i, sphere in enumerate(range_spheres):
            distance = np.linalg.norm(sat_positions[i] - receiver_pos)
            self.play(
                sphere.animate.set(radius=distance),
                run_time=2.2,
                rate_func=smooth,
            )
        self.wait(1)

        # --- Intersection visuals ---
        # Step 1: Intersection of 2 spheres (forms a ring)
        ring = Circle(radius=0.5, color=WHITE, stroke_width=2).move_to([0.0, 1.0, 0.0])
        self.play(Create(ring), run_time=1.5)
        self.wait(0.5)
        self.play(FadeOut(ring, run_time=1))

        # Step 2: Add third sphere — two possible points
        point_a = Dot3D(point=[0.3, 1.0, 0.5], color=WHITE)
        point_b = Dot3D(point=[0.3, 1.0, -0.5], color=WHITE)
        self.play(FadeIn(point_a), FadeIn(point_b), run_time=1.5)

        # Labels for candidate points
        point_labels = VGroup()
        point_a_label = Text("A", font_size=26, color=WHITE).move_to(np.array([0.3, 1.0, 0.5]) + np.array([0.0, 0.0, 0.3]))
        point_b_label = Text("B", font_size=26, color=WHITE).move_to(np.array([0.3, 1.0, -0.5]) + np.array([0.0, 0.0, 0.3]))
        self.add_fixed_orientation_mobjects(point_a_label, point_b_label)
        point_labels.add(point_a_label, point_b_label)
        self.play(FadeIn(point_labels), run_time=0.8)
        self.wait(0.8)

        # Step 3: Add fourth sphere — only one valid point remains
        highlight_point = point_a.copy().scale(1.5).set_color(YELLOW)
        highlight_label = Text("Solution", font_size=28, color=YELLOW)
        highlight_label.move_to(np.array([0.3, 1.0, 0.5]) + np.array([0.0, 0.0, 0.35]))
        self.add_fixed_orientation_mobjects(highlight_label)
        labels.add(point_labels)
        labels.add(highlight_label)

        self.play(
            FadeOut(point_b, scale=0.8),
            FadeOut(point_b_label),
            Transform(point_a, highlight_point),
            ReplacementTransform(point_a_label, highlight_label),
            run_time=2,
        )
        self.wait(1)

        # --- Subtle pulsing glow for emphasis ---
        for _ in range(2):
            self.play(FadeOut(highlight_point, scale=0.9, run_time=0.6))
            self.play(FadeIn(highlight_point, scale=1.2, run_time=0.6))

        # --- Fade labels before camera movement ---
        self.play(FadeOut(labels, run_time=0.8))

        # --- Ambient rotation for cinematic finish ---
        self.begin_ambient_camera_rotation(rate=0.1)
        self.wait(3)
        self.stop_ambient_camera_rotation()

        # --- Fade everything out smoothly ---
        self.play(
            *[FadeOut(mob, scale=1.2) for mob in [earth, sats, range_spheres, highlight_point, receiver]],
            run_time=3,
            rate_func=smooth,
        )
        self.wait(1)

