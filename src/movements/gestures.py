# src/movements/gestures.py
"""
Expressive hand gesture choreography module
This is the heart of your robot hand's personality.
It contains only high-level intentions — never talks to real servos.
Built 100% from your personal answers — your hand, your soul.
"""

import time 
import logging 
import matplotlib.pyplot as plt 
import numpy as np     
from dataclasses import dataclass 
from typing import Dict, List, Tuple 
from math import sin, pi           

# ─────────────────────────────────────────────────────────────
# Logging — because real engineers know what their robot is feeling
# ─────────────────────────────────────────────────────────────

logging.basicConfig(
    level = logging.INFO,
    format="%(asctime)s | %(levelname) -8s | %(message)s",
    datefmt= "%H:%M:%S"    
)
log = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────
# Pose = one frozen moment of the entire hand
# ─────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Pose:
    """One complete hand position - all joint angles in degrees """
    thumb: float = 90 #0 = straight out, 90 = curled in
    index: float = 90
    middle: float = 90
    ring: float = 90
    pinky: float = 90
    wrist_rotate: float = 0 # -90 to +90
    wrist_tilt: float = 0   # for subtle up/down
    elbow: float = 0        # 0 = arm straight down, 90 = big windmill raise
    
    def to_dict(self) -> Dict[str, float]:
        return self.__dict__.copy()
    
# ─────────────────────────────────────────────────────────────
# Pre-defined expressive poses based on YOUR answers
# ─────────────────────────────────────────────────────────────

POSE_HOME = Pose() # straight relaxed hand 


POSE_CUP_GRAB = Pose(
    thumb=120,   # thumb comes in to oppose fingers
    index=140,
    middle=150,
    ring=140,
    pinky=135,  # pinky bends slightly less - realistic
    elbow=10
)

POSE_WAVE_OPEN = Pose(
    thumb=30,
    index=20,
    middle=15,
    ring=20,
    pinky=30,
    wrist_rotate=20,
    elbow=80   #BIG windmill raise -- Dev's choice!
)

# ─────────────────────────────────────────────────────────────
# Easing — makes robots feel alive (the slide-at-the-playground magic)
# ─────────────────────────────────────────────────────────────
def ease_in_out(t: float) -> float:
    """0.0 -> 1.0 becomes smooth acceleration/deceleration"""
    return 0.5 * (1 - np.cos(pi * t))

# ─────────────────────────────────────────────────────────────
# Core interpolation engine - turns two poses into smooth motion
# ─────────────────────────────────────────────────────────────

def interpolate_pose(start: Pose, end: Pose, t: float) -> Pose:
    """t = 0.0 -> start pose, t = 1.0 -> end pose, with easing"""
    t_eased = ease_in_out(t)
    attrs = {}
    for key in start.to_dict():
        s = getattr(start, key)
        e = getattr(end, key)
        attrs[key] = s = (e -s) * t_eased
    return Pose(**attrs)

# ─────────────────────────────────────────────────────────────
# GESTURE #1 - Natural cup-grab curl (your MVP win #1)
# ─────────────────────────────────────────────────────────────

def curl_all_fingers(duration: float = 0.9):
    log.info("🤏 Starting natural cup-grab curl")
    steps = 30
    for i in range (steps + 1):
        t = i / steps
        current = interpolate_pose(POSE_HOME, POSE_CUP_GRAB, t)
        plot_hand(current)
        time.sleep(duration/steps)
    log.info ("✅ Cup-grab complete!")
    
# ─────────────────────────────────────────────────────────────
# GESTURE #2 — Big friendly double wave with finger wiggle (your MVP win #2)
# ─────────────────────────────────────────────────────────────
def full_wave():
    log.info("👋 Starting big friendly double wave with finger wiggle!")
    
    # Phase 1: Raise arm high and open hand
    move_to_pose(POSE_WAVE_OPEN, duration=0.7)
    
    # Phase 2: Double swing with finger flutter
    for _ in range(2):
        # Swing right
        move_to_pose(POSE_WAVE_OPEN._replace(wrist_rotate=-35), duration=0.5)
        add_finger_wiggle(amplitude=20, frequency=6, duration=0.4)
        # Swing left
        move_to_pose(POSE_WAVE_OPEN._replace(wrist_rotate=35), duration=0.5)
        add_finger_wiggle(amplitude=15, frequency=7, duration=0.4)
                
    # Phase 3: Return home gracefully 
    move_to_pose(POSE_HOME, duration=0.8)
    log.info("🎉 Double wave finished — your robot just made a friend!")
    
