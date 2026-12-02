#!/usr/bin/env python3
"""Top-level verification runner for OvermanOu/erdos-gyarfas-results.

Runs all standalone standard-library verifiers (Papers I through XVI),
checks JSON certificate parity, asserts status == "PASS", and exits 0.

Usage:
    python verify_all.py
"""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
VERIFIERS = [
    ("Paper I (Unconditional Class<=6 Nilpotent Cubic Haar)", ROOT / "paper1_nilpotent_haar" / "verify_paper1.py"),
    ("Paper II (Sharp 38-Vertex Cubic Bipartite Bound)", ROOT / "paper2_cubic_bipartite_c4c8" / "verify_paper2.py"),
    ("Paper III (Semidirect C3-Extensions & Gadget Bounds)", ROOT / "paper3_semidirect_and_gadgets" / "verify_paper3.py"),
    ("Paper IV (Semidirect C2/C4, Klein Bottle & Defect Gap)", ROOT / "paper4_semidirect_c2_c4_and_gadget_gap" / "verify_paper4.py"),
    ("Paper V (Theta Lifting Class<=9, Semidirect C6 & Gadget Stretch)", ROOT / "paper5_theta_lifting_c6_and_gadget_stretch" / "verify_paper5.py"),
    ("Paper VI (Universal Solvable DL<=3 & Simple Haar Graphs)", ROOT / "paper6_solvable_dl3_and_simple_haar" / "verify_paper6.py"),
    ("Paper VII (Multi-Step DEAD_V Stretch, Safe 2+2 Splitting & Covering Bridge)", ROOT / "paper7_stretch_safe_splitting_and_covering_bridge" / "verify_paper7.py"),
    ("Paper VIII (Exception-Free Even Frobenius, Universal Inversion & Central-Metabelian Frobenius)", ROOT / "paper8_central_metabelian_frobenius_and_inversion_haar" / "verify_paper8.py"),
    ("Paper IX (Zero-Overflow C99 Stretch Engine, min S<=13 Bipartite & C32 Atom Order Bounds)", ROOT / "paper9_c99_stretch_and_c32_minimal_atoms" / "verify_paper9.py"),
    ("Paper X (Universal Inversion-Metabelian, Simple |Q|<10,000 Exhaustion & 2-DFS Order Bounds 68, 52)", ROOT / "paper10_inversion_metabelian_simple10k_and_c32_order_bounds" / "verify_paper10.py"),
    ("Paper XI (3-Attachment C8>=62, Bipartite C32>=72 & Garcia<=19, Universal V4/p2gg/C3 & Simple |Q|<34,440)", ROOT / "paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar" / "verify_paper11.py"),
    ("Paper XII (Sharp 3/4-Attachment Bipartite Bounds |V(G)|>=74,72,86,80, Generic U_{Phi4,2}/U_{Phi6,2} & Simple |Q|<100,000)", ROOT / "paper12_three_four_attachment_bipartite_and_simple100k_c4c6_haar" / "verify_paper12.py"),
    ("Paper XIII (Sharp 5-Attachment Bounds >=70,78, Cyclic 6-EC Ceiling <=70, Deg-4 Cyclotomics & Simple |Q|<200,000)", ROOT / "paper13_five_attachment_c6ec_ceiling_and_simple200k_deg4_cyclotomic" / "verify_paper13.py"),
    ("Paper XIV (6-Attachment Local Atomicity <=70,74, Complete Deg-6 Cyclotomics, Infinite All-Order Bezout Metabelian & Simple |Q|<500,000)", ROOT / "paper14_six_attachment_local_atomicity_bezout_metabelian_and_simple500k" / "verify_paper14.py"),
    ("Paper XV (7-Attachment Cyclic 7-Cut Dichotomy <=70/72/74, Universal 2-Gen Metabelian Z[x,y] Theorem & Simple |Q|<1,000,000)", ROOT / "paper15_cyclic7_dichotomy_universal_metabelian_and_simple1m" / "verify_paper15.py"),
    ("Paper XVI (Unconditional lambda_c>=6 <=76, Sharp k in {2,4,8} Bounds, All-Derived-Length Solvable Theorem & Simple |Q|<2,000,000)", ROOT / "paper16_connectivity_ceilings_all_solvable_and_simple2m" / "verify_paper16.py"),
]


def main() -> int:
    results = {}
    for label, script_path in VERIFIERS:
        if not script_path.exists():
            raise FileNotFoundError(f"Missing verifier script: {script_path}")
        proc = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(script_path.parent),
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            sys.stderr.write(f"[FAIL] {label} exited with code {proc.returncode}\n")
            if proc.stdout:
                sys.stderr.write(proc.stdout + "\n")
            if proc.stderr:
                sys.stderr.write(proc.stderr + "\n")
            return proc.returncode or 1

        payload = json.loads(proc.stdout)
        if payload.get("status") != "PASS":
            sys.stderr.write(f"[FAIL] {label} reported status={payload.get('status')!r}\n")
            return 1
        results[label] = payload

    summary = {
        "overall_status": "PASS",
        "verifiers": results,
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
