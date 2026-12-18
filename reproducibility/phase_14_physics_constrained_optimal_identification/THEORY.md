# Physics-constrained optimal sequential identification under imperfect calibration and correlated observation errors

## Decision and instruments

Use fixed forecasts A,F and previsible nonnegative weights summing to one. The first minus second squared loss is
D = Σ w(A²−F²) + Σ 2w(F−A)S, with S the verifying surface field. Positive favours F. Use ±0.10 °C² with ties closed. Zero loading removes that site from the score. Scalar examples use anomalies, A=−0.25,F=0.25 and hence D=S numerically. For multiple sites use the joint score image, not a vote. Recovering a temperature vector, putting its score image inside one class and minimizing expected price at a prescribed classwise operating point are different tasks. Even a large reconstruction error orthogonal to the loadings is harmless.

Let a=h_s/(h_s+h_d), 0<a<1. With z=S−D_b (bottom D_b), m=aS+(1−a)D_b, the evolution is
h_s S'=−k z+Q_s, h_d D_b'=k z+Q_d.
Q uses heat flux divided by volumetric heat capacity, including separately budgeted transport if available. Thus m'=(Q_s+Q_d)/(h_s+h_d), z'=−k(1/h_s+1/h_d)z+Q_s/h_s−Q_d/h_d. Write r for the exponential of minus integrated decay. Then S_T=m_T+(1−a)z_T and D_b,T=m_T−az_T. Changing layer thickness during the window requires an additional entrainment budget.

Augment by fixed b, persistent vector U and calibration discrepancy e_c. An action returns its row below plus loading times U and fresh centred error. U can include an unobserved residual absent at the reference. Conditional on U use independent fresh blocks with within-block covariance R_j. Gaussian U yields stacked covariance R+L Cov(U)Lᵀ. For adaptive choices use conditional innovations or a cancelling contrast. Bounded alternatives below specify supports instead of Gaussian tails.

| action | nominal row | time | illustrative price | score relevance |
|---|---|---|---|---|
| O | S_T+g_s b | T | 1 | direct surface term |
| D | D_b,T+g_d b | T | 1 | late level, needs contrast |
| E | D_b,0+g_d b | 0 | 1 | difference constrains initial contrast |
| C | b+e_c | T synchronous | p | controls level ambiguity |
| J | O and reference with its own discrepancy | T | 2.5 | differencing if gains matched |

Actions must respect chronology, feasible menus, deadline and any hard cap, charging on attempt. Stop with sign or abstain. Prices are design units. Each proposition specifies its subexperiment. The Phase 11 comparison retains its original repeatable score channels and exact J reference. Section 4 considers purchased paired records, section 5 a live deployment. These menus cannot be interchanged in a converse.

## 1. Exact robust switching theorem

Require D, buy E or C for one additional unit. First use no forcing, common unit response, |b|≤B, |e_c|≤s, independent box coordinates for E,D errors of radius ε, |z₀|≤Z₀ and unrestricted m. In order make these changes.

1. Unequal constant thickness gives d=2ε/a and Z=Z₀. Known r=u. Gain over D alone is u[Z−d/(1−u)]₊, zero at u=1. The thin surface layer weakens the deep temporal response.
2. Let r vary in [l,u], l=cu, 0≤c≤1. This corresponds to a fixed width in integrated decay (c=0 a closure). Unknown r is allowed to differ between indistinguishable states. Put t=(1−u)Z. The exact early gain G is

| condition | G |
|---|---|
| t≤d | 0 |
| d<t≤2d | u(Z−d/(1−u)) |
| t>2d | [uZ+l(t−2d)/(1−l)]/2 |

3. A bounded surface heat input before exchange, after the early deep reading, of integrated magnitude ≤F in surface degrees gives Z=Z₀+F exactly. This is a split-step input or a finite interval with exchange off during heating. The deep initial level is unchanged and the new contrast fills the sum interval. Distributed forcing is treated separately below.
4. Let deep response be h>0 at both times, surface response 1, reference 1. Then the calibration gain is C=h(B−s)₊. Different depth gains do not imply changing gain on the same deep instrument.
5. Add an unobserved common deep residual v, |v|≤R, persisting through calibration. For any centred or noncentred law supported on this interval the following are support guarantees, sharp over the full box. Put H=hB+R+ε+uZ. Radii for D, DE, DC and DEC are respectively H, H−G, H−C and H−G−C. Thus persistent common residual can invalidate a required tolerance without moving either switch. For a tolerance w minimize price over these four feasible radii for fixed schedules. The result does not assert optimal adaptive radius for the union over r.

