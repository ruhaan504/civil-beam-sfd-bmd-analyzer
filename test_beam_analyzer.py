import unittest
from beam_analyzer import SimplySupportedBeam


class TestSimplySupportedBeam(unittest.TestCase):
    def test_full_udl_classic_formulas(self):
        beam = SimplySupportedBeam(span_m=6.0, E_gpa=200.0, I_cm4=10000.0)
        beam.add_udl(10.0, 0.0, 6.0)
        res = beam.analyze(steps=300)

        self.assertAlmostEqual(res["R_A_kN"], 30.0, places=2)
        self.assertAlmostEqual(res["R_B_kN"], 30.0, places=2)
        self.assertAlmostEqual(res["max_moment_kNm"], 45.0, places=2)

        expected_delta_mm = (5.0 * 10.0 * (6.0**4) / (384.0 * beam.EI_kn_m2)) * 1000.0
        self.assertAlmostEqual(res["max_deflection_mm"], expected_delta_mm, places=2)

    def test_midspan_point_load(self):
        beam = SimplySupportedBeam(span_m=5.0, E_gpa=200.0, I_cm4=8000.0)
        beam.add_point_load(40.0, 2.5)
        res = beam.analyze(steps=200)

        self.assertAlmostEqual(res["R_A_kN"], 20.0, places=2)
        self.assertAlmostEqual(res["R_B_kN"], 20.0, places=2)
        self.assertAlmostEqual(res["max_moment_kNm"], 50.0, places=2)

        expected_delta_mm = (40.0 * (5.0**3) / (48.0 * beam.EI_kn_m2)) * 1000.0
        self.assertAlmostEqual(res["max_deflection_mm"], expected_delta_mm, places=2)


if __name__ == "__main__":
    unittest.main()
