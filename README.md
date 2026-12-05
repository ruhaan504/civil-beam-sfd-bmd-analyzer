# Simply Supported Beam Analyzer (SFD, BMD & Deflection)

A lightweight, pure-Python structural analysis tool for computing **support reactions**, **shear force diagrams (SFD)**, **bending moment diagrams (BMD)**, and **Euler-Bernoulli beam deflections** for simply supported beams under arbitrary combinations of point loads and uniformly distributed loads (UDLs).

## Engineering Basis & Assumptions
- **Static Equilibrium:** $\sum F_y = 0$ and $\sum M_A = 0$ to solve support reactions $R_A$ and $R_B$.
- **Sign Convention:** Upward reactions positive; internal shear positive when upward on the left face; sagging bending moment positive; downward deflection positive.
- **Deflection:** Euler-Bernoulli beam theory ($EI \frac{d^4 w}{dx^4} = q(x)$) solved via exact point-load formulas and numerical superposition for partial/full UDLs.
- **Units:** Span and positions in `m`, point loads in `kN`, UDLs in `kN/m`, Young's modulus $E$ in `GPa`, second moment of area $I$ in `cm^4`, output deflection in `mm`.

## Quick Start

Run the sample analysis (6.0 m steel beam with 15 kN/m full UDL and 30 kN point load at 2.0 m):
```bash
python3 beam_analyzer.py
```

Sample output:
```text
=== Simply Supported Beam Analysis ===
Reaction R_A       : 65.0 kN
Reaction R_B       : 55.0 kN
Max Shear |V_max|  : 65.0 kN
Max Moment M_max   : 100.833 kN*m
Max Deflection     : 21.6754 mm
```

## Verification (Unit Tests)
Verified against closed-form textbook solutions ($M_{\max} = wL^2/8$, $\delta_{\max} = 5wL^4/(384EI)$, $M_{\max} = PL/4$, $\delta_{\max} = PL^3/(48EI)$):
```bash
python3 -m unittest test_beam_analyzer.py -v
``` Euler-Bernoulli Deflection analysis with unit tests.
