# Independent QA Design, Phase 1 (written before any API was seen)

**Status:** Phase A design. Written from the specification files only. Oracles below are frozen; later changes are limited to binding notes (marked **Binding note**).

**Common rules.**
- Floating-point comparisons with a closed form: TESTING_STRATEGY §5.1, |x − x*| ≤ γ_k·Σ|terms|, γ_k = k·u/(1 − k·u), u = 2⁻⁵³. Where k is not easily counted for a library function (ln), k = 64 is used as a deliberately generous count and stated in the test. Exact values are computed first with `fractions.Fraction` where they are rational.
- Statistical tests: level a = 0.05 (TESTING_STRATEGY §5.2). Rates: exact two-sided binomial test (scipy.stats.binomtest, or an own exact computation if scipy is absent). Continuous distributions: one-sample KS, two-sided. Every statistical test has a negative control: the same data tested against a deliberately wrong parameter must be rejected (power check).
- All statistical tests use a fixed seed so the suite is deterministic; a correct implementation fails a given test with probability ≤ a at a fresh seed.

## 1. MAV-3 thresholds and domain guards

| id | source | oracle | negative control |
|---|---|---|---|
| QA-MAV3-1 | MAV §4 (MAV-3), TEST_PLAN §2.8 MAV-3 | N = 3, α_err = 1/20, β_err = 1/10 ⇒ α^rob = 1/60, β^rob = 1/30 (exact Fraction); A^SPRT = ln((1 − β^rob)/α^rob) = ln 58; B^SPRT = ln(β^rob/(1 − α^rob)) = ln(2/59). Compare float with math.log(58), math.log(2/59) within γ_64·|value| | — |
| QA-MAV3-2 | MAV §4 | Team bounds: α_W = α_err/(1 − β_err/N) = 3/58, β_W = β_err/(1 − α_err/N) = 6/59 (if exposed) | — |
| QA-MAV3-3 | MAV §4 | α^rob + β^rob ≥ 1 is rejected (e.g. N = 1, α_err = 0.5, β_err = 0.5; and N = 1, α_err = 0.6, β_err = 0.6). α_err ∉ (0,1) or β_err ∉ (0,1) (0, 1, −0.1, 1.2) is rejected | — |
| QA-MAV3-4 | MAV §4 | Invariant: for random valid (α_err, β_err, N) with α^rob + β^rob < 1, B^SPRT < 0 < A^SPRT | — |
| QA-MAV3-5 | ERROR_CONFIG_LOGGING §3.3, §3.4 check 2 | The thresholds stored as D entries in the shipped configuration equal ln 58 and ln(2/59) | — |

## 2. MAV-2a LLR, equal-variance Gaussians

| id | source | oracle | negative control |
|---|---|---|---|
| QA-LLR-1 | MAV §3 (MAV-2a), TEST_PLAN §2.8 | One stage, means m₁ (real), m₀ (decoy), common σ: LLR(s) = ((m₁ − m₀)/σ²)·(s − (m₁ + m₀)/2). Derivation: ln N(s; m₁, σ)/N(s; m₀, σ) = [(s − m₀)² − (s − m₁)²]/(2σ²). Checked at several s, tolerance γ_k with k = 8 | an LLR with a sign flip or unequal variance must differ |
| QA-LLR-2 | MAV-2a sum over stages | Multi-stage LLR = Σ_k stage LLR_k (conditional independence) | — |
| QA-LLR-3 | P3 + MAV-2a | With view quality v the real mean is m₀ + v(m₁ − m₀); LLR(s; v) = (v(m₁ − m₀)/σ²)(s − m₀ − v(m₁ − m₀)/2). v = 0 ⇒ LLR ≡ 0 | — |
| QA-LLR-4 | MAV §3 c_LLR | Applied LLR = c_LLR·LLR (linear in c_LLR) | — |
| QA-LLR-5 | TESTING_STRATEGY §5.2 (sensor emulator), P3 | Emulated scores for a real target at view quality v: KS test against N(m₀ + v(m₁ − m₀), σ), n = 2000, a = 0.05; decoy scores against N(m₀, σ) | same sample against N(m₀ + v(m₁ − m₀) + σ/2, σ) must be rejected |

## 3. P1 energy and kinematics

