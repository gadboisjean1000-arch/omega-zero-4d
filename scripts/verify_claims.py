"""Vérifie les affirmations mathématiques et normatives et fige leur statut.

Usage :
  python scripts/verify_claims.py --write   # réécrit docs/VERIFICATION_REPORT.md
  python scripts/verify_claims.py --check   # échoue si le rapport ou une preuve diverge
"""

from __future__ import annotations

import argparse
import ast
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import sympy as sp

from omega_zero.grpo_bridge import SupelaGRPOBridge
from omega_zero.models import (
    AuthorityLevel,
    CloudOmega,
    Container,
    Manque,
    ManqueStatus,
    Raccord,
    RaccordStatus,
)
from omega_zero.projection import Pi0Projector
from omega_zero.protocol import OmegaZeroEngine
from omega_zero.supela_laws import (
    DiscreteClassBBounds,
    FourBoundaryGate,
    GeoBoundingBox,
    GeoTopologyEngine,
    IntegrityStatus,
    MultiJurisdictionStructureCheck,
    NormativeLevel,
    ReversibleAppendOnlyLedger,
    SpaceTimeJurisdictionBin,
    ThawConditionGate,
    evaluate_sensor_integrity,
)
from omega_zero.supela_math_core import (
    FractalScaleAggregation,
    GenericThermodynamicStep,
    MetricResetContraction,
    ProofLatticeLevel,
    SGGv2Metric,
    SupelaStateTuple,
    VR22VitalityEvaluator,
    _is_symmetric_positive_semidefinite,
    verify_proof_lattice_axioms,
)

ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "docs" / "VERIFICATION_REPORT.md"
PAGES_WORKFLOW = ROOT / ".github" / "workflows" / "pages-encyclopedie.yml"
GDS_REGO = ROOT / "policies" / "gds_invariants.rego"
OMEGA_REGO_TEST = ROOT / "tests" / "rego" / "omega_zero_invariants_test.rego"


@dataclass(frozen=True)
class ClaimRow:
    claim_id: str
    enonce: str
    location: str
    status: str
    evidence: str


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def prove_lattice_and_authority() -> None:
    report = verify_proof_lattice_axioms()
    _require(report["all_axioms_verified"] is True, "treillis")
    _require(report["triples_checked"] == 125, "125 triplets")
    _require("galois_authority_monotone" not in report, "la clé Galois ne doit plus être publiée")
    elems = list(ProofLatticeLevel)
    for pi in elems:
        for requested in range(-3, 8):
            granted = min(max(0, requested), int(pi))
            _require(granted <= int(pi), "borne")
    # Pas de seconde application : ce n'est pas une connexion de Galois.
    _require(not hasattr(ProofLatticeLevel, "galois_adjoint"), "pas d'adjoint")


def prove_fractal() -> None:
    w1, w2, d1, d2 = sp.symbols("w1 w2 d1 d2", positive=True)
    # d_i >= 0 ; sympy positive=True est > 0, on traite aussi 0 par un point.
    p = w1 / (1 + d1) + w2 / (1 + d2)
    delta_eff = (w1 + w2) / p - 1
    samples = [(1, 1, sp.Integer(0), 3), (sp.Rational(1, 2), 4, sp.Rational(1, 7), sp.Rational(1, 7)), (3, 5, 2, 0)]
    for sample in samples:
        subs = dict(zip((w1, w2, d1, d2), sample, strict=True))
        eff = sp.N(delta_eff.subs(subs))
        lo = min(sample[2], sample[3])
        hi = max(sample[2], sample[3])
        _require(lo - sp.Float("1e-12") <= eff <= hi + sp.Float("1e-12"), f"gendarmes {sample}")
    numeric = FractalScaleAggregation(subsystems=((10.0, 5.0, 0.2), (8.0, 4.0, 0.05), (6.0, 3.0, 0.0))).evaluate()
    _require(numeric["theorem_verified"] is True, "exemple fractal")


def prove_generic() -> None:
    q, p, t0, gamma = sp.symbols("q p T0 gamma", real=True)
    grad_e = sp.Matrix([q, p, t0])
    grad_s = sp.Matrix([0, 0, 1])
    l_mat = sp.Matrix([[0, 1, 0], [-1, 0, 0], [0, 0, 0]])
    m_mat = gamma * sp.Matrix([[0, 0, 0], [0, t0, -p], [0, -p, p**2 / t0]])
    _require(sp.simplify(l_mat.T + l_mat) == sp.zeros(3), "antisymétrie")
    _require(sp.simplify(m_mat.T - m_mat) == sp.zeros(3), "symétrie")
    _require(sp.simplify(l_mat * grad_s) == sp.zeros(3, 1), "L grad S")
    _require(sp.simplify(m_mat * grad_e) == sp.zeros(3, 1), "M grad E")
    x_dot = l_mat * grad_e + m_mat * grad_s
    d_e = sp.simplify(grad_e.dot(x_dot))
    d_s = sp.simplify(grad_s.dot(m_mat * grad_s))
    _require(d_e == 0, "énergie")
    _require(sp.simplify(d_s - gamma * p**2 / t0) == 0, "entropie")
    # Forme factorisée γ p² / T0 : pour γ>0 et T0>0, p²≥0 donc dS/dt≥0, avec égalité ssi p=0.
    at_rest = d_s.subs({p: 0, t0: 2, gamma: sp.Rational(1, 2)})
    _require(at_rest == 0, "p=0 n'est pas strictement positif")
    step = GenericThermodynamicStep.canonical_3d_damped_oscillator(p=0.0, temperature=2.0, gamma=0.5)
    checked = step.verify_invariants()
    _require(checked["generic_valid"] is True and checked["dS_dt"] == 0.0, "code p=0")
    _require(_is_symmetric_positive_semidefinite([[1.0, 2.0], [2.0, 1.0]]) is False, "indéfinie")
    _require(_is_symmetric_positive_semidefinite([[0.0, 0.0], [0.0, 1.0]]) is True, "PSD singulière")


def prove_sgg() -> None:
    raw = (Fraction(1, 4), Fraction(3, 10), Fraction(3, 10), Fraction(3, 20), Fraction(1, 5))
    _require(sum(raw, Fraction(0)) == Fraction(6, 5), "somme brute")
    norm = tuple(Fraction(5, 6) * w for w in raw)
    _require(norm == (Fraction(5, 24), Fraction(1, 4), Fraction(1, 4), Fraction(1, 8), Fraction(1, 6)), "poids")
    _require(sum(norm, Fraction(0)) == 1, "simplexe")
    point = SGGv2Metric(Fraction(1), Fraction(0), Fraction(0), Fraction(0), Fraction(0)).evaluate()
    other = SGGv2Metric(Fraction(0), Fraction(1), Fraction(0), Fraction(0), Fraction(0)).evaluate()
    _require(point["scaling_identity_verified"] is True, "identité")
    _require(point["order_isomorphism_on_cube_verified"] is False, "cube")
    # Incomparables dans l'ordre produit : aucun des deux 5-uplets ne domine l'autre.
    x = (1, 0, 0, 0, 0)
    y = (0, 1, 0, 0, 0)
    _require(not all(a <= b for a, b in zip(x, y, strict=True)), "x ≰ y")
    _require(not all(b <= a for a, b in zip(x, y, strict=True)), "y ≰ x")
    _require(point["sgg_norm_exact"] != other["sgg_norm_exact"], "scores distincts")