**Proof.** A scalar target at a given transcript has minimax radius half its range by the midpoint rule. Write its value as late deep reading minus level errors plus rz. For two equal transcripts write x₁=z₁,x₂=−z₂. Subtraction of temporal increments requires
|Σ(1−r_i)x_i|≤2d.
Half the maximum of Σr_i x_i under this constraint and |x_i|≤Z is the remaining contrast radius. Indeed level terms contribute at most h min(B,s)+R+ε with C, hB+R+ε without. At the maximizers below the unsigned increment sum before taking absolute value lies in [0,2d]. Choose first late error −ε, second +ε. The necessary first minus second early error is aΣ(1−r_i)x_i−2ε, feasible. Choose opposite extreme negative then positive b,v consistent with a zero reference and adjust free means to equalize late readings. This simultaneously attains all terms. Without E choose both x_i=Z and r_i=u.

For nonnegative x both rates can be raised to u, giving maximum sum 2u min(Z,d/(1−u)) with the evident u=1 convention. With one negative, write magnitudes x,y. Raising positive rate to u and lowering negative rate to l relaxes the upper constraint and improves the objective. Drop the lower constraint temporarily. The cheapest cancellation is y=[(1−u)x−2d]₊/(1−l) (l=1 trivial), always ≤x. The resulting objective is nondecreasing in x since u≥l. Take x=Z, which restores the lower constraint. Two negatives cannot improve. For t≤2d the mixed maximum is uZ, otherwise it is uZ−l(t−2d)/(1−l), at least the nonnegative maximum by l/(1−l)≤u/(1−u). Subtract half the best sum from uZ. This proves the table and its c=1 reduction. A common coefficient tuned separately at each r need not realize this radius. Use transcript extrema, computable by the two sign cones l|z|≤|rz|≤u|z| with matched signs.

**Sharp switch boundary.** For 0<d<Z the active curve is strictly unimodal. The middle expression has second derivative −2d/(1−u)³. The first active piece (t>2d) has second derivative c[(c−1)Z−2cd]/(1−cu)³, negative for c>0 and linear increasing for c=0. At t=2d the right derivative minus left is −uZ[1/(1−u)−c/(1−cu)]/2. Hence the peak M is unique, possibly a corner. Exactly two strict preference changes occur iff 0<C<M. Equality gives tangency or corner contact, above it no early preference. C=0 gives no strict calibration preference. For d≥Z no gain. For d=0 the curve for u<1 is nondecreasing (differentiate the last piece, or use concavity and nonnegative limiting left derivative for c<1), with a discontinuity possible at 1. No two interior switches then. Known exchange gives M=(√Z−√d)². A concrete loss of switching uses Z=4, ε=.1, a=.04, B=.6,s=.1,h=1. Even perfect knowledge of exchange cannot help.

**Distributed inputs and drift.** For a fixed feasible decay path let forced temperature increments at T be f_s,f_d from the two ODEs. If |f_s|≤P, |f_d|≤Q, and an extra late deep drift is bounded by W, then for either schedule the enlarged radius lies between the original (zero disturbance allowed) and the original with both thermometer errors inflated by Q+W, plus P. This follows by treating f_d as measurement error and then covering f_s. The positive transition matrix has unit row sums, so ∫max_i |Q_i/h_i| bounds both P,Q. A response change ≤η gives W=ηB. Comparing each upper bound with the rival lower bound certifies signs. Three ordered certified opposite/alternating signs force two reversals, without excluding extra changes. No exact general distributed-flux threshold follows. As a distinct failure case, an independent early instrument drift of radius aZ hides the entire temporal increment. In the D-only extremal pair choose early errors equal to the late errors and add drift a(1−r)z to each early observation. E now contributes zero.

## 2. Physics-constrained identifiability

Assume all listed records can be collected together, with known parameter-independent Gaussian covariance (including persistent random effects), fixed unknown biases and bounded forcing. In the absence of fresh noise write the mean E,D,C as y₀,y₁,y_c. Let v be any fixed uncalibrated residual in its allowed set. The exact score set for unit score loading is the range of

    y₁ − hb − v + rz + f_s − f_d

over |b|≤B, |y_c−b|≤s, |z|≤Z, admissible exchange/forcing paths and
a(1−r)z+f_d=y₁−y₀.
Drop missing equations and impose any extra surface, joint and residual mean rows simultaneously. For E absent drop the increment equation. A known centred random residual enters covariance only. For a general score apply its affine map to the joint feasible temperatures.

**Necessity and sufficiency.** The law identifies the class iff this set lies in a single class at every attainable mean. Equal means give identical complete Gaussian laws and hence the same stopped laws by simulation. Conversely the complete law determines its mean, and every feasible tuple yields an actual initial mean by solving the late level equation. This proves both directions, including disconnected sets. For compact hypotheses with separated disjoint mean images, independent repetitions of whole deployments give uniform consistent classification by nearest image, since the mean error tends uniformly to zero and the image distance is positive. Repeating one deployment with the same residual need not suffice. For a mean separation vector d_m and common positive definite covariance V, size α implies power ≤Φ(√(d_mᵀV⁻¹d_m)−z₁₋α) by the simple normal likelihood ratio. This is a finite-experiment obstruction, not a law-identification criterion.

