#!/usr/bin/env python3
"""Pure-Python binary STL generator and watertight manifold validator.

Generates all 17 workshop STL assets for the WiraBot 3D Printing
Exposure Workshop (Ages 7-12, 09:30-12:30) using only the Python 3 standard library.
(11 original templates/props + 6 chunky ready-made Icons Library STLs.)

All generated meshes rest flat on z = 0, use millimeter units, and are built
as single-shell, strictly watertight, closed 2-manifold meshes with outward-
facing normals and zero degenerate triangles.
"""

from __future__ import annotations

import math
import struct
import sys
from collections import Counter, deque
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

Vec2 = Tuple[float, float]
Vec3 = Tuple[float, float, float]
Tri3 = Tuple[Vec3, Vec3, Vec3]

EPS = 1e-9


# ---------------------------------------------------------------------------
# Float32 quantization & vector math
# ---------------------------------------------------------------------------


def f32(x: float) -> float:
    """Round a Python float to exact IEEE-754 float32 (binary STL precision)."""
    v = struct.unpack("<f", struct.pack("<f", x))[0]
    return 0.0 if v == 0.0 else v


def q2(p: Vec2) -> Vec2:
    return (f32(p[0]), f32(p[1]))


def q3(p: Vec3) -> Vec3:
    return (f32(p[0]), f32(p[1]), f32(p[2]))


def cross2(a: Vec2, b: Vec2, c: Vec2) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def signed_area_2d(poly: Sequence[Vec2]) -> float:
    area = 0.0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    return 0.5 * area


def ensure_ccw(poly: Sequence[Vec2]) -> List[Vec2]:
    pts = [q2(p) for p in poly]
    return pts if signed_area_2d(pts) > 0.0 else list(reversed(pts))


def ensure_cw(poly: Sequence[Vec2]) -> List[Vec2]:
    pts = [q2(p) for p in poly]
    return pts if signed_area_2d(pts) < 0.0 else list(reversed(pts))


def dist2_sq(a: Vec2, b: Vec2) -> float:
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx * dx + dy * dy


