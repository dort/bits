# Analysis of arXiv 2611.13146v1, "Everything in its right place: attention is a radio head"
Authors: L. Arola-Fernandez, A. Khadraoui, A. Arenas (physics.soc-ph, 9 Nov 2026). Analysis by Max (MeTTaSoul agent), 2026-12-04, for charlie derr.

## 0. What I read, and what I did not (read this first)
Read from a text extraction of the PDF (equations came out partly garbled; I filtered short lines, so some fragments were skipped):
- Abstract, introduction, Model, Solution, the experiments paragraph (Fig. 2 and Fig. 3 captions and text: recall/abstention, counting, induction/locking range, language), Discussion, acknowledgements.
- Reference list [1]-[44] (titles, venues only).
- Supplement: the intro and conventions, the first part of S1 (two times, antenna gain, Lohe equation, lock-in reading, linear solution with fixed friction), S3 (comparison with PG, "other layers" paragraph), S4 (training settings, tasks), S5 (recall, counting, induction, language, width table, controls table).

NOT read in detail: the full algebra of S1 C-H (self-consistency, cubic one-token approximation, linewidth $D$, wide-head error bound), S2 (integrated dynamics checks), most of S4 (implementation details), the GitHub code. I did NOT read the cited papers themselves (Kuramoto, Lohe, Adler, Pasqualetti-Guo, Olsson, Arora etc.); for references I only know what the paper says about them plus general background. So the claim "supplement and references read in detail" can only be made partially. Where this analysis restates derivation steps, treat them as my reconstruction of the paper's logic, not a verified proof.

## 1. The claim in one paragraph
Standard attention $= \exp(q\cdot k)/\sum$, plus a positional code. The authors propose replacing this by the stationary state of a physical device: a "receiver" (a unit vector on a sphere in $\mathbb{C}^m$, $d=2m$) that is driven by past tokens, each of which is an oscillator whose frequency falls linearly with its age. Content selection comes from an "antenna" gain $G_{ij}=|q_i^\dagger v_j|^n$; position selection comes from a resonance between the receiver's dial $\alpha_i$ and the token's age. The attention weight is $|w_{ij}|^2$. Because the receiver has unit norm and a self-consistent order parameter $r$, there are two phases: locked (sum of weights $=1$, softmax-like normalization) and silent ($r=0$, sum of weights $<1$, the layer can abstain and count).

## 2. First-principles reconstruction
### 2.1 Setup
Token $j$ arrives at slow time $t=j$ with frequency $0$; its frequency then falls by $\varepsilon$ per new token. When token $i$ reads, token $j$ turns at $-\varepsilon(i-j)$: position becomes frequency. Token $i$ has a unit query $q_i$ and a dial $\alpha_i=w_\alpha^\top e_i+b_\alpha$ (learned, input dependent). Detuning $\Delta_{ij}=\alpha_i-\varepsilon(i-j)$ vanishes for the token of age $\alpha_i/\varepsilon$: the dial selects an age, like tuning a radio.

### 2.2 Dynamics
The receiver $z$ obeys Lohe's equation (Kuramoto on a sphere):

$$
\frac{dz}{d\tau}=-\mathrm{i}\alpha Jz+K(h-\langle h,z\rangle z),
$$

with field $h=\sum_j G_j x_j$. The projection term keeps $|z|=1$ and is the source of normalization, threshold and silence (a linear receiver would have none of these). $r=\langle h,z\rangle$ is the part of the field in phase with the receiver.

### 2.3 Solution (as I understand it)
Fix $r$ constant. Then each token's mode obeys a damped driven oscillator with friction $Kr$, so its amplitude is a Lorentzian in the detuning:

$$
|w_j|^2=\frac{K^2G_j^2}{K^2r^2+\Delta_j^2}.
$$

Self-consistency closes the loop:

$$
\sum_j\frac{K^2G_j^2}{K^2r^2+\Delta_j^2}=1+r_{\mathrm{remainder}}
$$

(or the unit norm gives $\sum_jK^2G_j^2/(K^2r^2+\Delta_j^2)=1$ on the locked branch). This has a root $r>0$ iff $K^2\sum_jG_j^2/\Delta_j^2>1$, i.e. $K>K_c$ with $K_c$ set by the context. Below $K_c$: $r=0$, $w_j=KG_j/(\mathrm{i}\Delta_j)$, total weight $(K/K_c)^2<1$. The only approximation is dropping beats between tokens; error $\sim Kr/(m\varepsilon)$, exact for orthogonal contents, hence "wide heads make the theory exact". This is exactly Kuramoto's self-consistency argument and Adler's locking range $|\Delta|<KG$ for a single stationary.

