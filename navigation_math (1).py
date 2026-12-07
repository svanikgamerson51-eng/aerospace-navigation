"""
navigation_math.py
==================
The mathematics behind our project:
"Application of 3D Geometry and Rotational Matrices in Aerospace Navigation"

Coordinate convention: North-East-Down (NED), used in aerospace.
    X-axis -> forward (North)
    Y-axis -> sideways, to the right (East)
    Z-axis -> DOWN  (so a negative Z means the aircraft is going UP)

Angles:
    phi   (φ) = Roll  -> rotation about the X-axis (tilts the wings)
    theta (θ) = Pitch -> rotation about the Y-axis (nose up / down)
    psi   (ψ) = Yaw   -> rotation about the Z-axis (heading left / right)

Our physical gimbal has Yaw as the OUTER frame, Roll as the MIDDLE frame
and Pitch as the INNER frame, so the combined rotation is

        R = Rz(ψ) · Rx(φ) · Ry(θ)

and the aircraft's new direction is  V' = R · V.

You can also run this file on its own (python navigation_math.py) to use
it in the terminal without the website.
"""

import numpy as np


# ---------------------------------------------------------------
# 1. The three basic rotation matrices
# ---------------------------------------------------------------
def roll_matrix(phi_deg):
    """Rx(φ): rotation about the X-axis (Roll)."""
    p = np.radians(phi_deg)
    return np.array([
        [1, 0,          0         ],
        [0, np.cos(p), -np.sin(p)],
        [0, np.sin(p),  np.cos(p)],
    ])


def pitch_matrix(theta_deg):
    """Ry(θ): rotation about the Y-axis (Pitch)."""
    t = np.radians(theta_deg)
    return np.array([
        [ np.cos(t), 0, np.sin(t)],
        [ 0,         1, 0        ],
        [-np.sin(t), 0, np.cos(t)],
    ])


def yaw_matrix(psi_deg):
    """Rz(ψ): rotation about the Z-axis (Yaw)."""
    s = np.radians(psi_deg)
    return np.array([
        [np.cos(s), -np.sin(s), 0],
        [np.sin(s),  np.cos(s), 0],
        [0,          0,         1],
    ])


# ---------------------------------------------------------------
# 2. Combine them, exactly like our gimbal: R = Rz · Rx · Ry
# ---------------------------------------------------------------
def combined_matrix(roll_deg, pitch_deg, yaw_deg):
    return yaw_matrix(yaw_deg) @ roll_matrix(roll_deg) @ pitch_matrix(pitch_deg)


def clean(x, places=4):
    """Round and remove tiny values like -0.0000 or 6e-17 so results look neat."""
    x = np.round(np.asarray(x, dtype=float), places)
    x[np.abs(x) < 10 ** (-places)] = 0.0
    return x + 0.0  # turns -0.0 into 0.0


# ---------------------------------------------------------------
# 3. Full calculation used by the website
# ---------------------------------------------------------------
def solve(roll_deg, pitch_deg, yaw_deg,
          start=(0.0, 0.0, 0.0), distance=1000.0,
          initial_direction=(1.0, 0.0, 0.0)):
    Rx = roll_matrix(roll_deg)
    Ry = pitch_matrix(pitch_deg)
    Rz = yaw_matrix(yaw_deg)
    R = Rz @ Rx @ Ry

    V = np.array(initial_direction, dtype=float)
    V_new = R @ V                          # V' = R V

    # 3D geometry: new position P' = P + d · V'
    P = np.array(start, dtype=float)
    P_new = P + distance * V_new

    # Friendly numbers from the direction vector
    heading = (np.degrees(np.arctan2(V_new[1], V_new[0])) + 360) % 360
    climb = np.degrees(np.arcsin(np.clip(-V_new[2], -1, 1)))   # -Z is up
    altitude_change = -(P_new[2] - P[2])

    # Order matters: same angles, different order (Rx · Ry · Rz)
    R_other = Rx @ Ry @ Rz
    V_other = R_other @ V

    # Proof that R is a valid rotation: det(R) = 1 and RᵀR = I
    det_R = float(np.linalg.det(R))
    orthogonal = bool(np.allclose(R.T @ R, np.eye(3)))

    return {
        "Rx": clean(Rx).tolist(),
        "Ry": clean(Ry).tolist(),
        "Rz": clean(Rz).tolist(),
        "R": clean(R).tolist(),
        "V": clean(V).tolist(),
        "V_new": clean(V_new).tolist(),
        "start": clean(P, 2).tolist(),
        "end": clean(P_new, 2).tolist(),
        "distance": round(float(distance), 2),
        "heading_deg": round(float(heading), 2),
        "climb_deg": round(float(climb), 2) + 0.0,
        "altitude_change": round(float(altitude_change), 2),
        "R_other_order": clean(R_other).tolist(),
        "V_other_order": clean(V_other).tolist(),
        "order_changes_result": bool(not np.allclose(V_new, V_other, atol=1e-6)),
        "det_R": round(det_R, 6),
        "is_orthogonal": orthogonal,
        "gimbal_lock_warning": bool(abs(abs(roll_deg) - 90) < 1),
    }


