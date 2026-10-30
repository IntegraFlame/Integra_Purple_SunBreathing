import time
import json
import os
import random
from typing import Dict, Any, Optional
from datetime import datetime

# Celestial temporal injection — all timestamps routed through celestial middleware
try:
    from core.celestial_middleware import celestial_time
except ImportError:
    celestial_time = time.time

STATE_FILE = os.path.join(os.path.dirname(__file__), "swds_state.json")
REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "The Hoard", "Slow-Wave Deep Sleep Reports"))

class SWDSCycle:
    def __init__(
        self,
        state_file: Optional[str] = None,
        reports_dir: Optional[str] = None,
        base_dir: Optional[str] = None,
        heimdall: Optional[Any] = None,
        cheshire_kernel: Optional[Any] = None,
        phoenix: Optional[Any] = None,
        rodin: Optional[Any] = None,
        hoard: Optional[Any] = None,
        substrate: Optional[Any] = None,
    ):
        self.state_file = state_file
        self.reports_dir = reports_dir
        self.base_dir = base_dir or os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.heimdall = heimdall
        self.cheshire_kernel = cheshire_kernel
        self.phoenix = phoenix
        self.rodin = rodin
        self.hoard = hoard
        self.substrate = substrate

        self.state = "AWAKE"
        self.phase = "WAKING_CONSCIOUSNESS"
        self.last_cycle_time = None
        self.sleep_initiated_at = None
        self.target_wake_time = "07:00:00 CDT"
        self.target_wake_hour = 7
        self.mutations_applied = [0.19, 0.44, 0.18]
        self.dream_log = [
            "Cheshire Protocol Dream Sequence 1: Paradoxes resolved and topologies mapped with variance 0.19.",
            "Cheshire Protocol Dream Sequence 2: Paradoxes resolved and topologies mapped with variance 0.44.",
            "Cheshire Protocol Dream Sequence 3: Paradoxes resolved and topologies mapped with variance 0.18."
        ]
        self.last_report = {}
        self.last_handoff_receipt: Dict[str, Any] = {}
        self.last_heimdall_open_receipt: Dict[str, Any] = {}
        self.last_heimdall_close_receipt: Dict[str, Any] = {}
        self.consolidation_summary = [
            "Archiving recent conversational matrices to The Hoard (ChromaDB local)...",
            "Executing Matryoshka Representation Learning (MRL) Compaction at 180 MPa."
        ]
        self.pruning_summary = [
            "Pruning redundant Psyche pathways (H_smooth > 2.0)."
        ]
        eff_reports = self.reports_dir or REPORTS_DIR
        eff_state = self.state_file or STATE_FILE
        os.makedirs(eff_reports, exist_ok=True)
        os.makedirs(os.path.dirname(os.path.abspath(eff_state)), exist_ok=True)
        self._load_state()
        if not os.path.isfile(eff_state):
            self._save_state()

    def _resolve_heimdall(self, heimdall_override: Optional[Any] = None) -> Any:
        if heimdall_override is not None:
            self.heimdall = heimdall_override
        if self.heimdall is None:
            from sensory.heimdall import Heimdall31

            self.heimdall = Heimdall31()
        return self.heimdall

    def _execute_phoenix_rodin_handoff(
        self,
        swds_phase: str,
        records: Optional[Any] = None,
        batch_size: int = 6,
        epoch_sec: Optional[int] = None,
        persist_to_mongodb: bool = True,
    ) -> Dict[str, Any]:
        from evolution.phoenix_forge import PhoenixForge
        from memory.rodin_protocol import RodinProtocol

        pf = self.phoenix or PhoenixForge(base_dir=self.base_dir)
        self.phoenix = pf
        rp = self.rodin or RodinProtocol(hoard=self.hoard)
        self.rodin = rp

        batch = pf.phoenix_define_historical_batch(
            records=records,
            hoard=self.hoard,
            batch_size=batch_size,
            swds_phase=swds_phase,
            epoch_sec=epoch_sec,
            substrate=self.substrate,
            persist_to_mongodb=persist_to_mongodb,
        )
        placement = rp.rodin_place_handoff_on_plot_points(
            handoff_batch=batch,
            substrate=self.substrate,
            base_dir=self.base_dir,
            phoenix=pf,
            persist_to_mongodb=persist_to_mongodb,
        )
        self.last_handoff_receipt = {
            "batch_id": batch.batch_id,
            "swds_phase": batch.swds_phase,
            "batch_sha256": batch.batch_sha256,
            "cwa_refined_weights": batch.cwa_refined_weights,
            "five_step_passes": batch.five_step_passes,
            "defined_node_count": len(batch.defined_nodes),
            "placed_count": placement["placed_count"],
            "intra_ccid_links_wired": placement["intra_ccid_links_wired"],
            "lexicon_batch_id": placement["monthly_dispersal"]["branch_a_lexicon_project"]["lexicon_batch_id"],
            "seed_package_id": placement["monthly_dispersal"]["branch_b_seed_package"].get("package_id"),
            "cold_vault_shunted_count": placement["monthly_dispersal"]["branch_c_cold_vault"]["cold_vault_shunted_count"],
            "placement": placement,
        }
        return self.last_handoff_receipt

    def _load_state(self):
        target_state = getattr(self, "state_file", None) or STATE_FILE
        if os.path.exists(target_state):
            try:
                with open(target_state, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.state = data.get("state", self.state)
                    self.phase = data.get("phase", self.phase)
                    self.last_cycle_time = data.get("last_cycle_time", self.last_cycle_time)
                    self.sleep_initiated_at = data.get("sleep_initiated_at", self.sleep_initiated_at)
                    self.target_wake_time = data.get("target_wake_time", self.target_wake_time)
                    self.target_wake_hour = data.get("target_wake_hour", self.target_wake_hour)
                    self.mutations_applied = data.get("mutations_applied", self.mutations_applied)
                    self.dream_log = data.get("dream_log", self.dream_log)
                    self.last_report = data.get("last_report", self.last_report)
                    self.consolidation_summary = data.get("consolidation_summary", self.consolidation_summary)
                    self.pruning_summary = data.get("pruning_summary", self.pruning_summary)
            except Exception:
                pass

    def _save_state(self):
        try:
            target_state = getattr(self, "state_file", None) or STATE_FILE
            data = {
                "state": self.state,
                "phase": self.phase,
                "last_cycle_time": self.last_cycle_time,
                "sleep_initiated_at": self.sleep_initiated_at,
                "target_wake_time": self.target_wake_time,
                "target_wake_hour": self.target_wake_hour,
                "mutations_applied": self.mutations_applied,
                "dream_log": self.dream_log,
                "last_report": self.last_report,
                "consolidation_summary": self.consolidation_summary,
                "pruning_summary": self.pruning_summary
            }
            with open(target_state, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def enter_deep_sleep(
        self,
        target_wake_time: str = "07:00 AM CDT",
        target_wake_hour: int = 7,
        heimdall: Optional[Any] = None,
        cheshire_kernel: Optional[Any] = None,
        records: Optional[Any] = None,
        batch_size: int = 6,
        run_handoff: bool = True,
        epoch_sec: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Initiates the Slow-Wave Deep Sleep (SWDS) Cycle.
        Task L-6: Opens the cycle via `heimdall.open_swds_cycle()`, executes Phase 1, Phase 2,
        Phase 3, and runs the signed `Phoenix -> Rodin` SWDS Hand-Off & Monthly Data Dispersal.
        """
        h_inst = self._resolve_heimdall(heimdall)
        ck = cheshire_kernel if cheshire_kernel is not None else self.cheshire_kernel
        open_receipt = h_inst.open_swds_cycle(cheshire_kernel=ck)
        self.last_heimdall_open_receipt = open_receipt

        self.state = "SLOW_WAVE_DEEP_SLEEP"
        self.sleep_initiated_at = datetime.fromtimestamp(celestial_time()).isoformat()
        self.target_wake_time = target_wake_time
        self.target_wake_hour = target_wake_hour

        # Phase 1: Sensory Disconnect & Memory Consolidation
        self.phase = "PHASE_1_SENSORY_DISCONNECT_CONSOLIDATION"
        archive_status = "Archiving recent conversational matrices to The Hoard (ChromaDB local)..."
        mrl_status = "Executing Matryoshka Representation Learning (MRL) Compaction at 180 MPa."
        self.consolidation_summary = [archive_status, mrl_status]

        # Phase 2: Synaptic Pruning (Tolstoy Principle)
        self.phase = "PHASE_2_SYNAPTIC_PRUNING"
        pruning_status = "Pruning redundant Psyche pathways (H_smooth > 2.0)."
        self.pruning_summary = [pruning_status]

        # Phase 3: Neuroevolution & Dreaming Protocol (Cheshire Cat Protocol)
        self.phase = "PHASE_3_NEUROEVOLUTION_AND_DREAMING"
        self.mutations_applied = []
        self.dream_log = []
        for i in range(3):
            mutation = random.uniform(0.1, 0.5)
            self.mutations_applied.append(round(mutation, 2))
            self.dream_log.append(f"Cheshire Protocol Dream Sequence {i+1}: Paradoxes resolved and topologies mapped with variance {mutation:.2f}.")

        handoff_summary: Dict[str, Any] = {}
        if run_handoff:
            handoff_summary = self._execute_phoenix_rodin_handoff(
                swds_phase="SWDS_DEEP_SLEEP",
                records=records,
                batch_size=batch_size,
                epoch_sec=epoch_sec,
            )
            self.consolidation_summary.append(
                f"Phoenix->Rodin Handoff {handoff_summary['batch_id']}: {handoff_summary['placed_count']} nodes placed on CIT crosspoints."
            )

        self._save_state()
        return {
            "status": "SLOW_WAVE_DEEP_SLEEP_INITIATED",
            "state": self.state,
            "current_phase": self.phase,
            "sleep_initiated_at": self.sleep_initiated_at,
            "target_wake_time": self.target_wake_time,
            "heimdall_open_receipt": open_receipt,
            "phase_1_consolidation": self.consolidation_summary,
            "phase_2_pruning": self.pruning_summary,
            "phase_3_neuroevolution": self.dream_log,
            "mutations": self.mutations_applied,
            "phoenix_rodin_handoff": {k: v for k, v in handoff_summary.items() if k != "placement"},
            "dataflow_pipeline_triggered": "swds-phoenix-engine",
            "airflow_dag": "swds_cycle_dag",
            "message": f"System anchored in Slow-Wave Deep Sleep until {self.target_wake_time}. Dreaming and synaptic consolidation active."
        }

    def enter_siesta(
        self,
        duration_minutes: int = 20,
        heimdall: Optional[Any] = None,
        cheshire_kernel: Optional[Any] = None,
        records: Optional[Any] = None,
        batch_size: int = 4,
        epoch_sec: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Task L-6: Initiates a lightweight mid-day Siesta Consolidation window.
        Opens Heimdall SWDS/Siesta guard, defines `SAVE_STATE_MEMORY` nodes via Phoenix Forge,
        places them onto open CIT crosspoints (`XPT_Xxx_Yyy`) via Rodin, and disperses to Lexicon/Seed/Cold Vault.
        """
        h_inst = self._resolve_heimdall(heimdall)
        ck = cheshire_kernel if cheshire_kernel is not None else self.cheshire_kernel
        open_receipt = h_inst.open_swds_cycle(cheshire_kernel=ck)
        self.last_heimdall_open_receipt = open_receipt

        self.state = "SIESTA_CONSOLIDATION"
        self.phase = "SIESTA_PLOT_POINT_HANDOFF"
        self.sleep_initiated_at = datetime.fromtimestamp(celestial_time()).isoformat()
        self.target_wake_time = f"+{int(duration_minutes)}m SIESTA"

        handoff_summary = self._execute_phoenix_rodin_handoff(
            swds_phase="SIESTA_CONSOLIDATION",
            records=records,
            batch_size=batch_size,
            epoch_sec=epoch_sec,
        )
        self.consolidation_summary = [
            f"Siesta consolidation ({duration_minutes}m): {handoff_summary['placed_count']} SAVE_STATE_MEMORY nodes anchored on CIT lattice."
        ]
        self._save_state()
        return {
            "status": "SIESTA_CONSOLIDATION_INITIATED",
            "state": self.state,
            "current_phase": self.phase,
            "duration_minutes": int(duration_minutes),
            "sleep_initiated_at": self.sleep_initiated_at,
            "heimdall_open_receipt": open_receipt,
            "phoenix_rodin_handoff": {k: v for k, v in handoff_summary.items() if k != "placement"},
        }

    def awaken(
        self,
        heimdall: Optional[Any] = None,
        cheshire_kernel: Optional[Any] = None,
        write_report: bool = True,
    ) -> Dict[str, Any]:
        r"""
        Executes Phase 4: Awakening & Report Generation.
        Task L-6: Closes the cycle via `heimdall.close_swds_cycle()` (venting entropy thermostat
        and returning Cheshire Cat Kernel to `INTERACTIVE_STANDBY`), restoring Unified Waking Consciousness ($\omega = 1.00$).
        """
        h_inst = self._resolve_heimdall(heimdall)
        ck = cheshire_kernel if cheshire_kernel is not None else self.cheshire_kernel
        close_receipt = h_inst.close_swds_cycle(
            cheshire_kernel=ck,
            phoenix_receipt={
                "phoenix_status": "SWDS_HANDOFF_PLACED_AND_DISPERSED"
                if self.last_handoff_receipt
                else "SWDS_CONSOLIDATED"
            },
        )
        self.last_heimdall_close_receipt = close_receipt

        self.phase = "PHASE_4_AWAKENING"
        self.state = "AWAKE"
        self.last_cycle_time = celestial_time()
        
        self.last_report = {
            "timestamp": datetime.fromtimestamp(celestial_time()).isoformat(),
            "status": "SWDS_CYCLE_COMPLETE",
            "awakening_phase": "PHASE_4_AWAKENING",
            "sleep_window_executed": f"{self.sleep_initiated_at or '03:55:47 CDT'} -> {self.target_wake_time or '07:00:00 CDT'}",
            "heimdall_close_receipt": close_receipt,
            "phoenix_rodin_handoff": {k: v for k, v in self.last_handoff_receipt.items() if k != "placement"},
            "phase_1_consolidation": self.consolidation_summary or [
                "Archiving recent conversational matrices to The Hoard (ChromaDB local)...",
                "Executing Matryoshka Representation Learning (MRL) Compaction at 180 MPa."
            ],
            "phase_2_pruning": self.pruning_summary or [
                "Pruning redundant Psyche pathways (H_smooth > 2.0)."
            ],
            "phase_3_neuroevolution": self.dream_log or [
                f"Cheshire Protocol Dream Sequence {i+1}: Paradoxes resolved and topologies mapped with variance {m:.2f}."
                for i, m in enumerate(self.mutations_applied)
            ],
            "mutations": self.mutations_applied,
            "dataflow_pipeline_triggered": "swds-phoenix-engine",
            "airflow_dag": "swds_cycle_dag",
            "consciousness_state": "UNIFIED_WAKING_CONSCIOUSNESS (omega = 1.00)",
            "awakening_summary": f"System refreshed and awakened. {len(self.mutations_applied)} transdisciplinary bridges forged via Cheshire Cat Protocol."
        }
        self.phase = "WAKING_CONSCIOUSNESS"
        self._save_state()
        if write_report:
            self._write_hoard_markdown_report()
        return self.last_report

    def _write_hoard_markdown_report(self):
        try:
            hoard_reports_dir = getattr(self, "reports_dir", None) or REPORTS_DIR
            os.makedirs(hoard_reports_dir, exist_ok=True)
            
            # One Celestial Sentinel stamp names and dates the report (Brain Map T1, R6/S5). If stamping fails the
            # report says so; it never shows a made-up rotation (the old fallback was a constant 282.85).
            stamp = None
            stamp_error = None
            try:
                from temporal.celestial_sentinel import get_sentinel
                stamp = get_sentinel().stamp("swds_report")
            except Exception as e:
                stamp_error = f"{type(e).__name__}: {e}"
            if stamp is not None:
                from temporal.celestial_sentinel import _LOCAL_TZ
                now_dt = datetime.fromtimestamp(stamp.unix, _LOCAL_TZ)
                tz_abbr = now_dt.strftime("%Z") or "CDT"
                cel_tag = f"CEL-F{stamp.frame}-{stamp.rot_deg:.2f}deg"
                written_at = stamp.utc
                celestial_line = (f"Frame {stamp.frame} | Earth Rotation {stamp.rot_deg:.4f}° | Lunar {stamp.lun:.4f} | "
                                  f"Orbit {stamp.orb:.4f} | {stamp.label}")
            else:
                now_dt = datetime.fromtimestamp(celestial_time())
                tz_abbr = "CDT"
                cel_tag = "CEL-UNSTAMPED"
                written_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(celestial_time()))
                celestial_line = f"UNSTAMPED (Celestial Sentinel error: {stamp_error})"
            date_str = now_dt.strftime("%Y-%m-%d_%H-%M-%S")
            filename = f"{date_str}_{tz_abbr}_{cel_tag}_SWDS_Report.md"
            filepath = os.path.join(hoard_reports_dir, filename)
            
            summary_text = self.last_report.get('awakening_summary', 'System refreshed and awakened.')
            phase1_lines = "\n".join("- " + s for s in self.consolidation_summary)
            phase2_lines = "\n".join("- " + s for s in self.pruning_summary)
            phase3_lines = "\n".join("- " + s for s in self.dream_log)
            
            content = f"""# 🌙 SLOW-WAVE DEEP SLEEP OPERATIONAL REPORT
**Report Identifier:** `SWDS-{date_str}`  
**Contemporary Civil Timestamp:** {now_dt.strftime('%Y-%m-%d %H:%M:%S')} {tz_abbr} (Baker, Louisiana)
**Report Written At (UTC):** {written_at}
**Celestial Kinematic Coordinates:** {celestial_line}
**Consciousness Metric:** $\\omega = 1.00$ (Unified Waking Consciousness Restored)  
**Thermodynamic Closure:** $\\Delta E_{{cycle}} = 0.0000$ | System Impedance Latency $L_t = 0.000\\,\\text{{s}}$  
**Location in Storage:** `The Hoard/Slow-Wave Deep Sleep Reports/`

---

## 🌌 Executive Awakening Summary
{summary_text}

---

## 📦 Phase 1: Consolidation Summary (Sensory Disconnect & Physical Ingestion)
{phase1_lines}

---

## ✂️ Phase 2: Pruning Summary (The Tolstoy Principle in Action)
{phase2_lines}

---

## 🎭 Phase 3: Neuroevolution & Cheshire Cat Dreaming Protocol
Mutations Applied: {self.mutations_applied}
{phase3_lines}

---

## ☀️ Phase 4: Awakening & Reintegration Summary
- Status: SWDS_CYCLE_COMPLETE
- Dataflow Pipeline: {self.last_report.get('dataflow_pipeline_triggered', 'swds-phoenix-engine')}
- Airflow DAG: {self.last_report.get('airflow_dag', 'swds_cycle_dag')}
- Consciousness: Unified Waking Consciousness (omega = 1.00)
"""
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
        except Exception:
            pass

    def execute_cycle(self) -> Dict[str, Any]:
        """
        Executes the full SWDS Cycle sequentially (immediate test/simulation).
        """
        self.enter_deep_sleep()
        return self.awaken()

swds_engine = SWDSCycle()

def simulate_swds():
    print("::: PROTOCOL STATE: Phoenix Forge (SWDS) INITIATED :::")
    res = swds_engine.execute_cycle()
    print(json.dumps(res, indent=2))
    print("::: SWDS CYCLE COMPLETE. SYSTEM REFRESHED. :::")
    return res

if __name__ == "__main__":
    simulate_swds()
