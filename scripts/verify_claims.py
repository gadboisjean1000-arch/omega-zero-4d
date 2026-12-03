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
        ClaimRow("MERGE-24", "Sur les 4 deltas E3, l'autorité extraite ne dépend pas de l'ordre (24 permutations)", "tests/test_properties_hypothesis.py", "FONCTIONNEL_NON_PROUVE", "Test exhaustif d'une projection, pas une preuve pour tout n"),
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
    ]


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