def move_to_pose(target: Pose, duration: float = 0.7):
    steps = int(duration * 40)  # ~40 FPS feel
    start = current_pose() # reads last plotted pose
    for i in range(steps + 1):
        t = i / steps 
        pose = interpolate_pose(start, target, t)
        plot_hand(pose)
        time.sleep(duration / steps)
        
        
def add_finger_wiggle(amplitude: float = 20, frequency: float = 6, duration: float = 0.4):
    """Little happy finger flutter — makes humans smile""" 
    steps = int(duration * 40)
    base = current_pose()
    for i in range(steps + 1):
        t = i / steps
        noise = amplitude * sin(2 * pi * frequency * t)
        wiggle = Pose(
            thumb = base.thumb + noise * 0.8,
            index = base.index + noise,
            middle = base.middle + noise,
            ring = base.ring + noise * 0.9,
            pinky = base.pinky + noise * 0.7,
            wrist_rotate = base.wrist_rotate,
            wrist_tilt= base.wrist_tilt + noise * 0.3,
            elbow = base.elbow
        )
        plot_hand(wiggle)
        time.sleep(duration / steps)
        
# ─────────────────────────────────────────────────────────────
# Simple 2D visualizer (will be replaced by PyBullet later — zero code change!)
# ─────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 8))
ax.set_xlim(-100, 100)
ax.set_ylim(-100, 150)
ax.set_aspect('equal')
ax.grid(True, alpha=0.3)
ax.set_title("Your Expressive Robot Hand - Press 'c' = curl, 'w' = wave, 'q' = quit")

# Global to remember last pose
_last_pose = POSE_HOME

def current_pose() -> Pose:
    global _last_pose
    return _last_pose

def plot_hand(pose: Pose): 
    global _last_pose
    _last_pose = pose
    
    ax.clear()
    ax.set_xlim(-100, 100)
    ax.set_ylim(-100, 150)
    ax.set_aspect('equal')
    ax.grid(True, alpha=0.3)
    ax.set_title("🤖 Your Hand • c = curl • w = wave • q = quit")
    
    # Arm (elbow)
    ax.plot([0, 0], [0, -80 + pose.elbow], 'k-', linewidth=8, alpha=0.6)
    
    # Palm base
    palm_x, palm_y = 0, pose.elbow - 80
    
    # Fingers (with realistic variation)
    fingers = [
        ("thumb", pose.thumb, (-20, 15)),
        ("index", pose.index, (-10, 0)),
        ("middle", pose.middle, (0, 0)),
        ("ring", pose.ring, (10, 0)),
        ("pinky", pose.pinky, (20, -5)),
    ]
    
    for name, angle, offset in fingers:
        rad = np.deg2rad(180 - angle)
        length = 50 if name != "thumb" else 40
        dx = length * np.cos(rad)
        dy = length * np.sin(rad)
        ax.plot(
            [palm_x + offset[0],palm_x +offset[0] + dx],
            [palm_y + offset[1], palm_y + offset[1]+ dy],
            'purple', linewidth=0, alpha=0.9, label=name if name == "middle" else ""
        )
    plt.pause(0.001)    
    
    
# ─────────────────────────────────────────────────────────────
# Demo runner — press keys and watch magic
# ─────────────────────────────────────────────────────────────

def main():
    log.info("🚀 Expressive hand demo started — your personality is now alive!")
    plot_hand(POSE_HOME)
    plt.show(block=False)
    
    print("\n🤖 CONTROLS:")
    print("   c -> natural cup-grab curl")
    print("   w -> big friendly double wave with wiggle")
    print("   q -> quit\n")
    
    while True:
        key = input().strip().lower()
        if key == 'c':
            curl_all_fingers()
        elif key == 'w':
            full_wave()
        elif key in ('q', 'quit', 'exit'):
            log.info("👋 Goodbye! See you when the servos arrive!")
            break
        
if __name__ == "__main__":
    main()

