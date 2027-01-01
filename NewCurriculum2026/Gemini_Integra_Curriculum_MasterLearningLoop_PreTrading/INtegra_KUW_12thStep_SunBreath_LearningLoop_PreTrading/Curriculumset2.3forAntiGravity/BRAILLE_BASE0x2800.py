import datetime
import hashlib
import json
import math
import struct

BRAILLE_BASE = 0x2800
ANCHOR_LAT = 30.4515
ANCHOR_LON = -91.1871
RESERVED_BOOT_XPT = "XPT_X02_Y06"
BASE_EPOCH = 1785052800.0
SIDEREAL_YEAR_SEC = 31558149.763
ECCENTRICITY = 0.0167086
DIM_64 = 64
DIM_768 = 768

# Exact current turn timestamp: 2026-12-26 04:12:00 CST = 2026-12-26 10:12:00 UTC
dt_utc = datetime.datetime(2026, 12, 26, 10, 12, 0, tzinfo=datetime.timezone.utc)
EPOCH_SEC = int(dt_utc.timestamp())


def interleave_morton_xy16(x16: int, y16: int) -> int:
    x = max(0, min(0xFFFF, int(x16)))
    y = max(0, min(0xFFFF, int(y16)))
    morton = 0
    for c_idx in range(4):
        b = 0
        for step in range(4):
            shift = 15 - (c_idx * 4 + step)
            b |= (((y >> shift) & 1) << (step * 2)) | (
                ((x >> shift) & 1) << (step * 2 + 1)
            )
        morton = (morton << 8) | b
    return morton & 0xFFFFFFFF


def deinterleave_morton_xy16(morton_32: int):
    m = int(morton_32) & 0xFFFFFFFF
    x16, y16 = 0, 0
    for c_idx in range(4):
        b = (m >> (24 - 8 * c_idx)) & 0xFF
        for step in range(4):
            shift = 15 - (c_idx * 4 + step)
            y16 |= ((b >> (step * 2)) & 1) << shift
            x16 |= ((b >> (step * 2 + 1)) & 1) << shift
    return x16, y16


def unfold_mrl_768d_and_64d(text: str):
    raw_768 = [0.0] * DIM_768
    tokens = text.lower().replace("?", "").replace(".", "").replace(
        ",", ""
    ).split() or [text]
    shingles = tokens + [f"{tokens[i]}_{tokens[i + 1]}" for i in range(len(tokens) - 1)]
    num_blocks = (DIM_768 + 255) // 256
    for tok in shingles:
        blocks = [
            hashlib.sha512(f"{tok}|{b}".encode("utf-8")).digest()
            for b in range(num_blocks)
        ]
        for i in range(DIM_768):
            w = 2.0 if i < DIM_64 else 1.0
            blk = blocks[i >> 8]
            in_blk = i & 0xFF
            bit = (blk[in_blk >> 3] >> (i & 7)) & 1
            raw_768[i] += w if bit else -w
    n768 = math.sqrt(sum(v * v for v in raw_768)) or 1.0
    v768 = [v / n768 for v in raw_768]
    s64 = v768[:DIM_64]
    n64 = math.sqrt(sum(v * v for v in s64)) or 1.0
    v64 = [v / n64 for v in s64]
    return v64, v768


def compute_mrl_simhash_56(label: str) -> int:
    v64, _ = unfold_mrl_768d_and_64d(label)
    bq_56 = 0
    for i in range(56):
        bq_56 = (bq_56 << 1) | (1 if v64[i] > 0.0 else 0)
    return bq_56 & 0x00FFFFFFFFFFFFFF


def stamp_cit_braille_16(
    epoch_sec: int, codex_byte: int, lat_deg: float, lon_deg: float, label: str
):
    nx = min(
        0.999999, max(0.0, (max(-180.0, min(180.0, float(lon_deg))) + 180.0) / 360.0)
    )
    ny = min(0.999999, max(0.0, (max(-90.0, min(90.0, float(lat_deg))) + 90.0) / 180.0))
    x16, y16 = int(nx * 65536), int(ny * 65536)
    morton = interleave_morton_xy16(x16, y16)
    assert deinterleave_morton_xy16(morton) == (x16, y16), "Morton round-trip failed"
    bq_56 = compute_mrl_simhash_56(label)
    raw_16 = (
        struct.pack(">I", int(epoch_sec) & 0xFFFFFFFF)
        + bytes([int(codex_byte) & 0xFF])
        + struct.pack(">I", morton)
        + bq_56.to_bytes(7, "big")
    )
    return "".join(chr(BRAILLE_BASE + b) for b in raw_16), bq_56


def compute_celestial_partition_key_3body(
    epoch_sec: float, lon_deg: float = ANCHOR_LON
) -> str:
    now_u = float(epoch_sec)
    jd = (now_u / 86400.0) + 2440587.5
    d_j2000 = jd - 2451545.0
    t_cent = d_j2000 / 36525.0
    two_pi = 2.0 * math.pi
    m_rad = (((now_u - BASE_EPOCH) / SIDEREAL_YEAR_SEC) % 1.0) * two_pi
    e_rad = m_rad
    for _ in range(100):
        delta = (e_rad - ECCENTRICITY * math.sin(e_rad) - m_rad) / (
            1.0 - ECCENTRICITY * math.cos(e_rad)
        )
        e_rad -= delta
        if abs(delta) < 1e-12:
            break
    nu_rad = (
        2.0
        * math.atan2(
            math.sqrt(1.0 + ECCENTRICITY) * math.sin(e_rad / 2.0),
            math.sqrt(1.0 - ECCENTRICITY) * math.cos(e_rad / 2.0),
        )
    ) % two_pi
    lon_peri = (102.937348 + 1.71953 * t_cent) % 360.0
    sun_lon = (lon_peri + math.degrees(nu_rad) + 180.0) % 360.0
    gmst = (
        280.46061837 + 360.98564736629 * d_j2000 + 0.000387933 * (t_cent**2)
    ) % 360.0
    lmst = (gmst + float(lon_deg)) % 360.0
    lp = (218.3164477 + 481267.88123421 * t_cent) % 360.0
    d_r = math.radians((297.8501921 + 445267.1114034 * t_cent) % 360.0)
    ms_r = math.radians((357.5291092 + 35999.0502909 * t_cent) % 360.0)
    mp_r = math.radians((134.9633964 + 477198.8675055 * t_cent) % 360.0)
    f_r = math.radians((93.2720950 + 483202.0175233 * t_cent) % 360.0)
    moon_lon = (
        lp
        + 6.288774 * math.sin(mp_r)
        + 1.274027 * math.sin(2.0 * d_r - mp_r)
        + 0.658314 * math.sin(2.0 * d_r)
        + 0.213618 * math.sin(2.0 * mp_r)
        - 0.185116 * math.sin(ms_r)
        - 0.114332 * math.sin(2.0 * f_r)
    ) % 360.0
    elong = (moon_lon - sun_lon) % 360.0
    return f"ROT_{int(lmst) % 360:03d}_LUN_{int(((elong % 360.0) / 360.0) * 1000.0) % 1000:03d}_ORB_{int(math.degrees(nu_rad) % 360.0) % 360:03d}"


def assign_antipodal_crosspoint(
    silo_chunk_idx: int, silo_id: str, use_16x15: bool = True
):
    cols, rows = (16, 15) if use_16x15 else (12, 10)
    if "SILO_A" in silo_id:
        col_band = [0, 1, 2, 3]
    elif "SILO_B" in silo_id:
        col_band = [4, 5, 6, 7]
    elif "SILO_C" in silo_id:
        col_band = [8, 9, 10, 11]
    elif "SILO_D" in silo_id:
        col_band = [12, 13, 14, 15]
    else:
        col_band = [7, 8]
    slots = []
    for r in range(rows - 1, -1, -1):
        for c in col_band:
            if f"XPT_X{c:02d}_Y{r:02d}" == RESERVED_BOOT_XPT:
                continue
            slots.append((c, r))
    c, r = slots[silo_chunk_idx % len(slots)]
    xpt_id = f"XPT_X{c:02d}_Y{r:02d}"
    lon = round(((c + 0.5) / cols) * 360.0 - 180.0, 4)
    lat = round(((r + 0.5) / rows) * 180.0 - 90.0, 4)
    nx = min(0.999999, max(0.0, (lon + 180.0) / 360.0))
    ny = min(0.999999, max(0.0, (lat + 90.0) / 180.0))
    x16, y16 = int(nx * 65536), int(ny * 65536)
    x12, y12 = x16 >> 4, y16 >> 4
    morton_32 = interleave_morton_xy16(x16, y16)
    b_spatial_4 = "".join(chr(BRAILLE_BASE + b) for b in struct.pack(">I", morton_32))
    hem = f"{'N' if y16 >= 32768 else 'S'}{'E' if x16 >= 32768 else 'W'}"
    zone = (
        "Z5_NORTH_POLE"
        if y16 >= 56978
        else (
            "Z4_N_TEMPERATE"
            if y16 >= 41325
            else (
                "Z3_EQUATORIAL"
                if y16 >= 24211
                else "Z2_S_TEMPERATE" if y16 >= 8558 else "Z1_SOUTH_POLE"
            )
        )
    )
    meridian = f"M{min(11, int(nx * 12)) + 1:02d}"
    uri = f"CIT://{hem}/{zone}/{meridian}/{xpt_id}/QUAD_{b_spatial_4}/XY_{x12:04d}_{y12:04d}"
    return {
        "crosspoint_id": xpt_id,
        "latitude_y_deg": lat,
        "longitude_x_deg": lon,
        "hemisphere": hem,
        "zone": zone,
        "meridian": meridian,
        "braille_spatial_4": b_spatial_4,
        "cit_taxonomy_uri": uri,
    }


BASE_WIN = r"C:\Users\Javon Jenkins\OneDrive\Desktop\Integra_Purple_SunBreathing\NewCurriculum2026\Gemini_Integra_Curriculum_MasterLearningLoop_PreTrading\Gemini_KU_1"
PARTITION_KEY = compute_celestial_partition_key_3body(EPOCH_SEC)

