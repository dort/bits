# v38: Section 2 of the radio-head analysis (2.1 to 2.4 of v34), explained simply
For charlie derr, 2026-12-08. Same approach as v37: each idea is first said in kid words, then the formula is given "for the record". Source for every claim about the paper: my text extraction of arXiv 2611.13146v1 (main text and supplement). I did not re-derive the math. The subsections below follow v34 section 2: 2.1 Setup, 2.2 Dynamics, 2.3 Solution, 2.4 Mapping to attention.

## 2.1 Setup: who is in the room, and how do they sound?
**Kid version.** Imagine a row of kids, one for each word of a sentence. Each kid arrives at a different time and starts humming. When a kid arrives the hum is at one fixed note (frequency 0). Every time a new kid arrives, all the older kids' hums slide down a tiny bit, always by the same small step. So an old kid hums lower and a young kid hums higher. How low a hum is tells you how long ago the kid came. That is how the radio knows *where* a word is: position is turned into pitch.

Now one kid, number $`i`$, wants to listen. This kid has two tools:
* **A pointing antenna** (the "query"). It decides *what* kind of song the kid likes to hear.
* **A tuning dial.** It decides *which pitch*, so *which age*, the kid listens to. The dial setting is computed from the kid's own word, so it can change from word to word (the paper says "learned, input dependent").

The dial and the hum can be out of tune. The size of the mismatch is the "detuning". If the mismatch is zero, you hear that kid perfectly, like landing exactly on a radio station.

**For the record.** The pitch step is $`\varepsilon`$. When token $`i`$ listens, token $`j`$ turns at the frequency $`-\varepsilon\,(i-j)`$, set by its age $`i-j`$. The dial is

$$
\alpha_i = w_\alpha \cdot e_i + b_\alpha ,
$$

and the detuning is

$$
\Delta_{ij} = \alpha_i - \varepsilon\,(i-j).
$$

It is zero for the token of age $`\alpha_i/\varepsilon`$. The unit query is $`q_i`$. Paper pointers: supplement S1 (setup, Eqs. S1 and S4) and the main text, Model section.

## 2.2 Dynamics: the little arrow that is pulled around
**Kid version.** The listener is a compass needle that always has length exactly 1. It can spin and it can point in many directions. Two things push it:
1. **Its own spin.** Left alone, it turns at the speed of its dial setting, like a spinning top.
2. **The pull of the humming kids.** All the kids together make a "field" that tugs the needle toward what they sing.

There is also a rule: the needle may turn, but it may never get longer or shorter. The tug from the kids is therefore cut down so that it only turns the needle and does not stretch it. That cut-down part is the clever bit. It is why the needle can "push back" when the pull is strong, and it is where three nice properties come from: shares that add up to one, a threshold, and the ability to stay silent. (The paper says a plain, straight-line receiver would have none of these.)

One more number: $`r`$ is "how much of the kids' pull points the same way as the needle". If $`r`$ is big, the needle and the field agree. If $`r`$ is zero, the needle does its own thing.

**For the record.** The equation is Lohe's equation (a Kuramoto model on a sphere):

$$
\frac{dz}{d\tau} = -\mathrm{i}\,\alpha J z + K\,\bigl(h - \langle h, z\rangle z\bigr),
$$

with the field

$$
h = \sum_j G_j x_j ,
$$

where $`G_j`$ is how well the antenna matches kid $`j`$'s song (the gain), $`K`$ is the coupling (how hard the needle is pulled), and $`J`$ is a quarter-turn. The term $`\langle h, z\rangle z`$ keeps $`|z|=1`$. The in-phase part of the field is

$$
r = \langle h, z\rangle .
$$

Paper pointers: main text Eq. (4); supplement S1 A (Eq. S2) says "this constraint is the origin of the normalization, of the threshold and of the silent phase".

## 2.3 Solution: how loud is each kid in the end?
This is the hard part, so I go in small steps. Paper pointers: supplement S1 B (constant friction) and S1 C (self-consistency); main text Eqs. (10) to (13).

**Step 1. Pretend $`r`$ is fixed.** Now each kid pulls on the needle separately, like a child pushing a swing. A swing pushed at its own rhythm goes very high. A swing pushed at a different rhythm barely moves. The needle also has "friction" (the push-back), and the friction is the number $`Kr`$. So the loudness of kid $`j`$ depends on how out of tune they are. Right in tune is loudest, and the loudness fades smoothly as the mismatch grows. This bell-shaped fade is called a Lorentzian.

$$
|w_j|^2 = \frac{K^2 G_j^2}{K^2 r^2 + \Delta_j^2}
$$

Read it like this: top is "how strong the kid's song matches", bottom is "friction squared plus mismatch squared". Large mismatch, big bottom, quiet.

