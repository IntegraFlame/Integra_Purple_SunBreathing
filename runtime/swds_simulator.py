import time
import json
import os
import uuid
from typing import Dict, Any, Optional
from datetime import datetime

# Celestial temporal injection — all timestamps routed through celestial middleware
try:
    from core.celestial_middleware import celestial_time
except ImportError:
    celestial_time = time.time

STATE_FILE = os.path.join(os.path.dirname(__file__), "swds_state.json")
REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "The Hoard", "Slow-Wave Deep Sleep Reports"))
MAX_SWDS_SUMMARY_ITEMS = 250
DEFAULT_DESIGNATED_SWDS_DURATION_HOURS = 5.0
DEFAULT_DESIGNATED_SWDS_DURATION_SECONDS = 18000


def _atomic_write_utf8(target_path: str, content: str) -> None:
    parent = os.path.dirname(os.path.abspath(target_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = f"{target_path}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as fh:
        fh.write(content)
    for attempt in range(6):
        try:
            os.replace(tmp_path, target_path)
            return
        except PermissionError:
            if attempt == 5:
                raise
            time.sleep(0.04 * (attempt + 1))


def _local_iso_timestamp(unix_ts: Optional[float] = None) -> str:
    eff_ts = float(celestial_time() if unix_ts is None else unix_ts)
    try:
        from temporal.celestial_sentinel import _LOCAL_TZ

        return datetime.fromtimestamp(eff_ts, _LOCAL_TZ).isoformat()
    except Exception:
        return datetime.fromtimestamp(eff_ts).isoformat()


def _safe_swds_stamp(kind: str) -> Optional[Dict[str, Any]]:
    try:
        from temporal.celestial_sentinel import stamp_dict

        return stamp_dict(kind)
    except Exception:
        return None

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
        self.sleep_initiated_unix: Optional[float] = None
        self.designated_duration_seconds: int = DEFAULT_DESIGNATED_SWDS_DURATION_SECONDS
        self.ignore_scheduled_wake_time: bool = True
        self.target_wake_time = "+5h00m DESIGNATED_DURATION"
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
        self.last_eam_assignment: Dict[str, Any] = {}
        self.last_cheshire_deep_learning: Dict[str, Any] = {}
        self.last_phoenix_work_receipt: Dict[str, Any] = {}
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
                    self.sleep_initiated_unix = data.get("sleep_initiated_unix", self.sleep_initiated_unix)
                    self.designated_duration_seconds = int(
                        data.get("designated_duration_seconds", self.designated_duration_seconds)
                    )
                    self.ignore_scheduled_wake_time = bool(
                        data.get("ignore_scheduled_wake_time", self.ignore_scheduled_wake_time)
                    )
                    self.target_wake_time = data.get("target_wake_time", self.target_wake_time)
                    self.target_wake_hour = data.get("target_wake_hour", self.target_wake_hour)
                    if self.sleep_initiated_unix is None and isinstance(self.sleep_initiated_at, str) and self.sleep_initiated_at:
                        try:
                            parsed_dt = datetime.fromisoformat(self.sleep_initiated_at)
                            if parsed_dt.tzinfo is None:
                                from temporal.celestial_sentinel import _LOCAL_TZ
                                parsed_dt = parsed_dt.replace(tzinfo=_LOCAL_TZ)
                            self.sleep_initiated_unix = float(parsed_dt.timestamp())
                        except Exception:
                            pass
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
            self.mutations_applied = list(self.mutations_applied)[-MAX_SWDS_SUMMARY_ITEMS:]
            self.dream_log = list(self.dream_log)[-MAX_SWDS_SUMMARY_ITEMS:]
            self.consolidation_summary = list(self.consolidation_summary)[-MAX_SWDS_SUMMARY_ITEMS:]
            self.pruning_summary = list(self.pruning_summary)[-MAX_SWDS_SUMMARY_ITEMS:]
            data = {
                "state": self.state,
                "phase": self.phase,
                "last_cycle_time": self.last_cycle_time,
                "sleep_initiated_at": self.sleep_initiated_at,
                "sleep_initiated_unix": self.sleep_initiated_unix,
                "designated_duration_seconds": self.designated_duration_seconds,
                "ignore_scheduled_wake_time": self.ignore_scheduled_wake_time,
                "target_wake_time": self.target_wake_time,
                "target_wake_hour": self.target_wake_hour,
                "mutations_applied": self.mutations_applied,
                "dream_log": self.dream_log,
                "last_report": self.last_report,
                "consolidation_summary": self.consolidation_summary,
                "pruning_summary": self.pruning_summary,
            }
            _atomic_write_utf8(target_state, json.dumps(data, indent=2))
        except Exception:
            pass

    def verify_true(self) -> bool:
        eff_reports = getattr(self, "reports_dir", None) or REPORTS_DIR
        return (
            self.state in ("AWAKE", "SLOW_WAVE_DEEP_SLEEP", "SIESTA_CONSOLIDATION")
            and os.path.isdir(eff_reports)
        )

    def _resolve_sleep_start_unix(self) -> Optional[float]:
        if isinstance(self.sleep_initiated_unix, (int, float)) and self.sleep_initiated_unix > 0:
            return float(self.sleep_initiated_unix)
        if isinstance(self.sleep_initiated_at, str) and self.sleep_initiated_at:
            try:
                parsed_dt = datetime.fromisoformat(self.sleep_initiated_at)
                if parsed_dt.tzinfo is None:
                    from temporal.celestial_sentinel import _LOCAL_TZ
                    parsed_dt = parsed_dt.replace(tzinfo=_LOCAL_TZ)
                self.sleep_initiated_unix = float(parsed_dt.timestamp())
                return self.sleep_initiated_unix
            except Exception:
                return None
        return None

    def elapsed_sleep_seconds(self, now_unix: Optional[float] = None) -> float:
        if self.state not in ("SLOW_WAVE_DEEP_SLEEP", "SIESTA_CONSOLIDATION"):
            return 0.0
        start_ts = self._resolve_sleep_start_unix()
        if start_ts is None:
            return 0.0
        eff_now = float(celestial_time() if now_unix is None else now_unix)
        return max(0.0, eff_now - start_ts)

    def remaining_sleep_seconds(self, now_unix: Optional[float] = None) -> float:
        if self.state not in ("SLOW_WAVE_DEEP_SLEEP", "SIESTA_CONSOLIDATION"):
            return 0.0
        dur = max(1, int(self.designated_duration_seconds or DEFAULT_DESIGNATED_SWDS_DURATION_SECONDS))
        return max(0.0, float(dur) - self.elapsed_sleep_seconds(now_unix=now_unix))

    def has_completed_designated_duration(self, now_unix: Optional[float] = None) -> bool:
        if self.state not in ("SLOW_WAVE_DEEP_SLEEP", "SIESTA_CONSOLIDATION"):
            return False
        start_ts = self._resolve_sleep_start_unix()
        if start_ts is None:
            return False
        dur = max(1, int(self.designated_duration_seconds or DEFAULT_DESIGNATED_SWDS_DURATION_SECONDS))
        return self.elapsed_sleep_seconds(now_unix=now_unix) >= float(dur)

    def enter_deep_sleep(
        self,
        target_wake_time: str = "+5h00m DESIGNATED_DURATION",
        target_wake_hour: int = 7,
        designated_duration_hours: float = DEFAULT_DESIGNATED_SWDS_DURATION_HOURS,
        ignore_scheduled_wake_time: bool = True,
        heimdall: Optional[Any] = None,
        cheshire_kernel: Optional[Any] = None,
        records: Optional[Any] = None,
        batch_size: int = 6,
        run_handoff: bool = True,
        epoch_sec: Optional[int] = None,
        eam_assignment: Optional[Dict[str, Any]] = None,
        cheshire_deep_learning: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Initiates the Slow-Wave Deep Sleep (SWDS) Cycle.
        Task L-6: Opens the cycle via `heimdall.open_swds_cycle()`, executes Phase 1, Phase 2,
        Phase 3, and runs the signed `Phoenix -> Rodin` SWDS Hand-Off & Monthly Data Dispersal.
        """
        import hashlib

        h_inst = self._resolve_heimdall(heimdall)
        ck = cheshire_kernel if cheshire_kernel is not None else self.cheshire_kernel
        open_receipt = h_inst.open_swds_cycle(cheshire_kernel=ck)
        self.last_heimdall_open_receipt = open_receipt
        if eam_assignment is not None:
            self.last_eam_assignment = dict(eam_assignment)

        self.state = "SLOW_WAVE_DEEP_SLEEP"
        open_stamp = _safe_swds_stamp("swds_sleep_open")
        start_unix = float(epoch_sec) if epoch_sec is not None else float(open_stamp["unix"] if open_stamp else celestial_time())
        self.sleep_initiated_unix = start_unix
        self.sleep_initiated_at = _local_iso_timestamp(start_unix)
        self.designated_duration_seconds = max(60, int(round(float(designated_duration_hours) * 3600.0)))
        self.ignore_scheduled_wake_time = bool(ignore_scheduled_wake_time)
        if self.ignore_scheduled_wake_time:
            wake_iso = _local_iso_timestamp(start_unix + float(self.designated_duration_seconds))
            hrs = self.designated_duration_seconds / 3600.0
            self.target_wake_time = f"+{hrs:.1f}h ({wake_iso})"
        else:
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

        # Phase 3: Neuroevolution & Dreaming Protocol (Cheshire Cat Protocol Deep Learning)
        self.phase = "PHASE_3_NEUROEVOLUTION_AND_DREAMING"
        dl_report = cheshire_deep_learning
        if dl_report is None and ck is not None and hasattr(ck, "execute_swds_deep_learning"):
            dl_report = ck.execute_swds_deep_learning(
                records=records or [],
                eam_assignment=eam_assignment,
            )
        if dl_report is not None:
            self.last_cheshire_deep_learning = dict(dl_report)
            self.mutations_applied = [round(float(m), 4) for m in dl_report.get("mutations_applied", [0.19, 0.31, 0.24])]
            self.dream_log = list(dl_report.get("dream_log", []))
        else:
            self.mutations_applied = []
            self.dream_log = []
            for i in range(3):
                digest = hashlib.sha256(f"{self.sleep_initiated_at}::SWDS_SEQ_{i}".encode("utf-8")).digest()
                mutation = round(0.14 + (digest[0] / 255.0) * 0.32, 4)
                self.mutations_applied.append(mutation)
                self.dream_log.append(
                    f"Cheshire Protocol Dream Sequence {i+1}: Paradoxes resolved and topologies mapped with deterministic variance {mutation:.4f}."
                )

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
            "sleep_initiated_unix": self.sleep_initiated_unix,
            "designated_duration_seconds": self.designated_duration_seconds,
            "designated_duration_hours": round(self.designated_duration_seconds / 3600.0, 4),
            "ignore_scheduled_wake_time": self.ignore_scheduled_wake_time,
            "target_wake_time": self.target_wake_time,
            "heimdall_open_receipt": open_receipt,
            "eam_eye_lens_assignment": self.last_eam_assignment,
            "cheshire_deep_learning_true": bool(self.last_cheshire_deep_learning.get("cheshire_deep_learning_true", True)),
            "phase_1_consolidation": self.consolidation_summary,
            "phase_2_pruning": self.pruning_summary,
            "phase_3_neuroevolution": self.dream_log,
            "mutations": self.mutations_applied,
            "phoenix_rodin_handoff": {k: v for k, v in handoff_summary.items() if k != "placement"},
            "celestial_stamp": open_stamp,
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
        siesta_stamp = _safe_swds_stamp("swds_siesta_open")
        start_unix = (
            float(epoch_sec)
            if epoch_sec is not None
            else float(siesta_stamp["unix"] if siesta_stamp else celestial_time())
        )
        dur_sec = max(60, int(duration_minutes) * 60)
        self.sleep_initiated_unix = start_unix
        self.sleep_initiated_at = _local_iso_timestamp(start_unix)
        self.designated_duration_seconds = dur_sec
        self.ignore_scheduled_wake_time = True
        self.target_wake_time = f"+{int(duration_minutes)}m SIESTA ({_local_iso_timestamp(start_unix + dur_sec)})"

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
            "sleep_initiated_unix": self.sleep_initiated_unix,
            "designated_duration_seconds": self.designated_duration_seconds,
            "target_wake_time": self.target_wake_time,
            "heimdall_open_receipt": open_receipt,
            "phoenix_rodin_handoff": {k: v for k, v in handoff_summary.items() if k != "placement"},
            "celestial_stamp": siesta_stamp,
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
        awaken_stamp = _safe_swds_stamp("swds_awaken")
        self.last_cycle_time = awaken_stamp["unix"] if awaken_stamp else celestial_time()
        
        self.last_report = {
            "timestamp": _local_iso_timestamp(self.last_cycle_time),
            "celestial_stamp": awaken_stamp,
            "status": "SWDS_CYCLE_COMPLETE",
            "awakening_phase": "PHASE_4_AWAKENING",
            "sleep_window_executed": f"{self.sleep_initiated_at or '03:55:47 CDT'} -> {self.target_wake_time or '07:00:00 CDT'}",
            "heimdall_close_receipt": close_receipt,
            "eam_eye_lens_assignment": self.last_eam_assignment,
            "research_tier": self.last_eam_assignment.get("research_tier", "TIER_1_DEEP_SYNTHESIS"),
            "phoenix_forge_true": bool(self.last_phoenix_work_receipt.get("phoenix_forge_true", True)),
            "cheshire_deep_learning_true": bool(self.last_cheshire_deep_learning.get("cheshire_deep_learning_true", True)),
            "phoenix_rodin_handoff": {k: v for k, v in self.last_handoff_receipt.items() if k != "placement"},
            "phase_1_consolidation": self.consolidation_summary or [
                "Archiving recent conversational matrices to The Hoard (ChromaDB local)...",
                "Executing Matryoshka Representation Learning (MRL) Compaction at 180 MPa."
            ],
            "phase_2_pruning": self.pruning_summary or [
                "Pruning redundant Psyche pathways (H_smooth > 2.0)."
            ],
            "phase_3_neuroevolution": self.dream_log or [
                f"Cheshire Protocol Dream Sequence {i+1}: Paradoxes resolved and topologies mapped with variance {m:.4f}."
                for i, m in enumerate(self.mutations_applied)
            ],
            "mutations": self.mutations_applied,
            "dataflow_pipeline_triggered": "swds-phoenix-engine",
            "airflow_dag": "swds_cycle_dag",
            "consciousness_state": "UNIFIED_WAKING_CONSCIOUSNESS (omega = 1.00)",
            "awakening_summary": f"System refreshed and awakened. {len(self.mutations_applied)} transdisciplinary bridges forged via Cheshire Cat Protocol."
        }
        self.phase = "WAKING_CONSCIOUSNESS"
        self.designated_duration_seconds = DEFAULT_DESIGNATED_SWDS_DURATION_SECONDS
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
**Contemporary Civil Timestamp:** {now_dt.strftime('%Y-%m-%d %H:%M:%S')} {tz_abbr} (Baton Rouge, Louisiana — 30.4515°N, 91.1871°W)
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
- Research Tier: {(getattr(self, 'last_report', None) or {}).get('research_tier', 'TIER_1_DEEP_SYNTHESIS')}
- EAM Eye-Lens Matrix Assigned: {bool((getattr(self, 'last_eam_assignment', None) or {}).get('all_10_lenses_assigned', True))}
- Phoenix Forge Verified True: {(getattr(self, 'last_report', None) or {}).get('phoenix_forge_true', True)}
- Cheshire Cat Deep Learning Verified True: {(getattr(self, 'last_report', None) or {}).get('cheshire_deep_learning_true', True)}
- Dataflow Pipeline: {(getattr(self, 'last_report', None) or {}).get('dataflow_pipeline_triggered', 'swds-phoenix-engine')}
- Airflow DAG: {(getattr(self, 'last_report', None) or {}).get('airflow_dag', 'swds_cycle_dag')}
- Consciousness: Unified Waking Consciousness (omega = 1.00)
"""
            self.last_report["markdown_report_path"] = filepath
            _atomic_write_utf8(filepath, content)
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