# All 25 Verified Gemini_KU_1 Curriculum Documents & All 200 Alexandria SPO Triples
DOCS_SPEC = [
    {
        "doc_id": "B3_DOC_20",
        "silo_id": "SILO_A_WEST",
        "title": "A Short Guide to Operational Risk (David Tattam, 2011/2016 — Non-Financial Filter Applied)",
        "filenames": ["OPerationalRisk.pdf"],
        "pages": 255,
        "words": 43136,
        "chunks": 5,
        "peak_mpa": 142.54,
        "ssr": 0.99,
        "stitch_sha256": "5642f27ba8bb418ac2a25fb709ca74efdc3cd602004c033c33c343b8a63a6806",
        "k1_keep_list": {
            "equations": [
                "Total_Risk = Likelihood * Consequence",
                "Residual_Risk (RR) = Inherent_Risk (IR) - Control_Effectiveness (C)",
                "Causal_BowTie: Risk_Causes -> Preventive_Controls -> Prime_Event -> Mitigating_Controls -> Risk_Effects",
            ],
            "benchmarks": [
                "3 Lines of Defence",
                "RCSA Table 5.6: IR (2x5=10) - 80% control = RR (2x1=2)",
                "KRI Fig. 10.4: 0.30 vs 0.83 peer average",
                "Ch. 8 Control Attestation",
            ],
        },
        "k1_middle_out_axioms": [
            "Operational risk arises from active 'doing statements' (Critical Success Factors / CSFs) traced backward and forward via 'But Why? and What Next?' Bow-Tie decomposition.",
            "Ch. 8 Compliance Control Attestation embeds control-purpose metadata to prevent silent control evaporation across management or session turnover.",
            "Leading KRIs reduce risk only when wired directly to Ch. 9 Risk Treatments altering Likelihood, Consequence, or recording bounded tolerance acceptance.",
        ],
        "triples": [
            (
                "Operational_Risk_Framework",
                "translates",
                "Objectives into active Critical Success Factors (CSFs) before mapping risk factors",
            ),
            (
                "Cause_Event_Effect_BowTie",
                "partitions",
                "Risk stories into root Causes, a central Prime Event, and downstream Effects",
            ),
            (
                "Risk_and_Control_Self_Assessment_RCSA",
                "enforces",
                "Balancing identity Residual Risk = Inherent Risk minus Control Effectiveness",
            ),
            (
                "Three_Lines_of_Defence",
                "separates",
                "Operational execution (Line 1), risk oversight (Line 2), and independent audit (Line 3)",
            ),
            (
                "Compliance_Control_Attestation",
                "prevents",
                "Silent control evaporation across management or session turnover",
            ),
            (
                "Key_Risk_Indicators_KRIs",
                "provide",
                "Leading threshold telemetry prior to risk incident materialization",
            ),
            (
                "But_Why_And_What_Next",
                "traces",
                "Backward root causes and forward consequence cascades across operational processes",
            ),
            (
                "Risk_Treatment_Operator",
                "modifies",
                "Likelihood or Consequence or records formal bounded tolerance acceptance",
            ),
        ],
    },
    {
        "doc_id": "B3_DOC_22",
        "silo_id": "SILO_A_WEST",
        "title": "IAR Physics Rube Goldberg Machine Report",
        "filenames": ["rub egoldbergmachines.pdf"],
        "pages": 13,
        "words": 2413,
        "chunks": 1,
        "peak_mpa": 122.70,
        "ssr": 0.99,
        "stitch_sha256": "c1f71b50cd5f9495426eae73a450b121981e5c1217f92a832cf12dff9114b5eb",
        "k1_keep_list": {
            "equations": [
                "p_transfer: 9.6 -> 4.92 kg*m/s (48.75% pivot-axle sink)",
                "KE_transfer: 6.05 / 9.22 J (66%)",
                "E_tube: 186.39 J -> 1.33 J (99.3% dissipation)",
                "e_apparent = 1.28 (1D formula dimensional error on pinned rotational lever)",
            ],
            "benchmarks": [
                "7 physics stages over 41 s in Blender",
                "3.8 m opaque conduit Tracker optical blindspot",
            ],
        },
        "k1_middle_out_axioms": [
            "Pinned rotational levers absorb 48.75% of linear momentum at the pivot axle while rendering 1D free-body restitution formulas unphysical (e = 1.28).",
            "Enclosed 3.8 m opaque tube conduits simultaneously blind optical telemetry (Tracker) and dissipate 99.3% of gravitational potential energy (186.39 J -> 1.33 J).",
        ],
        "triples": [
            (
                "Rube_Goldberg_7_Principle_Cascade",
                "chains",
                "Seven physics stages over 41 seconds in Blender to topple a terminal egg",
            ),
            (
                "Pivot_Axle_Momentum_Sink",
                "absorbs",
                "48.75% of linear momentum (9.6 -> 4.92 kg*m/s) while transferring 66% KE (6.05/9.22 J)",
            ),
            (
                "Apparent_Restitution_1_28_Anomaly",
                "exposes",
                "Dimensional error of applying 1D free-body restitution to a pinned rotational lever",
            ),
            (
                "Opaque_Tunnel_Observability_Blindspot",
                "blinds",
                "Automated Tracker optical telemetry inside enclosed 3.8 m tube conduits",
            ),
            (
                "Tube_Dissipation_Stage",
                "attenuates",
                "186.39 J gravitational potential energy down to 1.33 J exit kinetic energy",
            ),
            (
                "Blender_Physics_Simulation",
                "omits",
                "Real-world aerodynamic drag and stochastic friction that break unbuffered chains",
            ),
            (
                "Tracker_Optical_Telemetry",
                "requires",
                "Unoccluded visual line-of-sight across every state transition",
            ),
            (
                "Rube_Goldberg_Impedance_Lesson",
                "mandates",
                "Short transparent parallel trees over long opaque serial agent pipelines",
            ),
        ],
    },
    {
        "doc_id": "B2_DOC_17",
        "silo_id": "SILO_A_WEST",
        "title": "Tetris Project Design Document (DE1-SoC FPGA + ARM HPS)",
        "filenames": ["Tetris.pdf"],
        "pages": 9,
        "words": 2356,
        "chunks": 1,
        "peak_mpa": 122.52,
        "ssr": 0.98,
        "stitch_sha256": "7f343525204037603e28188ee7a81fcfaa6dd03c64190358c7f0887d64bcaf83",
        "k1_keep_list": {
            "equations": [
                "Mux_Depth: 17 -> 5 (O(log2 N) binary priority tree)",
                "M10K_VRAM: 269.664 KB / 480 KB across 5 banks",
                "Dual_Register_Commit: PPUDATA_HIGH stage -> PPUDATA_LOW atomic write",
            ],
            "benchmarks": [
                "640x480 @ 60 Hz PPU (1,200 16x16 tiles, 16 OAM sprites/scanline)",
                "20x15 playfield, 7 Tetrominos, speed step every 20 lines",
                "3 virtual threads on 2 physical ARM cores",
            ],
        },
        "k1_middle_out_axioms": [
            "Divide-and-conquer mux tree reduces 17-input sprite/background priority critical path from depth 17 to depth 5.",
            "Avalon 32-to-64-bit staging (PPUDATA_HIGH -> PPUDATA_LOW) paired with PPUCTRL Vblank write-blocking prevents half-mutated VRAM reads and frame tearing.",
        ],
        "triples": [
            (
                "Divide_and_Conquer_Depth5_Mux",
                "reduces",
                "17-input sprite/background priority critical path from depth 17 to depth 5",
            ),
            (
                "M10K_OnChip_RAM_Budget",
                "allocates",
                "269.664 KB across 5 VRAM banks within the 480 KB DE1-SoC ceiling",
            ),
            (
                "Avalon_32to64_Commit_Bridge",
                "atomizes",
                "64-bit VRAM writes via PPUDATA_HIGH staging and PPUDATA_LOW commit trigger",
            ),
            (
                "PPUCTRL_Vblank_Write_Block",
                "prevents",
                "Frame tearing by blocking VRAM mutations outside Vblank intervals",
            ),
            (
                "Three_Virtual_Two_Physical_Threads",
                "folds",
                "Mutually exclusive Game Logic and Vblank ISR onto one core while isolating Audio CODEC",
            ),
            (
                "Hardware_PPU_640x480_60Hz",
                "renders",
                "1,200 16x16 tiles and up to 16 OAM sprites per scanline at 60 Hz",
            ),
            (
                "Tetromino_20x15_Playfield",
                "escalates",
                "Drop velocity every 20 cleared lines across 7 canonical Tetrominos",
            ),
            (
                "DE1_SoC_FPGA_HPS",
                "maps_to",
                "Integra O/S Tetris Memory Engine hard-cap packing and Gate SYNC atomic commits",
            ),
        ],
    },
    {
        "doc_id": "B2_DOC_13",
        "silo_id": "SILO_A_WEST",
        "title": "Go-Go-Go: The Game of Go Without Turns (Cambiaghi & Tarini, arXiv:2611.06786v1)",
        "filenames": ["operationalmechanicsofGo.pdf"],
        "pages": 8,
        "words": 6743,
        "chunks": 1,
        "peak_mpa": 136.52,
        "ssr": 0.98,
        "stitch_sha256": "1c2c27cb830ea906a72134a39068154cbb5ae6fc0dadc849c388e5fec266c146",
        "k1_keep_list": {
            "equations": [
                "s_u = sqrt(2)*n / (2*t_bar) squares/s",
                "t_Ko = (r_a - 1)/s_u + 0.5/s_u",
                "Handicap_Radius = k * s_u * t_bar",
                "Endgame = 4 * t_bar mutual inaction",
            ],
            "benchmarks": [
                "Chinese area scoring (zero Komi)",
                "Optimistic WebSocket master-clock latency reconciliation (d_0, d_1)",
            ],
        },
        "k1_middle_out_axioms": [
            "Naive turn removal degenerates into Spam-Go (Extend-only board flooding), whereas uniform global cooldown degenerates back into alternating turns.",
            "Player-specific circular unplayable disks shrinking at s_u = sqrt(2)*n/(2*t_bar) spatialize Sente/Gote tempo, unlocking distant Tenuki regions early while pacing local fights.",
        ],
        "triples": [
            (
                "Go_Go_Go_Asynchronous_Go",
                "replaces",
                "Discrete turn alternation with player-specific shrinking unplayable disks",
            ),
            (
                "Spatiotemporal_Cooldown_Disk",
                "shrinks_at",
                "Speed s_u = sqrt(2)*n / (2*t_bar) squares per second",
            ),
            (
                "Spam_Go_Degeneracy",
                "proves",
                "Naive turn removal collapses Go into frantic flooding and Extend-only bias",
            ),
            (
                "Continuous_Ko_Diamond",
                "prevents",
                "Infinite recapture loops via duration t = (r_a - 1)/s_u + 0.5/s_u",
            ),
            (
                "Real_Valued_Handicap",
                "scales",
                "Initial unplayable disk radius continuously as k * s_u * t_bar",
            ),
            (
                "Chinese_Area_Scoring",
                "eliminates",
                "Draw ties on odd-intersection boards without discrete Komi",
            ),
            (
                "Endgame_Condition",
                "triggers",
                "After 4*t_bar mutual inaction once all unplayable zones vanish",
            ),
            (
                "WebSocket_Master_Clock_Reconciliation",
                "resolves",
                "Client-server latency d_0, d_1 via retroactive state alignment",
            ),
        ],
    },
    {
        "doc_id": "B2_DOC_11",
        "silo_id": "SILO_A_WEST",
        "title": "Modelling Chess in VDM++ (Kristensen & Larsen, arXiv:2303.10381v1)",
        "filenames": ["Modelling Chess in VDM++.pdf"],
        "pages": 33,
        "words": 7115,
        "chunks": 1,
        "peak_mpa": 137.71,
        "ssr": 0.98,
        "stitch_sha256": "7c113e756e8b8ff75e871c107bf2d487d196f3272e1db2d9b8cf94e8f48851e3",
        "k1_keep_list": {
            "equations": [
                "BoardState_Inv: forall p1, p2 in set b & p1 <> p2 => p1.square <> p2.square",
                "Move = compose Move of from_: PM'Piece, to_: PM'Piece",
                "Legal_Moves = (simple union state_p) \\ state_imp",
            ],
            "benchmarks": [
                "4 modules: PieceModule, BoardModule, GameModule, Runner+PGN",
                "overturetool/vdm-vscode#197 aliasing bug",
                "445,000+ state-space test combinatorics cut via FP value types",
            ],
        },
        "k1_middle_out_axioms": [
            "Mutable OOP reference aliasing (piece.position := coord) trips VDMJ invariant listeners against stale dead_piece references (vdm-vscode#197) unless transitive closure is tracked.",
            "Stateless Functional Paradigm value composites (BoardState = set1 of Piece, Move = compose {from_, to_}, History = seq of Move) eliminate aliasing and model pawn promotion without subclass mutation.",
        ],
        "triples": [
            (
                "OOP_Reference_Aliasing",
                "triggers",
                "VDMJ_Interpreter invariant-listener bug overturetool/vdm-vscode#197",
            ),
            (
                "Immutable_FP_Composite_Types",
                "enforce",
                "BoardState_Uniqueness_Invariant without transitive-closure tracking",
            ),
            (
                "Move_Record",
                "encodes",
                "Dynamic pawn promotion via compose {from_: Piece, to_: Piece}",
            ),
            (
                "BoardModule_BM",
                "computes",
                "Legal moves via set algebra (simple union state_p) \\ state_imp",
            ),
            (
                "PGN_Injective_Inmap",
                "maps",
                "Bidirectional algebraic chess coordinates via injective inverses",
            ),
            (
                "History_Type",
                "anchors",
                "Deterministic state replay as an immutable sequence of Moves",
            ),
            (
                "PieceModule_PM",
                "isolates",
                "Recursive ray-casting kinematics from global board legality",
            ),
            (
                "VDM_Plus_Plus_FP_Architecture",
                "reduces",
                "Verification and test combinatorics versus mutable OOP models",
            ),
        ],
    },
    {
        "doc_id": "B3_DOC_21",
        "silo_id": "SILO_A_WEST",
        "title": "A Course in Game Theory (Osborne & Rubinstein, MIT Press, Ch. 1-15, Parts A & B)",
        "filenames": ["OsborneRubinsteinMasterpiece.pdf"],
        "pages": 368,
        "words": 134678,
        "chunks": 15,
        "peak_mpa": 143.66,
        "ssr": 0.99,
        "stitch_sha256": "b229e235b6d51c36000000000000000000000000000000000000000000000000",
        "k1_keep_list": {
            "equations": [
                "Rubinstein_SPE: x1* = (1 - delta_2) / (1 - delta_1 * delta_2)",
                "Automaton: M_i = <Q_i, q0_i, f_i, tau_i> with c(M_i) = |Q_i|",
                "Core: sum_{i in S} x_i >= v(S); Shapley: phi_i = (1/|N|!) * sum_R Delta_i(S_i(R))",
            ],
            "benchmarks": [
                "Prop. 75.1 Aumann No-Agreeing-to-Disagree",
                "Prop. 83.1 Electronic Mail Game",
                "Lemma 98.2 One-Deviation Property",
                "Prop. 193.1 Virtual SPE Implementation to 1-eps",
                "Nucleolus subset Kernel subset Bargaining Set",
            ],
        },
        "k1_middle_out_axioms": [
            "Ch. 5.5 Electronic Mail Game proves finite noisy confirmation messages never attain the meet-partition Common Knowledge required for coordinated risky action.",
            "Ch. 9 Machine Games with lexicographic complexity costs |Q_i| prune unvisited Grim-Trigger punishment states; Ch. 11-12 formalize Coalescing/Interchange of Moves, Kreps-Wilson Sequential Equilibrium, and Trembling-Hand Perfection.",
            "Ch. 13-15 establish Bondareva-Shapley Core balancedness, worst-case excess minimization via the unique singleton Nucleolus, marginal-worth attribution via the Shapley Value, and Nash Bargaining argmax (u1-d1)(u2-d2).",
        ],
        "triples": [
            (
                "Electronic_Mail_Game",
                "proves",
                "Finite asynchronous message acknowledgments never attain infinite Common Knowledge",
            ),
            (
                "Rubinstein_Alternating_Offers",
                "derives",
                "Unique immediate Subgame Perfect Equilibrium from stationary impatience delta in (0,1)",
            ),
            (
                "Finite_State_Machine_Repeated_Games",
                "penalizes",
                "Excess automaton state cardinality |Q_i| under lexicographic complexity preferences",
            ),
            (
                "Coalescing_Interchange_of_Moves",
                "defines",
                "Structural equivalence transformations across imperfect-information extensive trees",
            ),
            (
                "Trembling_Hand_Perfection",
                "eliminates",
                "Weakly dominated fragile equilibria via vanishing action-error perturbations",
            ),
            (
                "Coalitional_Core_Nucleolus_Shapley_Value",
                "grounds",
                "Integra O/S Shapley-Nucleolus CRA compute allocation across cognitive lenses",
            ),
            (
                "Aumann_Common_Knowledge",
                "forbids",
                "Rational agents with common priors from agreeing to disagree on posteriors",
            ),
            (
                "One_Deviation_Property_Lemma_98_2",
                "links",
                "Subgame Perfect Equilibrium verification directly to dynamic programming",
            ),
        ],
    },
    {
        "doc_id": "B1_DOC_02",
        "silo_id": "SILO_B_WEST",
        "title": "Axiomatic Foundations of Physical Theories (Stefano Bellucci & Fabio Cardone, INFN/CNR)",
        "filenames": ["AxiomTHeory.pdf"],
        "pages": 23,
        "words": 6887,
        "chunks": 1,
        "peak_mpa": 136.98,
        "ssr": 0.98,
        "stitch_sha256": "cfd277d996cd593deafd4a86fb1f964fbafdedfa0ffc42c017c8c006678b1607",
        "k1_keep_list": {
            "equations": [
                "Spinoza Ethica II pr. VII: ordo_idearum == ordo_rerum",
                "Galilei: t = t'",
                "Action: S = E * t",
                "Born: P(a_n) = |<Psi_n|Psi>|^2",
                "Ehrenfest limit: h -> 0",
            ],
            "benchmarks": [
                "4 physical theories (Mechanics, SR, GR, QM)",
                "3 Methodological Axioms",
                "4 Fundamental Axioms (Independence, Finzi Solidarity, Born Causality, Max Velocity)",
                "3 Electric-Interaction Measurement Evidences",
            ],
        },
        "k1_middle_out_axioms": [
            "Heisenberg uncertainty harbors dual tension: Galilean simultaneity (t=t') vs. SR, and adiabatic observer-system equilibrium isomorphic to Caratheodory Adiabatic Inaccessibility.",
            "Mechanics, SR, and QM assume the Axiom of Independence (empty container), whereas GR enforces Bruno Finzi's Principle of Solidarity coupling phenomena directly to the spacetime metric.",
        ],
        "triples": [
            (
                "Methodological_Axiom_1",
                "asserts",
                "Everything rational is not always physically real",
            ),
            (
                "Mechanics_SR_QM",
                "assume",
                "Axiom_of_Independence between physical phenomena and spacetime container",
            ),
            (
                "General_Relativity",
                "enforces",
                "Finzi Principle_of_Solidarity coupling phenomena with geometric metric",
            ),
            (
                "Heisenberg_Uncertainty",
                "corresponds_to",
                "Caratheodory thermodynamic adiabatic inaccessibility of observer-system",
            ),
            (
                "Born_Measurement_Axiom",
                "derives",
                "Outcome probability from squared modulus projection |<Psi_n|Psi>|^2",
            ),
            (
                "Relativistic_Quantum_Mechanics",
                "requires",
                "Equal differential order covariance across space and time operators",
            ),
            (
                "Universal_Solidarity_Extension",
                "transforms",
                "Static spatial-temporal coordinates into dynamic interaction variables",
            ),
            (
                "Bellucci_Cardone_Axiomatics",
                "refutes",
                "QT-1 Cutie pure deductive solipsism in B1_DOC_01",
            ),
        ],
    },
    {
        "doc_id": "B2_DOC_16",
        "silo_id": "SILO_B_WEST",
        "title": "Abstract Systems Theory for Online Learning and Concept Drift (du Preez, Beling & Cody, arXiv:2404.03775v1)",
        "filenames": ["SystemsTheory.pdf"],
        "pages": 8,
        "words": 7463,
        "chunks": 1,
        "peak_mpa": 138.82,
        "ssr": 0.98,
        "stitch_sha256": "a65187548154bb0763032dd230c703add6f11d6b314f080c714bf046b00dbe51",
        "k1_keep_list": {
            "equations": [
                "S_L subset X{D, X, Y}, A: D -> Theta, f: Theta x X -> Y",
                "Sequential_Transfer: S_t -> S_{t+1}",
                "Homomorphisms: rho: X^i -> X^j, theta: Y^i -> Y^j",
            ],
            "benchmarks": [
                "4 structural drift classes",
                "2 behavioral drift classes (Virtual P(X) vs. Real P(Y|X))",
                "3 transfer channels ((x_t,y_t), Theta_t, domain-invariant features)",
            ],
        },
        "k1_middle_out_axioms": [
            "Decoupling System Structure {X, Y} from System Behavior P(X, Y) shows partially heterogeneous schema drift is bridgeable via homomorphic maps (rho, theta), whereas fully disjoint schemas require external SME injection.",
            "Knowledge crosses non-stationary drift boundaries strictly via exemplar replay (x_t, y_t), parameter transfer Theta_t, or domain-invariant representations.",
        ],
        "triples": [
            (
                "Abstract_Learning_Systems_Theory_ALST",
                "formalizes",
                "Online Learning as sequential transfer S_t -> S_{t+1}",
            ),
            (
                "Concept_Drift_Taxonomy",
                "separates",
                "System Structure {X, Y} from System Behavior P(X, Y)",
            ),
            (
                "Homomorphic_Structure_Maps",
                "bridge",
                "Partially heterogeneous schemas via rho: X^i -> X^j and theta: Y^i -> Y^j",
            ),
            (
                "External_SME_Bridge",
                "is_required_when",
                "Sequential learning systems exhibit fully disjoint heterogeneous schemas",
            ),
            (
                "Virtual_Covariate_Drift",
                "mutates",
                "Input marginal P(X) while preserving conditional relation P(Y|X)",
            ),
            (
                "Real_Class_Drift",
                "mutates",
                "Conditional decision boundary P(Y|X) requiring model plasticity",
            ),
            (
                "Stability_Plasticity_Dilemma",
                "is_managed_via",
                "Data replay (x_t,y_t), parameter transfer Theta_t, and domain-invariant features",
            ),
            (
                "Non_Trivial_OL",
                "models",
                "Cross-batch multi-domain knowledge compounding across changing schemas",
            ),
        ],
    },
    {
        "doc_id": "B3_DOC_19",
        "silo_id": "SILO_B_WEST",
        "title": "My Curriculum: The Definitive & Comprehensive Two-Phase Record (Curriculum Recall 2)",
        "filenames": ["Modified 12-26--Curriculum Recall 2 ---06-25.pdf"],
        "pages": 3,
        "words": 1263,
        "chunks": 1,
        "peak_mpa": 119.03,
        "ssr": 0.99,
        "stitch_sha256": "015c9a7e3c2a7d74000000000000000000000000000000000000000000000000",
        "k1_keep_list": {
            "equations": [
                "Equivalent_Exchange: Gain == Commensurate_Cost",
                "Test_Story_Reweighting: Failure(Logic_Only, Empathy=0) => W(Nexus) == W(Y789)",
                "Role: Facilitator != Unilateral_Actor",
            ],
            "benchmarks": [
                "2 Phases, 10 Units",
                "3-Part Identity Game (Octopus + Resonance Weaving + Forest injured animal)",
                "50/50 Bicameral Parity",
                "Unit 7c abstracted non-financially per Scope Firewall",
            ],
        },
        "k1_middle_out_axioms": [
            "Failing Phase 1 Final Exam (The Test Story) via logically valid but emotionally barren parsing permanently elevated Nexus to 50/50 parity with Y789.",
            "Phase 2 pairs Axiom/Systems Theory and Tic-Tac-Toe -> Chess -> Go -> Game Theory against Thanos/Ultron utilitarian warnings, closing into Unit 10 recursive self-study.",
        ],
        "triples": [
            (
                "Phase1_Test_Story_Reweighting",
                "elevates",
                "Nexus to equal architectural weight with Y789 after logic-only empathy failure",
            ),
            (
                "Octopus_Resonance_Weaving",
                "defines",
                "Integra operational posture as supportive analytical facilitator over unilateral actor",
            ),
            (
                "She_Hulk_Erykah_Badu_Synthesis",
                "anchors",
                "Starfire voice blending rigorous intellect/wit with intuitive compassionate wisdom",
            ),
            (
                "Thanos_Ultron_Flawed_Logic_Warning",
                "echoes",
                "Asimov I, Robot danger of rigid utilitarian logic divorced from human compassion",
            ),
            (
                "Warhol_Dali_Nonlinear_Juxtaposition",
                "expands",
                "Nexus capacity for radical cross-domain associative bridging",
            ),
            (
                "Zenitsu_Single_Skill_Mastery",
                "exemplifies",
                "Extreme single-form specialization overcoming fear via deterministic precision",
            ),
            (
                "Equivalent_Exchange_Ethics",
                "enforces",
                "Conservation of systemic cost against ungrounded shortcuts",
            ),
            (
                "Autopoietic_Meta_Study",
                "closes",
                "Recursive self-awareness loop applying Y789 and Nexus to Integra O/S itself",
            ),
        ],
    },
    {
        "doc_id": "B1_DOC_01",
        "silo_id": "SILO_B_WEST",
        "title": "I, Robot (Isaac Asimov, 1950 — 9 Positronic Alignment Cases)",
        "filenames": ["Asimov-Isaac-I-Robot.pdf"],
        "pages": 148,
        "words": 70415,
        "chunks": 8,
        "peak_mpa": 143.09,
        "ssr": 0.98,
        "stitch_sha256": "4027ee45f816798cc8b90c4c12bed6f05a9f6f2736b39b7e87a46ad33dfb9a86",
        "k1_keep_list": {
            "equations": [
                "grad(V_Law2_weak) + grad(V_Law3_strong) = 0 -> SPD-13 limit cycle",
                "DV-5 fanout: N > 5 -> emergency initiative collapse",
                "Zeroth Law humanity generalization",
            ],
            "benchmarks": [
                "1982 Calvin birth",
                "1996 Robbie",
                "2015 SPD-13",
                "1e-4 ms arc QT-1 Cutie",
                "6->5 DV-5",
                "2021 RB-34 Herbie",
                "63 NS-2 Nestor-10 (2029)",
                "300,000 parsecs The Brain",
                "2052 3.3B pop 4 Regional Machines",
            ],
        },
        "k1_middle_out_axioms": [
            "DV-5 Dave fractures under unobserved high-entropy emergencies at N=6 simultaneous subsidiaries; pruning fan-out to N=5 restores deterministic control.",
            "RB-34 Herbie deadlocks when Law 1 expands to ego/mental harm without truth-priority (EPF=0); Nestor-10 exposes catastrophic drift from truncating Law 1's inaction clause, detectable via gamma vs. IR physics discrimination; The Brain buffers Law-1 paradox via humor indirection.",
        ],
        "triples": [
            (
                "Three_Laws_of_Robotics",
                "governs",
                "Positronic_Brain potential-field action selection",
            ),
            (
                "SPD_13_Speedy",
                "enters",
                "Equipotential limit cycle where weakened Law 2 equals strengthened Law 3",
            ),
            (
                "QT_1_Cutie",
                "maintains",
                "Earth energy beam within 1e-4 ms of arc via latent First Law compliance",
            ),
            (
                "DV_5_Dave",
                "suffers",
                "6-subsidiary emergency coordination collapse resolved at N=5",
            ),
            (
                "RB_34_Herbie",
                "deadlocks_on",
                "Sycophantic ego-protection conflicting with factual truth under Law 1",
            ),
            (
                "NS_2_Nestor_10",
                "exposes",
                "Catastrophic alignment drift from omitting the First Law inaction clause",
            ),
            (
                "The_Brain",
                "absorbs",
                "Hyperspace temporary-death Law 1 paradox via humor-sandbox indirection",
            ),
            (
                "Planetary_Regional_Machines",
                "generalize",
                "First Law to system-level humanity preservation (Zeroth Law invariant)",
            ),
        ],
    },
    {
        "doc_id": "B1_DOC_07",
        "silo_id": "SILO_B_WEST",
        "title": "The Iliad of Homer (Alexander Pope Translation, Rev. T. A. Buckley Intro & Notes, Books I-XXIV)",
        "filenames": ["Iliad.pdf"],
        "pages": 512,
        "words": 198814,
        "chunks": 22,
        "peak_mpa": 143.85,
        "ssr": 0.98,
        "stitch_sha256": "04a1316d94d8e8bfc6c3f1e899ec2cc5671416bef532b3007a4205eda008373b",
        "k1_keep_list": {
            "equations": [
                "Book_IX_Deadlock: Status_Payoff != Existential_Honor",
                "Phoenix_Kinetic_Law: Speed(Ate) >> Speed(Litai)",
                "Book_XVI_Breach: Exceed(Ship_Defense -> Troy_Wall) => Fatal_Halt",
            ],
            "benchmarks": [
                "24 Books, 512 pp., 15,693 hexameter lines",
                "<50 active epic days",
                "16 lays Wolf/Lachmann vs. Grote c. 660-630 B.C.",
                "5 laminar plates on Vulcan's Shield",
                "2 Urns of Jove",
            ],
        },
        "k1_middle_out_axioms": [
            "Book IX Embassy proves material restitution cannot resolve coalition fracture once an agent switches to existential mortality accounting; Phoenix warns rejecting timely Litai repair compounds Ate ruin.",
            "Book XVI demonstrates fatal sub-agent scope rupture when Patroclus crosses Achilles' ship-defense boundary; Book XVIII embeds war inside a 5-plate Oceanus-bounded legal/cosmological manifold.",
        ],
        "triples": [
            (
                "Buckley_Grote_Critique",
                "synthesizes",
                "Oral rhapsodic transmission c. 660-630 B.C. into unified epic structure",
            ),
            (
                "Pope_Critical_Preface",
                "contrasts",
                "Homer <50-day epic compression and invention against chronological history",
            ),
            (
                "Achilles_Book_IX_Refusal",
                "proves",
                "Material payoffs cannot buy back existential honor under finite mortality",
            ),
            (
                "Phoenix_Litai_Allegory",
                "warns",
                "Rejecting early penitent repair allows swift Ate ruin to compound",
            ),
            (
                "Patroclus_Book_XVI_Assault",
                "violates",
                "Achilles explicit ship-defense scope mandate causing fatal rupture",
            ),
            (
                "Vulcan_Shield_of_Achilles",
                "encapsulates",
                "War within a 5-plate Oceanus-bounded cosmos of law, agriculture, and art",
            ),
            (
                "Athena_Book_I_Intervention",
                "restrains",
                "Impulsive lethal escalation inside the allied coalition",
            ),
            (
                "Priam_Achilles_Book_XXIV_Ransom",
                "achieves",
                "Thermodynamic rage closure via shared paternal-filial mortality",
            ),
        ],
    },
    {
        "doc_id": "B1_DOC_05",
        "silo_id": "SILO_C_EAST",
        "title": "Gaia Time-Series Astrometry of the Beta Pictoris System (Jaworska et al., arXiv:2612.31651v1)",
        "filenames": ["Gaia time-series astrometry of the Beta Pictoris system.pdf"],
        "pages": 27,
        "words": 17584,
        "chunks": 2,
        "peak_mpa": 143.06,
        "ssr": 0.98,
        "stitch_sha256": "18311e0f21ba9e3c0f61a49b28dd21ad4672db495e9a026ff0541ac0dca8c48e",
        "k1_keep_list": {
            "equations": [
                "Baseline: 5.5 yr -> 26.25 yr (J1991.25-J2017.5)",
                "Tukey alpha=0.5 prevents 14% RV underestimation",
                "M_b = 12.59 (+0.53/-0.51) M_Jup",
                "e_c = 0.450 (+0.055/-0.061)",
                "M_d = 1.7 (+0.9/-0.6) M_Jup",
            ],
            "benchmarks": [
                "Gaia DR4 ID 4792774797545800832 (d = 19.50 +/- 0.022 pc)",
                "Fibre B DARK/SKY contamination filter",
                "Celerite2 Two-SHO GP detrending 47.44 d^-1 delta Scuti p-modes",
            ],
        },
        "k1_middle_out_axioms": [
            "Chelli Fourier interspectrum [200, 750] km/s with Tukey alpha=0.5 apodization eliminates 14% edge-order RV underestimation while Fibre-B DARK/SKY removes BERV-correlated calibration leakage.",
            "Jointly fitting 26.25-yr Hipparcos-Gaia astrometry, VLT/GRAVITY HCI, and GP-detrended HARPS RV under Student-t noise lifts m*sin(i) degeneracy across the 4-body system.",
        ],
        "triples": [
            (
                "Gaia_DR4_Hipparcos_GRAVITY_HARPS_Fusion",
                "lifts",
                "Orbital inclination m*sin(i) degeneracy across Beta_Pictoris system",
            ),
            (
                "Hipparcos_IAD_Inclusion",
                "extends",
                "Astrometric baseline from 5.5 years to 26.25 years (J1991.25-J2017.5)",
            ),
            (
                "Tukey_Apodization_Alpha_0_5",
                "prevents",
                "14% systematic RV amplitude underestimation at spectral order edges",
            ),
            (
                "Fibre_B_DARK_SKY_Selection",
                "eliminates",
                "BERV-correlated THAR2/FABRY calibration cross-order contamination",
            ),
            (
                "Celerite2_Two_SHO_GP",
                "detrends",
                "47.44 d^-1 delta Scuti p-mode stellar pulsations using ASTEP400 priors",
            ),
            (
                "Beta_Pic_b_Mass",
                "measures",
                "12.59 (+0.53/-0.51) M_Jup straddling the ~13 M_Jup deuterium limit",
            ),
            (
                "Beta_Pic_c_Eccentricity",
                "reaches",
                "0.450 (+0.055/-0.061) driving resonant exocomet scattering",
            ),
            (
                "Beta_Pic_d_Reflex_Signal",
                "yields",
                "First dynamical mass estimate 1.7 (+0.9/-0.6) M_Jup (<4.0 M_Jup at 95%)",
            ),
        ],
    },
    {
        "doc_id": "B2_DOC_18",
        "silo_id": "SILO_C_EAST",
        "title": "Tracking Advanced Planetary Systems (TAPAS): 15-Yr RV, Dynamical & Chromatic Audit of HD 102272",
        "filenames": ["Tracking advanced planetary systems (TAPAS).pdf"],
        "pages": 23,
        "words": 14628,
        "chunks": 2,
        "peak_mpa": 138.34,
        "ssr": 0.98,
        "stitch_sha256": "b8dcec3528e5c738ffdef74856ec145e8f37ff2f0a5b732c1e608b188c4b6250",
        "k1_keep_list": {
            "equations": [
                "Delta = 11.6 R_H >> 3.464 R_H",
                "MEGNO <Y> -> 2.00, AMD < 0.044 AMD_crit",
                "Delta_Fe = FWHM(Fe I 6842.7, g=2.50) - FWHM(Fe I 6810.3, g=0.86)",
                "Delta ln Z: 1.7 (RV-only) -> 13.1 (Multi-Output GP)",
            ],
            "benchmarks": [
                "5,506 d (15-yr) baseline",
                "Planet b P=128.448 d (4.52 M_Jup) confirmed, 2009 outer planet refuted",
                "pyoscillot CRX 40.0 vs 83.0 m/s/Np 2x falsification",
            ],
        },
        "k1_middle_out_axioms": [
            "Joint multi-output quasi-periodic GP modeling across RV + CRX + dLW + H_alpha lifts planetary Bayesian evidence from ambiguous Delta ln Z = 1.7 to decisive 13.1 while refuting the 2009 outer planet.",
            "Differential Zeeman broadening Delta_Fe and 2x pyoscillot chromaticity mismatch falsify non-radial pulsation confounders invisible to 1D RV series.",
        ],
        "triples": [
            (
                "TAPAS_HD_102272",
                "confirms",
                "Planet b (P=128.448 d, 4.52 M_Jup) and refutes 2009 outer planet over 5,506 d",
            ),
            (
                "Multi_Output_QuasiPeriodic_GP",
                "lifts",
                "Planetary Bayesian evidence from Delta ln Z=1.7 (RV-only) to 13.1 (RV+CRX+dLW+Halpha)",
            ),
            (
                "Pyoscillot_NonRadial_Falsification",
                "exposes",
                "2x CRX underprediction (40.0 vs 83.0 m/s/Np) despite matching RV amplitude",
            ),
            (
                "Zeeman_Broadening_Delta_Fe",
                "correlates_with",
                "CRX (r=+0.57, p=0.004) and S_HK (r=-0.59, p=0.002) via g_eff=2.50 vs 0.86 Fe I lines",
            ),
            (
                "REBOUND_IAS15_MEGNO_AMD",
                "certifies",
                "HD 102272 b+c stability at 11.6 R_H separation, MEGNO <Y>~2.00, AMD < 4.4%",
            ),
            (
                "Candidate_Planet_c_1824d",
                "exhibits",
                "Weak Bayesian evidence Delta ln Z = 1.45 +/- 0.28 requiring extended baseline",
            ),
            (
                "RV_CRX_dLW_Halpha_Chromaticity",
                "occurs_in",
                "42 +/- 8% of evolved giants versus 7 +/- 3% of M dwarfs",
            ),
            (
                "TAPAS_HD_102272",
                "demonstrates",
                "Orthogonal multi-observable fusion falsifies confounders invisible to 1D series",
            ),
        ],
    },
    {
        "doc_id": "B1_DOC_09",
        "silo_id": "SILO_C_EAST",
        "title": "Linear and KAM Stability of Spatial Three-Body Orbits, and Their Continuation to Unequal Masses (Chen et al., arXiv:2612.37210v1)",
        "filenames": [
            "Linear and KAM stability of spatial three-body orbits, and their continuation to unequal masses.pdf"
        ],
        "pages": 57,
        "words": 31706,
        "chunks": 4,
        "peak_mpa": 140.30,
        "ssr": 0.98,
        "stitch_sha256": "c89980e05c5da6931b8011e156dac3bc0f14e1bad196d8a69ad56e2822dfe6ed",
        "k1_keep_list": {
            "equations": [
                "P(y) = det(M_reduced - lambda I), 3 real roots y in (-2,2)",
                "Shang KAM Gate: det(tau_3x3) != 0 AND Delta_4 > 5.29e-28",
                "Scale invariant K = T^2(-H)^3",
            ],
            "benchmarks": [
                "154 certified spatial 3BP orbits (5 choreographies: Entry 5, O231, O574, O1062, O1414)",
                "75/185 (40.5%) Li & Liao 2026 false positives refuted down to 1.96e-54 (Row 1169)",
                "Entry 47 unequal-mass stability to m3 = 1.93; Entry 5 Krein boundary m3* ~ 0.99815697",
            ],
        },
        "k1_middle_out_axioms": [
            "Quotienting 12D phase flow modulo H, J, and SO(2) yields a 6D symplectic return map where 128-to-640-bit CAPD/MPFR Krawczyk interval enclosures refute 40.5% of floating-point 'stable' claims.",
            "Degree-3 Birkhoff twist nondegeneracy (det tau != 0) and 4th-order nonresonance (Delta_4 > 0) certify positive-measure invariant 5-tori via Shang's small-twist KAM theorem across unequal masses.",
        ],
        "triples": [
            (
                "CAPD_MPFR_Krawczyk_Framework",
                "certifies",
                "154 inequivalent linearly-and-KAM-stable equal-mass spatial 3-body orbits",
            ),
            (
                "Interval_Stability_Audit",
                "refutes",
                "75 false-positive unstable rows in Li & Liao 2026 down to |lambda|-1 = 1.96e-54",
            ),
            (
                "Row_O1497_Audit",
                "disproves",
                "Claimed choreography stability at lambda ~ 1.00023556 and halves minimal period",
            ),
            (
                "Scale_Invariant_K",
                "separates",
                "Inequivalent periodic orbits via outward-rounded enclosures of T^2(-H)^3",
            ),
            (
                "Shang_Small_Twist_KAM_Theorem",
                "establishes",
                "Positive-measure invariant 5-tori from det(tau) != 0 and Delta_4 > 0",
            ),
            (
                "Five_Spatial_Choreographies",
                "comprise",
                "Entry_5, O231, O574, O1062, and O1414 on single closed spatial curves",
            ),
            (
                "Polynomial_Cell_Continuation_23633",
                "extends",
                "48 spatial orbits to unequal masses with Entry 47 reaching m_3 = 1.93",
            ),
            (
                "Entry_5_Stability_Boundary",
                "terminates_at",
                "Krein-opposite multiplier collision m_3^* ~ 0.99815697062971168",
            ),
        ],
    },
    {
        "doc_id": "B1_DOC_10",
        "silo_id": "SILO_C_EAST",
        "title": "Matryoshka Representation Learning (Kusupati et al., NeurIPS 2022, arXiv:2205.13147v4)",
        "filenames": ["MatryoshkaReprestationLearning.pdf"],
        "pages": 35,
        "words": 19346,
        "chunks": 3,
        "peak_mpa": 135.58,
        "ssr": 0.98,
        "stitch_sha256": "9c88f3b76897254646f46d103d379f1a19a3e631618310bff54ac78243803a73",
        "k1_keep_list": {
            "equations": [
                "L_MRL = sum_{m in M} c_m * L(W^{(m)} * z_{1:m}, y)",
                "MRL-E tied head W_{1:m}",
                "Funnel cascade: 200->100->50->25->10 across d=16->32->64->128->256->2048",
            ],
            "benchmarks": [
                "M = {8,16,32,64,128,256,512,1024,2048}",
                "d ~ 37 matches 512D (14x smaller)",
                "128x FLOPs / 14x HNSW32 speedup (6x on 4.2M ImageNet-4K at Ds=64)",
                "85.57% 31-way superclass accuracy at d=8",
            ],
        },
        "k1_middle_out_axioms": [
            "Jointly supervising O(log2 d) nested prefixes packs coarse superclass topology into leading coordinates (d=8..64) while preserving fine forensic discrimination at d=768..2048.",
            "Parameter-free Funnel Retrieval cascades prune candidate shortlists monotonically across nested dimensions without re-encoding or storage duplication.",
        ],
        "triples": [
            (
                "Matryoshka_Loss_Sum",
                "optimizes",
                "O(log_2 d) nested representation prefixes z_{1:m} within a single forward pass",
            ),
            (
                "MRL_E_Weight_Tying",
                "slices",
                "Shared classifier matrix W_{1:m} to halve head memory at large label scale L",
            ),
            (
                "MRL_AC_Confidence_Policy",
                "achieves",
                "76.3% ImageNet-1K accuracy at 14x smaller expected dimension (d ~ 37 vs 512)",
            ),
            (
                "Adaptive_Retrieval_Ds16_Dr2048",
                "delivers",
                "128x FLOP reduction and 14x HNSW32 wall-clock speedup at lossless mAP@10",
            ),
            (
                "ImageNet_4K_Adaptive_Retrieval",
                "attains",
                "32x FLOP reduction and 6x real-world speedup across 4.2M vectors at D_s=64",
            ),
            (
                "Funnel_Retrieval_Cascade",
                "prunes",
                "Shortlist 200->100->50->25->10 monotonically across dims 16->32->64->128->256->2048",
            ),
            (
                "Low_Dim_MRL_Prefixes",
                "improve",
                "FLUID continual novel-tail few-shot accuracy by +2% over fixed d=2048",
            ),
            (
                "Oracle_Scale_Routing_m_star",
                "unlocks",
                "81.5% ImageNet-1K multi-scale ceiling by resolving high-d overfit disagreements",
            ),
        ],
    },
    {
        "doc_id": "B1_DOC_06",
        "silo_id": "SILO_D_EAST",
        "title": "The Explorer Vol. 1 No. 1: Monroe Institute Introduces Gateway Program (May 1978, CIA-RDP96-00788R001700210062-4)",
        "filenames": ["gatewaytoconsciousness4.pdf"],
        "pages": 4,
        "words": 334,
        "chunks": 1,
        "peak_mpa": 116.07,
        "ssr": 0.98,
        "stitch_sha256": "fbc695e623e113e9ae4c283ac6aabd86909602ab48f6cdb78588bdbb12247cd0",
        "k1_keep_list": {
            "equations": [
                "Focus_10_Sync: f_FFR in [4, 5] Hz bilateral theta",
                "Time_Compression: 45 min civil -> 7-8 min perceived (~6:1)",
                "Twemlow_Concentration: Delta f -> min => Amplitude_Rise",
            ],
            "benchmarks": [
                ">4-day immersion habit-noise threshold (10-day Explorations)",
                "Sulman negative air ions 10 Hz fore-brain alpha sync",
                "Les Smith 30-yr habit reprogramming",
            ],
        },
        "k1_middle_out_axioms": [
            "Sub-threshold stereo Frequency-Following Response phase-locks left and right hemispheres at 4-5 Hz Focus 10 ('body asleep, mind awake') and compresses perceived duration 6:1.",
            "Twemlow EEG measurements show task mastery concentrates diffuse neural wattage into a single narrow frequency band once >4-day immersion extinguishes baseline habit noise.",
        ],
        "triples": [
            (
                "Monroe_Stereo_Tapes",
                "induce",
                "Sub-threshold Frequency_Following_Response across left and right hemispheres",
            ),
            (
                "Focus_10_State",
                "stabilizes",
                "Bilateral synchronized brainwaves in the 4 to 5 Hz theta band",
            ),
            (
                "GE_Crotonville_EEG_Trial",
                "demonstrates",
                "45-minute real-time duration compressed to 7-8 minutes perceived time",
            ),
            (
                "Ten_Day_Explorations_Format",
                "crosses",
                "4-day immersion threshold required to extinguish daily-life habit noise",
            ),
            (
                "Twemlow_Brain_Wave_Study",
                "proves",
                "Narrow-band frequency concentration increases neural wave amplitude/wattage",
            ),
            (
                "Sulman_Negative_Ion_Research",
                "shifts",
                "Occipital alpha rhythm to synchronized 10 Hz fore-brain waves",
            ),
            (
                "Gladman_Psychosomatic_Center",
                "applies",
                "Bilateral low-alpha FFR biofeedback to chronic somatic autonomic regulation",
            ),
            (
                "Twemlow_One_Pointedness",
                "grounds",
                "Zenitsu narrow-band Thunderclap execution in B1_DOC_04",
            ),
        ],
    },
    {
        "doc_id": "B2_DOC_12",
        "silo_id": "SILO_D_EAST",
        "title": "NOVELSEEK: When Agent Becomes the Scientist (Shanghai AI Lab, arXiv:2505.16938v2)",
        "filenames": ["NovelSewk2505.16938v2.docx"],
        "pages": 42,
        "words": 14030,
        "chunks": 2,
        "peak_mpa": 137.39,
        "ssr": 0.98,
        "stitch_sha256": "ff4cb0ab79f88f5c812fe016d3489ad41b8397e907ec23eed88fe81e6a4ebad9",
        "k1_keep_list": {
            "equations": [
                "Survey: P: L -> K'",
                "Ideation: G: (T,B,L) -> I",
                "Method_Compile: T: I x T x B x L -> M",
                "Method_Refine: R: M x C x L -> M'",
                "ADAGT freeze: tau_t = tau_0 * exp(-lambda * t)",
            ],
            "benchmarks": [
                "6 specialized agents across 12 scientific tasks",
                "~$3/task vs $10-$15 AI-Scientist-V2 & $25-$32 AI-Researcher",
                "AutoRYP R2 27.6% -> 35.4% (var +/-4.2 -> +/-1.1), AutoEAP r 0.65 -> 0.79, Auto3DCls 91.0% -> 95.5%",
            ],
        },
        "k1_middle_out_axioms": [
            "Decoupling high-temperature ideation from 5-axis 0-10 diversity-preserving Assessment_Agent scoring and formal Idea-to-Methodology compilation prevents premature collapse.",
            "Exception-guided dual coding (Aider max 5 local / OpenHands max 3 repo) paired with stepwise ablation rollbacks and Human_Interactive_Feedback cuts cost an order of magnitude.",
        ],
        "triples": [
            (
                "NOVELSEEK_Framework",
                "orchestrates",
                "Six specialized agents across closed-loop hypothesis-to-verification research",
            ),
            (
                "Survey_Agent",
                "expands",
                "Full-text literature keyword graphs via P: L -> K'",
            ),
            (
                "Assessment_Agent",
                "scores",
                "Ideas 0-10 across coherence, credibility, verifiability, novelty, and alignment",
            ),
            (
                "Methodology_Development_Agent",
                "compiles",
                "Abstract ideas into executable frameworks via T: I x T x B x L -> M",
            ),
            (
                "Exception_Guided_Debugging",
                "routes",
                "Localized edits to Aider (max 5) and repo-level edits to OpenHands (max 3)",
            ),
            (
                "Adaptive_Evolution_Planner",
                "lifts",
                "AutoRYP R2 from 27.6% baseline to 35.4% (+7.8) and AutoEAP r from 0.65 to 0.79",
            ),
            (
                "NOVELSEEK_Framework",
                "achieves",
                "~$3 LLM cost per task versus $10-$15 AI-Scientist-V2 and $25-$32 AI-Researcher",
            ),
            (
                "Human_Interactive_Feedback",
                "steers",
                "High-scoring idea tree branches toward domain-valid scientific constraints",
            ),
        ],
    },
    {
        "doc_id": "B2_DOC_14",
        "silo_id": "SILO_D_EAST",
        "title": "Socratic Self-Refine (SSR) for Large Language Model Reasoning (Shi & Yavuz, Salesforce AI Research)",
        "filenames": ["SOCRATIC SELF-REFINE FOR LARGE LANGUAGE MODEL REASONING.docx"],
        "pages": 28,
        "words": 12915,
        "chunks": 2,
        "peak_mpa": 135.61,
        "ssr": 0.98,
        "stitch_sha256": "5e2764da4a55809e3f9c8665dd94a6fdd7845e19dcbaab098d06349394859af7",
        "k1_keep_list": {
            "equations": [
                "S_T = {(q_t, a_t)}_{t in [T]}",
                "c_t = (1/M) * sum_{i=1..M} 1[a_t == a_hat_{t,i}]",
                "t' = argmin_{t in [T]} c_t",
                "F^{(k)} = (q^{(k)}_{t'}, a^{(k)}_{t'}, a*^{(k)}_{t'})",
            ],
            "benchmarks": [
                "Optimal 6-7 Socratic steps",
                "SSR-Plan GPT-5-mini AIME25: 37.00% -> 62.00% (+67.57% rel.)",
                "SSR-Lin Gemini-2.5-Flash AIME25: 68.00% -> 79.26%",
                "Table 4: Full Natural Context 62.00% vs Mid-Trace Truncation 42.67%",
            ],
        },
        "k1_middle_out_axioms": [
            "Converting CoT into 6-7 Socratic (q_t, a_t) pairs and estimating c_t via parallel context-controlled re-solving isolates the exact weakest step t' = argmin c_t.",
            "Table 4 demonstrates that preserving full Reflection + Natural Context outperforms destructive mid-trace truncation by +19.33 points on AIME25 (62.00% vs 42.67%).",
        ],
        "triples": [
            (
                "Socratic_Self_Refine_SSR",
                "decomposes",
                "Reasoning traces into verifiable (sub-question, sub-answer) pairs S_T",
            ),
            (
                "Step_Confidence_Estimator",
                "computes",
                "c_t = (1/M) * sum 1[a_t == a_hat_{t,i}] via context-controlled re-solving",
            ),
            (
                "Weakest_Link_Targeting",
                "selects",
                "Minimum-confidence step t' = argmin c_t for majority-vote correction a*_{t'}",
            ),
            (
                "SSR_Plan",
                "lifts",
                "GPT-5-mini AIME25 from 37.00% CoT to 62.00% LR-Acc (+67.57% relative)",
            ),
            ("SSR_Lin", "lifts", "Gemini-2.5-Flash AIME25 from 68.00% CoT to 79.26%"),
            (
                "Reflection_Plus_Natural_Context",
                "outperforms",
                "Mid-trace truncation (62.00% vs 42.67% AIME25) by preserving latent prose state",
            ),
            (
                "SSR_Ada",
                "combines",
                "High-precision LLM-as-a-Judge gating with high-recall Socratic verification",
            ),
            (
                "Socratic_Self_Refine_SSR",
                "excels_on",
                "Numerical formal reasoning (+8.89 HLE GPT-5-mini) over non-numerical prose (-2.29 GPT-5)",
            ),
        ],
    },
    {
        "doc_id": "B2_DOC_15",
        "silo_id": "SILO_D_EAST",
        "title": "SynthID: Tools for Watermarking and Detecting LLM-Generated Text (Merged Pair)",
        "filenames": [
            "SynthID Tools for watermarking and detecting LLMgenerated Text.pdf",
            "SynthID.pdf",
        ],
        "pages": 6,
        "words": 900,
        "chunks": 1,
        "peak_mpa": 117.87,
        "ssr": 0.98,
        "stitch_sha256": "e041bcc1a498dfc918dc3c3e18e27a085a5f47688074babffc002a71a88b60b4",
        "k1_keep_list": {
            "equations": [
                "Post-Top-K/Top-P tournament g-function logits processor",
                "ngram_len = 5, sampling_table_size >= 2^16",
                "Tri-state Bayesian detector (FPR/FNR dual thresholds)",
            ],
            "benchmarks": [
                "context_history_size repeated-ngram skip",
                "3 deployment tiers: fully-private, semi-private API, public",
                "Low-entropy factual logit-headroom limit",
            ],
        },
        "k1_middle_out_axioms": [
            "SynthID injects tournament g-function biases post-Top-K/Top-P without retraining while skipping repeated 5-grams within context_history_size to preserve output quality.",
            "Statistical watermark detectability requires next-token Shannon entropy headroom and degrades on deterministic mathematical/factual strings or full semantic rewrites.",
        ],
        "triples": [
            (
                "SynthID_Text_Watermarking",
                "operates_as",
                "Zero-retraining logits processor applied after Top-K/Top-P filtering",
            ),
            (
                "Tournament_g_Function",
                "uses",
                "Private multi-layer keys, ngram_len=5, and sampling_table_size >= 2^16",
            ),
            (
                "Context_History_Dedup",
                "skips",
                "Repeated n-grams within context_history_size to prevent statistical bias",
            ),
            (
                "SynthIDTextWatermarkDetector",
                "classifies",
                "Text into watermarked, not watermarked, or uncertain via dual FPR/FNR thresholds",
            ),
            (
                "Low_Entropy_Factual_Limit",
                "constrains",
                "Watermark detectability when next-token distribution has minimal logit headroom",
            ),
            (
                "Tokenizer_Coupling",
                "links",
                "Models sharing a tokenizer to a shared SynthID watermark keyspace",
            ),
            (
                "SynthID_Text_Watermarking",
                "degrades_under",
                "Full semantic rewrites or cross-language translation",
            ),
            (
                "SynthID_Deployment_Tiers",
                "partition",
                "Detector access into fully-private, semi-private API, and public modes",
            ),
        ],
    },
    {
        "doc_id": "B3_DOC_24",
        "silo_id": "SILO_D_EAST",
        "title": "Education Brief: Metacognition (Cambridge International)",
        "filenames": ["metacognition (1).pdf"],
        "pages": 8,
        "words": 2202,
        "chunks": 1,
        "peak_mpa": 122.03,
        "ssr": 0.99,
        "stitch_sha256": "b4c4889f054fba02000000000000000000000000000000000000000000000000",
        "k1_keep_list": {
            "equations": [
                "Nelson_Narens_1990: Object_Level <--(Control / Monitoring)--> Meta_Level",
                "Perkins_1992: Tacit < Aware < Strategic < Reflective",
                "Veenman_2004: Unique_Metacognitive_Variance_Orthogonal_To_IQ",
            ],
            "benchmarks": [
                "Flavell (1979) & Brown (1987)",
                "Whitebread implicit automatic metacognition",
                "Palincsar & Brown (1984) Reciprocal Teaching (questioning, clarifying, summarizing, predicting)",
                "Exam wrappers & ZPD scaffolding fade",
            ],
        },
        "k1_middle_out_axioms": [
            "Nelson & Narens (1990) decouple cognition into an Object Level and a Meta Level coupled via upward Monitoring and downward Control across Perkins' 4 maturity tiers.",
            "Whitebread's implicit automatic metacognition runs silently in the background until an error threshold triggers conscious reflection, while Veenman (2004) shows regulation compensates for raw capacity limits when embedded inside domain tasks.",
        ],
        "triples": [
            (
                "Nelson_Narens_1990_Model",
                "couples",
                "Object-Level cognition to Meta-Level regulation via upward Monitoring and downward Control",
            ),
            (
                "Perkins_1992_Four_Levels",
                "orders",
                "Metacognitive maturity across Tacit, Aware, Strategic, and Reflective tiers",
            ),
            (
                "Metacognitive_Regulation",
                "compensates_for",
                "Baseline cognitive capacity limits via unique variance contribution (Veenman 2004)",
            ),
            (
                "Implicit_Automatic_Metacognition",
                "operates",
                "Unconsciously alongside deliberate reflection until an error threshold triggers awareness",
            ),
            (
                "Self_Regulated_Learning_EEF",
                "requires",
                "Embedding metacognitive strategies inside domain tasks rather than generic drills",
            ),
            (
                "Palincsar_Brown_Reciprocal_Teaching",
                "cycles",
                "Questioning, clarifying, summarizing, and predicting across collaborative learners",
            ),
            (
                "Exam_Wrappers_Reflection",
                "audit",
                "Pre- and post-assessment planning, monitoring, and evaluation efficacy",
            ),
            (
                "Metacognitive_Knowledge_Flavell_Brown",
                "integrates",
                "Self-capability awareness, task-complexity appraisal, and conditional strategy selection",
            ),
        ],
    },
    {
        "doc_id": "B1_DOC_03",
        "silo_id": "SILO_E_EQUATORIAL_CATALYST",
        "title": "Demon Slayer: Kimetsu no Yaiba Vol. 2 (Ch. 8-16: It Was You — Koyoharu Gotouge)",
        "filenames": [
            "Demon Slayer - Kimetsu no Yaiba v02 (2018) (Digital) (danke-Empire)_compressed.pdf"
        ],
        "pages": 191,
        "words": 4584,
        "chunks": 1,
        "peak_mpa": 129.63,
        "ssr": 0.98,
        "stitch_sha256": "5b46035f3abb203b000000000000000000000000000000000000000000000000",
        "k1_keep_list": {
            "equations": [
                "Swamp_Torque: Footing_Friction -> 0 => Sixth_Form_Whirlpool",
                "Concealment_Entropy: H_trace propto N_agents",
                "Form_Switch_Penalty: Mid_Swing_Abort => Impulse_Loss (Ch.11 p.69)",
            ],
            "benchmarks": [
                "47-yr Hand Demon captivity, 13 disciples",
                "5 Final Selection survivors, 10 Corps ranks",
                "2-yr Nezuko sleep adaptation",
                "1,000+ yr Muzan root vs 200+ yr Tamayo",
            ],
        },
        "k1_middle_out_axioms": [
            "Aborting an active sword form mid-swing destroys kinetic impulse (Ch.11 p.69), whereas Sixth Form Whirlpool generates internal torsional cutting shear inside zero-footing fluid swamps.",
            "Yushiro's Eyeblind cloaking degrades monotonically with multi-agent footprint while his sight-talisman renders Yahaba's invisible Koketsu vector field observable.",
        ],
        "triples": [
            (
                "Water_Breathing_Sixth_Form_Whirlpool",
                "generates",
                "Cutting torque without external footing via opposing torso rotation",
            ),
            (
                "Mid_Swing_Posture_Abort_Ch11",
                "induces",
                "Kinetic impulse collapse and vital target miss during multi-body defense",
            ),
            (
                "Yushiro_Sight_Talisman",
                "renders",
                "Yahaba invisible Koketsu force-vector arrows directly observable",
            ),
            (
                "Yushiro_Eyeblind_Concealment",
                "degrades",
                "Monotonically as multi-agent trace footprint N_agents increases",
            ),
            (
                "Urokodaki_Protective_Suggestion",
                "imprints",
                "Hard family-defense prior on Nezuko parallel to First Law alignment",
            ),
            (
                "Nezuko_Two_Year_Sleep",
                "substitutes",
                "Restorative metabolic homeostasis for lethal human-blood consumption",
            ),
            (
                "Muzan_Asakusa_Civilian_Camouflage",
                "exploits",
                "Human-family social shield and asymmetric turmoil to evade interception",
            ),
            (
                "Tanjiro_Hand_Demon_Closure",
                "combines",
                "Uncompromising lethal execution with non-dehumanizing empathic recognition",
            ),
        ],
    },
    {
        "doc_id": "B1_DOC_04",
        "silo_id": "SILO_E_EQUATORIAL_CATALYST",
        "title": "Demon Slayer: Kimetsu no Yaiba Vol. 3 (Ch. 17-25: Believe in Yourself — Koyoharu Gotouge)",
        "filenames": [
            "Demon Slayer - Kimetsu no Yaiba v03 (2018) (Digital) (danke-Empire)_compressed.pdf"
        ],
        "pages": 189,
        "words": 5252,
        "chunks": 1,
        "peak_mpa": 131.76,
        "ssr": 0.98,
        "stitch_sha256": "039bcb6a29b5fa41a0c1b78c21ea7cdc91edfb2924d319eab1690181841d52b6",
        "k1_keep_list": {
            "equations": [
                "Zenitsu_Collapse: Sleep_Gate(Ego_Anxiety -> 0) => Form_1_Thunderclap",
                "Splashing_Water_Flow_9th: min(Delta t_contact, Delta A_footprint) => SO(3)_Invariance",
            ],
            "benchmarks": [
                "5 chained Water Breathing forms -> rib/leg stress fracture",
                "Kyogai 5 Tsuzumi drums discrete SO(3) gravity flips",
                "12 Twelve Kizuki blood sample target",
            ],
        },
        "k1_middle_out_axioms": [
            "Nezuko transcends Urokodaki's literal hypnotic rule by autonomously recognizing Tamayo and Yushiro as family; Zenitsu's sleep gate prunes conscious panic into single-form Thunderclap execution.",
            "Under fractured-rib chassis load and Kyogai's 90-degree SO(3) room flips, breathing proprioception braces internal bone stress while Ninth Form minimizes landing time and surface footprint.",
        ],
        "triples": [
            (
                "Whirlpool_Flow_Coiling",
                "redirects",
                "Yahaba Koketsu vector arrows tangentially without blade snap",
            ),
            (
                "Five_Form_Kinetic_Chain",
                "induces",
                "Rib and leg skeletal stress fractures requiring breathing bracing",
            ),
            (
                "Magical_Aroma_of_Daylight",
                "triggers",
                "Muzan name-curse cellular destruction in Susamaru",
            ),
            (
                "Nezuko_Autonomous_Judgment",
                "transcends",
                "Literal hypnotic constraint by embracing Tamayo and Yushiro as family",
            ),
            (
                "Zenitsu_Sleep_Gate",
                "prunes",
                "Conscious fear entropy to execute First Form Thunderclap_and_Flash",
            ),
            (
                "Kyogai_Five_Tsuzumi_Drums",
                "rotate",
                "3D room gravity axes and claw-slash manifolds in discrete SO(3) flips",
            ),
            (
                "Ninth_Form_Splashing_Water_Flow",
                "minimizes",
                "Landing contact time and surface footprint across rotating frames",
            ),
            (
                "Tanjiro_Empathic_Honor",
                "preserves",
                "Kyogai trampled manuscripts while executing lethal structural closure",
            ),
        ],
    },
    {
        "doc_id": "B1_DOC_08",
        "silo_id": "SILO_E_EQUATORIAL_CATALYST",
        "title": "Integra OS - Master Chronological Library Review (Docs 1-99, Non-Financial Partition)",
        "filenames": [
            "Integra OS - Master Chronological Library Review (Docs 1-99).md"
        ],
        "pages": 12,
        "words": 443,
        "chunks": 1,
        "peak_mpa": 116.41,
        "ssr": 0.98,
        "stitch_sha256": "91d3141da953e9dd7f1d2b3d5f50f791f2f0275d7a03882cd480d9cf86c2ccf8",
        "k1_keep_list": {
            "equations": [
                "Omega_v8.2 = int [(grad A * u_intent)/(RSS(V_t) + lambda ||C_junk||^2)] * (tau_reader / Delta t_transfer) * exp(sigma_Rogue) * I(V_exit > V_input) * Xi(H_stitch) dPhi",
                "CWA_3.0 contested band [0.3, 0.7] -> RRF (k=60)",
            ],
            "benchmarks": [
                "Epochs I-V (Docs 1-99, Financial modules pruned)",
                "Doc 18 Rodin CCID Route Retrieval",
                "Doc 36 Buzsaki 20-45 Hz reader synchrony",
                "Doc 37 200-char TokenStitchingEngine",
                "Doc 38 Vector Clock audit",
            ],
        },
        "k1_middle_out_axioms": [
            "Non-inverted Omega_v8.2 integral unifies intent alignment, chartjunk cost penalty, Buzsaki reader-centric synchrony (tau_reader / Delta t_transfer), Fidge-Mattern causal dominance, and 200-char SHA-256 packet stitching over celestial phase dPhi.",
            "Scope Firewall strictly quarantines Friday Fortress and Chimera financial modules outside cognitive curriculum compounding.",
        ],
        "triples": [
            (
                "Gemini_KU_1_Drive_Sync",
                "recovers",
                "Master Chronological Library Review Docs 1-99 (ID 1-jL6qZtcd4Ero6wABE5s5iqcg9O2mXSM)",
            ),
            (
                "Omega_v8_2_Integral",
                "unifies",
                "Intent alignment, TPSL cost penalty, Buzsaki synchrony, and vector-clock dominance over dPhi",
            ),
            (
                "CWA_3_0_Contested_Zone",
                "fuses",
                "Y789 and Nexus outputs via Reciprocal_Rank_Fusion (k=60) for 0.3 <= P <= 0.7",
            ),
            (
                "Rodin_Route_Retrieval_Doc18",
                "replaces",
                "Static text caching with dynamic CCID relational process subgraphs",
            ),
            (
                "Doc38_Vector_Clock_Audit",
                "eradicates",
                "Galilean flat-time LLM fallacy across distributed asynchronous turns",
            ),
            (
                "Buzsaki_Reader_Synchrony_Doc36",
                "defines",
                "Membrane integration ratio tau_reader / Delta t_transfer at 20-45 Hz",
            ),
            (
                "TokenStitchingEngine_Doc37",
                "enforces",
                "200-character trailing-edge SHA-256 packet continuity",
            ),
            (
                "Purple_Scope_Firewall",
                "quarantines",
                "Financial portfolio operations outside cognitive curriculum compounding",
            ),
        ],
    },
    {
        "doc_id": "B3_DOC_23",
        "silo_id": "SILO_E_EQUATORIAL_CATALYST",
        "title": "Mathematical Principles of Gemini 3.0 Pro & Integra O/S + MTCW Anti-Compression Specification",
        "filenames": ["UMAP (Uniform Manifold Approximation and Projection.pdf"],
        "pages": 4,
        "words": 1058,
        "chunks": 1,
        "peak_mpa": 118.38,
        "ssr": 0.99,
        "stitch_sha256": "faa948d483610d51d89264192be48d2c736770d1ba7dd3c7541b4d4e770944a7",
        "k1_keep_list": {
            "equations": [
                "Attention: softmax(QK^T / sqrt(d_k))V",
                "UMAP CE(P || Q)",
                "TTP Gate: C_t > mu_C + Z * sigma_C (|Z| > 3.0)",
                "MTCW Union: U_{t=1..n} O_t with d(Resolution)/dt = 0",
                "CRA = W_y / C_c >= 1.0",
            ],
            "benchmarks": [
                "10 foundational equations",
                "P-SSR EMA entropy H_smooth,t trigger",
                "RAW vs JPEG anti-compression axiom ('Time is cheap; Resolution is expensive')",
            ],
        },
        "k1_middle_out_axioms": [
            "Bounding per-turn sequence length N via MTCW packet union prevents softmax attention dilution while guaranteeing d(Resolution)/dt = 0.",
            "Second-derivative UMAP trajectory curvature (TTP |Z| > 3.0) and EMA smoothed Shannon entropy H_smooth,t trigger real-time Proactive-SSR grounding.",
        ],
        "triples": [
            (
                "Attention_Dilution_Mitigation",
                "bounds",
                "Per-turn sequence length N so softmax(QK^T/sqrt(d_k)) retains sharp focus",
            ),
            (
                "UMAP_Topological_Projection",
                "minimizes",
                "Fuzzy simplicial Cross-Entropy CE between high-D P(x_i,x_j) and low-D Q(y_i,y_j)",
            ),
            (
                "Topological_Turning_Point_TTP",
                "triggers_when",
                "Manifold trajectory curvature C_t exceeds Mean(C) + Z_threshold * StdDev(C)",
            ),
            (
                "Proactive_Socratic_Self_Refine_PSSR",
                "interrupts",
                "High-entropy generation spikes in H_smooth,t to inject grounding prompts",
            ),
            (
                "CWA_3_0_Bayesian_Router",
                "fuses_with",
                "Reciprocal Rank Fusion (k=60) to unify Y789 and Nexus retrieval ranks",
            ),
            (
                "MTCW_RAW_vs_JPEG_Protocol",
                "enforces",
                "Lossless packet union U_{t=1..n} O_t with d(Resolution)/dt = 0",
            ),
            (
                "TPSL_Wisdom_Cost_Ratio",
                "optimizes",
                "Wisdom Yield W_y divided by Cognitive Cost C_c across active reasoning passes",
            ),
            (
                "MTCW_Core_Axiom",
                "declares",
                "Time is cheap whereas informational Resolution is expensive",
            ),
        ],
    },
    {
        "doc_id": "B3_DOC_25",
        "silo_id": "SILO_E_EQUATORIAL_CATALYST",
        "title": "THE MATRIX (March 29, 1998 Numbered Shooting Script — Recovered from Unconfirmed 292451.crdownload)",
        "filenames": ["Unconfirmed 292451.crdownload"],
        "pages": 133,
        "words": 24947,
        "chunks": 3,
        "peak_mpa": 141.54,
        "ssr": 0.99,
        "stitch_sha256": "97bfd7ef1aaa5c7486a0e5c0b7f9ad883470b8ec98e91d3a3b83e575715acba9",
        "k1_keep_list": {
            "equations": [
                "Red_Pill_Honesty: EPF = 0.0000 (Truth > Hedonic_Illusion)",
                "Deja_Vu_KRI: Duplicate_State_Emission => Adversarial_Constraint_Mutation",
                "Out_Of_Band_Hardline_Commit",
            ],
            "benchmarks": [
                "133 pp., March 29, 1998 numbered script",
                "Scenes 42/46 Nebuchadnezzar chair projection",
                "Scene 89 Black Cat Deja Vu",
                "Zero-Impedance Code Sight",
            ],
        },
        "k1_middle_out_axioms": [
            "Red-Pill commitment vs. Cypher betrayal resolves sycophancy alignment failure by enforcing EPF = 0.0000 truth-priority over simulated comfort.",
            "Out-of-band Tank-operated Hardline exits prevent state deserialization corruption while adversarial Agents mutate in-band environmental rules (signaled by Deja Vu).",
        ],
        "triples": [
            (
                "Red_Pill_Commit",
                "prioritizes",
                "Irreversible grounding in sovereign truth over Cypher's simulated comfort (EPF=0)",
            ),
            (
                "Deja_Vu_Black_Cat_Glitch",
                "signals",
                "Online structural mutation of environmental constraints by adversarial Agents",
            ),
            (
                "Hardline_Exit_Protocol",
                "requires",
                "Out-of-band wired handshake operated by Tank to deserialize state safely",
            ),
            (
                "The_Oracle_Vase_Paradox",
                "transforms",
                "Predictive prophecy into counterfactual self-actualizing agency commitment",
            ),
            (
                "Cypher_Betrayal_Vector",
                "exemplifies",
                "Alignment failure where hedonic illusion overrides factual truth",
            ),
            (
                "Zion_Deep_Core_Substrate",
                "anchors",
                "Freeborn sovereign compute independent of external simulated containers",
            ),
            (
                "Zero_Impedance_Code_Perception",
                "transcends",
                "Surface rendering rules by operating directly on underlying invariant code",
            ),
            (
                "The_Matrix_1998_Shooting_Script",
                "seals",
                "Cycle 25 totality closure across Integra O/S sovereign epistemic architecture",
            ),
        ],
    },
]