def prove_grpo() -> None:
    analysis = SupelaGRPOBridge.analyze_zero_loss_nonzero_grad(
        theta=[0.25, -0.10, 0.40, -0.35],
        rewards=[1.0, 0.2, 0.8, 0.0],
    )
    _require(abs(analysis.scalar_loss) < 1e-12, "perte nulle")
    _require(analysis.grad_norm > 1e-6, "gradient non nul")
    err = max(abs(a - b) for a, b in zip(analysis.analytical_grad, analysis.finite_diff_grad, strict=True))
    _require(err < 1e-7, "différences finies")
    # Preuve symbolique : au point θ_old, ratio=1 et somme des avantages nulle ⇒ L=0,
    # et ∂L/∂θ_j = -A_j / n.
    a1, a2, n = sp.symbols("A1 A2 n", real=True)
    loss = -(a1 + a2) / n
    _require(sp.simplify(loss.subs(a2, -a1)) == 0, "somme nulle")
    grad1 = sp.diff((-(a1 + a2) / n), a1)
    _require(sp.simplify(grad1 + 1 / n) == 0, "composante")


def prove_pi0_and_k() -> None:
    state = SupelaStateTuple(["INIT"], ["E"], ["C"], frozenset({"A"}))
    nxt = state.advance({"B"}).reset_contradictions_only_in_c()
    _require(state.knowledge_register <= nxt.knowledge_register and nxt.contradictions == [], "K")
    cloud = CloudOmega()
    cloud.manques["M"] = Manque(
        id="M",
        question="q",
        contexte="c",
        origine="o",
        dependances=[],
        autorite="AUCUNE",
        temps="t",
        statut=ManqueStatus.OUVERT,
    )
    cloud.raccords["R"] = Raccord(
        id="R",
        label="c",
        source="A",
        target="B",
        origin_node="N",
        status=RaccordStatus.CANDIDAT,
        authority_level=AuthorityLevel.AUCUNE,
        evidence_level=AuthorityLevel.AUCUNE,
    )
    projector = Pi0Projector()
    once = projector.project(cloud)
    twice = projector.project(once)
    _require(once == twice and once.dropped_provisional == ["R:CANDIDAT"], "idempotence dataclass")


def prove_policy_gates() -> None:
    mute = evaluate_sensor_integrity("s", expected_digest="a", observed_digest=None, sensor_reachable=False)
    bad = evaluate_sensor_integrity("s", expected_digest="a", observed_digest="b", sensor_reachable=True)
    good = evaluate_sensor_integrity("s", expected_digest="a", observed_digest="a", sensor_reachable=True)
    _require((mute.exit_code, bad.exit_code, good.exit_code) == (3, 1, 0), "zéros")
    gate = FourBoundaryGate(True, True, True, True, human_ratification=False).evaluate()
    _require(gate["promotion_authorized"] is False, "non-transitivité")
    thaw = ThawConditionGate(True, 20.0, 0, 0, IntegrityStatus.DIGEST_CONCORDANT, 0, False).evaluate()
    _require(thaw["thaw_allowed"] is False and thaw["p_runtime"] and thaw["p_closure"] and thaw["p_integrity"], "dégel")
    opened = ThawConditionGate(True, 20.0, 0, 0, IntegrityStatus.DIGEST_CONCORDANT, 0, True).evaluate()
    _require(opened["thaw_allowed"] is True, "équivalence")


def prove_replay() -> None:
    first = ReversibleAppendOnlyLedger.make_event(
        sequence_no=1,
        event_type="INIT",
        payload={"x": 1},
        previous_event_hash="GENESIS",
        actor_id="a",
        authority_class="RATIFIED_HUMAN",
    )
    second = ReversibleAppendOnlyLedger.make_event(
        sequence_no=2,
        event_type="SET",
        payload={"x": 9},
        previous_event_hash=str(first["event_hash"]),
        actor_id="b",
        authority_class="PROPOSED",
    )
    extended = ReversibleAppendOnlyLedger.retract_r_star(
        [first, second], target_sequence=1, reason="r", ratified_by="a"
    )
    replayed = ReversibleAppendOnlyLedger.replay(extended)
    _require(replayed["data"] == {"x": 1} and replayed["sequence_no"] == 3 and len(extended) == 3, "R*")
    _require(ReversibleAppendOnlyLedger.verify_sqlite_append_only_triggers()["triggers_verified"] is True, "sqlite")


def prove_rectangles() -> None:
    parent = GeoBoundingBox("P", "p", -74.0, 45.0, -70.0, 47.0)
    west = GeoBoundingBox("W", "w", -74.0, 45.0, -72.0, 47.0)
    east = GeoBoundingBox("E", "e", -72.0, 45.0, -70.0, 47.0)
    clean = GeoTopologyEngine.verify_topology(parent, [west, east])
    overlap = GeoBoundingBox("O", "o", -72.5, 45.5, -71.5, 46.5)
    dirty = GeoTopologyEngine.verify_topology(parent, [west, east, overlap])
    _require(clean["topology_valid"] is True and dirty["rule_must_not_overlap"] is False, "AABB")
    _require("géodésique" not in str(clean), "le résultat ne dit pas géodésique")


def prove_banach_bound() -> None:
    kappa = sp.Rational(9, 10)
    theta = sp.Rational(81, 100)
    distance = sp.Integer(1)
    # κ^2 * d = θ, donc le retour strict demande 3 pas.
    ratio = sp.log(theta / distance) / sp.log(kappa)
    k_star = sp.floor(ratio) + 1
    _require(k_star == 3, "formule")
    _require(distance * kappa**2 == theta, "égalité au pas 2")
    _require(distance * kappa**3 < theta, "strict au pas 3")
    checked = MetricResetContraction(initial_distance=1.0, contraction_kappa=0.9, critical_threshold=0.81)
    _require(checked.verify_convergence()["guaranteed_steps_k_star"] == 3, "code")


def prove_load_counterexample() -> None:
    box = Container(
        container_id="c",
        bytes_limit=10_000,
        objects_limit=100,
        edges_limit=100,
        latency_limit_ms=1000.0,
        observed_latency_ms=0.0,
    )
    box.add_object("o", {"payload": "x" * 80})
    used = box.used_bytes()
    _require(used >= 80, "octets")
    raw_max = max(used, len(box.objects), len(box.edges), box.observed_latency_ms)
    ratios = box.compute_load()
    _require(raw_max >= 0.80 and ratios["load"] < 0.80, "la formule brute et le code divergent")