def sub3(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross3(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def dot3(a: Vec3, b: Vec3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def tri_normal(a: Vec3, b: Vec3, c: Vec3) -> Tuple[Vec3, float]:
    n = cross3(sub3(b, a), sub3(c, a))
    mag = math.sqrt(dot3(n, n))
    if mag <= 0.0:
        return ((0.0, 0.0, 0.0), 0.0)
    return ((n[0] / mag, n[1] / mag, n[2] / mag), mag)


# ---------------------------------------------------------------------------
# 2D polygon-with-holes triangulation (visibility bridge + ear clipping)
# ---------------------------------------------------------------------------


def _same2(a: Vec2, b: Vec2) -> bool:
    return abs(a[0] - b[0]) < 1e-7 and abs(a[1] - b[1]) < 1e-7


def _in_cone(prev_pt: Vec2, curr_pt: Vec2, next_pt: Vec2, target: Vec2) -> bool:
    """Return True if ray curr_pt -> target enters the strict interior cone.

    Valid for CCW outer boundaries and CW hole boundaries (in both cases the
    walkable face lies to the LEFT of prev->curr and curr->next).
    """
    turn = cross2(prev_pt, curr_pt, next_pt)
    c1 = cross2(prev_pt, curr_pt, target)
    c2 = cross2(curr_pt, next_pt, target)
    if turn > EPS:
        return c1 > EPS and c2 > EPS
    if turn < -EPS:
        return c1 > EPS or c2 > EPS
    return c1 > EPS


def _on_segment(a: Vec2, b: Vec2, p: Vec2) -> bool:
    if abs(cross2(a, b, p)) > 1e-7:
        return False
    return (
        min(a[0], b[0]) - 1e-7 <= p[0] <= max(a[0], b[0]) + 1e-7
        and min(a[1], b[1]) - 1e-7 <= p[1] <= max(a[1], b[1]) + 1e-7
    )


def _segments_interfere(a: Vec2, b: Vec2, c: Vec2, d: Vec2) -> bool:
    """Return True if open segment (a, b) intersects closed segment [c, d]."""
    # If segments share an endpoint, check collinear overlap only.
    if _same2(a, c) or _same2(a, d) or _same2(b, c) or _same2(b, d):
        other = d if (_same2(a, c) or _same2(b, c)) else c
        if _same2(other, a) or _same2(other, b):
            return True
        return _on_segment(a, b, other)

    d1 = cross2(a, b, c)
    d2 = cross2(a, b, d)
    d3 = cross2(c, d, a)
    d4 = cross2(c, d, b)

    if ((d1 > EPS and d2 < -EPS) or (d1 < -EPS and d2 > EPS)) and (
        (d3 > EPS and d4 < -EPS) or (d3 < -EPS and d4 > EPS)
    ):
        return True

    if abs(d1) <= 1e-7 and _on_segment(a, b, c):
        return True
    if abs(d2) <= 1e-7 and _on_segment(a, b, d):
        return True
    if abs(d3) <= 1e-7 and _on_segment(c, d, a):
        return True
    if abs(d4) <= 1e-7 and _on_segment(c, d, b):
        return True
    return False


def _point_in_or_on_tri(p: Vec2, a: Vec2, b: Vec2, c: Vec2) -> bool:
    """Assumes (a, b, c) is CCW."""
    return (
        cross2(a, b, p) >= -1e-7
        and cross2(b, c, p) >= -1e-7
        and cross2(c, a, p) >= -1e-7
    )


def _splice_holes(outer: Sequence[Vec2], holes: Sequence[Sequence[Vec2]]) -> List[Vec2]:
    """Splice CW holes into a CCW outer polygon via non-crossing visibility bridges."""
    poly = ensure_ccw(outer)
    if not holes:
        return poly

    cw_holes = [ensure_cw(h) for h in holes]
    # Process holes from rightmost max-x to leftmost so bridges stay clean.
    cw_holes.sort(key=lambda h: max(p[0] for p in h), reverse=True)

    remaining_holes = list(cw_holes)
    while remaining_holes:
        hole = remaining_holes.pop(0)
        nh = len(hole)
        # Try hole vertices starting from the rightmost vertex.
        hole_order = sorted(range(nh), key=lambda idx: (hole[idx][0], hole[idx][1]), reverse=True)

        # Collect all edges that a bridge must not intersect.
        all_edges: List[Tuple[Vec2, Vec2]] = []
        np_ = len(poly)
        for i in range(np_):
            all_edges.append((poly[i], poly[(i + 1) % np_]))
        for i in range(nh):
            all_edges.append((hole[i], hole[(i + 1) % nh]))
        for oh in remaining_holes:
            noh = len(oh)
            for i in range(noh):
                all_edges.append((oh[i], oh[(i + 1) % noh]))

        bridged = False
        for m_idx in hole_order:
            m_pt = hole[m_idx]
            h_prev = hole[(m_idx - 1) % nh]
            h_next = hole[(m_idx + 1) % nh]

            # Candidate vertices on poly sorted by distance to m_pt.
            cand_indices = sorted(range(np_), key=lambda idx: dist2_sq(poly[idx], m_pt))
            for p_idx in cand_indices:
                p_pt = poly[p_idx]
                p_prev = poly[(p_idx - 1) % np_]
                p_next = poly[(p_idx + 1) % np_]

                if _same2(p_pt, m_pt):
                    continue
                if not _in_cone(p_prev, p_pt, p_next, m_pt):
                    continue
                if not _in_cone(h_prev, m_pt, h_next, p_pt):
                    continue

                blocked = False
                for e0, e1 in all_edges:
                    if _segments_interfere(p_pt, m_pt, e0, e1):
                        blocked = True
                        break
                if blocked:
                    continue

                # Splice hole into poly at p_idx <-> m_idx.
                hole_rot = [hole[(m_idx + k) % nh] for k in range(nh)]
                poly = (
                    poly[: p_idx + 1]
                    + hole_rot
                    + [m_pt, p_pt]
                    + poly[p_idx + 1 :]
                )
                bridged = True
                break
            if bridged:
                break

        if not bridged:
            raise RuntimeError("Failed to find visibility bridge for hole")

    return poly


def _tri_quality(a: Vec2, b: Vec2, c: Vec2) -> float:
    area2 = cross2(a, b, c)
    p = (
        math.hypot(b[0] - a[0], b[1] - a[1])
        + math.hypot(c[0] - b[0], c[1] - b[1])
        + math.hypot(a[0] - c[0], a[1] - c[1])
    )
    if p <= EPS:
        return 0.0
    return area2 / (p * p)


def triangulate_polygon(
    outer: Sequence[Vec2],
    holes: Sequence[Sequence[Vec2]] = (),
) -> List[Tuple[Vec2, Vec2, Vec2]]:
    """Triangulate a 2D CCW polygon with optional CW holes using ear clipping.

    Returns CCW 2D triangles whose total area is verified against the exact
    polygon-minus-holes area.
    """
    outer_ccw = ensure_ccw(outer)
    holes_cw = [ensure_cw(h) for h in holes]
    expected_area = signed_area_2d(outer_ccw) + sum(signed_area_2d(h) for h in holes_cw)

    pts = _splice_holes(outer_ccw, holes_cw)
    # Use a circular index list so bridge-duplicated vertices keep distinct ring slots.
    ring = list(range(len(pts)))
    tris: List[Tuple[Vec2, Vec2, Vec2]] = []

    while len(ring) > 3:
        m = len(ring)
        best_ear = None
        best_q = -1.0

        for pos in range(m):
            i_prev = ring[(pos - 1) % m]
            i_curr = ring[pos]
            i_next = ring[(pos + 1) % m]

            a, b, c = pts[i_prev], pts[i_curr], pts[i_next]
            if _same2(a, b) or _same2(b, c) or _same2(a, c):
                continue
            area2 = cross2(a, b, c)
            if area2 <= 1e-8:
                continue

            # Ensure diagonal (a, c) stays inside local cones at a and c (protects bridges).
            i_pp = ring[(pos - 2) % m]
            i_nn = ring[(pos + 2) % m]
            if not _in_cone(pts[i_pp], a, b, c):
                continue
            if not _in_cone(b, c, pts[i_nn], a):
                continue

            # No other distinct vertex may lie inside or on triangle (a, b, c).
            contains_other = False
            for k in ring:
                if k == i_prev or k == i_curr or k == i_next:
                    continue
                vk = pts[k]
                if _same2(vk, a) or _same2(vk, b) or _same2(vk, c):
                    continue
                if _point_in_or_on_tri(vk, a, b, c):
                    contains_other = True
                    break
            if contains_other:
                continue

            q = _tri_quality(a, b, c)
            if q > best_q:
                best_q = q
                best_ear = pos

        if best_ear is None:
            raise RuntimeError(f"Ear clipping stalled with {len(ring)} vertices remaining")

        i_prev = ring[(best_ear - 1) % m]
        i_curr = ring[best_ear]
        i_next = ring[(best_ear + 1) % m]
        tris.append((pts[i_prev], pts[i_curr], pts[i_next]))
        del ring[best_ear]

    if len(ring) == 3:
        a, b, c = pts[ring[0]], pts[ring[1]], pts[ring[2]]
        if cross2(a, b, c) > 1e-8:
            tris.append((a, b, c))
        else:
            raise RuntimeError("Final ear triangle is degenerate or inverted")

    tri_area = sum(0.5 * cross2(a, b, c) for a, b, c in tris)
    if abs(tri_area - expected_area) > 1e-3:
        raise RuntimeError(
            f"Triangulation area mismatch: got {tri_area:.6f}, expected {expected_area:.6f}"
        )
    return tris


# ---------------------------------------------------------------------------
# 3D Mesh assembly helpers (all quantized to exact float32 vertices)
# ---------------------------------------------------------------------------


class Mesh:
    """Accumulator of outward-facing 3D triangles."""

    def __init__(self) -> None:
        self.tris: List[Tri3] = []

    def add_tri(self, a: Vec3, b: Vec3, c: Vec3) -> None:
        qa, qb, qc = q3(a), q3(b), q3(c)
        _, mag = tri_normal(qa, qb, qc)
        if mag <= 1e-9:
            raise ValueError(f"Attempted to add degenerate triangle: {qa}, {qb}, {qc}")
        self.tris.append((qa, qb, qc))

    def add_quad(self, a: Vec3, b: Vec3, c: Vec3, d: Vec3) -> None:
        """Add quad (a, b, c, d) in CCW outward order as two triangles."""
        self.add_tri(a, b, c)
        self.add_tri(a, c, d)

    def add_cap_z(
        self,
        z: float,
        outer: Sequence[Vec2],
        holes: Sequence[Sequence[Vec2]] = (),
        upward: bool = True,
    ) -> None:
        """Add a horizontal triangulated cap at height z."""
        zf = f32(z)
        for a, b, c in triangulate_polygon(outer, holes):
            va = (a[0], a[1], zf)
            vb = (b[0], b[1], zf)
            vc = (c[0], c[1], zf)
            if upward:
                self.add_tri(va, vb, vc)
            else:
                self.add_tri(va, vc, vb)

    def add_wall_loop(
        self,
        loop: Sequence[Vec2],
        z0: float,
        z1: float,
    ) -> None:
        """Add vertical wall strip from z0 to z1 (z1 > z0).

        - CCW loop -> outward-facing outer wall.
        - CW loop  -> inward-facing hole wall.
        """
        z0f, z1f = f32(z0), f32(z1)
        pts = [q2(p) for p in loop]
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            self.add_quad(
                (x0, y0, z0f),
                (x1, y1, z0f),
                (x1, y1, z1f),
                (x0, y0, z1f),
            )

    def add_loft_ring(
        self,
        loop_bot: Sequence[Vec2],
        z_bot: float,
        loop_top: Sequence[Vec2],
        z_top: float,
    ) -> None:
        """Connect two matched CCW rings at z_bot and z_top with quad strips."""
        assert len(loop_bot) == len(loop_top)
        zb, zt = f32(z_bot), f32(z_top)
        pb = [q2(p) for p in loop_bot]
        pt = [q2(p) for p in loop_top]
        n = len(pb)
        for i in range(n):
            j = (i + 1) % n
            self.add_quad(
                (pb[i][0], pb[i][1], zb),
                (pb[j][0], pb[j][1], zb),
                (pt[j][0], pt[j][1], zt),
                (pt[i][0], pt[i][1], zt),
            )


def extrude_prism(
    outer: Sequence[Vec2],
    z0: float,
    z1: float,
    holes: Sequence[Sequence[Vec2]] = (),
) -> Mesh:
    """Create a closed watertight 2.5D prism with optional through-holes."""
    m = Mesh()
    outer_ccw = ensure_ccw(outer)
    holes_cw = [ensure_cw(h) for h in holes]
    m.add_cap_z(z0, outer_ccw, holes_cw, upward=False)
    m.add_cap_z(z1, outer_ccw, holes_cw, upward=True)
    m.add_wall_loop(outer_ccw, z0, z1)
    for h in holes_cw:
        m.add_wall_loop(h, z0, z1)
    return m


# ---------------------------------------------------------------------------
# 2D Shape constructors
# ---------------------------------------------------------------------------


def make_circle(cx: float, cy: float, r: float, segments: int, ccw: bool = True) -> List[Vec2]:
    pts: List[Vec2] = []
    for i in range(segments):
        ang = (2.0 * math.pi * i) / segments
        if not ccw:
            ang = -ang
        pts.append(q2((cx + r * math.cos(ang), cy + r * math.sin(ang))))
    return pts


def make_rect(x0: float, x1: float, y0: float, y1: float, ccw: bool = True) -> List[Vec2]:
    pts = [q2((x0, y0)), q2((x1, y0)), q2((x1, y1)), q2((x0, y1))]
    return pts if ccw else list(reversed(pts))


def make_stadium(length: float, width: float, arc_segments: int = 36) -> List[Vec2]:
    """Centered stadium (rounded rectangle with full semicircle ends)."""
    r = width / 2.0
    half_flat = length / 2.0 - r
    assert half_flat >= 0.0
    pts: List[Vec2] = []
    # Right semicircle: -pi/2 -> +pi/2 (hits (+length/2, 0) exactly when arc_segments is even)
    for i in range(arc_segments + 1):
        ang = -0.5 * math.pi + (math.pi * i) / arc_segments
        pts.append(q2((half_flat + r * math.cos(ang), r * math.sin(ang))))
    # Left semicircle: +pi/2 -> +3*pi/2 (hits (-length/2, 0) exactly when arc_segments is even)
    for i in range(arc_segments + 1):
        ang = 0.5 * math.pi + (math.pi * i) / arc_segments
        pts.append(q2((-half_flat + r * math.cos(ang), r * math.sin(ang))))
    return ensure_ccw(pts)


def make_charm_coin_outline() -> Tuple[List[Vec2], List[Vec2]]:
    """Build the 20 mm coin (R=10) + integrated top eyelet lug (R=4.25 at y=+10.25).

    Uses smooth concave neck fillets (r_f = 1.5 mm) joining the coin and lug,
    keeping exact extrema at x=+-10, y=-10, y=+14.5, and >= 2.0 mm radial wall
    around the 4.5 mm (r=2.25) bore centered at (0, +10.25).
    """
    r_coin = 10.0
    y_lug = 10.25
    r_lug = 4.25
    r_fillet = 1.5

    # Solve for right concave fillet center (xf, yf) externally tangent to both circles:
    # xf^2 + yf^2 = (r_coin + r_fillet)^2
    # xf^2 + (yf - y_lug)^2 = (r_lug + r_fillet)^2
    rc_f = r_coin + r_fillet
    rl_f = r_lug + r_fillet
    yf = (rc_f * rc_f - rl_f * rl_f + y_lug * y_lug) / (2.0 * y_lug)
    xf = math.sqrt(rc_f * rc_f - yf * yf)

    # Tangent angles on coin (from origin)
    ang_coin_r = math.atan2(yf, xf)  # ~60.0 deg
    ang_coin_l = math.pi - ang_coin_r  # ~120.0 deg

    # Tangent angles on lug (from (0, y_lug))
    ang_lug_r = math.atan2(yf - y_lug, xf)  # ~-2.8 deg
    ang_lug_l = math.pi - ang_lug_r  # ~182.8 deg

    # Tangent angles on right fillet (from (xf, yf))
    ang_rf_coin = math.atan2(-yf, -xf)  # toward origin
    ang_rf_lug = math.atan2(y_lug - yf, -xf)  # toward lug center

    # Tangent angles on left fillet (from (-xf, yf))
    ang_lf_lug = math.atan2(y_lug - yf, xf)
    ang_lf_coin = math.atan2(-yf, xf)

    def sample_arc(
        cx: float,
        cy: float,
        r: float,
        a_start: float,
        a_end: float,
        n_steps: int,
        include_end: bool = False,
    ) -> List[Vec2]:
        count = n_steps + 1 if include_end else n_steps
        out = []
        for i in range(count):
            t = i / n_steps
            ang = a_start + t * (a_end - a_start)
            out.append(q2((cx + r * math.cos(ang), cy + r * math.sin(ang))))
        return out

    pts: List[Vec2] = []

    # 1. Coin arc CCW from left fillet tangent -> (-10,0) -> (0,-10) -> (10,0) -> right fillet tangent.
    # Split at cardinal angles pi, 3*pi/2, 2*pi so exact extrema (-10,0), (0,-10), (10,0) are vertices!
    pts.extend(sample_arc(0.0, 0.0, r_coin, ang_coin_l, math.pi, 10))
    pts.extend(sample_arc(0.0, 0.0, r_coin, math.pi, 1.5 * math.pi, 18))
    pts.extend(sample_arc(0.0, 0.0, r_coin, 1.5 * math.pi, 2.0 * math.pi, 18))
    pts.extend(sample_arc(0.0, 0.0, r_coin, 0.0, ang_coin_r, 12))

    # 2. Right concave fillet (CW around (xf, yf)) from coin tangent up to lug tangent.
    # Ensure angle decreases (CW) from ang_rf_coin (~-120 deg) to ang_rf_lug (~+177 deg -> -183 deg).
    a_rf_end = ang_rf_lug - 2.0 * math.pi if ang_rf_lug > ang_rf_coin else ang_rf_lug
    pts.extend(sample_arc(xf, yf, r_fillet, ang_rf_coin, a_rf_end, 8))

    # 3. Top lug arc CCW from right tangent -> exact top (0, 14.5) -> left tangent.
    pts.extend(sample_arc(0.0, y_lug, r_lug, ang_lug_r, 0.5 * math.pi, 18))
    pts.extend(sample_arc(0.0, y_lug, r_lug, 0.5 * math.pi, ang_lug_l, 18))

    # 4. Left concave fillet (CW around (-xf, yf)) from lug tangent down to coin tangent.
    a_lf_end = ang_lf_coin - 2.0 * math.pi if ang_lf_coin > ang_lf_lug else ang_lf_coin
    pts.extend(sample_arc(-xf, yf, r_fillet, ang_lf_lug, a_lf_end, 8))

    hole = make_circle(0.0, y_lug, 2.25, segments=36, ccw=False)
    return ensure_ccw(pts), ensure_cw(hole)


def make_flower_silhouette(
    cx: float = 0.0,
    cy: float = -0.6,
    n_petals: int = 6,
    petal_dist: float = 4.3,
    petal_radius: float = 2.4,
    arc_steps: int = 12,
) -> List[Vec2]:
    """Exact 2D union contour of n_petals overlapping circular petals."""
    half_step = math.pi / n_petals
    half_chord = petal_dist * math.sin(half_step)
    assert petal_radius > half_chord, "Petals must overlap to form a single contour"
    r_valley = petal_dist * math.cos(half_step) + math.sqrt(
        petal_radius * petal_radius - half_chord * half_chord
    )
    # Local angle from petal center to intersection valley point.
    u_val = r_valley * math.cos(half_step) - petal_dist
    v_val = r_valley * math.sin(half_step)
    phi_half = math.atan2(v_val, u_val)

    pts: List[Vec2] = []
    for k in range(n_petals):
        a_k = math.radians(30.0) + (2.0 * math.pi * k) / n_petals
        pcx = cx + petal_dist * math.cos(a_k)
        pcy = cy + petal_dist * math.sin(a_k)
        # Emit valley vertex and arc points up to (but excluding) next valley vertex.
        for s in range(arc_steps):
            ang = a_k - phi_half + (2.0 * phi_half * s) / arc_steps
            pts.append(q2((pcx + petal_radius * math.cos(ang), pcy + petal_radius * math.sin(ang))))
    return ensure_ccw(pts)


def make_regular_polygon(
    cx: float,
    cy: float,
    inradius: float,
    sides: int,
    rot_deg: float = 0.0,
) -> List[Vec2]:
    r_circ = inradius / math.cos(math.pi / sides)
    rot = math.radians(rot_deg)
    pts = []
    for i in range(sides):
        ang = rot + (2.0 * math.pi * i) / sides
        pts.append(q2((cx + r_circ * math.cos(ang), cy + r_circ * math.sin(ang))))
    return ensure_ccw(pts)


def make_blunt_star(
    cx: float,
    cy: float,
    r_tip: float = 4.1,
    r_in: float = 2.3,
    tip_half_w: float = 0.8,
    points: int = 5,
) -> List[Vec2]:
    """Bold 5-point star with 1.6 mm blunted tips (>= 1.5 mm feature thickness)."""
    pts: List[Vec2] = []
    step = 2.0 * math.pi / points
    for k in range(points):
        ang_tip = 0.5 * math.pi + k * step
        ux, uy = math.cos(ang_tip), math.sin(ang_tip)
        tx, ty = -uy, ux  # 90 deg CCW tangent

        # Right-hand tip corner, then left-hand tip corner (CCW order)
        pts.append(q2((cx + r_tip * ux - tip_half_w * tx, cy + r_tip * uy - tip_half_w * ty)))
        pts.append(q2((cx + r_tip * ux + tip_half_w * tx, cy + r_tip * uy + tip_half_w * ty)))

        # Inner valley
        ang_val = ang_tip + 0.5 * step
        pts.append(q2((cx + r_in * math.cos(ang_val), cy + r_in * math.sin(ang_val))))
    return ensure_ccw(pts)


def make_notched_bar(
    length: float,
    width: float,
    notch_width: float,
    notch_depth: float,
) -> List[Vec2]:
    """Centered rectangular bar with symmetric V-notches on both long edges at x=0."""
    hx = length / 2.0
    hy = width / 2.0
    hnw = notch_width / 2.0
    ny = hy - notch_depth
    pts = [
        q2((-hx, -hy)),
        q2((-hnw, -hy)),
        q2((0.0, -ny)),
        q2((hnw, -hy)),
        q2((hx, -hy)),
        q2((hx, hy)),
        q2((hnw, hy)),
        q2((0.0, ny)),
        q2((-hnw, hy)),
        q2((-hx, hy)),
    ]
    return ensure_ccw(pts)


# ---------------------------------------------------------------------------
# Individual STL model builders
# ---------------------------------------------------------------------------


def build_name_tag_blank() -> Mesh:
    """1. 52 x 18 x 3.4 mm stadium centered at (0,0,0), 4.5 mm hole at (-20.5, 0)."""
    outer = make_stadium(length=52.0, width=18.0, arc_segments=36)
    hole = make_circle(cx=-20.5, cy=0.0, r=2.25, segments=36, ccw=False)
    return extrude_prism(outer, z0=0.0, z1=3.4, holes=[hole])


def build_charm_coin_20mm() -> Mesh:
    """2. 20 mm coin x 4.4 mm + integrated top eyelet lug with 4.5 mm bore."""
    outer, hole = make_charm_coin_outline()
    return extrude_prism(outer, z0=0.0, z1=4.4, holes=[hole])


def build_charm_flower_example() -> Mesh:
    """3. charm_coin_20mm (z=0..4.4) + raised 6-petal flower & central dome (z=4.4..7.6)."""
    outer, hole = make_charm_coin_outline()
    flower_ccw = make_flower_silhouette(
        cx=0.0, cy=-0.6, n_petals=6, petal_dist=4.3, petal_radius=2.4, arc_steps=12
    )
    flower_cw = ensure_cw(flower_ccw)

    # Central dome stacked smoothly on top of petals (z=6.6..7.6)
    dome_segs = 32
    dome_rings = [
        (6.60, 2.50),
        (6.95, 2.25),
        (7.28, 1.75),
        (7.50, 1.05),
        (7.60, 0.45),
    ]
    base_dome_ccw = make_circle(0.0, -0.6, dome_rings[0][1], dome_segs, ccw=True)
    base_dome_cw = ensure_cw(base_dome_ccw)

    m = Mesh()
    # Base coin z=0..4.4
    m.add_cap_z(0.0, outer, [hole], upward=False)
    m.add_wall_loop(outer, 0.0, 4.4)
    m.add_wall_loop(hole, 0.0, 4.4)
    m.add_cap_z(4.4, outer, [hole, flower_cw], upward=True)

    # Petals z=4.4..6.6
    m.add_wall_loop(flower_ccw, 4.4, 6.6)
    m.add_cap_z(6.6, flower_ccw, [base_dome_cw], upward=True)

    # Central dome z=6.6..7.6
    prev_loop = base_dome_ccw
    prev_z = dome_rings[0][0]
    for z_next, r_next in dome_rings[1:]:
        next_loop = make_circle(0.0, -0.6, r_next, dome_segs, ccw=True)
        m.add_loft_ring(prev_loop, prev_z, next_loop, z_next)
        prev_loop = next_loop
        prev_z = z_next
    m.add_cap_z(prev_z, prev_loop, upward=True)
    return m


def build_charm_stepped_3color() -> Mesh:
    """4. Red coin (0..4.4) + Green 15 mm octagon (4.4..7.8) + Orange 8 mm star (7.8..11.2)."""
    outer, hole = make_charm_coin_outline()
    tier1_ccw = make_regular_polygon(cx=0.0, cy=-0.5, inradius=7.5, sides=8, rot_deg=22.5)
    tier1_cw = ensure_cw(tier1_ccw)
    tier2_ccw = make_blunt_star(cx=0.0, cy=-0.5, r_tip=4.1, r_in=2.3, tip_half_w=0.8, points=5)
    tier2_cw = ensure_cw(tier2_ccw)

    m = Mesh()
    # Base Red coin z=0..4.4
    m.add_cap_z(0.0, outer, [hole], upward=False)
    m.add_wall_loop(outer, 0.0, 4.4)
    m.add_wall_loop(hole, 0.0, 4.4)
    m.add_cap_z(4.4, outer, [hole, tier1_cw], upward=True)

    # Tier 1 Green octagon z=4.4..7.8
    m.add_wall_loop(tier1_ccw, 4.4, 7.8)
    m.add_cap_z(7.8, tier1_ccw, [tier2_cw], upward=True)

    # Tier 2 Orange star z=7.8..11.2
    m.add_wall_loop(tier2_ccw, 7.8, 11.2)
    m.add_cap_z(11.2, tier2_ccw, upward=True)
    return m


def build_fail_a_overhang_fin() -> Mesh:
    """5. Failure Exhibit A: 24x16x3 base + 70-deg 10 mm overhang + 0.5x12x10 mm thin fin."""
    base_outer = make_rect(-12.0, 12.0, -8.0, 8.0, ccw=True)
    stem_x0, stem_x1 = -11.0, -7.0
    stem_y0, stem_y1 = -5.0, 5.0
    stem_hole = make_rect(stem_x0, stem_x1, stem_y0, stem_y1, ccw=False)

    fin_ccw = make_rect(8.0, 8.5, -6.0, 6.0, ccw=True)
    fin_cw = ensure_cw(fin_ccw)

    m = Mesh()
    # Base z=0..3.0
    m.add_cap_z(0.0, base_outer, upward=False)
    m.add_wall_loop(base_outer, 0.0, 3.0)
    m.add_cap_z(3.0, base_outer, [stem_hole, fin_cw], upward=True)

    # 0.5 mm thick vertical fin standing 10 mm tall (z=3.0..13.0)
    m.add_wall_loop(fin_ccw, 3.0, 13.0)
    m.add_cap_z(13.0, fin_ccw, upward=True)

    # 70-degree unsupported overhanging ledge extending 10 mm in +X:
    # Overhang starts at z=6.0 (3 mm above base) and rises dz = 10 / tan(70 deg) = 3.6397 mm.
    overhang_dx = 10.0
    overhang_dz = overhang_dx / math.tan(math.radians(70.0))
    z_start = 6.0
    z_tip_bot = z_start + overhang_dz
    z_top = z_tip_bot + 2.0  # 2.0 mm solid top lip

    # XZ profile in CCW order (looking from -Y toward +Y; normal on y=stem_y0 points -Y):
    xz_prof = [
        q2((stem_x0, 3.0)),                  # 0: bottom-left on base deck
        q2((stem_x1, 3.0)),                  # 1: bottom-right on base deck
        q2((stem_x1, z_start)),              # 2: overhang root
        q2((stem_x1 + overhang_dx, z_tip_bot)),  # 3: overhang tip underside (70 deg)
        q2((stem_x1 + overhang_dx, z_top)),  # 4: overhang tip top
        q2((stem_x0, z_top)),                # 5: back top
    ]
    y0f, y1f = f32(stem_y0), f32(stem_y1)

    # Triangulate XZ profile for front (y = y0, outward normal -Y) and back (y = y1, outward normal +Y)
    xz_tris = triangulate_polygon(xz_prof)
    for (x0, z0), (x1, z1), (x2, z2) in xz_tris:
        # Front face at y = y0: normal must point -Y.
        # (x1-x0, 0, z1-z0) x (x2-x0, 0, z2-z0) = (0, (z1-z0)(x2-x0) - (x1-x0)(z2-z0), 0)
        # Since (x,z) is CCW, (x1-x0)(z2-z0) - (z1-z0)(x2-x0) > 0, so cross product Y is NEGATIVE (-Y)!
        m.add_tri((x0, y0f, z0), (x1, y0f, z1), (x2, y0f, z2))
        # Back face at y = y1: reverse winding so normal points +Y.
        m.add_tri((x0, y1f, z0), (x2, y1f, z2), (x1, y1f, z1))

    # Side quads around XZ profile (skipping edge 0->1 which is the open join to base deck at z=3.0)
    n_prof = len(xz_prof)
    for i in range(1, n_prof):
        xa, za = xz_prof[i]
        xb, zb = xz_prof[(i + 1) % n_prof]
        # Verify outward normal:
        # On edge 1->2 (x=-7, z: 3->6), outward normal must be +X.
        # Quad (xa, y0, za) -> (xa, y1, za) -> (xb, y1, zb) -> (xb, y0, zb):
        # e1 = (0, +10, 0), e2 = (0, 0, +3) => e1 x e2 = (+30, 0, 0) -> +X!
        m.add_quad((xa, y0f, za), (xa, y1f, za), (xb, y1f, zb), (xb, y0f, zb))

    return m


def build_fail_b_thin_wall() -> Mesh:
    """6. Failure Exhibit B: 30x16x2 base + 0.4 mm thick x 24 mm wide x 18 mm tall wall."""
    base_outer = make_rect(-15.0, 15.0, -8.0, 8.0, ccw=True)
    wall_ccw = make_rect(-12.0, 12.0, -0.2, 0.2, ccw=True)
    wall_cw = ensure_cw(wall_ccw)

    m = Mesh()
    m.add_cap_z(0.0, base_outer, upward=False)
    m.add_wall_loop(base_outer, 0.0, 2.0)
    m.add_cap_z(2.0, base_outer, [wall_cw], upward=True)

    m.add_wall_loop(wall_ccw, 2.0, 20.0)
    m.add_cap_z(20.0, wall_ccw, upward=True)
    return m


def build_fail_c_tall_needle() -> Mesh:
    """7. Failure Exhibit C: 4 x 4 x 40 mm tall thin pillar with no base flange."""
    outer = make_rect(-2.0, 2.0, -2.0, 2.0, ccw=True)
    return extrude_prism(outer, z0=0.0, z1=40.0)


def build_fail_e_floating_bridge() -> Mesh:
    """8. Failure Exhibit E: 26x16x3 base + hovering 18x10x2.4 plate at 2.0mm air gap on tiny edge pins."""
    base_outer = make_rect(-13.0, 13.0, -8.0, 8.0, ccw=True)
    p1_ccw = make_rect(-8.5, -7.3, -1.0, 1.0, ccw=True)
    p2_ccw = make_rect(7.3, 8.5, -1.0, 1.0, ccw=True)
    p1_cw = ensure_cw(p1_ccw)
    p2_cw = ensure_cw(p2_ccw)

    # Hovering flat plate (z=5.0..7.4) creating a 14.6 mm wide flat 90-deg air gap at z=5.0
    plate_ccw = make_rect(-9.0, 9.0, -5.0, 5.0, ccw=True)

    m = Mesh()
    # Base z=0..3.0
    m.add_cap_z(0.0, base_outer, upward=False)
    m.add_wall_loop(base_outer, 0.0, 3.0)
    m.add_cap_z(3.0, base_outer, [p1_cw, p2_cw], upward=True)

    # Two tiny 1.2x2.0 mm side pins bridging z=3.0..5.0
    m.add_wall_loop(p1_ccw, 3.0, 5.0)
    m.add_wall_loop(p2_ccw, 3.0, 5.0)

    # Floating plate bottom cap (excluding the two pins) + outer walls + top cap
    m.add_cap_z(5.0, plate_ccw, [p1_cw, p2_cw], upward=False)
    m.add_wall_loop(plate_ccw, 5.0, 7.4)
    m.add_cap_z(7.4, plate_ccw, upward=True)
    return m


def build_fail_f_stringing_tiny_text() -> Mesh:
    """9. Failure Exhibit F: 28x14x2.4 base + twin stringing spires (22mm) + micro 0.25/0.35/0.50mm bars."""
    base_outer = make_rect(-14.0, 14.0, -7.0, 7.0, ccw=True)

    t1_bot = make_rect(-9.0, -5.0, 0.5, 4.5, ccw=True)
    t1_top = make_rect(-7.6, -6.4, 1.9, 3.1, ccw=True)
    t2_bot = make_rect(5.0, 9.0, 0.5, 4.5, ccw=True)
    t2_top = make_rect(6.4, 7.6, 1.9, 3.1, ccw=True)

    # Three ultra-thin micro stroke bars along front deck (y = -5.0..-2.0): 0.25, 0.35, 0.50 mm wide
    b1 = make_rect(-6.0, -5.75, -5.0, -1.5, ccw=True)
    b2 = make_rect(-0.175, 0.175, -5.0, -1.5, ccw=True)
    b3 = make_rect(5.5, 6.0, -5.0, -1.5, ccw=True)

    holes_top = [ensure_cw(p) for p in (t1_bot, t2_bot, b1, b2, b3)]

    m = Mesh()
    # Base z=0..2.4
    m.add_cap_z(0.0, base_outer, upward=False)
    m.add_wall_loop(base_outer, 0.0, 2.4)
    m.add_cap_z(2.4, base_outer, holes_top, upward=True)

    # Twin tapered stringing spires z=2.4..22.0
    m.add_loft_ring(t1_bot, 2.4, t1_top, 22.0)
    m.add_cap_z(22.0, t1_top, upward=True)
    m.add_loft_ring(t2_bot, 2.4, t2_top, 22.0)
    m.add_cap_z(22.0, t2_top, upward=True)

    # Three micro thin-stroke ridges z=2.4..3.8
    for bar in (b1, b2, b3):
        m.add_wall_loop(bar, 2.4, 3.8)
        m.add_cap_z(3.8, bar, upward=True)
    return m


def build_strength_test_beam() -> Mesh:
    """8. LM4 Exp A beam: 90 x 10 x 2.8 mm bar with symmetric 2 x 1 mm side notches at x=0."""
    outer = make_notched_bar(length=90.0, width=10.0, notch_width=2.0, notch_depth=1.0)
    return extrude_prism(outer, z0=0.0, z1=2.8)


def build_strength_layer_tab() -> Mesh:
    """9. LM4 Exp B strip: 70 x 6 x 1.4 mm bar with symmetric 1.5 x 0.6 mm side notches at x=0."""
    outer = make_notched_bar(length=70.0, width=6.0, notch_width=1.5, notch_depth=0.6)
    return extrude_prism(outer, z0=0.0, z1=1.4)


# ---------------------------------------------------------------------------
# Binary STL writer & strict built-in validator
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Chunky Ready-Made Icon Pack (for Snap-In Hero Bag Tag Insert Tiles)
# ---------------------------------------------------------------------------


def build_icon_star() -> Mesh:
    """Chunky 5-point star (R=7.0, r=3.4, height 2.4mm)."""
    pts: List[Vec2] = []
    for i in range(10):
        ang = math.pi / 2.0 + (math.pi * i) / 5.0
        r = 7.0 if i % 2 == 0 else 3.4
        pts.append(q2((r * math.cos(ang), r * math.sin(ang))))
    return extrude_prism(ensure_ccw(pts), 0.0, 2.4)


def build_icon_heart() -> Mesh:
    """Chunky rounded heart (approx 13.6 x 12.6 x 2.4mm)."""
    pts: List[Vec2] = []
    n = 48
    # Classic smooth heart curve; scale x,y to ~13.6mm wide x ~12.6mm tall.
    sx, sy = 0.425, 0.425
    raw: List[Vec2] = []
    for i in range(n):
        t = (2.0 * math.pi * i) / n
        x = 16.0 * (math.sin(t) ** 3)
        y = (
            13.0 * math.cos(t)
            - 5.0 * math.cos(2.0 * t)
            - 2.0 * math.cos(3.0 * t)
            - math.cos(4.0 * t)
        )
        raw.append((x * sx, y * sy))
    # Avoid duplicate cusp point at top/bottom by checking distance.
    for p in raw:
        qp = q2(p)
        if not pts or dist2_sq(qp, pts[-1]) > 1e-4:
            pts.append(qp)
    if len(pts) > 2 and dist2_sq(pts[0], pts[-1]) <= 1e-4:
        pts.pop()
    # Center Y around 0.
    ys = [p[1] for p in pts]
    yc = 0.5 * (min(ys) + max(ys))
    pts = [q2((p[0], p[1] - yc)) for p in pts]
    return extrude_prism(ensure_ccw(pts), 0.0, 2.4)


def build_icon_bolt() -> Mesh:
    """Chunky lightning bolt (approx 9.6 x 15.0 x 2.4mm, >= 2.2mm strokes)."""
    pts = [
        (-1.2, 7.5),
        (4.2, 7.5),
        (1.0, 1.4),
        (4.8, 1.4),
        (-2.0, -7.5),
        (-0.2, -0.8),
        (-4.8, -0.8),
    ]
    return extrude_prism(ensure_ccw(pts), 0.0, 2.4)


def build_icon_rocket() -> Mesh:
    """Chunky flat rocket with circular porthole (11.0 x 15.0 x 2.4mm)."""
    outer = [
        (0.0, 7.5),
        (2.8, 3.6),
        (3.2, -2.0),
        (5.5, -5.6),
        (5.5, -7.5),
        (2.2, -5.8),
        (-2.2, -5.8),
        (-5.5, -7.5),
        (-5.5, -5.6),
        (-3.2, -2.0),
        (-2.8, 3.6),
    ]
    porthole = make_circle(0.0, 1.0, 1.5, segments=24, ccw=False)
    return extrude_prism(ensure_ccw(outer), 0.0, 2.4, holes=[porthole])


def _make_ellipse(cx: float, cy: float, rx: float, ry: float, segments: int = 24, ccw: bool = False) -> List[Vec2]:
    pts: List[Vec2] = []
    for i in range(segments):
        ang = (2.0 * math.pi * i) / segments
        if not ccw:
            ang = -ang
        pts.append(q2((cx + rx * math.cos(ang), cy + ry * math.sin(ang))))
    return pts


def build_icon_paw() -> Mesh:
    """Chunky paw-print cutout badge (14.0 x 14.0 x 2.4mm, single watertight shell)."""
    outer = make_circle(0.0, 0.0, 7.0, segments=40, ccw=True)
    holes = [
        _make_ellipse(0.0, -2.0, 2.6, 1.9, segments=24, ccw=False),
        make_circle(-3.2, 1.6, 1.2, segments=18, ccw=False),
        make_circle(0.0, 3.2, 1.25, segments=18, ccw=False),
        make_circle(3.2, 1.6, 1.2, segments=18, ccw=False),
    ]
    return extrude_prism(outer, 0.0, 2.4, holes=holes)


def build_icon_smile() -> Mesh:
    """Chunky smiley face cutout badge (14.0 x 14.0 x 2.4mm, single watertight shell)."""
    outer = make_circle(0.0, 0.0, 7.0, segments=40, ccw=True)
    # Build thick arc smile hole from 210 deg to 330 deg centered at (0, 0.4).
    r_out, r_in = 4.3, 2.8
    cy_s = 0.6
    a0, a1 = math.radians(212.0), math.radians(328.0)
    steps = 16
    smile: List[Vec2] = []
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * (i / steps)
        smile.append(q2((r_out * math.cos(a), cy_s + r_out * math.sin(a))))
    for i in range(steps, -1, -1):
        a = a0 + (a1 - a0) * (i / steps)
        smile.append(q2((r_in * math.cos(a), cy_s + r_in * math.sin(a))))
    holes = [
        make_circle(-2.2, 2.0, 1.05, segments=18, ccw=False),
        make_circle(2.2, 2.0, 1.05, segments=18, ccw=False),
        ensure_cw(smile),
    ]
    return extrude_prism(outer, 0.0, 2.4, holes=holes)


def write_binary_stl(path: Path, mesh: Mesh, header_text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    header_bytes = header_text.encode("ascii", errors="replace")[:80].ljust(80, b"\x00")
    buf = bytearray()
    buf.extend(header_bytes)
    buf.extend(struct.pack("<I", len(mesh.tris)))
    for a, b, c in mesh.tris:
        n, mag = tri_normal(a, b, c)
        if mag <= 1e-9:
            raise ValueError(f"Degenerate triangle encountered while writing {path.name}")
        buf.extend(
            struct.pack(
                "<12fH",
                n[0], n[1], n[2],
                a[0], a[1], a[2],
                b[0], b[1], b[2],
                c[0], c[1], c[2],
                0,
            )
        )
    path.write_bytes(buf)


def validate_stl(
    path: Path,
    expected_bbox: Tuple[float, float, float, float, float, float],
    tol: float = 0.05,
) -> Dict[str, object]:
    """Read binary STL from disk and validate geometry, manifoldness, and normals."""
    data = path.read_bytes()
    if len(data) < 84:
        raise AssertionError(f"{path.name}: file too short ({len(data)} bytes)")

    tri_count = struct.unpack_from("<I", data, 80)[0]
    expected_size = 84 + 50 * tri_count
    if len(data) != expected_size:
        raise AssertionError(
            f"{path.name}: binary size mismatch ({len(data)} != {expected_size})"
        )
    if tri_count == 0:
        raise AssertionError(f"{path.name}: zero triangles")

    min_x = min_y = min_z = float("inf")
    max_x = max_y = max_z = float("-inf")
    edge_counts: Counter = Counter()
    vert_adj: Dict[Vec3, List[Vec3]] = {}
    signed_vol6 = 0.0

    offset = 84
    for i in range(tri_count):
        vals = struct.unpack_from("<12fH", data, offset)
        offset += 50
        stored_n = (vals[0], vals[1], vals[2])
        v0 = (vals[3], vals[4], vals[5])
        v1 = (vals[6], vals[7], vals[8])
        v2 = (vals[9], vals[10], vals[11])

        if v0 == v1 or v1 == v2 or v2 == v0:
            raise AssertionError(f"{path.name}: triangle {i} has duplicate vertices")

        comp_n, mag = tri_normal(v0, v1, v2)
        if mag <= 1e-8:
            raise AssertionError(f"{path.name}: triangle {i} is degenerate (2*area={mag})")
        if dot3(stored_n, comp_n) < 0.999:
            raise AssertionError(
                f"{path.name}: triangle {i} stored normal {stored_n} disagrees with winding {comp_n}"
            )

        for vx, vy, vz in (v0, v1, v2):
            if vx < min_x:
                min_x = vx
            if vx > max_x:
                max_x = vx
            if vy < min_y:
                min_y = vy
            if vy > max_y:
                max_y = vy
            if vz < min_z:
                min_z = vz
            if vz > max_z:
                max_z = vz

        for ea, eb in ((v0, v1), (v1, v2), (v2, v0)):
            edge_counts[(ea, eb)] += 1
            vert_adj.setdefault(ea, []).append(eb)
            vert_adj.setdefault(eb, []).append(ea)

        signed_vol6 += dot3(v0, cross3(v1, v2))

    # 1. Exact bounding box check
    actual_bbox = (min_x, max_x, min_y, max_y, min_z, max_z)
    labels = ("min_x", "max_x", "min_y", "max_y", "min_z", "max_z")
    for lbl, act, exp in zip(labels, actual_bbox, expected_bbox):
        if abs(act - exp) > tol:
            raise AssertionError(
                f"{path.name}: bbox {lbl} mismatch: got {act:.4f}, expected {exp:.4f} (tol {tol})"
            )

    # 2. Strictly watertight closed 2-manifold check
    non_manifold_dup = [e for e, c in edge_counts.items() if c != 1]
    if non_manifold_dup:
        raise AssertionError(
            f"{path.name}: {len(non_manifold_dup)} directed edges appear != 1 time (non-manifold)"
        )
    unpaired = [e for e in edge_counts if (e[1], e[0]) not in edge_counts]
    if unpaired:
        raise AssertionError(
            f"{path.name}: {len(unpaired)} directed edges lack a reverse twin (open/inverted mesh)"
        )

    # 3. Positive signed volume check (outward normals)
    volume = signed_vol6 / 6.0
    if volume <= 0.0:
        raise AssertionError(f"{path.name}: non-positive signed volume ({volume:.4f} mm^3)")

    # 4. Connected component check (confirms single unified watertight shell)
    visited = set()
    components = 0
    for start in vert_adj:
        if start in visited:
            continue
        components += 1
        q = deque([start])
        visited.add(start)
        while q:
            u = q.popleft()
            for w in vert_adj[u]:
                if w not in visited:
                    visited.add(w)
                    q.append(w)
    if components != 1:
        raise AssertionError(f"{path.name}: expected 1 connected shell, found {components}")

    return {
        "name": path.name,
        "bytes": len(data),
        "triangles": tri_count,
        "bbox": actual_bbox,
        "size": (max_x - min_x, max_y - min_y, max_z - min_z),
        "volume_mm3": volume,
        "shells": components,
    }


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------


SPECS = [
    (
        "name_tag_blank.stl",
        build_name_tag_blank,
        (-26.0, 26.0, -9.0, 9.0, 0.0, 3.4),
        "WiraBot Name Tag Blank 52x18x3.4mm (4.5mm hole at x=-20.5)",
    ),
    (
        "charm_coin_20mm.stl",
        build_charm_coin_20mm,
        (-10.0, 10.0, -10.0, 14.5, 0.0, 4.4),
        "WiraBot Charm Coin 20mm x 4.4mm + Top Eyelet Lug (4.5mm bore)",
    ),
    (
        "charm_flower_example.stl",
        build_charm_flower_example,
        (-10.0, 10.0, -10.0, 14.5, 0.0, 7.6),
        "WiraBot Charm Flower Example 2-Color (Red 4.4 + Green 7.6mm)",
    ),
    (
        "charm_stepped_3color.stl",
        build_charm_stepped_3color,
        (-10.0, 10.0, -10.0, 14.5, 0.0, 11.2),
        "WiraBot Charm Stepped 3-Color Badge (4.4 / 7.8 / 11.2mm)",
    ),
    (
        "fail_A_overhang_fin.stl",
        build_fail_a_overhang_fin,
        (-12.0, 12.0, -8.0, 8.0, 0.0, 13.0),
        "WiraBot Failure Exhibit A: 70-deg Overhang + 0.5mm Vertical Fin",
    ),
    (
        "fail_B_thin_wall.stl",
        build_fail_b_thin_wall,
        (-15.0, 15.0, -8.0, 8.0, 0.0, 20.0),
        "WiraBot Failure Exhibit B: 0.4mm Thin Vertical Wall",
    ),
    (
        "fail_C_tall_needle.stl",
        build_fail_c_tall_needle,
        (-2.0, 2.0, -2.0, 2.0, 0.0, 40.0),
        "WiraBot Failure Exhibit C: 4x4x40mm Tall Needle (No Brim Flange)",
    ),
    (
        "fail_E_floating_bridge.stl",
        build_fail_e_floating_bridge,
        (-13.0, 13.0, -8.0, 8.0, 0.0, 7.4),
        "WiraBot Failure Exhibit E: Floating Air-Gap Plate (2mm Hover)",
    ),
    (
        "fail_F_stringing_tiny_text.stl",
        build_fail_f_stringing_tiny_text,
        (-14.0, 14.0, -7.0, 7.0, 0.0, 22.0),
        "WiraBot Failure Exhibit F: Twin Stringing Spires + Micro 0.25-0.5mm Bars",
    ),
    (
        "strength_test_beam.stl",
        build_strength_test_beam,
        (-45.0, 45.0, -5.0, 5.0, 0.0, 2.8),
        "WiraBot LM4 Exp A Strength Beam 90x10x2.8mm (Centered V-Notch)",
    ),
    (
        "strength_layer_tab.stl",
        build_strength_layer_tab,
        (-35.0, 35.0, -3.0, 3.0, 0.0, 1.4),
        "WiraBot LM4 Exp B Layer Tab 70x6x1.4mm (Centered V-Notch)",
    ),
    (
        "icon_star.stl",
        build_icon_star,
        (-6.66, 6.66, -5.66, 7.0, 0.0, 2.4),
        "WiraBot Icon: Chunky 5-Point Star (2.4mm tall)",
    ),
    (
        "icon_heart.stl",
        build_icon_heart,
        (-6.8, 6.8, -6.15, 6.15, 0.0, 2.4),
        "WiraBot Icon: Chunky Heart (2.4mm tall)",
    ),
    (
        "icon_bolt.stl",
        build_icon_bolt,
        (-4.8, 4.8, -7.5, 7.5, 0.0, 2.4),
        "WiraBot Icon: Chunky Lightning Bolt (2.4mm tall)",
    ),
    (
        "icon_rocket.stl",
        build_icon_rocket,
        (-5.5, 5.5, -7.5, 7.5, 0.0, 2.4),
        "WiraBot Icon: Chunky Flat Rocket w/ Porthole (2.4mm tall)",
    ),
    (
        "icon_paw.stl",
        build_icon_paw,
        (-7.0, 7.0, -7.0, 7.0, 0.0, 2.4),
        "WiraBot Icon: Chunky Paw Badge (2.4mm tall)",
    ),
    (
        "icon_smile.stl",
        build_icon_smile,
        (-7.0, 7.0, -7.0, 7.0, 0.0, 2.4),
        "WiraBot Icon: Chunky Smiley Badge (2.4mm tall)",
    ),
]


def main() -> int:
    stl_dir = Path(__file__).resolve().parent.parent / "stl"
    stl_dir.mkdir(parents=True, exist_ok=True)

    print(f"Generating and validating {len(SPECS)} binary STLs into {stl_dir} ...\n")
    print(
        f"{'Filename':<28} {'Tris':>6}  {'Dimensions (X x Y x Z mm)':<26} "
        f"{'Z Range':<12} {'Vol (mm3)':>10}  Status"
    )
    print("-" * 98)

    failures = 0
    for filename, builder, expected_bbox, header in SPECS:
        out_path = stl_dir / filename
        try:
            mesh = builder()
            write_binary_stl(out_path, mesh, header)
            info = validate_stl(out_path, expected_bbox, tol=0.05)
            sx, sy, sz = info["size"]
            _, _, _, _, z0, z1 = info["bbox"]
            print(
                f"{filename:<28} {info['triangles']:>6}  "
                f"{sx:6.2f} x {sy:6.2f} x {sz:6.2f} mm   "
                f"[{z0:.2f}, {z1:5.2f}] {info['volume_mm3']:>10.1f}  PASS"
            )
        except Exception as exc:
            failures += 1
            print(f"{filename:<28}  FAIL: {exc}", file=sys.stderr)

    print("-" * 98)
    if failures:
        print(f"FAILED: {failures}/{len(SPECS)} STLs failed validation.", file=sys.stderr)
        return 1
    print(f"ALL {len(SPECS)} STLs PASSED (watertight 2-manifold, outward normals, exact bbox).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
