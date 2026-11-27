"""The sensor as a simulator loads it (surface.simulation): the map's simulation document and the Library's files.

A mapped build carries ``simulation``, the ``rss-flexitac-sensor/v1`` document RoboSimStudio loads
as ``rss.flexitac(sensor="<file>")``: the taxel grid fitted to the mapped taxels, the columns each
row keeps (the design's mask) and the face.  ``cli.py surface fit --out`` writes it as
``<build>.sim.json``; the Library ships one per sensor, web/library/sim/<id>.json
(tools/library_sim.py), which its page links.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from surface import api, simulation  # noqa: E402

LIBRARY = ROOT / "web" / "library"


def _mapped(ident: str):
    entries = json.loads((LIBRARY / "entries.json").read_text(encoding="utf-8"))
    parts = json.loads((LIBRARY / "parts.json").read_text(encoding="utf-8"))["parts"]
    variant = entries["variants"][ident]
    fit = json.loads((LIBRARY / variant["fit"]).read_text(encoding="utf-8"))
    mesh = (LIBRARY / parts[variant["part"]]["mesh"]["file"]).read_bytes()
    reply = api.fit(fit["request"], mesh)
    proposal = reply["proposals"][0]
    header = {k: fit["request"][k] for k in ("unit", "name", "selection") if k in fit["request"]}
    header.update(placement=proposal["placement"], design=proposal["design"], options=proposal["placement"]["options"])
    return variant, proposal, api.map_placement(header, mesh)


class TestTheMapsSimulationDocument(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.variant, cls.proposal, cls.mapped = _mapped("seeed-rebot-2mm")
        cls.sim = cls.mapped["simulation"]

    def test_it_names_its_format_build_mesh_and_use(self) -> None:
        sim = self.sim
        self.assertEqual(simulation.FORMAT, sim["format"])
        self.assertEqual(self.mapped["build_id"], sim["build_id"])
        self.assertEqual(self.mapped["mesh"]["sha256"], sim["mesh_sha256"])
        self.assertEqual("simulation", sim["use"]["for"])
        self.assertIn('rss.flexitac(sensor="<this file>")', sim["use"]["load"])

    def test_the_grid_is_the_mapped_taxels(self) -> None:
        sim, lat = self.sim, self.sim["lattice_mm"]
        self.assertEqual(self.mapped["taxel_count"], sim["taxels"])
        worst = 0.0
        for t in self.mapped["taxels"]:
            p = [lat["origin"][k] + (t["row"] - 1) * lat["row_step"][k] + (t["column"] - 1) * lat["col_step"][k] for k in range(3)]
            worst = max(worst, math.dist(p, t["xyz_mm"]))
        self.assertLess(worst, sim["flat_within_mm"] + 1e-3)
        self.assertAlmostEqual(sim["pitch_mm"], math.hypot(*lat["col_step"]), places=4)
        self.assertAlmostEqual(sim["pitch_mm"], math.hypot(*lat["row_step"]), places=4)

    def test_the_rows_keep_the_designs_columns(self) -> None:
        matrix = self.proposal["design"]["matrix"]
        self.assertEqual([list(s) for s in matrix["mask"]], self.sim["row_spans"])
        self.assertEqual((matrix["rows"], matrix["columns"]), (self.sim["rows"], self.sim["cols"]))
        self.assertEqual(sum(b - a + 1 for a, b in self.sim["row_spans"]), self.sim["taxels"])
        self.assertGreater(len(self.sim["face_mm"]), 2)


class TestTheCliWritesIt(unittest.TestCase):
    def test_surface_fit_out_writes_the_sim_json(self) -> None:
        fit = json.loads((LIBRARY / "fits" / "seeed-rebot-2mm.json").read_text(encoding="utf-8"))
        request = fit["request"]
        with tempfile.TemporaryDirectory() as tmp:
            ops, options, out = Path(tmp) / "ops.json", Path(tmp) / "options.json", Path(tmp) / "out"
            ops.write_text(json.dumps({"ops": request["selection"]["ops"]}))
            options.write_text(json.dumps(request["options"]))
            base = ",".join(str(v) for v in request["base"]["point_xyz"])
            run = subprocess.run(
                [sys.executable, "-B", str(ROOT / "cli.py"), "surface", "fit", str(LIBRARY / "meshes" / "seeed-rebot.stl"),
                 "--unit", "mm", "--ops", str(ops), f"--base={base}", "--options", str(options), "--out", str(out)],
                capture_output=True, text=True, timeout=600, check=False,
            )  # fmt: skip
            self.assertEqual(0, run.returncode, run.stderr[-2000:])
            files = json.loads(run.stdout)["files"]
            sim = json.loads(Path(files["simulation"]).read_text())
            self.assertEqual(simulation.FORMAT, sim["format"])
            self.assertTrue(files["simulation"].endswith(".sim.json"))
            self.assertNotIn("simulation", json.loads(Path(files["taxel_map"]).read_text()))


class TestTheLibrarysFiles(unittest.TestCase):
    def test_every_sensor_has_its_simulation_config(self) -> None:
        entries = json.loads((LIBRARY / "entries.json").read_text(encoding="utf-8"))
        for ident, variant in entries["variants"].items():
            with self.subTest(sensor=ident):
                sim = json.loads((LIBRARY / "sim" / f"{ident}.json").read_text(encoding="utf-8"))
                self.assertEqual(simulation.FORMAT, sim["format"])
                self.assertEqual((ident, variant["part"], variant["build_id"]), (sim["id"], sim["part"], sim["build_id"]))
                self.assertEqual((variant["rows"], variant["columns"], variant["taxels"]), (sim["rows"], sim["cols"], sim["taxels"]))

    def test_two_files_are_what_the_engine_builds_now(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        import library_sim

        entries = json.loads((LIBRARY / "entries.json").read_text(encoding="utf-8"))
        parts = json.loads((LIBRARY / "parts.json").read_text(encoding="utf-8"))["parts"]
        for ident in ("seeed-rebot-2mm", "robotiq-2f-85-1mm"):
            with self.subTest(sensor=ident):
                text = library_sim.document(ident, entries["variants"][ident], parts)
                self.assertEqual(text, (LIBRARY / "sim" / f"{ident}.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
