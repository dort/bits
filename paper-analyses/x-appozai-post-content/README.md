# Does the number 12 have a temperature?

Try building a rectangle with 12 buttons. Now try with 13.

```text
12 buttons                  13 buttons
● ● ● ●                     ● ● ● ●
● ● ● ●                     ● ● ● ●
● ● ● ●                     ● ● ● ●    ●
                                       left over
```

Twelve and thirteen are next-door neighbors when we count. When we build rectangles, they behave very differently. With 12 you can also make two rows of six. With 13 the only full rectangle you can make has a single row or a single column.

**One number can answer many questions.** “How many buttons?” is just the first. We can also ask which rows fit, how often a factor fits, and what we can still learn if someone hides part of the answer.

The [post on X][post] describes a way to ask questions like these using ideas from waves, heat and computer programs. **The 12 buttons could get warm. The number 12 has no temperature of its own.** In the math, the researchers choose a setting they call temperature. Some of the formulas they get really do match formulas for particles of light.

**How far does the match go?** The post goes too far when it treats physics, computing and prime numbers as identical. The same rules can count very different things. A dozen eggs and a dozen crayons both make 12. You still know which dozen to put in the fridge.

**Where the story comes from.** The [saved post][saved] points to ideas in [OpenAI’s December math papers][history]. The two PDFs supplied with it study gravity and electromagnetism. Both help explain why the physics language sounds familiar. [The last part of this guide](#what-the-two-pdfs-add) shows the connection, with pages you can open.

## Pick a question

For a first read, try the buttons, the coin games and the last puzzle. The boxes marked **A closer look** are for when you want to try the symbols.

| What the post talks about | What you can try |
|---|---|
| Prime factors | [Sort 12 into cups](#1-what-is-hiding-inside-12) |
| A signal on a circle | [Tell time on a clock with just five numbers](#2-what-can-you-see-through-a-window) |
| Tensors and temperature | [Make a clue disappear](#3-where-do-temperature-momentum-and-tensors-come-in) |
| Particles of light | [Play two coin games](#4-why-does-a-formula-for-light-show-up) |
| A derivative for each prime | [Grow a square](#5-can-you-take-a-derivative-of-5) |
| Two layers of information | [Find the missing corner](#6-how-do-two-windows-give-two-layers) |
| Two famous number puzzles | [Look for three powerful neighbors](#7-what-do-the-extra-clues-help-prove) |
| Computer programs and geometry | [Check a triangle](#8-why-is-a-computer-program-in-a-geometry-proof) |
| What the two PDFs have in common | [Solve the last puzzle](#one-last-puzzle) |

## 1. What is hiding inside 12?

An **integer** is a number like −2, −1, 0, 1 or 2, with no fractional part. Let's start with the positive ones. A **factor** is a positive whole number that divides another number with nothing left over. A **prime** is a whole number bigger than 1 whose only positive factors are 1 and itself. So 13 is prime. We can split 12 into smaller pieces.

```text
       12
      /  \
     3    4
         / \
        2   2
```

The pieces at the ends are prime. Put them back together by multiplying. We get **12 = 2 × 2 × 3**. Even if we start with 6 × 2, we end up with the same prime pieces. Every whole number bigger than 1 has just one such list, apart from the order.

Now give each prime a cup. Put a button in its cup each time that prime appears in the list.

| Number | Prime pieces | Cup for 2 | Cup for 3 | Cup for 5 |
|---|---|---|---|---|
| 12 | 2 × 2 × 3 | ●● | ● | empty |
| 25 | 5 × 5 | empty | empty | ●● |
| 60 | 2 × 2 × 3 × 5 | ●● | ● | ● |

**Multiplication becomes adding buttons to cups.** To turn 12 into 60, multiply by 5. Just drop one button in the 5 cup. Remember the cups when we get to the two PDFs.

In **5²** the raised 2 is called an **exponent**. It tells us to use two copies of 5. So 5² = 25. We call 25 a **power** of 5. A prime that occurs exactly once is a **simple prime factor**. A number is **powerful** if every occupied cup has at least two buttons. Empty cups are fine.

**Try it.** Which of 8, 9 and 10 are powerful?

- 8 = 2 × 2 × 2. The only occupied cup has three buttons.
- 9 = 3 × 3. The only occupied cup has two.
- 10 = 2 × 5. Two cups have just one button each.

So 8 and 9 are powerful neighbors. Can three powerful numbers ever stand side by side? Keep that question in mind.

## 2. What can you see through a window?

Imagine I hide some buttons under a bowl. I tell you that when I put them in groups of five, two are left over. How many did I hide?

```text
 2     ●●
 7     ●●●●●  ●●
12     ●●●●●  ●●●●●  ●●
17     ●●●●●  ●●●●●  ●●●●●  ●●
```

All four answers fit. You have learned one exact fact, the **remainder**. Mathematicians also call it a **residue**. A clock with five positions shows just that fact.

```text
           0
       4       1
         3   2
```

Start at 0 and count 12 clicks. You land on 2. Count another five clicks and you're back at 2. This is called counting **modulo 5**.

We can add and multiply on this clock. We can even undo multiplication by any number except 0. For example, doubling 4 gives 8, which lands on 3. So on this clock, half of 3 is 4. A finite collection with these arithmetic rules is called a **finite field**. This one is written **𝔽₅**. The little 5 counts its positions.

### Why does raising a number to a power bring it back?

Take any position on this clock and multiply it by itself until you've used five copies.

| Start | Five copies multiplied | Remainder after grouping by 5 |
|---|---|---|
| 0 | 0 | 0 |
| 1 | 1 | 1 |
| 2 | 32 | 2 |
| 3 | 243 | 3 |
| 4 | 1,024 | 4 |

**Every answer lands back where it started.** That's what `x⁵ = x` means here. In everyday arithmetic 32 and 2 are different. On this clock they share a position.

More generally, in a finite field with **q** elements, `x^q = x`. The `^` means “raised to the power of.” For a prime-sized clock this is **Fermat’s little theorem**. The letter **q** can be a prime or a power of a prime. For a power like 4, building the field takes more than drawing an ordinary four-position clock.

### How does a clock turn into a logarithmic circle?

Think of a piano. Play a note, then the note an octave higher, then another octave higher. A note's **frequency** means how many times the air vibrates each second. Each octave doubles that rate. The jumps sound equally spaced even though the rates might go 100, 200, 400, 800.

A **logarithm**, or **log**, tells us how many multiplication steps we've taken from 1. Even part of a step counts. That gives us a ruler like the piano. Equal steps on the ruler mean multiplying by the same amount. Let's use jumps of five.

```text
ordinary labels       1         5         25        125
                      |---------|---------|---------|
steps of ×5           0         1          2          3
```

The post talks about a **signal**. Imagine a song with many notes. A **spectrum** tells you how the song is spread across low and high notes. A **window** lets you focus on one band of notes. The math papers build a way to measure information on a range of scales. The scales play the part of the notes.

Here is the extra step that connects the two pictures. In the papers' rules, raising the input to the fifth power can move a reading to five times the frequency. On our five-position clock that power gives the original input back. So readings a whole jump apart can carry the same information.

Now cut out one jump of the ruler and join its ends into a loop. Think of **2, 10 and 50** sitting in the same place on successive turns. Each is five times the one before it. Using the papers' standard log ruler, one turn has length **log 5**. With a field of size **q**, it's **log q**. The loop's length measures how far you go before the pattern repeats. That's the meaning of **period** here.

**One complete turn can give the full remainder.** In this example a suitable window from 1 up to, but excluding, 5 gives the same access to the field label as reading it directly at the same setting. It can tell you “2 left over.” That's one **digit** when counting in fives, just as 2 is the last digit of 12 when counting in tens. You still can't tell whether I hid 2, 7, 12 or 17 buttons.

> **A closer look.** The five positions count possible answers. The smooth loop tracks measurement scales. Those are two different circles. The result about a full window needs both the field identity and a rule about how the measurements move. The table alone proves only the identity for 5. See [the section on windows and the logarithmic circle][comparison] and [the example on residues and products][height].

## 3. Where do temperature, momentum and tensors come in?

Imagine a game with two secret numbers, red and blue. I give you two clues.

1. The first clue tells you the red number.
2. The second tells you five times the blue number.

With ordinary numbers you can recover both secrets. Now play the entire game on our five-position clock. The second clue always says **0**. Blue could be anything.

```text
                      red     blue
first clue             1        0
second clue            0        5    ← becomes 0 on the clock
```

This table is a **matrix**. Its **rank** counts how many independent clues its rows give. We just watched the rank fall from two to one. On a three-position clock, five times blue would still be useful. The choice of prime matters.

Replace 5 with 25. The same clue disappears on the five-position clock. Yet 25 contains two factors of 5. **A simple yes-or-no test loses the difference.** The researchers want a way to keep track of how deep the loss goes and to add up losses across many primes.

- A **tensor** here is a table that can have more ways to look up an entry. A calendar of temperatures might need a day and a town. Add the year and you have a stack of tables.
- In **arithmetic tensor geometry**, each lookup label gets a place on a map. Labels at the same point can be handled together. A **tensor network** links tables so the result of one calculation can feed another.
- A **height** measures size. For a positive whole number, think of the length of its name in digits. The papers use logarithms, which give a smoother way to measure size. A **bound** is a limit, like “the answer has at most four digits.”

Why would size limit what the primes can do? Adding one more 5 to a product makes it five times as big. If your number is smaller than 100, its 5 cup cannot contain three buttons. Three alone would already give 125. There is also a way to add up the effects of *all* the cups. Our log ruler turns multiplication into addition. Two jumps of ×2 and one jump of ×3 take us from 1 to 12. Their lengths add up.

```text
1 ──×2──► 2 ──×2──► 4 ──×3──► 12

log 12 = log 2 + log 2 + log 3
```

For one number the total fits exactly. For the more complicated tables the researchers prove a limit on how big the combined losses can be.

### The controls on the measurement

Picture an arrow on a sheet of paper. Its direction and length together make the mathematical **momentum**. Pick an upward direction. How much the arrow points up gives a frequency setting, **r**, in one version of the measurement. Where you put the reader on the map helps set its **temperature**, **h**.

Think of choosing a station on a radio and adjusting how faint a sound you can hear. The **window** picks a band. The **temperature** helps set how much you can read there. The **capacity** measures how much extra information the reading can carry when the input is free to vary.

**Try turning the dial.** In [one measurement in the comparison paper][comparison], start with h, subtract a penalty divided by r, and stop at zero if the answer would go below zero. Suppose the penalty is 6 and the frequency is 3. That takes away 6 ÷ 3 = 2.

- Set h to 2 and you get 2 − 2 = **0** depth to read.
- Turn h up to 3 and you get 3 − 2 = **1** unit of depth.

You changed the reading without changing the input number. That's why asking “How hot is 12?” has no single answer.

> **A closer look.** The papers also work with **algebraic integers**. These include ordinary integers and numbers such as √2, the positive number that gives 2 when squared. It solves `x² − 2 = 0`. An algebraic integer solves an equation like this, with zero on the right. On the left we can add and subtract whole-number multiples of powers of x and a whole number. The highest power must appear on its own with multiplier 1.

## 4. Why does a formula for light show up?

Think of a slot that can hold buttons. Play two games with a fair coin. Heads and tails are equally likely.

### Game A. The slot can hold any number

Flip until you get tails. Put in one button for every head before that first tail.

| Flips | Buttons | Chance |
|---|---|---|
| T | 0 | 1 in 2 |
| HT | 1 | 1 in 4 |
| HHT | 2 | 1 in 8 |
| HHHT | 3 | 1 in 16 |
| … | … | … |

What's the average number of buttons per game? Count the buttons one at a time. Half the games get a first button. A quarter get a second. An eighth get a third.

**½ + ¼ + ⅛ + … = 1.** Imagine coloring half a sheet, then half the blank part, then half what's still blank. The uncolored piece shrinks toward zero. So the average is **one button**.

### Game B. Only zero or one button is allowed

Play the same game, but if you get two heads in a row at the start, cancel that round and start again. To see why this matters, imagine flipping twice even if the first flip already settled the answer.

```text
+-----------+-----------+-----------+-----------+
| TT        | TH        | HT        | HH        |
| 0 buttons | 0 buttons | 1 button  | try again |
+-----------+-----------+-----------+-----------+
```

Of the three equally likely results you keep, only one gives a button. The average drops to **⅓ of a button**. That means about one button for every three finished games.

### The two signs in the post

A **photon** is a tiny packet of light. Photons belong to a family called **bosons**. Many can share the same state, like the same slot in Game A. Electrons belong to a family called **fermions**. At most one can occupy a particular complete state, like Game B. Physicists call these the [Bose–Einstein and Fermi–Dirac rules][statistics].

| What a slot allows | Average in the formula | When the weight drops by half each time |
|---|---|---|
| Any number | `1 / (eᶻ − 1)` | 1 ÷ (2 − 1) = **1** |
| Just zero or one | `1 / (eᶻ + 1)` | 1 ÷ (2 + 1) = **⅓** |

The expression **eᶻ** tells us the factor by which each extra button becomes less likely. In our game that factor is 2. The letter **e** stands for a number close to 2.718, and **z** is a setting. You don't have to calculate either to play the game.

**The two games give the exact answers in the table.** So a rule about counting copies can produce the same numbers in a coin game, a calculation about light and a proof about arithmetic. We could replace the buttons with raisins and get the same answers again.

> **A closer look at the actual proof.** The researchers make a list of powers `1, ux, (ux)², (ux)³, …` at two points on their map. Here **x** is the input, and **ux** means u times x. They choose **u** so each extra copy carries a bigger penalty. This is **damping**. They start with finite lists and study what happens as the lists grow. The penalty concerns how the math weighs the entries. The ordinary numbers in the list can still grow.
>
> Imagine arrows drawn on a page. Pick a direction and measure the shadow each arrow casts along it. The **tail** counts how much weight lies beyond a chosen mark **z**. **Rotationally invariant** means turning the measuring direction gives the same answer. The unlimited-copy calculation gives the minus formula above for that tail. It can exceed 1 because it measures weight. The authors point to Bose's 1924 calculation of the average number of photons per cell. [See the explanation just before the Bose law.][comparison]
>
> A related calculation uses **exterior powers**. Slide the top of a rectangle sideways while holding the bottom still. The shape you get is a **parallelogram**. Draw two arrows from one corner along its two sides. A **determinant** gives its area with a sign that depends on the order of the arrows. Use the same arrow twice and the shape flattens to zero area. Repeated choices disappear in this calculation. That is where the one-per-slot rule enters. The plus formula appears in [Arithmetic tensor geometry, Theorem B.1][geometry].

## 5. Can you take a derivative of 5?

Start by counting how often 5 divides a number exactly. Stop when the next division would leave a remainder.

| Start | Keep dividing by 5 | Successful divisions |
|---|---|---|
| 12 | Can't start | 0 |
| 5 | 5 → 1 | 1 |
| 25 | 25 → 5 → 1 | 2 |
| 125 | 125 → 25 → 5 → 1 | 3 |

This count is called the **5-adic valuation**. It's the number of buttons in the 5 cup. In symbols, `v₅(25) = 2`. Choose a different prime **p** and you've got the **p-adic** version.

In this kind of math, two numbers count as close when their difference has lots of copies of p. The numbers 2 and 27 are a good match for 5. Their difference is 25, so they give the same remainder both in groups of 5 and in groups of 25. Even the neighbors 2 and 3 don't match that well.

**Counting factors of 5 already tells 5 from 25.** What failed in the clue game was looking only at the remainder. In a long proof the challenge is to keep useful information about repeated factors while combining many measurements under one size limit.

### Grow a square

A **derivative** usually tells you how quickly something changes. A speedometer gives you an example. It tells you how quickly the distance you've traveled is growing.

Draw a square five tiles wide. Add a thin strip of width **s** on the right and another along the bottom.

```text
+--------------------+---+
|                    |   |
|    original        |5×s|
|    5 × 5           |   |
|                    |   |
+--------------------+---+
|       5 × s        |s×s|
+--------------------+---+
```

The new area is `25 + 10s + s²`. The two long strips together give **10s**. The little corner uses the new width twice. If we keep only the original area and the change that uses the new width once, we get **25 and 10**. Mathematicians call this keeping the **first-order** information.

The post's derivative uses the same counting idea. We keep two pieces, the original value and the coefficient of a single change. The **coefficient** is the number in front of the change, like 10 in 10s.

### Where does the change come from if 5 stays 5?

Imagine two ways of packing the same toy. Both boxes give you the same toy when you open them. But if you keep the wrapping, you can compare how they were packed. A **lift** is a way to write a number in a bigger system where there's room for extra information.

1. **The algebraic lift** keeps the usual equations working. If five 1s add up to 5 downstairs, their copies add up to the copy of 5 upstairs.
2. **The Teichmüller lift** starts with the number and a chain of roots. For 5, choose a number whose fifth power is 5. Then choose one whose fifth power is that number, and keep going. These choices fit together like links in a chain. This packing method respects multiplication when the choices match. Addition can behave differently.

Use **P** for the second packing of 5. Both packings unpack to 5. Call the difference **ξ** (the Greek letter *xi*). Then `5 = P + ξ` upstairs.

Now play a precise game. Keep the original piece and terms with one ξ. Drop every term with two or more. The rule makes the little corner in the square picture disappear **exactly**.

```text
5² = (P + ξ)(P + ξ)
   = P² + Pξ + ξP + ξ²
```

The two middle pieces each contribute 5 when we read off what sits next to ξ. Together they give 10. The symbol **∂** in the post means “read that first extra coefficient.”

| Number | How many ways to pick one changed piece? | Extra coefficient | Factors of 5 in that coefficient |
|---|---|---|---|
| 5 | One | 1 | 0 |
| 5² | Two | 5 + 5 = 10 | 1 |
| 5³ | Three | 25 + 25 + 25 = 75 | 2 |

This explains the **power rule**. With **m** copies of a prime **p**, there are **m** places to pick one change. Each choice leaves **m − 1** copies of p. With matching root choices we get `∂(p^m) = m × p^(m−1)`.

**What vanishes?** For 5, the extra answer is 1. The 5 factor is gone. The answer itself is still there. For 25, the extra answer is 10, and you can still divide it by 5. With any odd prime p, the answer for p² is 2p, with exactly one copy of p. The prime 2 gets a bonus copy because 2 × 2 is itself 2².

### Why the word “derivative” needs care

Try adding five 1s. With the usual choice for 1, `∂1 = 0`. If this operation always worked with addition the way a school calculus derivative does, five copies of zero would give `∂5 = 0`. We just got **1**.

That tells us exactly where the comparison ends. **The power rule works here, yet the familiar addition rule can fail.** The prime stays fixed throughout. We can set up a separate calculation for each prime. Nobody needs to slide 5 a tiny distance toward 7.

> **A closer look.** A **ring** is a system where you can add, subtract and multiply. The construction starts with Fontaine's ring **A_inf**. For the two-layer comparison the authors allow division by p and work in a version where `ξ² = 0`. In the post's notation, `ξ = p − ⟨p⟩`. For an input **t**, the difference between its algebraic lift and **⟨t⟩** is `ξ × ∂t` in this system. “Dividing by ξ” means extracting that coefficient. Choosing the roots matters. [See “Two lifts” in the Beal paper.][beal]

### How can a prime count be negative, or even half a number?

A square root of 5 is a number that gives 5 when multiplied by itself. A pair of them supplies one factor of 5. So each gets a count of **½** in the larger number system. A factor downstairs in a fraction works backward. The count for 1/5 is **−1** because it cancels a 5.

Write **a = √5**. Since `a × a = 5`, the two ways to change one a give `2 × a × ∂a = 1`. With matching root choices,

```text
∂(√5) = 1 / (2 × √5)
```

The 2 has no factor of 5. The √5 downstairs contributes **−½**. That's the “blows up” in the post. It has a definite value. Multiply by √5 and you get ½, whose count of 5s is 0. The minus sign tells you where the factor sits. [The powerful-numbers paper works this out for primes bigger than 3 in its introduction.][emw]

## 6. How do two windows give two layers?

Let's grow a rectangle this time. It starts 3 wide and 4 tall. Grow the width by one strip and the height by two strips. Each strip is ξ thick.

```text
+----------------+-----+
|                |     |
|    3 × 4       | 4ξ  |
|                |     |
+----------------+-----+
|    3 × 2ξ      | 2ξ² |
+----------------+-----+
```

The old area is **12**. The added strips give **4ξ + 6ξ = 10ξ**. The corner uses ξ twice, so the two-layer rule drops it. Our answer fits on a card.

```text
┌──────────────────────┐
│ Original value    12 │
│ First change      10 │
└──────────────────────┘
```

A card like this is called a **jet**. The 10 here comes from the changes we chose for this rectangle. Different changes would give the same 12 a different second line.

The post's **multiplication gate** is simply a step that takes two inputs and multiplies them. The researchers arrange an ordinary window for each input, each near half the desired output frequency. For an output near 8, picture two input bands near 4. They arrange the bands and how deeply to read them so that the original rectangle and both strips can be accounted for. The missing corner doesn't matter at this order.

**Each strip needs just one change at a time.** That's why this works. The rest of the proof has to show that the windows really supply the needed information and account for anything they read twice.

> **A closer look.** If the original values are **z₁** and **z₂**, and their changes are **y₁** and **y₂**, multiply `(z₁ + ξy₁)(z₂ + ξy₂)`. The card reads `z₁z₂` and `z₁y₂ + y₁z₂`. The corner is `ξ²y₁y₂`. In “u/2” the letter u now means the output frequency. Each input gets half in the balanced case. The proof allows bands around half frequency and sets conditions on their depth. See [“Local jets and their overlap”][emw] and [the general treatment of products][height].

## 7. What do the extra clues help prove?

### Can we have three powerful neighbors?

We met 8 and 9 at the start. The **Erdős–Mollin–Walsh conjecture** says there is **no run of three consecutive powerful positive integers**. A conjecture is a proposed answer that needs a proof. Checking 8, 9 and 10 settles just one case.

Here's why our square root appeared. Call the middle number **n**. Multiply the neighbors.

```text
(n − 1) × (n + 1) = n² − 1
       8 × 10     =  81 − 1  = 80
      23 × 25     = 576 − 1  = 575
```

Look only at the 5 cup. In 80 there's **one** 5. In 575 there are **two**. The paper studies a square root involving this product with the sign reversed. Changing the sign leaves the count of 5s alone.

One 5 gives the troublesome **−½** we just saw. Two 5s give enough to keep the first change free of 5s downstairs. This is how a simple factor in a neighbor can make a difference to a bound.

The [Erdős–Mollin–Walsh paper][emw] reports a proof. The authors use estimates across primes to put a ceiling on the possible middle number. They then use a computer search to rule out the cases left under the ceiling. **A ceiling makes a search that could have gone on forever into one that can finish.**

### Can two big powers add up to another?

Yes. Try `2³ + 2³ = 2⁴`. That's **8 + 8 = 16**. All three bases, the numbers being raised to powers, share a prime factor of 2.

**Beal's conjecture** says that whenever `x^i + y^j = z^k` with positive whole-number bases and whole-number exponents of at least 3, **some prime divides all three bases**.

Imagine looking for an example that breaks this rule. Each prime that appears in a powered term must appear at least three times. But a prime that appears exactly three times can give a weaker estimate than one that appears four or more times.

| Term | How many 5s? | What the post calls it |
|---|---|---|
| 125 = 5³ | 3 | Order three |
| 625 = 5⁴ | 4 | Order four |

Here “order three” is about how many copies of a prime you find. The prime itself can be 5, 7 or something much larger.

> **A closer look.** In one part of the [Beal proof][beal], for primes at least 5, a square root again leads to a bound of `m/2 − 1` for a first change when the order is **m**. At order 3 this gives ½. At order 4 it gives 1, a whole factor. The authors combine several estimates and handle the primes 2 and 3 separately.

The [Beal paper][beal] reports a proof of the conjecture. **The rectangle trick is one ingredient.** It takes more work to turn the local clues into limits on the size of all three numbers and finish the remaining cases.

**What has a computer checked?** A search checks a list of possibilities. A proof checker such as **Lean** checks a proof written out in a language it can follow, step by step. [OpenAI’s verification notes][lean] describe a Lean proof of Beal's conjecture that differs from the printed one. They say the same project does not cover the main results of the other three papers in that release, including the powerful-neighbors result. This guide explains the arguments and checks the little examples. It doesn't independently verify the research proofs.

## 8. Why is a computer program in a geometry proof?

### A flat space for the tables

To give the address of a bead on a string, you need one number. To give the address of a square on a chessboard, you need two. For a box in a stack of chessboards, you need three. Each independent direction adds a **dimension**.

The authors want to put their tables on maps where distances work the way they do on flat paper. Mathematicians call that **Euclidean** geometry. There's a catch. The distances must also agree with the rules for measuring the tables. The [arithmetic tensor geometry paper][geometry] proves that suitable flat maps exist for every positive whole number of dimensions. This is a statement about mathematical maps. It doesn't tell us how many directions we can walk in our universe.

### A program that needs its own instructions

The proof starts by imagining there is a first dimension where the map fails. The authors use that failure to design a computation that would beat a limit they already proved. Both things can't hold. That kind of reasoning is called **proof by contradiction**.

**Computability** asks what jobs a program can do by following instructions. Here the program in charge, called the **controller**, faces a puzzle.

> Check that the first page of the log contains an exact copy of the instructions you're following.

A **log**, also called a **trace** here, is a record of a program's steps. How can you finish writing instructions if they have to contain a copy of themselves?

Write a checker that says, “Compare the first page with whatever is on the card.” Once the checker is finished, copy its own instructions onto the card. It can check the starting record without having to run a second copy of itself forever.

This is the idea of **self-reference** associated with **Kleene's recursion theorem**. The authors give an explicit way to do it. It solves one problem inside the longer proof. [See “Choosing the program and counting its witnesses.”][geometry]

### The triangle test and the Claude citation

Draw a triangle on flat paper. Mark the halfway points of two sides and measure the gap between the marks. Now make a triangle with the same three side lengths in another space, using shortest paths for sides. Compare the same gap.

**CAT(0)** is a rule that the second gap can never be larger than the flat-paper gap. The rule must work for every triangle and every matching pair of points on its sides. A flat plane passes with equality. Other spaces can pass with smaller gaps.

The post gets the citation right. In its discussion of the [squared midpoint inequality][geometry], OpenAI credits what it calls a *bosonic* construction in [Appendix B, equations 53–56, of the paper credited to Claude at Anthropic][claude]. It's dated October 26, 2026. The construction helps represent two crossing connections with tables of numbers. For a picture, imagine a red wire and a blue wire crossing while each keeps its own message.

The paper is called *A 2^o(n) Time Algorithm for 3-SAT*. An **algorithm** is a recipe of steps for solving a problem. **3-SAT** is a puzzle about switches. A rule might say “A is on, B is off, or C is on.” At least one of those three choices must hold. Can you set the switches so that every rule is satisfied at once? With three switches there are 2 × 2 × 2 = 8 settings. Each extra switch doubles the list. The title's `2^o(n)` says that as the number of switches **n** gets very large, the time needed grows more slowly than repeatedly multiplying by any fixed number bigger than 1, even 1.01. The geometry proof borrows the crossing construction. It doesn't need a computer to solve a switch puzzle for each triangle.

## What the two PDFs add

### The gravity paper asks how many different patterns can fit

[Venkatesa Chandrasekaran’s *An algebraic quantization of gravity from the null cone*][gravity] starts from light and gravity. Imagine switching on a flash at one instant. A moment later the light has reached a small sphere. Later it has reached a bigger one. Draw time going up the page and one direction of travel across it. The spreading light makes a V. Double it up with an upside-down V showing what can reach a later event.

```text
          later event
               ●
              / \
             /   \
            /     \
            \     /
             \   /
              \ /
               ●
          first flash
```

Inside the diamond are events that can receive a signal from the start and send one to the finish. That's a **causal diamond**. The edges are paths for light. Let the light spread in every direction and the V traces out a **light cone**, also called a **null cone**. In the paper's pictures the tips are trimmed. [See Figure 7 on page 13.][diamond]

Gravity can bend light paths toward each other. The author uses this focusing to limit how many patterns of gravitational waves fit. By studying how regions join, he also argues that a diamond of bounded size in this model can hold only a finite number of perfectly distinguishable **quantum states**. A state describes a possible way the system can be. The paper also studies how the area of a black hole's boundary relates to how many states it can hide. [Pages 5–6 outline the argument][goutline], and [pages 68–70 discuss open questions][gquestions].

**Where the cups come back.** Imagine a guitar string vibrating in different patterns. Physicists call each pattern a **mode**. The paper gives each mode of a gravitational ripple its own count of packets. One mode could have two packets, another one. A **bosonic Fock space** is the mathematical collection of these possibilities and their quantum combinations. [Figure 15 on page 30 shows two modes.][fock]

The list “two, one” also described the 2 and 3 cups for 12. In this PDF it describes possible ripples of gravity. [Page 71 credits OpenAI for computing resources and describes work with an AI model.][gthanks] The author studies gravity here. The arithmetic proofs come from [a separate set of papers][history].

### The electromagnetism paper asks where light can travel in loops

[*The Intrinsic Geometry of Electromagnetism Is the Poincaré Homology Sphere*][electro] begins with a world where a path can return to its start. Think of a game in which walking off one edge of the screen brings you back on another. You never hit a wall. The paper uses a more complicated three-dimensional version of this idea.

The long name **Poincaré homology sphere** means that some ways of counting holes give the same answers as for a three-dimensional sphere. A finer test can tell them apart. Imagine laying a rubber band along a path. In this space there are loops you can't shrink to a point while keeping the band inside the space. To build the space the paper starts with a higher-dimensional cousin of a ball's surface. It treats each group of 120 points related by certain symmetries as a single place. [Page 5 explains the loop count and the volume.][loops]

An **electric field** tells a small positive electric charge which way it would be pushed. A **magnetic field** can push a moving charge sideways. **Maxwell's equations** are rules for how these fields fit together and change. On [page 1][electro] the paper constructs a solution with no charges or currents supplying the field. Energy flows around closed paths.

**Building a possible world in equations is different from discovering the shape of our universe.** Imagine showing that a train can run on a circular track. You still need to look outside to learn whether the track near your house is circular.

Here are three places where the PDF comes especially close to the language of the post.

- **Prime cups.** [Page 13][cups] uses the prime counts themselves as occupation numbers. Our number 12 gets two occupants in the 2 slot and one in the 3 slot. In this particular code, all slots empty means **1**, since multiplying by 1 changes nothing.
- **Counting particles.** [Pages 23–24][zero] ask whether a particle count passes divisibility tests. Zero particles pass every test because, for example, `0 = 25 × 0`. Any positive count eventually fails one. Try testing 12 with 2, 4, then 8. Here zero means the total count of particles. That's a different question from which number has empty prime cups.
- **Frequency.** [Page 17][harmonics] uses prime factors to design repeating patterns. [Page 26][lightcycle] describes a light wave whose strength changes as the number label changes while its rate of repetition stays fixed. In the tweet's math papers, frequency tells us where to take a reading.

> **Try a puzzle from pages 5 and 23–24.** What's the smallest positive number you can split evenly into groups of 1, 2, 3, 4 *and* 5? The 4 requires two 2s. We also need a 3 and a 5. That gives **2 × 2 × 3 × 5 = 60**, our third row of cups. Adding 6 to the list changes nothing because 60 already has a 2 and a 3. This illustrates why [the paper's running list of common multiples][zero] jumps when a new prime power arrives.

## One last puzzle

A friend says, “I found two buttons in the 2 cup and one in the 3 cup. Every other cup is empty.” Can you find the number?

Yes. **2 × 2 × 3 = 12.**

Another friend says, “I found two packets in one pattern of a gravitational wave and one packet in another.” Did your friend find the number 12 in space?

They counted **three packets**. You *could* agree to use the first friend's prime code and label that pattern 12. The code is exact, and the choice to use it is yours.

That's the useful part of the post. **A counting rule can travel from one problem to another. To understand the answer, always ask what fills each cup.**

[post]: https://x.com/App0zai/status/2132949789365166278
[saved]: ../../../original_post_from_X.txt
[history]: https://github.com/openai/math/blob/main/history.md#december-14-2026
[lean]: https://github.com/openai/math/blob/main/lean/docs/385.md
[comparison]: https://github.com/openai/math/blob/main/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/paper.pdf
[height]: https://github.com/openai/math/blob/main/preprints/Absolute-spectral-height-inequalities-on-the-projective-line-December-14-2026/paper.pdf
[emw]: https://github.com/openai/math/blob/main/preprints/The-Erdos-Mollin-Walsh-conjecture-and-gaps-in-powerful-progressions-December-14-2026/paper.pdf
[beal]: https://github.com/openai/math/blob/main/preprints/Beals-conjecture-and-primes-of-order-three-December-14-2026/paper.pdf
[geometry]: https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf
[statistics]: https://courses.physics.ucsd.edu/2026/Winter/physics140b/LECTURES/UCH05.pdf#page=7
[claude]: https://hexagonmath.org/pdf/2610.00577v1#page=32
[gravity]: ../../../2611.34924v5.pdf
[diamond]: ../../../2611.34924v5.pdf#page=13
[goutline]: ../../../2611.34924v5.pdf#page=5
[gquestions]: ../../../2611.34924v5.pdf#page=68
[fock]: ../../../2611.34924v5.pdf#page=30
[gthanks]: ../../../2611.34924v5.pdf#page=71
[electro]: ../../../The%20Intrinsic%20Geometry%20of%20Electromagnetism%20is%20the%20Poincar%C3%A9%20Homology%20Sphere.pdf
[loops]: ../../../The%20Intrinsic%20Geometry%20of%20Electromagnetism%20is%20the%20Poincar%C3%A9%20Homology%20Sphere.pdf#page=5
[cups]: ../../../The%20Intrinsic%20Geometry%20of%20Electromagnetism%20is%20the%20Poincar%C3%A9%20Homology%20Sphere.pdf#page=13
[zero]: ../../../The%20Intrinsic%20Geometry%20of%20Electromagnetism%20is%20the%20Poincar%C3%A9%20Homology%20Sphere.pdf#page=23
[harmonics]: ../../../The%20Intrinsic%20Geometry%20of%20Electromagnetism%20is%20the%20Poincar%C3%A9%20Homology%20Sphere.pdf#page=17
[lightcycle]: ../../../The%20Intrinsic%20Geometry%20of%20Electromagnetism%20is%20the%20Poincar%C3%A9%20Homology%20Sphere.pdf#page=26