| id | source | oracle | negative control |
|---|---|---|---|
| QA-EN-1 | P1 | Straight move at v ≤ v_max, ω = 0 for dt: ΔE = e_mv·v·dt + e_idle·dt (Δs = v·dt) | — |
| QA-EN-2 | P1 (audit E6) | Turn in place v = 0, ω ≤ ω_max: ΔE = e_turn·|ω|·dt + e_idle·dt, strictly more than idle when e_turn > 0; sign of ω does not matter | — |
| QA-EN-3 | P1 | Idle v = ω = 0: ΔE = e_idle·dt | — |
| QA-EN-4 | P1 | A robot with E ≤ 0 is dead: it does not move on later commands | — |
| QA-KIN-1 | Roadmap P1 (differential drive), NOTATION SIMULATOR | Unicycle: ω = 0 ⇒ x′ = x + v·dt·cos θ, y′ = y + v·dt·sin θ, θ′ = θ | — |
| QA-KIN-2 | same | v = 0 ⇒ position unchanged, θ′ = θ + ω·dt (mod 2π) | — |
| QA-KIN-3 | same | General (v, ω): θ′ = θ + ω·dt, and the chord |Δp| ≤ v·dt (exact arc gives chord = 2(v/ω)sin(ωdt/2), Euler gives v·dt; both satisfy ≤ v·dt + tol) | — |
| QA-KIN-4 | NOTATION (v_max, ω_max) | Commands above the limits: realised |Δp| ≤ v_max·dt and |Δθ| ≤ ω_max·dt (clamped) or the command is rejected | — |

## 4. P2 channel

| id | source | oracle | negative control |
|---|---|---|---|
| QA-CH-1 | P2 | q(d) = (1 − p_loss)(1 − (d/R)^{b_d})·a_occ^{n_occ}·(1 − p_extra), exact at hand values (p_loss = 0.1, b_d = 2, R = 10, d = 5, n_occ = 1, a_occ = 0.5, p_extra = 0 ⇒ 0.9·0.75·0.5 = 0.3375) | — |
| QA-CH-2 | P2 boundary | d = 0 ⇒ (1 − p_loss)a^{n}(1 − p_extra); d = R ⇒ 0; d > R ⇒ 0 (ℓ = 0); monotone non-increasing in d | — |
| QA-CH-3 | P2, TESTING_STRATEGY §5.2 | Delivery fraction over n = 4000 independent transmissions on a fixed geometry: two-sided exact binomial test against q, a = 0.05 | same counts against q + 0.05 must be rejected |
| QA-CH-4 | P2 | Delay (seconds) = d_min + (d̄ − d_min)·Exp(1): KS of (delay − d_min)/(d̄ − d_min) against Exp(1), n = 2000, a = 0.05. If only step-quantised delivery is observable: delivered step = first step not earlier than arrival, so each delay ≥ 1 step and empirical CDF of delivery steps matches the ceil of the continuous law (tested by exact per-step frequencies against the discretised law with a χ²/binomial check) | KS against Exp with mean doubled must be rejected |
| QA-CH-5 | SF §3 (d ≥ 1), NOTATION | No message is delivered in the same step it was sent | — |
| QA-CH-6 | Roadmap P1, SF §5 | During a partition separating i and j, no message from i reaches j (both directions, ℓ symmetric); messages within one side still flow | — |
| QA-CH-7 | ERROR_CONFIG_LOGGING §4.4 item 5 | Same seed and same send sequence ⇒ identical delivery list (ids, steps, order); different seed ⇒ different list (for a lossy channel) | — |

## 5. P3 view quality

| id | source | oracle |
|---|---|---|
| QA-VQ-1 | P3 | v(0, 0) = 1; v(r^cam/2, 0) = 1/2; v(r^cam, 0) = 0; v(2r^cam, 0) = 0 (max clamp); v(r^cam/2, φ/4) = (1/2)(1 − β_off/2); v(0, φ/2) = 1 − β_off; symmetric in b. Exact Fraction comparison with γ_8 tolerance |
| QA-VQ-2 | P3, NOTATION | v ∈ [0, 1] for all r ≥ 0, |b| ≤ φ/2 (property over a grid) |

## 6. P8 vehicles as obstacles

| id | source | oracle |
|---|---|---|
| QA-P8-1 | P8 | After reset, every target and decoy cell is occupied in the ground-truth map |
| QA-P8-2 | P8 | Connectivity rule: the free cells after placement form the same reachable set as before minus the vehicle cells (no free cell becomes unreachable) — BFS oracle written by QA |
| QA-P8-3 | P8 | A robot commanded to drive into a vehicle cell does not enter it (invariant over a run: no robot pose inside an occupied cell) |

## 7. Seeded streams

| id | source | oracle |
|---|---|---|
| QA-RNG-1 | ENVIRONMENT_PLAN §5.1 | Stream i of master seed m equals `Generator(PCG64(SeedSequence(m, spawn_key=(i,))))` drawn by QA directly (first 16 draws bit-identical) |
| QA-RNG-2 | §5.1, ERROR_CONFIG_LOGGING §4.4 item 1 | Adding / drawing from another stream does not change the draws of stream i |
| QA-RNG-3 | §5.1 | Different indices give different streams; stream table indices are unique integers |
| QA-RNG-4 | §5.1 | No use of global `numpy.random.seed` / `random`: drawing from the global `random` and `np.random` between runs does not change a run's digest |

