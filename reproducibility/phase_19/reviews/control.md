# Internal simulated review by a sequential decision reviewer

Scope. I evaluated the switch policy in theory/robust_sequential_identification.tex and scripts/certificate.py before integration. I wrote the separate fallback and pilot analysis and do not independently review those results. This review is limited to the listed material.

## Assessment

The switch exploits one unbiased paired contrast and then removes sensitivity to repeated joint errors. The signwise interpolation is valid even though the two latent continuous paths do not share a common Brownian motion. A union bound for false crossings and subtraction of a competing hit for power avoid that assumption. Independent floating evaluations gave maximum enlarged-box vertex bound 0.049855300365 at (0.1,0.2,−0.1), power bound 0.957134550804 and price bound 35.925902823. The vertex argument survives a check of the mixed dependence on truth through the drift and initial mean. This offers a useful guarantee for sequential design researchers. Its broader oceanographic interest depends on identifying a stable independent channel.

## Major concerns

SD-M1. Nonblocking for the stated result. The first paragraph requires fresh ordinary and calibration noise. The following explicit stress event rules out extrapolating the title to arbitrary correlated channels. Suppose each ordinary error repeats one standard Gaussian Z and each calibration error repeats another independent standard Gaussian R. Keep U and the first joint difference X independent of both, with their nominal laws. At the tie (0.1,0.2,−0.1), require Z above 0.5, R below −0.3, U above −1 and X above −2. The probability exceeds 0.09 by multiplying the four Gaussian tails. Then Y exceeds −0.2, the positive initial score exceeds −2.54 and each subsequent positive increment exceeds 0.16. A declaration is certain before exhaustion, and either sign is wrong. Keep independence of the fallback tape explicit in the abstract and main conclusion.

SD-M2. Nonblocking. The last paragraph gives an upper cost, with no proof that the switch is necessary. The initial paired observation exploits only one marginal. Any two allowed dependence laws with that same marginal induce identical policy paths in distribution. Thus flat risk under correlation sweeps is a mathematical consequence of the design. Avoid presenting those sweeps as inferential evidence for covariance learning or a strictly positive optimality premium.

## Minor comments

SD-m1. scripts/certificate.py uses assertions against .95 and 35.93 in the inspected version. Tighten to the displayed .95713 and 35.926 for regression protection. An explicit check of all eight vertices should remain in release tests.

## Recommendation

Retain the finite guarantee with its channel restrictions. Reflection and exponential martingales are standard. The evidence supports a constructive application, with neither general optimality nor demonstration of field validity.