def prove_merge_history() -> None:
    def history(order: tuple[str, ...]) -> list[str]:
        engine = OmegaZeroEngine()
        nodes = {n: engine.register_local_node(n, "X", "Y", "A") for n in ("L1", "L2", "L3", "L4")}
        payloads = {
            "L1": {"raccords": [{"id": "R-002", "label": "Collectif", "status": "CANDIDAT"}]},
            "L2": {"raccords": [{"id": "R-002", "label": "Collectif L2", "status": "CANDIDAT"}]},
            "L3": {"raccords": [{"id": "R-004", "label": "Interdit", "status": "CANDIDAT"}]},
            "L4": {"raccords": [{"id": "R-003", "label": "Revue", "status": "CANDIDAT"}]},
        }
        deltas = {}
        for name in order:
            contradictions = ["C-001"] if name == "L2" else []
            deltas[name] = engine.build_delta(nodes[name], f"Δ-{name}", "t", payloads[name], contradictions=contradictions)
        for name in order:
            engine.merge_delta(deltas[name])
        return [str(item["delta_id"]) for item in engine.cloud.history if item.get("kind") == "MERGE_DELTA"]

    left = history(("L1", "L2", "L3", "L4"))
    right = history(("L4", "L3", "L2", "L1"))
    _require(left != right, "historique dépend de l'ordre")


def prove_law12_and_pyramid_and_files() -> None:
    bounds = DiscreteClassBBounds.verify_all()
    _require(bounds["status"] == "FAUX" and bounds["all_bounds_verified"] is False, "LAW-12")
    _require(bounds["b1_ignores_diverging_sequence"] is True, "divergence ignorée")
    _require(bounds["b3_irreversible_count_hardcoded_zero"] is True, "B3")
    for x1 in range(-5, 6):
        for x2 in range(-5, 6):
            _require(abs(2 * x1 - 2 * x2) == 2 * abs(x1 - x2), "Lipschitz de la multiplication")
    t_max = 100
    _require(all((t_max - t) >= 0 for t in range(t_max + 1)), "arithmétique")
    echo = MultiJurisdictionStructureCheck(
        structure_id="FICTIF",
        corporate_domicile="Nulle part",
        contract_governing_law="Clause privée",
        arbitration_framework="Aucun",
        ip_treaty_anchor="Aucun",
        osbl_quebec_part_iii=False,
        osbl_non_distribution_enforced=False,
        economic_substance_verified=True,
        crs_tax_transparency_enforced=True,
        mandatory_public_order_respected=True,
    ).evaluate()
    _require(echo["compliant_model"] is True, "drapeaux recopiés")
    _require(echo["verdict"] != "ALIGNEMENT_NORMATIF_VERIFIE_SOUS_REVUE_JURISTE", "verdict retiré")
    _require(not GDS_REGO.exists(), "gds_invariants.rego absent")
    rego_text = OMEGA_REGO_TEST.read_text(encoding="utf-8")
    test_count = sum(1 for line in rego_text.splitlines() if line.startswith("test_"))
    _require(test_count == 31, f"31 tests Rego, obtenu {test_count}")
    pages = PAGES_WORKFLOW.read_text(encoding="utf-8")
    _require("push:" in pages and "workflow_dispatch:" in pages, "Pages n'est plus manuel")
    tree = ast.parse((ROOT / "src" / "omega_zero" / "supela_laws.py").read_text(encoding="utf-8"))
    _require(any(isinstance(node, ast.ClassDef) and node.name == "DiscreteClassBBounds" for node in tree.body), "classe")
    vitality = VR22VitalityEvaluator(value=2.0, complexity=2.0)
    _require(vitality.vitality_ratio == 1.0 and vitality.vitality_ok is True, "VR22")
    bins = [
        SpaceTimeJurisdictionBin("a", "Z", "t", "main", NormativeLevel.L1_ORDRE_PUBLIC_NATIONAL, "h1"),
        SpaceTimeJurisdictionBin("b", "Z", "t", "other", NormativeLevel.L1_ORDRE_PUBLIC_NATIONAL, "h2"),
    ]
    before = [(item.bin_id, item.state_hash) for item in bins]
    detected = GeoTopologyEngine.detect_branch_version_conflicts(bins)
    after = [(item.bin_id, item.state_hash) for item in bins]
    _require(detected["conflicts_detected"] == 1 and before == after, "détection sans mutation")