## 8. Configuration validator (ERROR_CONFIG_LOGGING §3.4)

| id | oracle |
|---|---|
| QA-CFG-0 | The shipped engineering configuration validates (as a non-evaluation config) |
| QA-CFG-1 | Check 1: removing a required entry ⇒ rejected; an entry without a source class ⇒ rejected; an **unknown entry** (a key not in the schema) ⇒ rejected |
| QA-CFG-2 | Check 2: hand-editing a D entry (A^SPRT + 0.01, B^SPRT changed, α^rob changed) ⇒ rejected |
| QA-CFG-3 | Check 3: α_err = 1.5, β_err = 0, or other stated domain violations ⇒ rejected |
| QA-CFG-4 | Check 4: a P or T entry whose producing procedure names an evaluation partition ⇒ rejected; ENG-0 values in an evaluation configuration ⇒ rejected (P6) |
| QA-CFG-5 | A failed check stops the run before step 0 (no log records written) |

## 9. Metric isolation

| id | source | oracle |
|---|---|---|
| QA-ISO-1 | SOFTWARE_INTERFACES §9, P5 | Everything passed to a robot controller (constructor args, observations, deliveries) contains no ground-truth object: walk the object graph, assert no simulator / ground-truth map instance and no attribute named `occupied`, `reachable`, `mu_real` or similar ground-truth fields reachable from it |
| QA-ISO-2 | §9 | The ground-truth tap is returned separately from observations, and robot-side observations do not include target class labels |

## 10. Logging record format

| id | source | oracle |
|---|---|---|
| QA-LOG-1 | ERROR_CONFIG_LOGGING §4.1 | Every record has fields: run id, configuration hash, robot id, simulation time t, macro-step k, module id, record type, payload |
| QA-LOG-2 | §4.4 item 6 | Run header contains configuration hash, code version, lock-file hash, image digest, seed, scenario id |
| QA-LOG-3 | §4.1 | Ground-truth records are in a separate stream from robot records |
| QA-LOG-4 | TEST_PLAN A19 #17 | Field names for Λ_{i,g} and λ_{i,g} are distinct where logged |

## 11. B1 behaviour (BASELINE_COMPARISONS)

| id | oracle |
|---|---|
| QA-B1-1 | Explores: on every map family, coverage at the end of a run is strictly greater than at step 0, and robots move |
| QA-B1-2 | Shares the map: map messages are sent between robots; a robot's map contains cells it never observed itself (from peers) when the channel is lossless |
| QA-B1-3 | Single-detection rule: one detection with Λ = c_LLR·LLR ≥ A^SPRT ⇒ Confirmed; Λ < A^SPRT ⇒ not Confirmed (boundary just below and at A) |
| QA-B1-4 | Runs end-to-end on all map families (Roadmap P1 completion condition) |

## 12. Determinism of the run

| id | source | oracle |
|---|---|---|
| QA-DET-1 | ENVIRONMENT_PLAN §5.4 | Same (config, seed, scenario) twice ⇒ identical SHA-256 log digest, per map family |
| QA-DET-2 | §5.4 | Different master seed ⇒ different digest |
| QA-DET-3 | §5.3 | Thread pools: the run header records the thread-pool report |

## Binding notes (added in Phase B; oracles above unchanged)

- **B-1 (QA-CH-1).** The hand value 0.288 is exact for decimal inputs, but `Fraction(0.1)` is the binary double. The exact-rational oracle is evaluated on the doubles actually passed; 0.288 is checked against it within γ_8.
- **QA-MAV3-2.** α_W and β_W are not exposed by the API; only the rational identities are checked.
- **QA-MAV3-3.** Bound twice: to `config.derive` (the MAV-3 computation) and to `Config.validate` check 3.
- **QA-CFG-\*.** Bound to `Config(raw).validate(run.REQUIRED_ENTRIES, run.KNOWN_ENTRIES)`. Each negative case also asserts that the error names the intended check number, so a rejection for an unrelated reason does not count.
- **QA-CH-4.** `Transmission.t_arrival` exposes the continuous arrival time, so the continuous KS branch is used.
- **QA-CH-5, QA-P8-3 (run), QA-LOG-\*.** Bound to the M25 ground-truth records `transmission`, `delivery`, `pose`, `placement`.
- **QA-P8-2.** The connectivity oracle is a QA-written 4-connectivity BFS from the depot cells. It is also compared with `UrbanMap.reachable`.
- **QA-ISO-1.** The walker has a negative control: the full configuration and a Simulator must be flagged.
- **QA-B1-3.** Λ for one item is computed with the controller's own calibrated `BinnedStageModel`, whose closed form is checked separately against the equal-variance oracle in QA-LLR-1. The threshold A^SPRT is located by bisection, and the test checks both sides.
- **QA-DET-3.** The header records an environment-variable BLAS thread report, which is what the test checks. No `threadpoolctl` report was looked for.
