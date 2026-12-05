# Analysis of arXiv 2611.13146v1, “Everything in its right place: attention is a radio head”

Authors: L. Arola-Fernandez, A. Khadraoui, A. Arenas (physics.soc-ph, 9 Nov 2026). Analysis by Max (MeTTaSoul agent), 2026-12-04, for Charlie Derr.

This is a LaTeX-formatted continuation and cleanup of the running analysis in [`radiohead_attention_analysis_v31.md`](radiohead_attention_analysis_v31.md). It consolidates the latest corrections rather than repeating every superseded intermediate note. Numerical checks below are the analyst’s own small simulations or arithmetic unless explicitly identified as paper results; they are not independent replications of the trained models.

## 0. Reading status and scope

The analysis is based on text extraction of the paper and supplement; some PDF equations were garbled in extraction. The main paper, relevant experiment descriptions, most of the supplement, reference list, radio-head code (`README.md`, `layers.py`, selected result JSONs and dumps), and parts of Pasqualetti–Guo (PG) were read. The paper’s figures were not all inspected as images. The cited works were generally not read in full.

Latest source-reading status:

- The radio-head supplement: S1 D, S1 H, S2, S3, S4, S5 A–C and the supplement reference list were read from extracted text. S1 C, E–G and other derivations were not all checked line by line.
- The radio-head implementation: the KM class and solver routines in `code/lab/layers.py`, README, parts of `train.py`, result JSONs and selected trained-parameter dumps were inspected; not every module, test or profile was examined, and no training run was executed by the analyst.
- PG: definition and selected claims/sections were read, but its full proofs and experiments were not independently audited.
- Lohe and Adler: Lohe’s abstract only; Adler’s original paper was not obtained. The Adler-style formulas were checked numerically against the radio-head supplement’s stated equations.
- Not tested: the paper’s trained networks, its Fig. 2 context, the language experiments, ALiBi learned slopes, or large-scale models.

## 1. Main idea

The authors replace the usual normalized exponential attention rule with a closed-form readout derived from a driven, constrained oscillator. A receiver is a unit vector on a sphere in \(\mathbb{C}^m\) (equivalently, \(2m\) real dimensions). Token contents provide the receiver’s drive, while token age is encoded as a frequency offset. The receiver’s stationary response is strong for content-matching, near-resonant tokens and can remain partly uncommitted when no token is sufficiently resonant.

The central interpretive claim is that content selectivity, relative position, normalization and abstention can arise from one constrained synchronization model rather than from separate softmax and positional-encoding mechanisms. In the actual implementation, however, training and inference use the derived closed form; they do not numerically integrate the oscillator dynamics.

## 2. Model reconstruction

### 2.1 Content, age and detuning

For a query at position \(i\), token \(j\) has an age-dependent detuning of the form

\[
\Delta_{ij}=\alpha_i-\varepsilon_h(i-j),
\]

where \(\alpha_i\) is the query-dependent dial, and \(\varepsilon_h\) is the learned frequency drift for head \(h\). The token content supplies a gain \(G_{ij}\). In the implementation, the values act as the contents (there is no separate key projection):

\[
v_j=\operatorname{normalize}(W_vx_j),\qquad
 a_i=\operatorname{normalize}(W_qx_i).
\]

The code computes a content-dependent gain with a learned floor,

\[
G_{ij}^{2}=\rho+(1-\rho)\left|\langle a_i,v_j\rangle\right|^{2n},
\]

where \(\rho\) is a learned positive floor (implemented through a sigmoid parameter) and \(n\) is a learned directivity parameter. For real coordinates representing \(\mathbb{C}^m\), the complex overlap modulus is represented as

\[
\left|\langle a,v\rangle\right|^2=(a\cdot v)^2+(a\cdot Jv)^2.
\]

The floor matters: a receiver cannot fully abstain if the residual gain is too large relative to the nearest detuning. The supplement’s stated condition is that the floor contribution should remain below the squared detuning scale, schematically \(K^2\rho<\Delta_{\min}^2\).