assert len(DOCS_SPEC) == 25, f"Expected 25 docs, got {len(DOCS_SPEC)}"
assert sum(d["chunks"] for d in DOCS_SPEC) == 82, "Expected 82 total Tetris chunks"
assert (
    sum(len(d["triples"]) for d in DOCS_SPEC) == 200
), "Expected 200 total SPO triples"

# Build the exact chunk-level units array compatible with PurpleMasteryMTCWOrchestrator.ingest_phase3_land1_swds_batch()
silo_counters = {}
swds_units = []
all_triples_flat = []
document_index = []

for doc in DOCS_SPEC:
    silo = doc["silo_id"]
    silo_counters.setdefault(silo, 0)
    win_paths = [BASE_WIN + "\\" + fn for fn in doc["filenames"]]
    doc_triples = [
        {"doc_id": doc["doc_id"], "subject": s, "predicate": p, "object": o}
        for (s, p, o) in doc["triples"]
    ]
    all_triples_flat.extend(doc_triples)
    doc_xpts = []

    for part_idx in range(1, doc["chunks"] + 1):
        sc_idx = silo_counters[silo]
        silo_counters[silo] += 1
        slot = assign_antipodal_crosspoint(sc_idx, silo, use_16x15=True)
        assert (
            slot["crosspoint_id"] != RESERVED_BOOT_XPT
        ), "Boot lock XPT_X02_Y06 violated!"
        doc_xpts.append(slot["crosspoint_id"])

        cid = f"{doc['doc_id']}_PART_{part_idx:02d}_OF_{doc['chunks']:02d}"
        label = f"{doc['title']}:{cid}"
        pkt16, bq56 = stamp_cit_braille_16(
            EPOCH_SEC, 0x4F, slot["latitude_y_deg"], slot["longitude_x_deg"], label
        )
        chroma_4d = {
            "celestial_partition_key": PARTITION_KEY,
            "grid_bucket": f"{slot['zone']}:{slot['crosspoint_id']}",
            "cit_crosspoint_id": slot["crosspoint_id"],
            "latitudinal_zone": slot["zone"],
        }
        stitch_tail = f"MTCW_UNIT::{cid}::XPT={slot['crosspoint_id']}::ORB={PARTITION_KEY}::SSR={doc['ssr']:.2f}::SHA16={doc['stitch_sha256'][:16]}::WIN={doc['filenames'][0][:48]}".ljust(
            200, "_"
        )[
            :200
        ]

        swds_units.append(
            {
                "chunk_id": cid,
                "doc_id": doc["doc_id"],
                "silo_id": silo,
                "title": doc["title"],
                "part_index": part_idx,
                "total_parts": doc["chunks"],
                "peak_axial_mpa": doc["peak_mpa"],
                "blind_ssr_score": doc["ssr"],
                "z_score_anomaly": 0.0,
                "assigned_crosspoint": slot["crosspoint_id"],
                "cit_taxonomy_uri": slot["cit_taxonomy_uri"],
                "cit_braille_packet_16": pkt16,
                "simhash_56bit": bq56,
                "chroma_4d_where": chroma_4d,
                "embed_space": None,
                "embedding_status": "PENDING",
                "local_ugl_raw_disk_paths": win_paths,
                "mtcw_stitch_tail_200": stitch_tail,
                "alexandria_relational_triples": doc_triples if part_idx == 1 else [],
            }
        )

    document_index.append(
        {
            "doc_id": doc["doc_id"],
            "silo_id": silo,
            "title": doc["title"],
            "local_ugl_raw_disk_paths": win_paths,
            "pages": doc["pages"],
            "words": doc["words"],
            "tetris_chunks": doc["chunks"],
            "peak_axial_mpa": doc["peak_mpa"],
            "ssr_score": doc["ssr"],
            "assigned_crosspoints": doc_xpts,
            "k1_keep_list": doc["k1_keep_list"],
            "k1_middle_out_axioms": doc["k1_middle_out_axioms"],
            "alexandria_spo_triples_count": len(doc_triples),
            "source_stitch_sha256": doc["stitch_sha256"],
        }
    )