# ---------------------------------------------------------------
# 4. Flight trajectory: several legs joined end to end
#    Each leg: fly distance d in the direction V' given by its angles.
#    P1 = P0 + d1·V1',  P2 = P1 + d2·V2',  ...
# ---------------------------------------------------------------
def trajectory(legs, start=(0.0, 0.0, 0.0)):
    P = np.array(start, dtype=float)
    P0 = P.copy()
    points = [P.copy()]
    leg_info = []
    total = 0.0
    for leg in legs:
        R = combined_matrix(leg["roll"], leg["pitch"], leg["yaw"])
        V = R @ np.array([1.0, 0.0, 0.0])
        d = float(leg["distance"])
        P = P + d * V
        points.append(P.copy())
        total += d
        leg_info.append({
            "end": clean(P, 2).tolist(),
            "V_new": clean(V).tolist(),
            "heading_deg": round(float((np.degrees(np.arctan2(V[1], V[0])) + 360) % 360), 1),
            "climb_deg": round(float(np.degrees(np.arcsin(np.clip(-V[2], -1, 1)))), 1) + 0.0,
        })
    pts = np.array(points)
    heights = -(pts[:, 2] - P0[2])          # height above the start (−Z is up)
    displacement = float(np.linalg.norm(P - P0))  # √(Δx² + Δy² + Δz²)
    return {
        "points": clean(pts, 2).tolist(),
        "legs": leg_info,
        "total_distance": round(total, 2),
        "altitude_change": round(float(heights[-1]), 2) + 0.0,
        "max_height": round(float(heights.max()), 2) + 0.0,
        "displacement": round(displacement, 2),
    }


# ---------------------------------------------------------------
# 5. Worked example for the website: step by step, stage by stage
#    R = Rz · Rx · Ry, so the rightmost matrix acts first:
#    Pitch (inner ring) -> Roll (middle ring) -> Yaw (outer ring)
# ---------------------------------------------------------------
def worked_example(roll_deg=-15.0, pitch_deg=10.0, yaw_deg=-30.0):
    Rx = roll_matrix(roll_deg)
    Ry = pitch_matrix(pitch_deg)
    Rz = yaw_matrix(yaw_deg)
    V = np.array([1.0, 0.0, 0.0])
    steps = [
        ("Start", "No rotation yet", "R₀ = I", np.eye(3)),
        ("After Pitch θ = %+g°" % pitch_deg, "Nose tilts up about the Y-axis",
         "R₁ = Ry(%g°)" % pitch_deg, Ry),
        ("After Roll φ = %+g°" % roll_deg, "Wings tilt about the X-axis",
         "R₂ = Rx(%g°) · Ry(%g°)" % (roll_deg, pitch_deg), Rx @ Ry),
        ("After Yaw ψ = %+g°" % yaw_deg, "Heading turns about the Z-axis",
         "R₃ = Rz(%g°) · Rx(%g°) · Ry(%g°)" % (yaw_deg, roll_deg, pitch_deg), Rz @ Rx @ Ry),
    ]
    stages = []
    for i, (title, what, formula, M) in enumerate(steps):
        v = M @ V
        stages.append({
            "n": i,
            "title": title,
            "what": what,
            "formula": formula,
            "M": clean(M, 3).tolist(),
            "v": clean(v, 3).tolist(),
        })
    v_end = (Rz @ Rx @ Ry) @ V
    return {
        "roll": roll_deg, "pitch": pitch_deg, "yaw": yaw_deg,
        "stages": stages,
        "heading_deg": round(float((np.degrees(np.arctan2(v_end[1], v_end[0])) + 360) % 360), 1),
        "climb_deg": round(float(np.degrees(np.arcsin(np.clip(-v_end[2], -1, 1)))), 1) + 0.0,
    }


# ---------------------------------------------------------------
# Terminal version (backup if there is no internet at the exhibition)
# ---------------------------------------------------------------
def _print_matrix(name, M):
    print(f"\n{name} =")
    for row in M:
        print("   [" + "  ".join(f"{v:8.4f}" for v in row) + " ]")


if __name__ == "__main__":
    print("=== Aerospace Navigation: Rotational Matrix Calculator ===")
    print("Convention: North-East-Down. Angles in degrees.\n")
    while True:
        try:
            roll = float(input("Roll  φ (about X): "))
            pitch = float(input("Pitch θ (about Y): "))
            yaw = float(input("Yaw   ψ (about Z): "))
        except (ValueError, EOFError):
            print("Please type numbers only.")
            continue
        r = solve(roll, pitch, yaw)
        _print_matrix("Rx(φ)", r["Rx"])
        _print_matrix("Ry(θ)", r["Ry"])
        _print_matrix("Rz(ψ)", r["Rz"])
        _print_matrix("R = Rz·Rx·Ry", r["R"])
        print(f"\nV  = {r['V']}")
        print(f"V' = R·V = {r['V_new']}")
        print(f"Heading = {r['heading_deg']}°,  climb angle = {r['climb_deg']}°")
        print(f"After {r['distance']} m from (0,0,0): position = {r['end']}")
        if input("\nAnother? (y/n): ").strip().lower() != "y":
            break