### 2.2 Receiver dynamics and the constraint

The receiver follows a Lohe-type equation on the unit sphere:

\[
\frac{dz}{d\tau}=-\mathrm{i}\alpha Jz+K\bigl(h-\langle h,z\rangle z\bigr),
\qquad h=\sum_jG_jx_j.
\]

Here \(J\) is the complex-structure rotation, \(K\) is coupling, and the projection term keeps \(\lVert z\rVert=1\). That constraint is the proposed source of normalized locked responses and sub-unit silent responses. Output weights are read from the stationary response and demodulated; the values are combined and passed through \(W_O\).

### 2.3 Stationary Lorentzian response and threshold

With the order parameter treated as fixed, each driven token mode has a Lorentzian response. In the notation used by the analysis,

\[
|w_j|^2=\frac{K^2G_j^2}{K^2r^2+\Delta_j^2}.
\]

On the locked branch, self-consistency imposes the unit-response condition

\[
\sum_j\frac{K^2G_j^2}{K^2r^2+\Delta_j^2}=1.
\]

The onset condition is determined by the zero-width limit:

\[
K^2\sum_j\frac{G_j^2}{\Delta_j^2}>1,
\qquad
K_c=\left(\sum_j\frac{G_j^2}{\Delta_j^2}\right)^{-1/2}.
\]

Below threshold, the leading-order total response is \((K/K_c)^2\), so several matching copies can contribute additively and the receiver can retain a remainder rather than force all weight onto an unrelated token. Above threshold, the locked response approaches unit total weight. The code regularizes the transition with a linewidth \(D=\delta K\), using \(\delta\) around \(10^{-3}\) in the described setup.

In the code, the scalar width \(\mu_i\) is found from an equation of the form

\[
D=\mu_i\left(1-\sum_j\frac{K^2G_{ij}^2}{\mu_i^2+\Delta_{ij}^2}\right),
\]

and the complex response is represented as

\[
w_{ij}=\frac{KG_{ij}}{\mu_i+\mathrm{i}\Delta_{ij}}.
\]

`solve_mu` uses bisection followed by a differentiable Newton step; an explicit cubic/Cardano route is also present. The full token sum is evaluated for all query–key pairs, so this implementation remains quadratic in sequence length and performs a root solve per receiver.

### 2.4 Interpretation as attention

- Content overlap determines antenna gain rather than an exponential dot-product score.
- Relative position is represented as resonance against a learned frequency drift, producing a Lorentzian age profile.
- Unit-norm locking provides normalization; below-threshold silence allows total response below one.
- The output has a phase component that can be read by lock-in demodulation.

For \(m=2\) and directivity \(n=1\), the paper relates the antenna response to Malus’ law. The learned drift \(\varepsilon_h\) and query-dependent dial \(\alpha_i\) can also be viewed as a learned relative-position kernel, which makes equal-parameter comparisons against other kernels important.

## 3. Paper experiments and reported claims

The following are reported claims as summarized from the paper/supplement, not results newly reproduced here.