**Step 2. Close the loop.** But $`r`$ is not really fixed: it comes from the kids' own pull. So we ask for the $`r`$ that agrees with itself. The needle has length 1, so all the loudness shares must fill up exactly the needle's length. That gives a balance equation (paper's Eq. 10):

$$
\sum_j \frac{K^2 G_j^2}{K^2 r^2 + \Delta_j^2} = 1 \quad\text{(when the receiver is locked)}.
$$

(In v34 I wrote this with an extra "remainder" term on the right. In the paper, when it is locked the leftover memory dies away, so the shares add up to exactly 1. The remainder matters only in the silent case below.)

**Step 3. Is there a solution with $`r>0`$?** The left side gets smaller when $`r`$ grows, because the friction goes up. So there is a solution with $`r>0`$ only if the left side is already big enough at $`r=0`$. That happens exactly when the coupling is big enough. The paper writes this as "a root exists, and is unique, if and only if" $`K > K_c`$, with the threshold

$$
K_c = \Bigl(\sum_j \frac{G_j^2}{\Delta_j^2}\Bigr)^{-1/2}.
$$

The threshold depends on the whole room: many matching kids close to the dial make it easy to lock, so $`K_c`$ is small.

**Step 4. Two outcomes.**
* **Locked** ($`K>K_c`$): $`r>0`$, and the loudness shares add up to exactly 1.
* **Silent** ($`K<K_c`$): $`r=0`$. The needle does not lock. Each kid is heard only faintly, with

$$
w_j = \frac{K G_j}{\mathrm{i}\,\Delta_j}, \qquad \sum_j |w_j|^2 = \left(\frac{K}{K_c}\right)^2 < 1 .
$$

The missing part of the needle's length is stored in a leftover "memory" that the layer does not read. This is why the layer can say "nothing here is worth hearing".

**What is the one approximation?** The kids' songs can overlap and make "beats" with each other, like two slightly different notes wobbling. The theory simply averages the beats away (they are fast, so they cancel on average). The paper says this is the only approximation. It is exact if the songs are completely different from each other (orthogonal), and the error is of order $`1/m`$ for random songs, where $`m`$ is the width of the head. That is why the paper says wide heads make the theory work well. v34 wrote the error as $`\sim Kr/(m\varepsilon)`$. I did not recheck that exact form. What I read in S1 C is the order $`1/m`$ error, and the condition $`\varepsilon > Kr`$ for the beats to average out.

**Two famous cousins.** This balance argument is the same trick Kuramoto used for many coupled clocks. For a single kid, the equation reduces to Adler's law $`(Kr)^2 = K^2G^2 - \Delta^2`$: a single station can lock the receiver only if the mismatch is smaller than $`KG`$ (the "locking range").

## 2.4 Mapping to attention: what each radio part does in the usual language
**Kid version.** This is a dictionary between the radio picture and ordinary attention.

| In ordinary attention | In the radio head |
|---|---|
| a match score turned into a share with $`\exp`$ (softmax) | the antenna gain $`G`$ (a stronger match means a louder kid). A number $`n`$ ("directivity") says how narrow the antenna is. |
| position, added on the side | the pitch (age) and the dial, which gives a bell-shaped loudness in age |
| shares forced to add up to 1 | the needle's fixed length 1, which forces the shares to add up to 1 when locked |
| an "attention sink" (a dummy word that soaks up unwanted share) | not needed: a silent receiver just keeps the leftover in its memory |

A small fun fact from the paper: with $`n=1`$ and $`m=2`$ the gain squared is *Malus' law* from physics, the rule for how much light gets through a pair of polarizing glasses. The paper says nothing else below depends on that exact shape of gain.

**What comes out?** The receiver does not just report a share. Each kid's value (what they say) is mixed, with a quarter-turn twist that grows with the mismatch, and the result is read out by a "lock-in" method. Kid version of lock-in: you only listen to each kid at that kid's own pitch, and ignore the rest. Then the result is passed through a final learned map $`W_O`$, as in ordinary attention.

**For the record.**

$$
o_i = \sum_j \bigl[(\operatorname{Re} w_{ij})\,v_j + (\operatorname{Im} w_{ij})\,J v_j\bigr], \qquad \text{then } W_O .
$$

Paper pointers: supplement S1 A (Eq. S3 and the lock-in text), main text Model section.

## What I checked and did not check
Checked against the paper text file: the setup sentences (frequency falls with age, dial, detuning), Lohe's equation and the role of the length-1 constraint, Lorentzian weights, Eq. (10), the "if and only if" threshold, the silent weights and the remainder, the averaging approximation, the Adler remark, the Malus' law remark, the sink remark and the lock-in readout.
Not checked: the full derivations; the exact form of the error estimate in v34 ($`\sim Kr/(m\varepsilon)`$); the table above is my own plain-language summary. The LaTeX in this file was parsed locally only. I have not seen it rendered in Mattermost or on GitHub.