**Witnesses.** Use a=.5, zero forcing. With z=0 and b=±.3, h=1, S=−b and e_c=−b, all three means vanish for B,s≥.3, any r. More deep readings do nothing. Even with exact b=0, take y₁=−.5,y₀=−1. At r=0,z=1 and r=.5,z=2, scores are −.5,+.5. The corresponding free means are −.5,0. Adding independent identically distributed correlated Gaussian error vectors across experiments preserves equality of laws. Any power above size is impossible for such opposed calls. For known r in (0,1), exact reference and E together recover S. Without E the contrast can flip the score at y₁=0. Without reference a constant level shift can flip it. With known initial deep level E instead reveals hb and makes calibration redundant, assuming v=0 and known gains. Finally a sole repeated corrected level with residual N(0,τ²) and fresh variance σ² has endpoint separation g/√(τ²+σ²/n). Thus even when the law identifies, the limiting one-sided risk can preclude the desired power. An independent error in a fresh calibration on each repeat need not have this floor.

## 3. Finite-risk expected cost at the unchanged Phase 11 operating point

Retain THEORY.tex of Phase 11, g=1, τ=.5, B=.2, gain uncertainty .5, independent unit fresh errors, prices (1,1,2.5), Δ=.10, α=.05, power .95, unrestricted repeatable menu. Only purchase J and let X be its first minus second component. Then X is fresh N(θ,2) even after conditioning on the past. Let A=log 40. Accumulate both sums of (±X−Δ−.5)/2. Stop at the first sum ≥A and declare its sign, abstaining after 57 if neither crossed. The sums cannot cross simultaneously.

Here is a reusable bound. For iid normal log increments of variance 2I and mean ≤−I under the respective null, exponentiation gives a nonnegative supermartingale, so crossing probability ≤exp(−A). Use both signs, giving ≤.05 including ties. At a separated truth suppose correct drift ≥I. Failure is covered by wrong crossing or correct potential sum below A at N. Hence require

    N ≥ (x+√(x²+2A))²/(2I),   x=Φ⁻¹(power+.025).

This gives tail ≤1−power−.025. The formula applies for the powers used here. By coupling to the same standard normals the correct hitting time is longest at drift I. At this drift put s=√(2I). The expected number of purchases is at most

    min(N, [A+I+s φ(I/s)/Φ(I/s)]/I).

Indeed at any step the remaining gap y is positive. Conditional on crossing, mean excess of a N(I,2I) increment above y is bounded by its mean conditional on exceeding zero. To see this, the conditional excess density on positive x is proportional to the zero-threshold density times exp(−xy/s²), a decreasing likelihood ratio. Average over first crossings. On timeout the final sum is below A. The bounded stopped sum has expectation I times expected length by summing predictable continuation indicators. Stopping for the wrong sign only shortens this one-sided comparison.

With I=.25 this gives 17.416558 purchases or **43.5414** price rounded upward. The inherited all-policy lower bound 23.7715 (rounded) remains applicable. The new policy costs at most 1.832 times optimum using the inherited numerical evaluation. Interval width falls by 58.71% approximately. This is a new feasible upper bound, not a new converse or a proof of J optimality. Worst path costs 142.5. The bound concerns separated expected price, not the path cap.

## 4. Finite-risk physics-constrained price theorem for a paired archive

A restricted but common physical experiment makes the role of calibration quantifiable. Initial deep anomaly is known zero, initial surface unknown, forcing absent and r known. Thus late deep equals k S_T with k=a(1−r)/(a+(1−a)r). The archive sells only contrasts of already synchronized records until a deadline of N purchases. No raw levels or free pilot. E was logged at 0, the rest at T. Each ED purchase returns late minus early deep, each OC returns surface minus synchronous reference. Both cancel the same additive persistent offset within the pair. Across pairs allow an arbitrary common Gaussian level component that cancels too. Differential fixed residuals remain. This prices retrieval including the early record, not retroactive deployment.

For j in ED,OC let X_j=k_j θ+β_j+noise, k_j=k,1 respectively, independent fixed nuisance coordinates |β_j|≤b_j, fresh independent Gaussian variance σ_j²>0 (sum of component variances minus twice covariance), price p_j>0. The rectangular set is essential. For separated gap g define δ_j=(k_j g−2b_j)₊, I_j=δ_j²/(2σ_j²), L=max I_j/p_j. Then for α=.05 and required winner power π=.8 or .95,

    kl(π,.05)/L ≤ minimax separated expected cost ≤ p_j times the Section 3 length bound at I_j