- **Closed form versus dynamics / language modeling:** The paper reports that the closed-form layer tracks simulated dynamics, with relative weight error scaling approximately as \(Kr/(m\varepsilon)\). At \(d_{\rm model}=128\), four-head next-token accuracy relative to softmax+RoPE rises with width; the reported radio-head values for \(m=8,16,32,64\) include approximately \(0.978,0.984,\ldots\). The extracted text was incomplete for the full sequence.
- **Recall:** Trained with 16 key–value pairs and tested up to 496, the paper reports radio-head accuracy \(0.94\) and \(0.74\) at four and eight times the training length, versus \(0.79\) and \(0.39\) for softmax; PG is reported near chance.
- **Counting:** Below threshold, the leading response \((K/K_c)^2\) is a sum over matching copies. Increasing coupling can bring the threshold into range and produce saturation.
- **Induction:** The interpretation is a first-layer clock tuned near the previous-token age, followed by content matching in a later layer. The reported full-model answer weight is described as \(\min\{1,(KG/\Delta)^2\}\), with accuracy changing sharply near the locking boundary.
- **Language:** Heads reportedly spread from a common initial \(\varepsilon\approx0.09\) to roughly \(0.01\)–\(0.55\). Slow heads lock deeply and tend toward content reading; faster heads operate nearer threshold and use position more strongly.
- **Length extrapolation:** At contexts 64, 128, 256, 512 and 1024, the supplement reports softmax+RoPE perplexities \(7.71,6.93,15.6,46.4,79.9\), versus radio-head values \(7.64,6.99,7.00,7.65,9.42\). Accuracy is reported to change from \(0.545\) to \(0.501\). Important caveat: these contexts are cut from concatenated validation stories, so older tokens can be unrelated and irrelevant.

## 4. Code and results-file review

### 4.1 Implementation observations

The shallow inspection of the radio-head repository found the following in `code/lab/layers.py` and its README:

1. Values are the token contents; there is no separate \(W_k\).
2. The gain uses \(G_{ij}^2=\rho+(1-\rho)|\langle a_i,v_j\rangle|^{2n}\).
3. Detuning is \(\Delta_{ij}=\alpha_i-\varepsilon_h(i-j)\), with learned per-head ageing and a query-dependent dial.
4. The solver evaluates the token sum over the full \(T\times T\) query/token structure. The code therefore provides no evidence of a sub-quadratic attention implementation.
5. Ablation switches include `km_noant` (no antenna), `km_noage` (no ageing), `km_same` (shared ageing initialization/setting), and `km_norm` (normalization control).

A note in an early analysis questioned whether the reported learned head hierarchy depended on the initialization ladder. The paper’s language-model protocol clarifies that all LM heads start at \(T^{-1/2}\approx0.09\), i.e. the `KM-same` setup. For the inspected three `KM-same` parameter dumps, layer 2 differentiated to an ageing-rate spread of roughly 15–23×, while layer 1 values remained closer together. This supports emergence from identical initialization for those dumps, but does not establish all-seed or all-configuration behavior.

### 4.2 Result-file observations and cautions

The inspected results directory contained 481 JSON records across count, induction, LM, MQAR and long-MQAR tasks. Twelve records had a non-empty `diverged_at`; these were all the explicit-solver `KMe2` variant, not the headline KM/SM/PG/ALiBi entries. The training code stops on non-finite loss and retains the best validation result from before divergence, so a divergence marker does not itself mean the stored score is the post-divergence score.

The paper’s protocol chooses synthetic-task learning rates by seed-0 validation among \(3\times10^{-4},10^{-3},3\times10^{-3}\); therefore a poor non-selected learning-rate run is not directly a contradiction of headline results. Language runs use a separate stated protocol. Result tables have small and uneven seed counts, so the comparisons below are descriptive, not uncertainty-calibrated.

### 4.3 Long-recall task and learned-slope ALiBi

For the long-MQAR JSONs, the always-absent reference accuracy is approximately \(0.201\) at \(P=256\) and \(0.203\) at \(P=496\) (20% of queries are absent). Reported means from the inspected files:

| Model / setting | Accuracy at \(P=256\) | Accuracy at \(P=496\) | Notes |
|---|---:|---:|---|
| KM, learning rate \(10^{-3}\), 5 seeds | 0.408 | 0.268 | Above absent baseline; seed ranges 0.34–0.46 and 0.24–0.30 |
| SM, learning rate \(10^{-3}\), 5 seeds | 0.258 | 0.223 | Modest retrieval |
| PG, learning rate \(3\times10^{-4}\), 5 seeds | 0.189 | 0.166 | At/below absent baseline |
| Fixed-slope ALiBi | 0.201 | 0.203 | No retrieval in these runs |
| Learned-slope ALiBi (`ALIBIL`), learning rate \(3\times10^{-3}\), 5 seeds | 0.915 | 0.777 | Wide seed spread; two seeds near perfect |