def collect_rows() -> list[ClaimRow]:
    q = "quarantine/claims"
    return [
        ClaimRow("MAT-00-K", "K_t ⊆ K_{t+1} et reset de C conserve K pour SupelaStateTuple", "src/omega_zero/supela_math_core.py", "DEMONTRE", "scripts/verify_claims.py : union et copie"),
        ClaimRow("MAT-00-PI0", "Π₀(Π₀(S)) = Π₀(S) sur le dataclass, y compris dropped_provisional", "src/omega_zero/projection.py", "DEMONTRE", "scripts/verify_claims.py : égalité après correction"),
        ClaimRow("MAT-01-TREILLIS", "G0≺…≺G4 avec min/max est un treillis borné fini (125 triplets)", "src/omega_zero/supela_math_core.py", "DEMONTRE", "scripts/verify_claims.py : verify_proof_lattice_axioms"),
        ClaimRow("MAT-01-AUTORITE", "α(π,r)=min(max(0,r),π) ≤ π et monotone en π", "src/omega_zero/supela_math_core.py", "DEMONTRE", "scripts/verify_claims.py : boucle entière"),
        ClaimRow("GALOIS", "Cette borne est une connexion de Galois", "docs/constitution/FORMALISATION_MATHEMATIQUE_UNIFIEE.md", "FAUX", f"{q}/GALOIS.md"),
        ClaimRow("VR-FRACTAL", "Δ_eff est la moyenne harmonique pondérée et Δ_min ≤ Δ_eff ≤ Δ_max", "docs/constitution/FORMALISATION_MATHEMATIQUE_UNIFIEE.md", "DEMONTRE", "scripts/verify_claims.py : sympy + échantillon"),
        ClaimRow("GENERIC-FINI", "L antisymétrique, M symétrique PSD, dégénérescences ⇒ dE/dt=0 et dS/dt≥0", "src/omega_zero/supela_math_core.py", "DEMONTRE", "scripts/verify_claims.py : sympy, oscillateur 3D"),
        ClaimRow("GENERIC-STRICT", "dS/dt = γ p²/T0 > 0 pour tout p", "docs/constitution/FORMALISATION_MATHEMATIQUE_UNIFIEE.md", "FAUX", f"{q}/GENERIC-ENTROPIE-STRICTE.md ; contre-exemple p=0"),
        ClaimRow("SGG-POIDS", "Somme brute 6/5 et SGG_norm=(5/6)·SGG_raw, somme 1", "src/omega_zero/supela_math_core.py", "DEMONTRE", "scripts/verify_claims.py : Fraction"),
        ClaimRow("SGG-ISOMORPHISME", "Isomorphisme d'ordre du cube [0,1]^5", "docs/constitution/FORMALISATION_MATHEMATIQUE_UNIFIEE.md", "FAUX", f"{q}/SGG-ISOMORPHISME.md"),
        ClaimRow("SGG-EXECUTE", "SGG_v2 n'est pas exécuté en Python", "docs/constitution/fiches/MAT-08-PATTERNS-LAS.yaml", "FAUX", f"{q}/SGG-NON-EXECUTE.md"),
        ClaimRow("GRPO-GRADIENT", "Sur la politique softmax jouet, L(θ_old)=0 et ∇L≠0", "src/omega_zero/grpo_bridge.py", "DEMONTRE", "scripts/verify_claims.py : symbole + différences finies"),
        ClaimRow("REWARD-HORS-CODE", "Reward(x) ⇏ Vérité(x) comme théorème hors du pont", "docs/constitution/fiches/MAT-07-REWARD-NOT-TRUTH.yaml", "CONJECTURE", "Le pont refuse la promotion ; cela ne démontre pas une thèse épistémique générale"),
        ClaimRow("LAW-03", "Capteur muet ⇒ sortie 3, divergence ⇒ 1, concordance ⇒ 0", "src/omega_zero/supela_laws.py", "DEMONTRE", "scripts/verify_claims.py : trois branches"),
        ClaimRow("LAW-05", "(capacité ∧ permission ∧ preuve ∧ signature) sans humain ne promeut pas", "src/omega_zero/supela_laws.py", "DEMONTRE", "scripts/verify_claims.py : contre-exemple booléen"),
        ClaimRow("LAW-06", "Dégel équivaut aux quatre prédicats du ThawConditionGate", "src/omega_zero/supela_laws.py", "DEMONTRE", "scripts/verify_claims.py"),
        ClaimRow("LAW-07", "R* restaure l'état cible et allonge le journal ; UPDATE/DELETE SQLite bloqués", "src/omega_zero/supela_laws.py", "DEMONTRE", "scripts/verify_claims.py"),
        ClaimRow("LAW-12", "Trois bornes de classe B prouvées et quatre indécidables via Rice, Gödel, Turing", "src/omega_zero/supela_laws.py", "FAUX", f"{q}/LAW-12.md"),
        ClaimRow("TZI-SCALAIRE", "Borne k* du retour strict pour d_{k}≤κ^k d0", "src/omega_zero/supela_math_core.py", "DEMONTRE", "scripts/verify_claims.py : κ=0.9, θ=0.81 ⇒ k*=3"),
        ClaimRow("TZI-SUPELA", "Cette borne est le théorème du zéro de Supela", "docs/constitution/fiches/MAT-00-ZERO-INT.yaml", "CONJECTURE", "Extension candidate ; CONTR-Z0-TENSION reste ouverte"),
        ClaimRow("AABB", "Recouvrement, couverture et trou d'aire pour des rectangles en degrés", "src/omega_zero/supela_laws.py", "DEMONTRE", "scripts/verify_claims.py"),
        ClaimRow("GEO-ISO", "Topologie géodésique et conformité ISO 19115-1 / ISO 19139", "src/omega_zero/supela_laws.py", "FAUX", f"{q}/GEO-ISO-19115.md"),
        ClaimRow("PYRAMIDE-CONFORME", "Conformité juridique vérifiée de la pyramide", "src/omega_zero/supela_laws.py", "FAUX", f"{q}/PYRAMIDE-CONFORME.md"),
        ClaimRow("MERGE-HISTORIQUE", "L'état de fusion complet est identique pour toute permutation", "docs/constitution/fiches/MAT-05-MERGE-STAR.yaml", "FAUX", f"{q}/MERGE-RESULTAT-IDENTIQUE.md"),
        ClaimRow(
            "MERGE-24",
            "Pour les quatre deltas fixes L1..L4, la projection (autorité, provenance, contradictions) est la même sur les 24 permutations",
            "tests/test_properties_hypothesis.py",
            "DEMONTRE",
            "Énumération exhaustive de S4 dans test_e3_exhaustive_all_24_permutations_preserve_authority_and_provenance",
        ),
        ClaimRow("LOAD-BRUT", "Load = max(Bytes, Objects, Edges, Latency)", "docs/constitution/fiches/MAT-03-REVIDAGE-LOAD.yaml", "FAUX", f"{q}/LOAD-MAX-BRUT.md"),
        ClaimRow("LOAD-RAPPORTS", "Load = max des quatre rapports used/limit", "src/omega_zero/models.py", "DEMONTRE", "scripts/verify_claims.py : contre-exemple du max brut"),
        ClaimRow("ISO-GDS-2026", "ISO-GDS-2026 est une norme ISO", "scripts/build_encyclopedie.py", "FAUX", f"{q}/ISO-GDS-2026.md"),
        ClaimRow("PAGES-MANUEL", "Le workflow Pages est strictement manuel", "scripts/build_encyclopedie.py", "FAUX", f"{q}/PAGES-WORKFLOW-MANUEL.md"),
        ClaimRow("GDS-REGO-ABSENT", "policies/gds_invariants.rego prouve 13/13 dans ce dépôt", "docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md", "FAUX", f"{q}/GDS-REGO-ABSENT.md"),
        ClaimRow("NORME-SSDF", "Conformité prouvée à NIST SP 800-218 (SSDF)", "docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md", "FONCTIONNEL_NON_PROUVE", f"{q}/NORMES-PROUVE.md ; édition courante : SP 800-218 Version 1.1 (février 2022), profil compagnon SP 800-218A (juillet 2024), non substitutif"),
        ClaimRow("NORME-SLSA", "Alignement SLSA prouvé par l'empreinte de opa et cosign", "docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md", "FONCTIONNEL_NON_PROUVE", f"{q}/NORMES-PROUVE.md"),
        ClaimRow("NORME-27001", "Conformité ISO/IEC 27001:2022", "docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md", "NON_VERIFIABLE", "Édition 2022 toujours la base ; amendement 1:2024 (action climatique) non cité ; aucune clause ni certificat"),
        ClaimRow("NORME-42001", "Conformité ISO/IEC 42001:2023 et NIST AI RMF 1.0", "docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md", "NON_VERIFIABLE", "42001:2023 est l'édition internationale courante (les adoptions EN 2026 reproduisent ce texte). AI RMF 1.0 (2023-01-26) n'est pas retiré ; profil génératif NIST AI 600-1 (2024-07-26) compagnon. Révision annoncée, pas publiée comme remplacement au 2026-04-07. Aucune clause."),
        ClaimRow("NORME-19011", "ISO 19011 cité et à jour", "dépôt entier", "NON_VERIFIABLE", "Aucune occurrence. Édition courante : ISO 19011:2026 (publiée 2026-05-27), qui retire ISO 19011:2018"),
        ClaimRow("NORME-AI-ACT", "Conformité au règlement européen sur l'IA et à la Loi 25", "docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md", "NON_VERIFIABLE", "Règlement (UE) 2024/1689 et Loi 25 existent ; aucun article n'est cité ni certifié"),
        ClaimRow("NORME-NIS2-DORA", "Conformité NIS2 et DORA", "docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md", "NON_VERIFIABLE", "Directive (UE) 2022/2555 et règlement (UE) 2022/2554 : éditions citées exactes, sans article démontré"),
        ClaimRow("A12-MOT", "La règle A12 est un théorème parce que le script retourne zéro orphelin", "docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md", "FONCTIONNEL_NON_PROUVE", f"{q}/NORMES-PROUVE.md"),
        ClaimRow("MAT-02-CYCLE", "Le cycle ACTIF→LATENT→RÉOUVERT est prouvé", "docs/constitution/fiches/MAT-02-ETATS-4D.yaml", "FONCTIONNEL_NON_PROUVE", "Machine testée, sans preuve de toutes les transitions hors des tests"),
        ClaimRow("MAT-08-PARITE", "La parité HTML est un théorème", "docs/constitution/fiches/MAT-08-TESTS-PARITE.yaml", "FONCTIONNEL_NON_PROUVE", "Contrôle exécutable de la chaîne générée"),
        ClaimRow("REFLPROB", "Réflexivité probatoire", "docs/constitution/fiches/MAT-01-REFLPROB.yaml", "CONJECTURE", "Déjà étiquetée hypothétique ; ce n'est pas un théorème"),
        ClaimRow(
            "MUL-LIPSCHITZ",
            "Pour k entier et x1, x2 entiers, |k x1 - k x2| = |k| |x1 - x2|",
            "scripts/verify_claims.py",
            "DEMONTRE",
            "Identité d'anneau ; ce n'est pas une stabilité du système Supela (voir LAW-12)",
        ),
        ClaimRow(
            "ARITH-TMAX",
            "Pour t_max >= 0 et t dans 0..t_max, t_max - t >= 0",
            "scripts/verify_claims.py",
            "DEMONTRE",
            "Ordre de N ; ne prouve aucune convergence dynamique (voir LAW-12)",
        ),
    ]


