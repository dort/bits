# v37: Section 1 of the radio-head analysis, explained simply
For charlie derr, 2026-12-08. Only section 1 of v34 is expanded here. Source for every claim about the paper: the text extraction of arXiv 2611.13146v1 (main text and supplement) in my work folder. I did not re-derive the full math.

## 1. The one-sentence version
Ordinary attention asks "which earlier words match me?" and turns match scores into shares that add up to 1. This paper replaces that recipe with a little radio: the shares are whatever a tuned receiver ends up hearing.

## 2. Ordinary attention, in kid words
Every earlier word holds up a card. The current word scores each card ("how much do I like it?"), then the scores are turned into shares, so that the shares always add up to exactly 1. Formula, for the record:

$$
\text{share of word } l = \frac{\exp(q\cdot k_l)}{\sum_{l'} \exp(q\cdot k_{l'})}
$$

Position ("who came when") is not in this formula. It is added on the side as an extra code.

## 3. The radio picture
* **The receiver** is a little arrow. In the paper it is an arrow of length 1 (a "unit vector on a sphere"). Think of a compass needle that can point in many directions, and its length is fixed at 1.
* **Each earlier word is a radio station.** It plays its own song (its content) and it has its own pitch (its frequency).
* **The antenna** decides *what* you can hear well. A station whose song matches what the receiver is looking for is picked up strongly. This is the "content" part. The paper calls the strength the gain $`G_{ij}`$.
* **The dial** decides *when* you listen, meaning which age of word you tune to. This is the "position" part.
* **The weight** of a word is how loudly you hear that station. It is written $`|w_{ij}|^2`$, and it plays the role of the attention share.

## 4. Position, frequency and resonance
* **Frequency = age.** When a word arrives, its pitch is zero. With every new word that arrives after it, its pitch drops a little, by the same small step $`\varepsilon`$. So an old word has a low pitch and a young word has a high pitch. Age is written in the pitch. Position is not added as a code; it is the pitch.
* **Resonance** is what happens when two things swing at the same speed: a child on a swing keeps going higher if you push at the right rhythm. The receiver has a dial setting. The one word whose pitch exactly matches the dial setting swings together with the receiver, so it is heard loudly. Words with other pitches get out of step and are heard weakly.
* The mismatch between dial and word is called detuning:

$$
\Delta_{ij} = \alpha_i - \varepsilon\,(i-j)
$$

Here $`\alpha_i`$ is the dial and $`i-j`$ is the age of word $`j`$. Detuning is zero for the word of age $`\alpha_i/\varepsilon`$. So: **the antenna picks what to hear, the dial picks when.** The paper says this itself (main text, Model section, "The antenna chooses what to hear, the dial when").
* Loudness falls off smoothly with the mismatch. The paper's closed form is a bell shape in the detuning (a "Lorentzian"), which is why nearby ages are heard a bit and far ages hardly at all.

## 5. Locked and silent
The receiver has a fixed length 1, and it pushes back on the stations ("friction"). Two things can happen.

**Locked.** At least one station is strong enough that the receiver gets pulled into step with the stations. The pull and the push-back balance, and the loudness shares add up to exactly 1, just like softmax. Picture a radio that has found a station: the noise is gone and the volume is "full".

**Silent.** If the coupling is too weak compared with the room's total "pull", the receiver doesn't lock to anything. It keeps its own rhythm and hears only a faint bit of each station. The shares then add up to *less than 1*:

$$
\sum_j |w_{ij}|^2 < 1
$$

That missing amount is not an error. It is the layer saying "nothing here is worth listening to". That is why a silent layer can **abstain** (say nothing), and why it can **count**. (The paper's abstract says trained networks use the silent phase to abstain and count; I did not work out the counting mechanism here.) Softmax cannot do this, because its shares must always sum to 1, even if every word is irrelevant.

**What decides which one?** One number, the coupling $`K`$ (how hard the receiver is pulled by what it hears), compared with a threshold $`K_c`$ that depends on the context:

$$
K > K_c \Rightarrow \text{locked}, \qquad K < K_c \Rightarrow \text{silent}
$$

The paper calls this a phase transition, like water turning to ice at a certain temperature. Above the threshold the receiver locks; below it, it is silent (main text, text around Eqs. (10)-(12)).

## 6. Are there really no other options?
Short answer: in this paper's solution, **no, there are exactly two** (locked and silent), and I read that in the paper text: the abstract says "closed form with two phases"; the main text says "the same threshold separates the two phases"; the main text says a locked solution exists if and only if $`K>K_c`$, and that the silent state is a centre (orbits around it, neither growing nor decaying) exactly when $`K<K_c`$.

Caveats, so I don't oversell it:
* This is about the receiver's *stationary state* in the idealized (wide-head) theory. I did not read the whole supplement (S1 C-H, S2) line by line, so I can't rule out other behaviour in details I skipped.
* There are shades *inside* locked. How deeply it is locked changes how sharp the choice is, and the paper uses this: "locked" can mean one strong station or several at once.
* The paper's simpler "phase-only" model (no length, supplement S1 G, "Relation to Kuramoto's model") does have a different third behaviour: a station too far off in pitch cannot be locked, and it just drifts (Adler's drifting). The authors use this to explain why the sphere (with its length) is needed. It is not a third phase of the radio head itself.
* Real trained networks have noise and finite width. The paper adds a small noise to make the threshold smooth, so near $`K_c`$ the picture is blurred, not a razor edge.

## 7. About the arrow on the sphere
It has length exactly 1. This is the one rule that forces the "shares" to behave: if the receiver is locked, its length must come out as 1, and that is what makes the loudness shares add up to 1. If it can't reach length 1 from what it hears (silent), the rest of the length is carried by a leftover part that the layer does not read. So the missing amount is not lost; it sits in the leftover that is "unheard" (supplement S1 D: the remainder carries the missing norm).

## 8. What I checked and did not check
Checked: wording of the locked/silent definitions, the two-phase statement, detuning, the dial/antenna sentence, and the Adler remark, all against the paper text file (abstract; Model and Solution sections; supplement S1 D and S1 G).
Not checked: full math derivations; Greek and fractions in this file were only parsed locally, not viewed in Mattermost or GitHub.