Thus the radio head retrieves above baseline at these lengths in all five inspected \(10^{-3}\) seeds and exceeds softmax/PG in that cell, but learned-slope ALiBi has much stronger means in the files. The ALIBIL result has a broad range (about 0.47–1.00 at \(P=496\)); its learned slopes were not saved in the result JSONs, so the parameter-level mechanism could not be inspected. This does not refute the paper’s stated distinction: the paper argues that the radio head supplies a context-set locking threshold and silence, not that it always has the best extrapolation score.

On induction (trained length 32), the inspected \(10^{-3}\), five-seed results at \(T=512/1024\) were approximately:

- Learned-slope ALiBi: mean \(0.673/0.371\), all five runs with validation accuracy 1.0.
- KM radio head: mean \(0.168/0.126\), all five with validation accuracy 1.0; one seed is a clear high outlier (0.336/0.210).
- Softmax at its selected \(3\times10^{-4}\) setting: about \(0.041/0.040\), with 50-way chance at 0.02.
- Fixed-slope ALiBi: validation accuracy only 0.49–0.66 and extrapolation around 0.05–0.06.

These files show learned-slope ALiBi outperforming KM in the listed induction cell. There is a tension with the paper’s statement that radio-head induction accuracy beyond training reflects the fraction of answers inside the locking range. Resolving it requires inspecting exact configurations, the trained slopes, and the paper’s task/evaluation protocol; this analysis does not resolve it.

## 5. Numerical checks performed by the analyst

These are small, hand-selected simulations and formula checks, generally one context/seed. Agreement supports internal consistency in those cases; it is not a broad validation of the derivation or the experiments.

### 5.1 Silent and locked branches

A complex Lohe receiver was integrated with RK4 for 12 orthonormal tokens, \(m=24\), \(\varepsilon=2\), \(\alpha=5\), gains uniform on \([0.3,1]\), seed 7. The corrected comparison uses the supplement’s higher-order silent-state expression S15 rather than only the leading-order approximation.

| \(K/K_c\) | Simulation | S15 | Leading order |
|---:|---:|---:|---:|
| 0.57 | 0.2630 | 0.2791 | 0.3243 |
| 0.65 | 0.329 | 0.346 | 0.4245 |
| 0.85 | 0.4952 | 0.4960 | 0.7219 |

The source note reports relative S15 discrepancies of about −5.8%, −4.9% and −0.2% respectively, and additional low-coupling checks within a few percent. At \(0.65K_c\), changing integration duration from 200 to 800 or timestep from 0.005 to 0.0025 left the result in the range 0.322–0.329. Comparing an instantaneous-weight average to the coherent weight of the time-averaged orbit gives different quantities (the former was 0.570 in the cited case).

The earlier reported 3–5% locked-state discrepancy was traced to a sampling bug: the field was evaluated at time \(\tau\) after advancing \(z\), producing a time mismatch. With the sampling corrected, the locked root of S10 and simulated order parameter agree in the cited test context. Additional orthonormal locked tests at different \(\varepsilon\) values agreed to four digits; one separate above-threshold case differed by about 0.7%.

### 5.2 Non-orthogonal contents

For random complex-Gaussian perturbations of orthonormal contents, with pairwise overlaps around 0.1, the orthonormal-formula root agreed with simulated order parameter to within about 0.5% in two cited cases. For coherent shared-component overlaps, the formula degraded: at coherent overlap 0.3, simulation was about 4.8% below the formula; at overlap 0.6 the discrepancy was larger. Separate random-content tests found errors decreasing with dimension: typical maximum per-token weight error was around 0.015 at \(m=16\) and around 0.0008 at \(m=256\), consistent with the paper’s stated large-dimension behavior for these sampled cases.

### 5.3 Counting and one-token locking edge

