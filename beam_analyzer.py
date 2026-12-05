"""
Simply Supported Beam Analyzer (SFD, BMD, and Deflection)
Computes support reactions, shear force, bending moment, and Euler-Bernoulli
deflection for simply supported beams under point loads and partial/full UDLs.
"""

from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class PointLoad:
    """Downward point load P (kN) at distance a (m) from the left support A."""
    magnitude_kn: float
    position_m: float


@dataclass
class UniformLoad:
    """Downward uniformly distributed load w (kN/m) from start_m to end_m."""
    intensity_kn_per_m: float
    start_m: float
    end_m: float


class SimplySupportedBeam:
    def __init__(self, span_m: float, E_gpa: float = 200.0, I_cm4: float = 8000.0):
        if span_m <= 0:
            raise ValueError("Span length must be positive.")
        if E_gpa <= 0 or I_cm4 <= 0:
            raise ValueError("Flexural rigidity (E and I) must be positive.")
        self.span_m = span_m
        self.E_gpa = E_gpa
        self.I_cm4 = I_cm4
        self.EI_kn_m2 = E_gpa * I_cm4 * 1e-2
        self.point_loads: List[PointLoad] = []
        self.udls: List[UniformLoad] = []

    def add_point_load(self, magnitude_kn: float, position_m: float) -> None:
        if not (0.0 <= position_m <= self.span_m):
            raise ValueError("Point load position must lie within [0, span].")
        self.point_loads.append(PointLoad(magnitude_kn, position_m))

    def add_udl(self, intensity_kn_per_m: float, start_m: float, end_m: float) -> None:
        if not (0.0 <= start_m < end_m <= self.span_m):
            raise ValueError("UDL bounds must satisfy 0 <= start < end <= span.")
        self.udls.append(UniformLoad(intensity_kn_per_m, start_m, end_m))

    def reactions(self) -> Tuple[float, float]:
        """Return upward reactions (R_A, R_B) in kN."""
        L = self.span_m
        moment_about_A = 0.0
        total_load = 0.0

        for pl in self.point_loads:
            total_load += pl.magnitude_kn
            moment_about_A += pl.magnitude_kn * pl.position_m

        for udl in self.udls:
            length = udl.end_m - udl.start_m
            W = udl.intensity_kn_per_m * length
            centroid = udl.start_m + length / 2.0
            total_load += W
            moment_about_A += W * centroid

        R_B = moment_about_A / L
        R_A = total_load - R_B
        return R_A, R_B

    def shear_at(self, x: float) -> float:
        """Internal shear force V(x) in kN (positive upward on left face)."""
        R_A, _ = self.reactions()
        V = R_A
        for pl in self.point_loads:
            if x >= pl.position_m:
                V -= pl.magnitude_kn
        for udl in self.udls:
            if x > udl.start_m:
                active_len = min(x, udl.end_m) - udl.start_m
                V -= udl.intensity_kn_per_m * active_len
        return V

    def moment_at(self, x: float) -> float:
        """Internal bending moment M(x) in kN*m (sagging positive)."""
        R_A, _ = self.reactions()
        M = R_A * x
        for pl in self.point_loads:
            if x > pl.position_m:
                M -= pl.magnitude_kn * (x - pl.position_m)
        for udl in self.udls:
            if x > udl.start_m:
                active_len = min(x, udl.end_m) - udl.start_m
                centroid_dist = x - (udl.start_m + active_len / 2.0)
                M -= udl.intensity_kn_per_m * active_len * centroid_dist
        return M

    def _deflection_point_load_mm(self, P: float, a: float, x: float) -> float:
        """Standard Euler-Bernoulli deflection (mm, downward positive) for point load P at a."""
        L = self.span_m
        b = L - a
        if x <= a:
            delta_m = (P * b * x) * (L**2 - b**2 - x**2) / (6.0 * L * self.EI_kn_m2)
        else:
            delta_m = (P * a * (L - x)) * (2.0 * L * x - x**2 - a**2) / (6.0 * L * self.EI_kn_m2)
        return delta_m * 1000.0

    def deflection_at_mm(self, x: float, udl_slices: int = 200) -> float:
        """Downward deflection at x (mm) using superposition."""
        delta_mm = 0.0
        for pl in self.point_loads:
            delta_mm += self._deflection_point_load_mm(pl.magnitude_kn, pl.position_m, x)
        for udl in self.udls:
            dx = (udl.end_m - udl.start_m) / udl_slices
            for i in range(udl_slices):
                a = udl.start_m + (i + 0.5) * dx
                P_slice = udl.intensity_kn_per_m * dx
                delta_mm += self._deflection_point_load_mm(P_slice, a, x)
        return delta_mm

    def analyze(self, steps: int = 200) -> dict:
        """Sample beam along span and return key design values."""
        xs = [i * self.span_m / steps for i in range(steps + 1)]
        shears = [self.shear_at(x) for x in xs]
        moments = [self.moment_at(x) for x in xs]
        deflections = [self.deflection_at_mm(x) for x in xs]

        R_A, R_B = self.reactions()
        return {
            "R_A_kN": round(R_A, 3),
            "R_B_kN": round(R_B, 3),
            "max_shear_kN": round(max(shears, key=abs), 3),
            "max_moment_kNm": round(max(moments, key=abs), 3),
            "max_deflection_mm": round(max(deflections, key=abs), 4),
            "x_m": xs,
            "shear_kN": shears,
            "moment_kNm": moments,
            "deflection_mm": deflections,
        }


if __name__ == "__main__":
    beam = SimplySupportedBeam(span_m=6.0, E_gpa=200.0, I_cm4=8500.0)
    beam.add_udl(intensity_kn_per_m=15.0, start_m=0.0, end_m=6.0)
    beam.add_point_load(magnitude_kn=30.0, position_m=2.0)

    results = beam.analyze()
    print("=== Simply Supported Beam Analysis ===")
    print(f"Reaction R_A       : {results['R_A_kN']} kN")
    print(f"Reaction R_B       : {results['R_B_kN']} kN")
    print(f"Max Shear |V_max|  : {results['max_shear_kN']} kN")
    print(f"Max Moment M_max   : {results['max_moment_kNm']} kN*m")
    print(f"Max Deflection     : {results['max_deflection_mm']} mm")