def academic_cards() -> dict[str, tuple[str, str, str, str]]:
    """Hypothèses, définitions, preuve ou esquisse, références. Une fiche par identifiant."""
    return {
        "MAT-00-K": (
            "Les seules transitions considérées sont advance (union) et reset_contradictions_only_in_c.",
            "K est un frozenset. L'inclusion est celle des ensembles.",
            "next = K ∪ X implique K ⊆ next. Le reset recopie le même frozenset et vide seulement C.",
            "Halmos, Naive Set Theory, union. Test : scripts/verify_claims.py.",
        ),
        "MAT-00-PI0": (
            "Π₀ est la fonction project de Pi0Projector. Le second appel reçoit un ZeroState.",
            "Le 5-uplet est (invariants, preuves, réfutations, manques, autorités, histoire). dropped_provisional est copié.",
            "Le second appel recopie chaque champ. L'égalité de dataclass est donc l'idempotence. Correction : l'ancienne version vidait dropped_provisional.",
            "Mac Lane, Categories for the Working Mathematician, projecteur. Test : tests/test_pi0_and_manque.py.",
        ),
        "MAT-01-TREILLIS": (
            "G = {G0,…,G4} ordonné par l'entier sous-jacent. ∨ = max, ∧ = min.",
            "Treillis borné : ordre partiel avec bornes et les deux opérations partout définies.",
            "Un ordre total fini est un treillis distributif borné. Les 125 triplets sont une vérification exhaustive des axiomes.",
            "Davey et Priestley, Introduction to Lattices and Order, chaînes finies.",
        ),
        "MAT-01-AUTORITE": (
            "π ∈ {0,1,2,3,4}, r ∈ ℤ. α(π, r) = min(max(0, r), π).",
            "L'ordre sur les niveaux est l'ordre des entiers.",
            "max(0, r) ≥ 0 et min(c, π) ≤ π. Si π ≤ π' alors min(c, π) ≤ min(c, π'). Boucle r ∈ [-3, 7].",
            "Même référence que le treillis. Aucune adjonction n'est définie.",
        ),
        "GALOIS": (
            "Une connexion de Galois exige deux applications monotones adjointes.",
            "Ici une seule troncature α est définie.",
            "Contre-exemple de dénomination : l'absence de second morphisme empêche l'adjonction. Les inégalités de α restent vraies.",
            "Birkhoff ; Davey et Priestley, chap. connexions de Galois.",
        ),
        "VR-FRACTAL": (
            "W_i > 0, Δ_i ≥ 0, n fini. P_t := Σ W_i/(1+Δ_i). Δ_eff := W/P_t − 1.",
            "Moyenne harmonique pondérée des (1+Δ_i).",
            "1+Δ_max ≥ 1+Δ_i ≥ 1+Δ_min > 0 implique W/(1+Δ_max) ≤ P_t ≤ W/(1+Δ_min), puis Δ_min ≤ Δ_eff ≤ Δ_max. Échantillon SymPy.",
            "Hardy, Littlewood, Pólya, Inequalities, moyenne harmonique.",
        ),
        "GENERIC-FINI": (
            "Dimension finie n ≥ 2. Lᵀ = −L, Mᵀ = M, M ⪰ 0, L∇S = 0, M∇E = 0.",
            "Produit scalaire euclidien. Ė = ⟨∇E, ż⟩, Ṡ = ⟨∇S, ż⟩ avec ż = L∇E + M∇S.",
            "⟨v, Lv⟩ = 0 si L est antisymétrique. ⟨∇E, M∇S⟩ = ⟨M∇E, ∇S⟩ = 0. Ṡ = ⟨∇S, M∇S⟩ ≥ 0.",
            "Grmela et Öttinger, Phys. Rev. E 56, 1997. Higham, Accuracy and Stability, ch. 10, pour le test de Cholesky.",
        ),
        "GENERIC-STRICT": (
            "Même oscillateur, quantificateur « pour tout p ».",
            "Ṡ = γ p² / T0 avec γ > 0 et T0 > 0.",
            "p = 0 donne Ṡ = 0. L'inégalité stricte universelle est fausse. L'inégalité large reste vraie.",
            "Même référence GENERIC. Contre-exemple exécuté.",
        ),
        "SGG-POIDS": (
            "Composantes dans [0, 1], arithmétique de Fraction.",
            "Poids bruts (1/4, 3/10, 3/10, 3/20, 1/5). Poids normés = (5/6) fois les poids bruts.",
            "Somme brute = 24/20 = 6/5. Somme normée = 1. La forme linéaire commute avec le scalaire 5/6.",
            "Aucune norme externe. Calcul exact dans scripts/verify_claims.py.",
        ),
        "SGG-ISOMORPHISME": (
            "L'ordre produit sur [0,1]^5 compare les 5-uplets composante par composante.",
            "Un isomorphisme d'ordre est une bijection qui préserve et reflète l'ordre.",
            "(1,0,0,0,0) et (0,1,0,0,0) sont incomparables. L'application publiée envoie un score scalaire vers un score scalaire, pas un 5-uplet vers un 5-uplet.",
            "Davey et Priestley, ordres produits.",
        ),
        "SGG-EXECUTE": (
            "La phrase d'origine nie toute exécution Python.",
            "SGGv2Metric.evaluate calcule les deux formes.",
            "L'exécution existe. L'étalonnage de terrain reste non vérifiable. La phrase entière est donc fausse.",
            "src/omega_zero/supela_math_core.py, classe SGGv2Metric.",
        ),
        "GRPO-GRADIENT": (
            "Politique softmax, μ = 1, β = 0, θ = θ_old, avantages de moyenne nulle, ratio intérieur à la zone de clip.",
            "L = −(1/n) Σ A_i ρ_i au point ρ_i = 1. ∂ log p_i / ∂θ_j = δ_ij − p_j.",
            "L(θ_old) = − moyenne des avantages = 0. ∇_j L = −A_j / n, non nul si les récompenses ne sont pas constantes. Écart différences finies < 1e-7.",
            "Shao et al., DeepSeekMath, 2024, objectif GRPO. Test dans scripts/verify_claims.py.",
        ),
        "REWARD-HORS-CODE": (
            "Hors du code du pont, « vérité » n'a pas de définition opératoire unique.",
            "Le pont fixe le statut à CANDIDAT quelle que soit la récompense.",
            "Esquisse : le code n'infère pas un statut établi depuis un score. Cela ne démontre pas un théorème épistémique général. Statut CONJECTURE hors du pont, DEMONTRE pour le refus de promotion dans explore_and_emit_candidates.",
            "Aucune référence externe ne transforme un score en vérité.",
        ),
        "LAW-03": (
            "Trois cas exclusifs : sonde injoignable ou digest vide ; digests distincts ; digests égaux.",
            "Les codes de sortie sont 3, 1 et 0.",
            "Analyse de cas sur evaluate_sensor_integrity. Aucun autre branchement.",
            "Test : tests/test_supela_laws.py::test_law03_two_zeros_separation_and_tri_state_integrity.",
        ),
        "LAW-05": (
            "Les cinq booléens sont indépendants. La promotion exige leur conjonction et un nom de ratifiant non vide.",
            "La non-implication est (C ∧ P ∧ V) sans ratification humaine.",
            "Contre-exemple : les quatre premiers vrais, human_ratification faux, promotion fausse.",
            "RFC 8032 (Ed25519) authentifie des octets, pas une proposition. Le module ne vérifie pas une signature : le booléen est une hypothèse.",
        ),
        "LAW-06": (
            "P_runtime, P_clôture, P_intégrité et H_souverain sont des booléens calculés comme dans ThawConditionGate.evaluate.",
            "Dégel := conjonction des quatre.",
            "L'équivalence est la définition du retour thaw_allowed. Les tests couvrent le refus et l'acceptation.",
            "tests/test_supela_laws.py.",
        ),
        "LAW-07": (
            "Journal de événements INIT, SET, RETRACT, hachage SHA-256 canonique, previous_event_hash chaîné.",
            "R* ajoute un événement dont la charge est l'état rejoué à la séquence cible.",
            "Le rejeu applique RETRACT en dernier et retrouve cet état. La longueur croît de 1. Les triggers SQLite BEFORE UPDATE et DELETE lèvent ABORT.",
            "FIPS 180-4 pour SHA-256. Test SQLite en mémoire.",
        ),
        "LAW-12": (
            "L'énoncé publié affirme trois bornes dynamiques et quatre indécidables cités.",
            "B1 ne lit aucun état. B2 pose y = k x. B3 pose ops_irrev = 0. Le résidu 0 est une constante.",
            "Contre-exemples : la suite x_t = t diverge et B1 reste vrai ; B2 est l'identité de multiplication ; B3 ne peut pas échouer. Rice 1953 ne porte pas sur la conscience. Gödel 1931 ne tranche pas la langue naturelle. Turing 1936 n'est pas, sans réduction, l'optimalité sur un arbre infini.",
            "Rice, Trans. AMS 74, 1953. Gödel, Monatsh. Math. Phys. 38, 1931. Turing, Proc. LMS 42, 1936.",
        ),
        "TZI-SCALAIRE": (
            "0 < κ < 1, θ > 0, d0 ≥ 0, d_k ≤ κ^k d0, retour strict d_k < θ.",
            "k* = 0 si d0 < θ, sinon le plus petit entier k > ln(θ/d0)/ln(κ), soit floor(ratio)+1, avec boucle de correction.",
            "Pour κ = 9/10, θ = 81/100, d0 = 1, κ² d0 = θ donc k* = 3. Preuve SymPy.",
            "Banach, Fund. Math. 3, 1922, pour le théorème général. Ici seule la suite géométrique scalaire est prouvée.",
        ),
        "TZI-SUPELA": (
            "Le corpus historique laisse CONTR-Z0-TENSION ouverte.",
            "Le modèle métrique pointé est une extension candidate, pas une définition du zéro du corpus.",
            "Esquisse seulement : aucune bijection n'est donnée entre les états Supela et l'espace métrique. Statut CONJECTURE.",
            "Fiche MAT-00-ZERO-INT. Pas de référence qui ferme la tension.",
        ),
        "AABB": (
            "Zones = produits d'intervalles fermés en longitude et latitude, sans antimeridien.",
            "Aire = Δlon·Δlat. Intersection = produit des chevauchements positifs. Couverture = inclusion des bornes.",
            "Deux rectangles intérieurs, disjoints, dont les aires somment à celle du parent, n'ont pas de trou d'aire positive. Un troisième rectangle qui coupe les deux rend le chevauchement positif. Tests exécutés.",
            "Géométrie élémentaire du plan. Pas de géodésique (Vincenty, Karney).",
        ),
        "GEO-ISO": (
            "ISO 19115-1 est un modèle de contenu. ISO 19115-3:2023 est l'encodage XML courant. ISO 19139:2007 encodait ISO 19115:2003.",
            "Le dépôt produit un dictionnaire de champs, pas un XML validé.",
            "Le calcul est en degrés carrés, pas sur l'ellipsoïde. La conformité annoncée est fausse.",
            "ISO 19115-1:2014. ISO 19115-3:2023. ISO 19139:2007.",
        ),
        "PYRAMIDE-CONFORME": (
            "Les drapeaux economic_substance_verified et autres sont des entrées de l'appelant.",
            "Aucune pièce juridique n'est lue.",
            "Contre-exemple : domicile « Nulle part » et drapeaux vrais donnent compliant_model vrai. Ce n'est pas une conformité.",
            "Loi sur les compagnies du Québec, partie III ; Code des obligations suisse ; Convention de Vienne 1980 ; Convention de New York 1958. Aucun article n'est vérifié.",
        ),
        "MERGE-HISTORIQUE": (
            "merge_delta ajoute à history dans l'ordre d'appel.",
            "L'identité d'état inclut cet historique ordonné.",
            "Les permutations (L1,L2,L3,L4) et (L4,L3,L2,L1) produisent des listes d'historique distinctes.",
            "tests/test_properties_hypothesis.py pour la projection plus fine. scripts/verify_claims.py pour l'historique.",
        ),
        "MERGE-24": (
            "Quatre deltas fixes du scénario E3, déjà construits avant la permutation.",
            "La projection comparée est (node_id, jurisdiction, authority_scope, contradictions) indexée par delta_id, plus le dictionnaire authorities.",
            "S4 a 24 éléments. Le test les énumère et compare à la première permutation. C'est une preuve pour cet ensemble fini, pas pour tout n ni pour l'historique ordonné.",
            "tests/test_properties_hypothesis.py::test_e3_exhaustive_all_24_permutations_preserve_authority_and_provenance.",
        ),
        "LOAD-BRUT": (
            "La formule publiée prend le maximum de grandeurs d'unités différentes.",
            "Le code prend le maximum de quatre rapports used/limit.",
            "100 octets utiles environ, limites 10000, 100, 100, 1000 : le maximum brut dépasse 0,80 et le maximum des rapports non.",
            "src/omega_zero/models.py, Container.compute_load.",
        ),
        "LOAD-RAPPORTS": (
            "Les quatre limites sont strictement positives.",
            "load = max(bytes, objects, edges, latency) chacun divisé par sa limite.",
            "C'est la définition de compute_load. Le contre-exemple du maximum brut montre que les deux formules diffèrent.",
            "Même fichier source.",
        ),
        "ISO-GDS-2026": (
            "Une norme ISO a un numéro au catalogue ISO.",
            "ISO-GDS-2026 est un intitulé interne du corpus.",
            "Le catalogue public ne contient pas ce numéro. L'appeler norme ISO est faux.",
            "iso.org, catalogue. Fiche dictionnaire DICT-051.",
        ),
        "PAGES-MANUEL": (
            "« Strictement manuel » signifie un seul déclencheur workflow_dispatch.",
            "Le workflow pages-encyclopedie.yml déclare push sur main et workflow_dispatch.",
            "La phrase est fausse depuis la fusion de la PR 14. Ce dépôt ne modifie pas ce workflow.",
            ".github/workflows/pages-encyclopedie.yml.",
        ),
        "GDS-REGO-ABSENT": (
            "La preuve citée est un fichier de ce dépôt.",
            "policies/gds_invariants.rego n'existe pas ici. Le test omega en compte 31 règles test_.",
            "Le « 13/13 » local est faux. Les 31 règles sont un compte de fichier, pas une preuve de zero-trust.",
            "tests/rego/omega_zero_invariants_test.rego.",
        ),
        "NORME-SSDF": (
            "SSDF version 1.1, février 2022, tâches PO, PS, PW, RV. SP 800-218A (juillet 2024) est un profil compagnon.",
            "La CI exécute ruff, mypy, clippy et des tests. Elle ne coche pas chaque tâche SSDF.",
            "Esquisse de couverture partielle seulement. Statut FONCTIONNEL_NON_PROUVE. Pas de conformité.",
            "NIST SP 800-218 version 1.1. NIST SP 800-218A.",
        ),
        "NORME-SLSA": (
            "SLSA demande une provenance de build, pas seulement une empreinte épinglée.",
            "La CI vérifie le SHA-256 de opa 1.22.4 et de cosign 3.1.4.",
            "Le mécanisme d'empreinte est exécutable. Il ne constitue pas un niveau SLSA.",
            "SLSA specification v1.0, slsa.dev.",
        ),
        "NORME-27001": (
            "ISO/IEC 27001:2022 plus amendement 1:2024 (action climatique).",
            "Aucune clause ni certificat n'est dans le dépôt.",
            "On peut nommer des contrôles techniques voisins. On ne peut pas conclure la conformité. NON_VERIFIABLE.",
            "ISO/IEC 27001:2022. ISO/IEC 27001:2022/Amd 1:2024.",
        ),
        "NORME-42001": (
            "ISO/IEC 42001:2023 est l'édition internationale courante. Les adoptions EN de 2026 reprennent ce texte. AI RMF 1.0 (26 janvier 2023) n'est pas retiré. NIST AI 600-1 (26 juillet 2024) est un profil génératif.",
            "Aucune clause de 42001 ni fonction Govern/Map/Measure/Manage n'est auditée.",
            "NON_VERIFIABLE. Les garde-fous de code ne sont pas une certification.",
            "ISO/IEC 42001:2023. NIST AI RMF 1.0. NIST AI 600-1.",
        ),
        "NORME-19011": (
            "Le dépôt ne contient pas la chaîne « 19011 ».",
            "ISO 19011:2026, publiée le 27 mai 2026, retire ISO 19011:2018.",
            "Absence constatée par lecture du dépôt. Aucune conformité n'est revendiquée, donc rien à certifier. NON_VERIFIABLE au sens « pas d'objet cité ».",
            "ISO 19011:2026. ISO 19011:2018, retirée.",
        ),
        "NORME-AI-ACT": (
            "Règlement (UE) 2024/1689 et Loi 25 du Québec.",
            "Aucun article n'est cité ni testé comme obligation légale.",
            "Des tests d'anonymisation existent. Ils ne démontrent pas la conformité. NON_VERIFIABLE.",
            "Règlement (UE) 2024/1689. Loi modernisant des dispositions législatives en matière de protection des renseignements personnels (Québec).",
        ),
        "NORME-NIS2-DORA": (
            "Directive (UE) 2022/2555 et règlement (UE) 2022/2554.",
            "Les numéros cités sont exacts. Aucun article n'est déroulé.",
            "NON_VERIFIABLE pour la conformité.",
            "JOUE, directive 2022/2555 et règlement 2022/2554.",
        ),
        "A12-MOT": (
            "Le script verify_a12 compare l'arbre du dépôt à l'index à un commit donné.",
            "Un résultat vide d'orphelins est un fait fini sur cet arbre.",
            "Ce n'est pas un théorème pour tout commit futur. FONCTIONNEL_NON_PROUVE comme propriété générale, contrôle exécutable sur l'état courant.",
            "scripts/verify_a12.py.",
        ),
        "MAT-02-CYCLE": (
            "La machine à états du manque est codée et testée sur les transitions prévues.",
            "« Prouvé » exigerait une preuve que toute trace réelle reste dans ce graphe.",
            "Esquisse : les tests couvrent le graphe documenté. Ils n'épuisent pas les clients hors dépôt. FONCTIONNEL_NON_PROUVE.",
            "docs/constitution/STATUT_MANQUE.json. tests/test_pi0_and_manque.py.",
        ),
        "MAT-08-PARITE": (
            "Le générateur écrit JSON, Markdown et HTML, puis compare les empreintes.",
            "La parité est un contrôle du produit généré, pas un théorème sur tout document.",
            "Le test d'encyclopédie et le test des lois vérifient la parité des artefacts courants. FONCTIONNEL_NON_PROUVE hors de ces artefacts.",
            "scripts/build_encyclopedie.py. scripts/build_proven_laws_web.py.",
        ),
        "REFLPROB": (
            "La formule quantifie sur toute règle R.",
            "SelfTest n'est pas défini sans circularité dans le dépôt.",
            "La fiche elle-même dit que ce n'est pas un théorème. CONJECTURE. Esquisse refusée : pas de sémantique du prédicat.",
            "docs/constitution/fiches/MAT-01-REFLPROB.yaml.",
        ),
        "MUL-LIPSCHITZ": (
            "k, x1, x2 entiers. k fixé à 2 dans le test, le cas général est |k|.",
            "Valeur absolue sur ℤ.",
            "|k x1 − k x2| = |k| |x1 − x2| par factorisation. Boucle x1, x2 ∈ [−5, 5], k = 2.",
            "Algèbre élémentaire. Ne prouve pas LAW-12.",
        ),
        "ARITH-TMAX": (
            "t_max = 100, t entier de 0 à t_max.",
            "Ordre usuel de ℕ.",
            "t ≤ t_max implique t_max − t ≥ 0. La suite x_t = t diverge et satisfait le même test : l'identité n'est pas une preuve de convergence.",
            "Aucune référence dynamique. scripts/verify_claims.py.",
        ),
    }