for any positive-information j with sufficient deadline. At L=0 no policy works. For a hard cap M let K be the maximum Σn_j I_j over nonnegative integer counts satisfying price and deadline. The maximum smaller winner power is bracketed by

    Φ(√(2K)−z_.975) ≤ π* ≤ Φ(√(2K)−z_.95).

**Proof.** Pick θ=Δ+g versus Δ. Select fixed nuisance differences −min(2b_j,k_j g) simultaneously, giving precisely δ_j. Conditional KL per purchase equals I_j. Summing until bounded stop and retaining only a positive decision gives the lower bound. Each informative sample at this pair is equivalent after centring and scaling to a unit-variance-rate Brownian increment of duration 2I_j with drift 0 or 1. At zero information simulate independent common noise. A path to 2K simulates any policy using successive independent increments at predictable boundaries. The endpoint suffices since its conditional bridge law is drift free. The normal likelihood ratio proves the upper power bound. For attainment of the lower power curve take maximizing counts, discard zero information, and sum δ_j(±X_j−k_jΔ−b_j)/σ_j². Under each null its mean is ≤0 and variance 2K, on the corresponding winner its mean is ≥2K. Use cutoff z_.975√(2K) for each sign. For K=0 randomize .025 each. Subtract I_j per increment instead for the sequential construction in Section 3. This proves all assertions. Inverting the two quantiles brackets minimum additional hard price with existing counts by the same integer optimization. It does not imply that archive cost equals vessel cost.

For a=.5,g=1, unit variances, b=(.05,.10), prices (1,2.5), the most informative per price is ED for k>.1+.8/√2, otherwise OC (either at equality). This is an information allocation, not exact finite-risk policy selection. At r=0, ED alone suffices with zero calibration spend. At r=1 ED is useless, and the proof requires expected OC price ≥2.5 kl(.8,.05)/.32. For fixed ED cap n the necessary extra OC count is ceil([(.5)(z_.95+z_.8)²−n I_ED]₊/.32), sufficient with z_.975 instead if deadline permits. At r=1 this gives 10 to 13 OC purchases. For random persistent differential error the iid upper proof fails unless it is removed. The scalar ceiling in Section 2 then applies to a single stream.

## 5. A strict live adaptive advantage at 80% power

Consider the same unforced column with a=r=.5, hence S_T=3D_b,T−2D_b,0. Allow E at time zero for price q=.2, then D,C once each at T for unit price, including both in either order. No surface access. Offset b common, C measures b. Each reading can have any extra bounded error ≤.04 including correlated drift. For score θ=−1,0,1 and regime A or B set the noiseless instrument means as follows.

| regime | E | D | C=b |
|---|---|---|---|
| A | 2 | (4+θ)/3 | 0 |
| B | −2 | −4/3 | −θ |

These are physical solutions. Set D_b,0=E−b, D_b,T=D−b, z₀=4(D−E), m=D_b,0+z₀/2. Then 3D−2E−b=θ. Nuisance and truth are restricted together here. This construction does not establish a gain for a rectangular nuisance space. Require error ≤.05 and power ≥.8 separately in each regime, minimize worst expected price over the six states. The same lower bound holds for the worst separated cost when the extra errors have a common state-independent law, as is seen below.

With probability .775 buy E, then D in A or C in B, decoding by nearest codeword (minimum gap 1/3). Otherwise use unconditional masses .025 for each sign and .175 abstention. Worst price in expectation is .93. For the lower bound take zero errors, or an identical additive error law in every state. Before the informative action (D in A, C in B) all observations in that regime have identical laws for all three labels. If its purchase probability is p, the sum of two winner powers is ≤2p+.05 because the two calls without it share the tie error allowance. Thus p≥.775 in each regime, including on winners. For any randomized preordered schedule with early stopping let x,y be probabilities its first scheduled late action is D,C. Then x+y≤1. Expected late purchases averaged equally over regimes are at least

    .775 + ((.775−x)₊+(.775−y)₊)/2 ≥ 1.05.

The second term pays the preceding wrong instrument on paths reaching the useful one second. Stopping cannot evade that charge. The maximum dominates the average. This proves a strict gap against the optimum without needing its exact value. A feasible fixed policy buys both late readings and uses the sign of D to recover the regime. At any p₀=π−α/2>1/2 with π+α/2≤1, the same reasoning suffices if q<(p₀−.5)/p₀. If A alone is possible, randomized D alone attains the lower bound p₀ for both classes of policies. Evolution alone does not imply adaptivity. The witness uses a predictable relation between offset and regime and a cheap early diagnostic. Phase 13's separate four-bit cap remains unchanged.