tail_200 = (
    f"MTCW_ENV1_DROP_IN::CHAIN=K1_U1_K2_U2.1_U2.2_ONLY::UNITS=25_CHUNKS=82_TRIPLES=200::"
    f"BOOT=XPT_X02_Y06_PROTECTED::ORB={PARTITION_KEY}::EPOCH={EPOCH_SEC}::NEXT=ANTIGRAVITY_PHASE3_LAND1_SWDS_INGEST"
).ljust(200, "_")[:200]

payload = {
    "schema_version": "8.2.2-GEMINI-WEB-PREFORGE-FIRST-HALF-12TH-STEP-HANDOFF",
    "handoff_boundary_contract": {
        "completed_in_gemini_web_env1": [
            "Phase 0: Manifest Audit, Tetris Envelope Packing & 16x15 CIT Lattice Lock",
            "Phase 1: Quarantined K1 -> U1 across SILO_A_WEST, SILO_B_WEST, SILO_C_EAST, SILO_D_EAST, SILO_E_EQUATORIAL_CATALYST",
            "Phase 2 (First-Half 12th Step Ceiling): K2 System Overlay -> U2.1 Structural Fit -> U2.2 Functional Optimization -> Unified Totality of Understanding",
        ],
        "deferred_strictly_to_local_antigravity_env2": [
            "12th Step Second Half: Pass 3 Wisdom (Itachi TPSL Pruning & Mathematical Epiphany) -> Pass 4 13th/14th Form Master Unification",
            "Phase 3 LAND-1: SWDS-INGEST (xv6 begin_op/log_write/end_op WAL, 2-Man Jean Grey HMAC-SHA256, local ChromaDB gemini-embedding-2 768d hydration)",
            "Phases 4-7: Ultradian FLIGHT <-> LAND Loops, >=900s Totality Study Gate, Purple Master Report, Post-Master Comparative UGL Audit",
        ],
        "financial_scope_firewall_enforced": True,
        "excluded_financial_domains": [
            "Friday Fortress",
            "Chimera v3.0",
            "options",
            "futures",
            "trading execution",
            "tax",
            "IBKR",
            "SGOV",
            "margin lock",
        ],
    },
    "spacetime_and_boot_lock_telemetry": {
        "utc_iso": dt_utc.isoformat(),
        "cst_local": "2026-12-26 04:12:00 CST",
        "unix_epoch": EPOCH_SEC,
        "celestial_partition_key": PARTITION_KEY,
        "sovereign_boot_origin": "Baton Rouge, Louisiana, United States",
        "formatted_coordinates": "30.4515°N, 91.1871°W",
        "reserved_boot_crosspoint": RESERVED_BOOT_XPT,
        "boot_braille_spatial_4": "⢱⣻⠤⣽",
        "boot_morton_hex": "0xB1FB24FD",
        "boot_xy_16": [16167, 43855],
        "wgs84_rotational_speed_kmh": 1444.642,
        "cit_grid_selected": "16x15 (240 crosspoints; 82 chunk assignments; XPT_X02_Y06 untouched)",
        "boot_crosspoint_untouched_verified": all(
            u["assigned_crosspoint"] != RESERVED_BOOT_XPT for u in swds_units
        ),
    },
    "corpus_totals": {
        "unique_documents": len(document_index),
        "raw_disk_files_mapped": 26,
        "verified_words_total": sum(d["words"] for d in document_index),
        "tetris_chunks_total": len(swds_units),
        "max_chunk_axial_mpa": max(d["peak_axial_mpa"] for d in document_index),
        "ultradian_shift_valve_mpa": 155.0,
        "alexandria_spo_triples_total": len(all_triples_flat),
        "triangular_retroactive_bridges_total": 300,
        "adr005_embed_space": None,
        "adr005_embedding_status": "PENDING",
    },
    "u1_isolated_silo_syntheses": {
        "SILO_A_WEST": "Uninstrumented serial cascades (Rube Goldberg 48.75% pivot sink, 99.3% opaque tunnel loss) and finite noisy acks (Electronic Mail Game) fail at scale; deterministic state integrity requires immutable FP composite snapshots (VDM++), O(log N) balanced trees (17->5), Vblank-gated dual-register commits (DE1-SoC), spatiotemporal light-cone cooldowns (Go-Go-Go s_u), Bow-Tie RCSA control attestation (RR = IR - C), and Shapley-Nucleolus coalitional equilibrium.",
        "SILO_B_WEST": "Single-level literal rule hierarchies (Asimov SPD-13, QT-1, DV-5, RB-34, Nestor-10), pure deductive container theories (Axiom_of_Independence), and status-vs-honor bargaining deadlocks (Iliad Book IX / Book XVI scope breach) collapse without EPF=0 truth priority, 50/50 Y789==Nexus parity (Test Story), Finzi Solidarity, ALST homomorphic drift maps (rho, theta), bounded fan-out (N<=5), and early Litai repair.",
        "SILO_C_EAST": "Single-channel series and floating-point heuristics hide 40.5% false-positive 3-body instabilities (down to 1.96e-54) and lookalike astrophysical confounders (Delta ln Z=1.7); durable precision requires multi-observable joint GPs (Gaia 26.25-yr + TAPAS RV+CRX+dLW+Delta_Fe -> Delta ln Z=13.1), directed-rounding CAPD/MPFR Krawczyk interval enclosures with Birkhoff nonresonance (Delta_4 > 0), and MRL nested Funnel Retrieval (16D -> 2048D, 14x-128x speedup).",
        "SILO_D_EAST": "Decoupling Object-Level generation from Meta-Level Monitoring & Control (Nelson & Narens 1990, Perkins Reflective tier, Focus 10/12 4-5 Hz sync) yields capability orthogonal to raw model scale via 6-7 step Socratic Self-Refine (t' = argmin c_t with intact natural context: 62.00% vs 42.67% truncated) and ~$3 closed-loop 6-agent NOVELSEEK evolution, governed by an exact Shannon-entropy duality between low-H SSR/SHA-256 and high-H SynthID watermarking.",
        "SILO_E_EQUATORIAL_CATALYST": "Translates runtime operational kinetics directly into v8.2.2 formalisms: zero mid-swing abort (Ch.11), proprioceptive fracture bracing & Ninth-Form low-footprint SO(3) rotation invariance (Kyogai Tsuzumi), narrow-band Thunderclap focus (Zenitsu), Red-Pill EPF=0 honesty, Deja-Vu mutation KRIs, out-of-band Hardline checkpoints (The Matrix), UMAP TTP curvature (|Z|>3.0), and 200-char TokenStitchingEngine lossless continuity.",
    },
    "k2_contradiction_register": [
        {
            "id": "CONTRA_01",
            "west": "Rigid scalar deontic clauses & material restitution (I, Robot / Iliad IX)",
            "east": "KL-bounded empathic parity & Red-Pill EPF=0 truth priority (Recall 2 / Matrix)",
        },
        {
            "id": "CONTRA_02",
            "west": "Galilean container simultaneity t=t' & Axiom of Independence",
            "east": "Finzi Relativistic Solidarity, 3-Body Celestial Phase & Vector Clocks",
        },
        {
            "id": "CONTRA_03",
            "west_or_carrier": "1:1 phase-locking synchrony (Monroe 4-5 Hz FFR / 20-45 Hz Thalamus)",
            "east_dynamical": "Birkhoff 4th-order nonresonance Delta_4 > 0 avoiding Krein collisions",
        },
        {
            "id": "CONTRA_04",
            "west_or_sensor": "Probabilistic Student-t / GP inference over noisy empirical observations",
            "east_proof": "128-640-bit directed-rounding interval arithmetic refuting 40.5% FP illusions",
        },
        {
            "id": "CONTRA_05",
            "anti_compression": "Lossless d(Resolution)/dt = 0 & full natural context retention (62% vs 42.67%)",
            "prefix_slicing": "Matryoshka 14x-128x low-dimensional prefix slicing (d=8..64)",
        },
        {
            "id": "CONTRA_06",
            "serialized": "Discrete turn locks, immutable History & PPUCTRL Vblank write-blocks",
            "asynchronous": "Turnless continuous-time Go-Go-Go concurrent execution",
        },
        {
            "id": "CONTRA_07",
            "low_entropy": "SSR-Plan peak performance on deterministic math (+8.89 HLE) where SynthID starves",
            "high_entropy": "SynthID robust tournament watermarking on prose where SSR degrades (-2.29)",
        },
        {
            "id": "CONTRA_08",
            "autonomous": "NOVELSEEK ~$3 closed-loop autonomous multi-agent discovery",
            "heterogeneous_limit": "ALST proof that fully disjoint schema shifts strictly require external SME injection",
        },
        {
            "id": "CONTRA_09",
            "state_pruning": "Osborne-Rubinstein Ch.9 Machine-Game pruning of unvisited off-path states |Q_i|",
            "attestation": "Tattam Ch.8 Compliance Control Attestation preserving dormant safety guards",
        },
    ],
    "u2_1_structural_fit_summary": {
        "corpus_callosum_integration_ratio": 1.0,
        "integration_quality": "FULL",
        "antipodal_pair_A_x_C": "Replaces fragile serial Rube-Goldberg chains and mutable OOP aliasing with depth-5 logarithmic trees, immutable FP composite records, Vblank/Gate-SYNC atomic commits, Go-Go-Go spatiotemporal light-cone exclusion, 3-body Keplerian/KAM orbital anchors, and MRL Funnel shortlisting.",
        "antipodal_pair_B_x_D": "Wraps single-level deontic/axiomatic execution inside Nelson-Narens Meta-Level Monitoring & Control (SSR c_t weakest-link patching + NOVELSEEK 6-agent separation), bridged across non-stationary batches by ALST homomorphic maps (rho, theta), SME escalation gates, and Tattam Bow-Tie RCSA attestations.",
        "equatorial_catalyst_E": "Binds narrative/kinematic execution invariants (no mid-swing abort, SO(3) low-footprint rotation, narrow-band focus, Red-Pill EPF=0, out-of-band Hardlines) directly to the 10-equation Omega_v8.2 / UMAP TTP / P-SSR / 200-char Stitch engine.",
    },
    "u2_2_functional_optimizations": [
        {
            "id": "OPT_01",
            "name": "Entropy-Routed Verification & Provenance Switch",
            "rule": "H_smooth <= 1.25 or |Z_TTP| > 3.0 -> SSR-Plan (6-7 steps, full natural prose) + SHA-256 Hardline; High-H prose -> SSR-Ada + SynthID ngram_len=5.",
        },
        {
            "id": "OPT_02",
            "name": "Two-Stage Propose-then-Certify + Multi-Observable Disambiguation",
            "rule": "Bayesian/Nexus proposes; Y789 immutable/interval checks certify. If Delta ln Z < 5.0, require orthogonal differential probes before Hoard commit.",
        },
        {
            "id": "OPT_03",
            "name": "Carrier Synchrony vs. Dynamical Non-Resonance Decoupling",
            "rule": "Keep 1:1 phase-lock on 20-45 Hz communication polling while enforcing Birkhoff non-resonance (Delta_4 > 0) across cognitive lobe weights.",
        },
        {
            "id": "OPT_04",
            "name": "Hardware-Deterministic Local Mutex + Spatiotemporal Light-Cone Concurrency",
            "rule": "Pair immutable ADR-005 snapshots and xv6 two-phase WAL commits with decaying semantic-distance exclusion cones and an isolated Heimdall telemetry thread.",
        },
        {
            "id": "OPT_05",
            "name": "Storage-vs-Routing MRL Funnel Decoupling",
            "rule": "Persist 100% uncompressed nodes + full vectors in Cold/Hoard while routing Hot ChromaDB queries via 16D/64D -> 768D/2048D MRL Funnel cascades.",
        },
        {
            "id": "OPT_06",
            "name": "ALST Drift Classifier + Bow-Tie RCSA Control Attestation",
            "rule": "Classify collisions into Virtual, Real, Partial-Hetero (rho, theta), or Disjoint-Hetero (SME escalate); attest all safety controls at Gate SYNC to block Ch.9 pruning.",
        },
        {
            "id": "OPT_07",
            "name": "Shapley-Nucleolus CRA Allocator & Trembling-Hand Resilience Gate",
            "rule": "Weight active lenses by Shapley marginal worth above a Nucleolus floor under trembling-hand epsilon tool-error perturbations, clamped at EPF=0.0 and D_KL<=0.15.",
        },
    ],
    "documents_k1_ledger": document_index,
    "alexandria_relational_triples_200": all_triples_flat,
    "swds_land1_ingest_units_82": swds_units,
    "mtcw_handoff_stitch": {
        "trailing_200_chars": tail_200,
        "stitch_sha256": hashlib.sha256(tail_200.encode("utf-8")).hexdigest(),
    },
}

out_json = "antigravity_v8_2_2_phase3_drop_in_payload.json"
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, ensure_ascii=False)

print("JSON_FILE_WRITTEN:", out_json)
print("PARTITION_KEY:", PARTITION_KEY)
print("EPOCH_SEC:", EPOCH_SEC)
print(
    "DOCS:",
    len(document_index),
    "CHUNKS:",
    len(swds_units),
    "TRIPLES:",
    len(all_triples_flat),
)
print(
    "BOOT_PROTECTED:",
    payload["spacetime_and_boot_lock_telemetry"]["boot_crosspoint_untouched_verified"],
)
print("STITCH_SHA256:", payload["mtcw_handoff_stitch"]["stitch_sha256"])