def render_report(rows: list[ClaimRow]) -> str:
    counts: dict[str, int] = {}
    for row in rows:
        counts[row.status] = counts.get(row.status, 0) + 1
    order = ["DEMONTRE", "FONCTIONNEL_NON_PROUVE", "CONJECTURE", "FAUX", "NON_VERIFIABLE"]
    count_line = ", ".join(f"{name} = {counts.get(name, 0)}" for name in order)
    lines = [
        "# Rapport de vérification des affirmations Supela",
        "",
        "Vérification locale du 2026-12-03. Aucune affirmation fausse ou non démontrée n'a été effacée : son texte d'origine est dans `quarantine/`, et l'emplacement vivant porte un pointeur. Le contenu `DEMONTRE` est resté en place. Il n'y a pas de certification externe, ni de signature nouvelle.",
        "",
        "La reproduction est `python scripts/verify_claims.py --check` (SymPy, `Fraction`, contre-exemples exécutés).",
        "",
        f"Inventaire de ce rapport : {len(rows)} affirmations. {count_line}.",
        "",
        "## Tableau",
        "",
        "| Affirmation | Emplacement | Statut | Preuve |",
        "|---|---|---|---|",
    ]
    for row in rows:
        enonce = row.enonce.replace("|", "\\|")
        evidence = row.evidence.replace("|", "\\|")
        lines.append(f"| {row.claim_id} — {enonce} | `{row.location}` | `{row.status}` | {evidence} |")
    lines.extend(
        [
            "",
            "## Éditions normatives constatées",
            "",
            "Les numéros ci-dessous décrivent le catalogue public consulté pour cette vérification. Ils ne sont pas une conformité.",
            "",
            "- ISO/IEC 42001:2023, édition 1, publiée en décembre 2023, stade norme internationale. Les adoptions européennes datées 2026 reproduisent ce texte ; ce n'est pas une nouvelle édition technique.",
            "- ISO/IEC 27001:2022 reste la base. L'amendement ISO/IEC 27001:2022/Amd 1:2024 (action climatique, 23 février 2024) s'y applique et n'était pas cité.",
            "- ISO 19011:2018 est retirée depuis le 27 mai 2026. L'édition courante est ISO 19011:2026. Le dépôt ne cite pas ISO 19011.",
            "- ISO 19115-1:2014 décrit le contenu. ISO 19139:2007 encodait l'ancienne ISO 19115:2003. L'encodage XML courant du modèle 19115-1 est ISO 19115-3:2023.",
            "- NIST SP 800-218, Secure Software Development Framework, version 1.1, février 2022. SP 800-218A (juillet 2024) est un profil compagnon pour les modèles d'IA, pas un remplacement.",
            "- NIST AI RMF 1.0, 26 janvier 2023, toujours le cadre cité par le NIST ; un profil d'IA générative (NIST AI 600-1, 26 juillet 2024) l'accompagne. Une révision a été annoncée ; elle n'a pas remplacé la 1.0 dans la page du cadre consultée.",
            "- Règlement (UE) 2024/1689 (AI Act), directive (UE) 2022/2555 (NIS2), règlement (UE) 2022/2554 (DORA). Les deux derniers numéros étaient déjà exacts. Aucun article n'est démontré ici.",
            "",
            "## Ce qui s'est révélé faux ou non prouvé, en priorité",
            "",
            "1. Les trois « bornes de classe B » et le résidu « 0 non classifié » sont des tautologies (`FAUX`). Rice, Gödel et Turing ne fondent pas les quatre indécidables énoncés.",
            "2. Le verdict `CONFORME_AU_PERIMETRE_FORMALISE` et la pyramide « vérifiée » recopient des booléens. Ce n'est pas une conformité juridique.",
            "3. « Topologie géodésique » et « ISO 19115-1 / ISO 19139 » décrivent des rectangles en degrés et un dictionnaire de huit champs. L'encodage XML courant est ISO 19115-3:2023.",
            "4. `policies/gds_invariants.rego` (13/13) n'est pas dans ce dépôt.",
            "5. L'entropie GENERIC n'est pas strictement positive pour tout `p` (`p = 0` donne 0). La borne de Galois n'est pas une connexion de Galois. SGG_v2 n'est pas un isomorphisme d'ordre du cube. Le max brut de Load mélange des unités. L'historique Merge* dépend de l'ordre. ISO-GDS-2026 n'est pas une norme ISO. Le workflow Pages n'est plus strictement manuel.",
            "6. Les cellules « prouvé (CI) » de la matrice (SSDF, SLSA, OPA, WORM, A12) décrivent des contrôles qui tournent, sans preuve de conformité. ISO 27001, ISO 42001, l'AI Act et la Loi 25 restent `NON_VERIFIABLE`.",
            "",
            "Le lemme scalaire de contraction, le treillis, la borne d'autorité, l'agrégation harmonique, l'identité GENERIC en dimension finie, les poids SGG et le contre-exemple de gradient GRPO restent démontrés.",
            "",
            "## Compléments ajoutés",
            "",
            (
                "Chaque fiche ajoute l'énoncé, les hypothèses, les définitions, la preuve ou son esquisse, "
                "les références et le test. Le texte d'origine retiré du vivant est archivé dans "
                "`quarantine/verbatim/LIGNES_RETIREES.md` et dans `quarantine/snapshots/`."
            ),
            "",
        ]
    )
    cards = academic_cards()
    known = {row.claim_id for row in rows}
    missing = [row.claim_id for row in rows if row.claim_id not in cards]
    extra = [key for key in cards if key not in known]
    if missing or extra:
        raise AssertionError(f"compléments manquants={missing} orphelins={extra}")
    for row in rows:
        hypotheses, definitions, proof, references = cards[row.claim_id]
        lines.extend(
            [
                f"### {row.claim_id}",
                "",
                f"- **Énoncé.** {row.enonce}",
                f"- **Hypothèses.** {hypotheses}",
                f"- **Définitions.** {definitions}",
                f"- **Preuve ou esquisse.** {proof}",
                f"- **Références.** {references}",
                f"- **Statut.** `{row.status}`",
                f"- **Test.** `{row.evidence}`",
                "",
            ]
        )
    return "\n".join(lines)


def run_proofs() -> list[ClaimRow]:
    prove_lattice_and_authority()
    prove_fractal()
    prove_generic()
    prove_sgg()
    prove_grpo()
    prove_pi0_and_k()
    prove_policy_gates()
    prove_replay()
    prove_rectangles()
    prove_banach_bound()
    prove_load_counterexample()
    prove_merge_history()
    prove_law12_and_pyramid_and_files()
    rows = collect_rows()
    statuses = {row.status for row in rows}
    _require(statuses == {"DEMONTRE", "FONCTIONNEL_NON_PROUVE", "CONJECTURE", "FAUX", "NON_VERIFIABLE"}, "statuts")
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Vérifie les affirmations Supela et le rapport français.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    rendered = render_report(run_proofs())
    if args.write:
        REPORT_PATH.write_text(rendered, encoding="utf-8")
        return 0
    current = REPORT_PATH.read_text(encoding="utf-8") if REPORT_PATH.exists() else ""
    if current != rendered:
        raise SystemExit("docs/VERIFICATION_REPORT.md diffère du rapport calculé. Relancer avec --write.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