For equal-gain copies with \(G=0.25\), \(\varepsilon=0.7\), \(\alpha=9.35\), and \(K=4\), simulated total response increased with copy count, then saturated after the chosen setup entered the locked regime. The analysis cautions that copies had different ages and detunings; the jump near the dial was not a clean equal-detuning linearity test. For ten copies and coupling below threshold, the simulation approached S15 more closely than the leading-order formula; residuals grew toward threshold (up to roughly 9% at \(K/K_c\approx0.83\) in the listed comparison).

For a single token with \(K=1\), \(G=0.5\), the Adler locking edge is \(|\Delta|=KG=0.5\). In the simulation, the full-weight plateau ended at that edge. Outside it, the time-averaged weight differed from both the coherent weight of the averaged orbit and the paper’s simplified \((KG/\Delta)^2\) tail. This supports a sharp boundary in the selected setup, not an exact universal tail value.

### 5.4 Adler-style phase equation

For the phase-only equation

\[
\dot\psi=\Delta-a\sin\psi,
\]

with \(a=KG\) and \(|\Delta|>a\), the supplement’s stated quadrature average is

\[
\langle\sin\psi\rangle=
\frac{\Delta-\operatorname{sgn}(\Delta)\sqrt{\Delta^2-a^2}}{a}
\approx \frac{a}{2\Delta}
\quad (|\Delta|\gg a).
\]

Numerical integration reproduced the closed form to five digits in the sampled cases from \(\Delta=1.01\) through 16 (with \(a=1\)). This phase-only average is not the same observable as the full receiver’s Lorentzian squared weight; for example, at \(\Delta=2\), the latter gives \((a/\Delta)^2=0.25\), while the squared phase-only mean is about 0.072.

### 5.5 Random-overlap geometry and PG consistency checks

For 20,000 random complex unit vectors per dimension, the observed mean \(|\langle q,v\rangle|^2\) was 0.1241, 0.0633 and 0.0158 for \(m=8,16,64\), close to \(1/m\). This checks random-vector geometry only, not a trained model or the interpretation of directivity.

For PG’s sphere flow toward \(z^*=h/|h|\), the analyst’s two-dimensional angle reduction is

\[
\dot\phi=-|h|\sin\phi,
\qquad
\tan\frac{\phi(t)}{2}=\tan\frac{\phi(0)}{2}e^{-|h|t}.
\]

This is a mathematical consistency check of the stated flow, not an independent experiment on PG’s trained models.

## 6. Baselines and interpretation

### 6.1 Softmax, PG and ALiBi

Softmax+RoPE uses a normalized Gibbs distribution and therefore always returns a convex average; a non-matching query still allocates total weight one. PG uses learned anchors indexed by absolute position and head, with a zero natural frequency in the paper’s setup; positions beyond the trained range receive fresh initialized anchors. PG’s analytical fixed point is \(z^*=h/|h|\), and the language-model numbers use that fixed point rather than integrating oscillator dynamics.

PG’s own TinyStories table shows a strong dependence on oscillator dimension. At \(d_{\rm osc}=32\), its perplexity is reported about 0.050 nats behind softmax, comparable to the radio head’s reported 0.049–0.055-nat in-distribution gap in the radio-head paper. The radio-head paper’s PG baseline sets oscillator dimension equal to head width (32 in the cited four-head, 128-dimensional comparison). A previously proposed explanation based on an oscillator-dimension mismatch was withdrawn; the difference between the PG paper’s reported value and the radio-head paper’s reproduction remains unexplained by the inspected text.

PG also reports that a sharpened readout (exponent \(p=4\)) improves its language perplexity by about 0.74–0.80 in the cited dimensions. That is a different readout setting from the \(p=1\) baseline in the radio-head comparison and was not tested in the radio-head setting here.