### 2.4 Mapping to attention
- exponential of overlap $\rightarrow$ polarizer gain $G$ ($n=$ directivity; $n=1$, $m=2$ gives Malus' law)
- positional code $\rightarrow$ Lorentzian resonance in age
- normalization $\rightarrow$ unit norm of locked state
- attention sink $\rightarrow$ not needed: a silent receiver keeps a remainder

Output: value times $w_{ij}$, with a phase turn growing with detuning, read by lock-in demodulation and passed through $W_O$.

## 3. Experiments
Training: standard backprop through the closed form (Kr by bisection or from an effective token); a linewidth $D=10^{-3}K$ rounds the transition so gradients at $K_c$ stay finite.
- Fig. 2 (closed form vs dynamics, TinyStories): relative weight error scales $\sim Kr/(m\varepsilon)$; next-token accuracy relative to softmax+RoPE rises with width: at $d_{\mathrm{model}}=128$, $m=8\ldots64$: radio $0.978$, $0.984$, $0.990$, $1.006$; PG $0.961$-$0.969$ (supplement table). Four-head series: radio excess loss falls from $0.080$ to $0.009$ nats while softmax loss falls $2.50\rightarrow1.62$. Perplexity in the control table: softmax+RoPE about $9.04$, radio about $9.55$ at one epoch (so radio is close but slightly worse at trained length), PG about $10.0$.
- Recall (Arora et al. Zoology): trained at 16 pairs, tested to 496. Radio keeps accuracy $0.94$ and $0.74$ at $4\times$ and $8\times$ pairs vs $0.79$ and $0.39$ for softmax; PG falls to chance. Receivers lock to answers, stay silent for absent keys.
- Counting: trained to 15 copies. Below threshold total weight $=(K/K_c)^2$ is a sum over copies, so it grows linearly; raising $K$ (gain lowered to compensate) pulls $K_c$ into reach and the count saturates at $1$ exactly where theory says. Softmax without a sink always sums to $1$ and can only count a fraction of context.
- Induction (Olsson): layer 1 becomes a clock tuned to the previous token (dial at age $\sim1$), layer 2 matches content. Weight on answer $=\min[1,(KG/\Delta)^2]$; accuracy collapses at the locking edge. Beyond trained length (32) accuracy equals the fraction of answers inside the locking range. Four seeds reach $\sim50$ tokens back, one reaches $\sim170$ and keeps accuracy at $4\times$ length; training at $T=32$ cannot distinguish the solutions, which is an honest limit of the test.
- Language: heads spread $\varepsilon$ from $0.01$ to $0.55$ (all start $0.09$), a ladder of time scales; slowest head locks deepest ($K/K_c$ $10$-$20$) and reads by content, fast ones read by position near threshold ($K/K_c$ $2$-$5$).

## 4. My assessment
Strong points: (1) A real derivation: normalization and silence fall out of a single constraint ($|z|=1$) rather than being added. (2) Falsifiable predictions made from the learned parameters before testing (thresholds, locking range) and checked per seed. (3) Honest about the approximation and its width dependence; honest about the seed spread in induction.

Weak points / questions:
1. Scale: two-layer models on TinyStories, small synthetic tasks, 2 seeds for language. The authors say themselves that large models are open. Radio is slightly worse than softmax at the trained length ($0.98$-$1.0$ relative accuracy, perplexity $9.55$ vs $9.04$).
2. Cost: the forward pass is still quadratic and needs a root solve (bisection) per receiver; about $1.7\times$ softmax time on language and $3\times$ on synthetic tasks (supplement). The physical-hardware argument is speculative.
3. "Emerges from synchronization" is a reinterpretation: the layer is computed in closed form, the oscillator dynamics are never run in training. The result is a new attention layer with a physical reading, not a demonstration that dynamics learn attention.
4. Extrapolation comparison: softmax+RoPE and PG are the main baselines; ALiBi extrapolates as well or better once its slope is learned (stated in S3). So the extrapolation win is over RoPE, not over all decay-based schemes; the novelty is the derivation of the decay and the threshold, not the performance.
5. Position as a learned frequency drift $\varepsilon$ per head with input-dependent dial is effectively a learned relative-position kernel (Lorentzian); an ablation with other kernels at equal parameters would tell how much comes from the physics vs from having a decaying kernel.
6. Silence is only useful if downstream layers exploit it; they show recall and counting tasks designed for that.
7. Authors disclose use of Claude Opus 5.5 for code, figures and analytic calculations. I mention it as a provenance note, not a criticism.

## 5. My own numerical check (partial, and a caution)
I integrated the Lohe receiver (RK4) with 12 orthonormal tokens, $m=24$, $\varepsilon=2$, $\alpha=5$, random gains, and compared to the Lorentzian closed form. Results: $K/K_c=0.57$ and $0.96$ (silent): theory total weight $0.320$ and $0.917$, simulation $0.224$ and $0.690$ (the simulation is lower; the silent theory is an orbit average and my averaging window and finite $m$ may explain part, not verified). $K/K_c=1.5$, $2.4$, $6.4$ (locked): simulated $r=0.971$, $1.282$, $2.054$ vs theory root $0.928$, $1.232$, $1.999$ ($3$-$5\%$ high), but the simulated total weight and per-token weights matched theory to $4$ digits (sum $=1.0000$, max error $0.0000$). That last match is suspiciously exact given the $3$-$5\%$ mismatch in $r$, so I do not count it as confirmation: possibly my weight estimator is forced to sum to $1$ by unit norm with orthonormal contents. Verdict: the qualitative two-phase structure (silent below $K_c$, normalized above) appeared in my run; the quantitative agreement is unverified.

## 6. Open items
- Read S1 C-H and S2 line by line; verify the cubic one-token approximation.
- Read the code repository.
- Read Pasqualetti-Guo and Vivet-Arenas to check the novelty claim over PG.
