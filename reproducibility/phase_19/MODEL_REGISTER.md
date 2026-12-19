# Which uncertainty does the guarantee cover?

The complete comparison is [models.csv](results/models.csv). All actions remain available. A policy may use the full purchased history and private coins. The value minimizes the maximum separated expected cost subject to both uniform constraints. The original rule costs at most 70.5 per path. Its simulated power and price in the table are point values. The switch and guard columns of bounds are conservative uniform guarantees. See [envelope.csv](results/envelope.csv) for stronger original-policy bounds at independence.

The world chooses the parameters once before sampling. Streams advance in purchase order. Each ordinary and calibration purchase loads the common Gaussian intercept U and adds a fresh independent standard normal, except for calibration noise in M6. The fixed response error e remains in every class. For the two joint errors use (A+D,A−D)/√2, with A white standard normal and D as below. All latent inputs are independent unless a shared input is specified. This construction gives consistent positive semidefinite covariance at arbitrary horizons. It allows dependence between joint components across purchases. It does not allow the adversary to change the distribution after seeing an action.

|Class|Law and interpretation of r|Guarantee|
|---|---|---|
|M0|Independent D|Benchmark and switch|
|M1|Known equicorrelation r of D, one common Gaussian loading √r|Switch and prefix lower bound at r|
|M2|Unknown equicorrelation in [0,r]|Switch, lower bound from membership of r|
|M3|Stationary Gaussian AR(1) D, coefficient fixed at r or unknown in [0,r]|Switch for both, lower bound 24.48736 even at the specified coefficient|
|M4|One shared independent Gaussian per group of five purchases, loading √r, fresh variance 1−r|Switch, blockwise constant-direction precision ≤ block length|
|M5|D = √r Z + √(1−r) times stationary AR(1) of coefficient .4|Switch, r is persistent fraction, even r=0 retains AR dependence|
|M6|Independent D in point runs. Calibration errors have one shared Gaussian loading √r and fresh variance 1−r. Robust class allows calibration correlation [0,r] and joint equicorrelation [0,.01]|Guard with 48 pairs, lower bound by inclusion of independence. The original ignores C and gives the same point results as M0. The switch fails at calibration correlation .1.|
|M7|Unknown joint equicorrelation [0,.1], with independent external pilot of 32 pairs of standardized residuals at true r|Pilot interval reported separately. Switch ignores the pilot so coverage failures do not affect either guarantee. Each row supplies a valid lower bound from the fixed member. The strongest of these applies to the whole class.|

The pilot is simulated, supplied before the decision experiment at zero marginal decision cost and independent of truth at fixed r. A buyer paying per pilot pair must add 32 times that price. The chi-square pivot and risk debit for a future data-dependent policy are given in the supplement. [Pilot intervals](results/pilot.csv) are floating 99% intervals intersected with the parameter domain. A wide interval is evidence of low resolution in this design. No physical covariance was fitted.

[Path data](results/paths.csv) use 120,000 virtual paths per state with seeds 19002 and 19012. Evaluate a tie at (.1,.2,−.1) and separation at (1.1,0,0), in order θ,b,e. Unused future draws are for diagnostics only. The switch has an identical distribution across M0–M5 and M7 because it only reads the first joint difference. The simulation reuses exactly one pair of switch rows. The separated example does not simultaneously attain the two worst margins used in the proof. Zero observed errors do not imply zero risk. The executable callbacks are in experiments/policy.py and experiments/control.py.

At r=.005 the original tie estimate is 5.4258% (SE 0.0654 percentage points) and separated correct calls are 94.3192%. The directed failure proof covers the tie. We make no separate certified power-failure claim for this original rule. At r=.1 it remains feasible to meet both constraints using the complete menu even though joint differences alone cannot suffice. The unbounded-cost impossibility example in the supplement changes all component errors to repeated draws. It is outside the tabulated classes.

For nested equicorrelation, 0 ≤ extra optimum cost < 11.43864 and 1 ≤ cost ratio < 1.468. Bounds apply uniformly to every listed ceiling. The known-law value is no larger than its robust counterpart on a containing class. A known nonzero law need not be ordered relative to independence. No positive price of ignorance, exact optimum, continuous dependence away from zero or optimal switching surface was established.