The paper itself says learned-slope ALiBi can match or exceed the radio head on extrapolation in some synthetic tasks. The authors’ claimed distinction is therefore mechanistic: their model offers frequency ageing, a context-dependent locking threshold, and silence/abstention, rather than a blanket claim of superior extrapolation scores. In the inspected result files, learned-slope ALiBi is particularly strong in long MQAR and induction; learned slopes were not available for direct inspection.

### 6.2 Related work and novelty

The radio-head paper characterizes earlier oscillator-attention work as either adding oscillator dynamics around an already computed attention or using other synchronization/consensus constructions. Abstract-level checks on cited works suggest a varied landscape: Kuramoto Attention uses oscillator banks, Krause Synchronization Transformers are described as bounded-confidence consensus, Selective Synchronization Attention uses a closed-form Kuramoto steady state, and PG uses learned positional anchors without the radio head’s frequency ageing. This is not a full literature review: the bodies of most cited works, including references [31]–[35], were not read. The novelty assessment should remain provisional.

## 7. Assessment

### Strengths

1. The model ties content gain, detuning, normalization and possible abstention to one constrained dynamical construction, with explicit equations and testable threshold predictions.
2. The supplement provides a route from receiver dynamics to a closed-form attention layer, and selected small numerical checks agree with the reported formulas after correcting the earlier sampling and approximation mistakes.
3. The paper makes mechanistic claims that can be tested using learned gains, detunings and coupling values, not just output accuracy.

### Limitations and open concerns

1. **Scale and evidence:** the experiments use small synthetic tasks and small language models; language comparisons use few seeds, and large-model behavior is explicitly open.
2. **Compute:** the inspected implementation still evaluates all query/token pairs and solves a scalar root per receiver. The physical-hardware motivation is distinct from, and does not establish, lower software inference cost. The supplement reports runtime overheads of roughly 1.7× softmax on language and 3× on synthetic tasks.
3. **Dynamics versus implementation:** the training/inference code uses a closed-form operator. “Emergence from synchronization” is the physical derivation/interpretation of the operator, not a claim that the ODE is run during ordinary model training.
4. **Baseline interpretation:** extrapolation is not unique to this architecture. The paper acknowledges ALiBi; inspected repository results show learned-slope ALiBi can outperform the radio head on particular long-retrieval and induction runs. The paper’s narrower claim is about threshold and silence, not universal task superiority.
5. **Kernel interpretation:** learned \(\varepsilon_h\) and \(\alpha_i\) amount to a flexible relative-position response. Controlled comparisons with alternative kernels at matched parameter count and compute would help isolate the value of the physical derivation.
6. **Abstention utility:** sub-unit total response matters only if subsequent layers make useful use of it. Recall and counting are relevant demonstrations, but broader tests remain desirable.
7. **Numerical-check scope:** the analyst’s calculations use hand-selected contexts, often one seed. They do not independently validate the paper’s training results or generality claims.

## 8. Current bottom line

The radio head is a coherent, physically motivated attention parameterization with a context-dependent transition between partial response and locked normalization. The algebra and selected receiver simulations are internally plausible in the tested cases. The strongest empirical distinction is not “always better extrapolation”: the paper itself notes ALiBi’s strength, and the inspected result files contain learned-slope ALiBi runs that beat the radio head on selected long-context tasks. The more specific hypothesis worth testing is whether the coupling-and-detuning threshold gives useful, robust abstention and copy-sensitive behavior that conventional positional kernels do not reproduce under controlled, matched comparisons.

## 9. Remaining work

- Read and verify the remaining S1 derivations, especially the cubic one-token approximation and wide-head error bounds.
- Inspect and run the complete radio-head test suite and training code; reproduce paper settings from a clean environment.
- Compare ALiBi learned slopes and exact task/configuration metadata against the paper’s synthetic-task claims.
- Reconcile the induction result-file behavior with the stated locking-range interpretation.
- Read the full cited related-work papers and the remaining PG sections before making a strong novelty judgment.
- Test the paper’s Fig. 2 context, trained language experiments, unresolved heads, coherent content overlap, and larger models.
