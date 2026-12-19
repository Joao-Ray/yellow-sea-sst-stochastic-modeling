# Independent verification of a common tie with two alternatives

**Verdict.** The same nuisance law works for all three points. The obstruction applies even at the exact root, with an extra uniqueness argument. It supplies a necessary condition only.

Take (θ,b,e) equal to (0.1,0.2,0), (1.1,0,0) and (−1.1,0.2,0), respectively. All satisfy the Phase 19 parameter restrictions. The noise law is enlarged. For 0 < r ≤ 1 put Z_D = Z, Z_O = (Z+Z₁)/√2, Z_C = (−Z+Z₂)/√2 with independent standard Gaussian factors. Each stream uses √r times its persistent factor plus √(1−r) times its own fresh standard Gaussian. The joint sum uses independent white noise. U is independent N(0,1/4). Residual cross correlations are r/√2, −r/√2 and −r/2, excluding the shared intercept U. This construction is jointly positive semidefinite.

Consider S = θ+2b+2U, X = θ/2+√r Z_O, Y = e−θ/2+√r Z_C, W = θ+√(2r)Z. A parameter-independent kernel draws fresh noises and builds the whole tape: ordinary and calibration streams have persistent levels S/2+X and S/2+Y respectively and fresh variance 1−r. Joint sums and differences have levels S and W with independent fresh variances 2 and 2(1−r). Every adaptive stopped rule thus induces a randomized decision using these four coordinates. X−W/2 and Y+W/2 are independent of (S,W), and their laws coincide across all three points because e=0. This reduction would need checking again if e varied.

After centring at the tie, the independent unit-variance coordinates (S−0.5, (W−0.1)/√(2r)) have shifts (0.6,1/√(2r)) and (−1.2,−1.2/√(2r)). Thus H₊=0.36+0.5/r and H₋=1.44+0.72/r are the squared distances. Let q₊ and q₋ be the tie probabilities of declaring the respective directions. By the simple Gaussian likelihood-ratio lemma, achieving power 0.95 on each corresponding alternative requires qᵢ ≥ Φ(z−√Hᵢ), z=Φ⁻¹(0.95). The tie allows a total 0.05 for disjoint calls, even if abstention is permitted.

The unique critical value r* solves

    Φ(z−√(0.36+0.5/r*)) + Φ(z−√(1.44+0.72/r*)) = 0.05.

The sum is continuous, strictly increasing for r>0, tends to zero at zero and exceeds 0.05 at r=1. Independent double-precision evaluation using scipy.stats.norm and scipy.optimize.brentq gives r* ≈ 0.04590459675539738 and component bounds 0.04367274305412426 and 0.00632725694587570. At r=0.04590459 and 0.04590460 the sums are 0.04999997292 and 0.05000001301. At 0.046 the sum is 0.05038304006. These are numerical checks, not directed rounding certificates.

For r>r* the sum alone excludes feasibility. At equality each test must attain its own likelihood-ratio optimum. The likelihood ratios have continuous null laws, so each optimal rule agrees almost surely with its threshold halfspace, including when randomized tests are permitted. The two shift directions are linearly independent (determinant 0.48/√(2r)). Hence the two open halfspaces intersect in a nonempty open set with positive tie probability. A single decision cannot make both calls there. Therefore r<r* is necessary. Neither the exact feasible threshold below r* nor an attainable policy follows.
