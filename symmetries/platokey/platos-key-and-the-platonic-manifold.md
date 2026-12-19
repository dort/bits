# Can two computers draw the same map of meaning?

## A story about Plato’s Key, The Platonic Manifold, and Rob Freeman’s question

**EP stands for equilibrium propagation.** Say it in two pieces. *Equilibrium* means that things have settled into a balance. *Propagation* means that a change travels from one place to another. Imagine a row of people holding hands. You feel a little tug even when the person who started it is several places away.

In EP, a little tug toward a better answer helps a machine work out which connections to change. That last step matters to Rob. He wants to know how far a machine can get by looking back at examples each time it needs them. Even a clever new way to change connections still changes connections.

[Rob’s post](https://x.com/rob_freeman/status/2134203494282461673) uses the initials. The [addendum he shared](https://www.chaoticlanguage.com/papers/circle-sphere-and-context-web-essay.html#addendum) spells out the name. The [project’s own math](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/Foundation/Rung0_Substrate/FiniteTempEP.lean#L1-L18) and [the scientists who introduced EP](https://pmc.ncbi.nlm.nih.gov/articles/PMC5415673/) agree.

### The one-minute story

Mina draws a pond, a gate, and a tree. Jo draws the same places on a sheet turned sideways. Mina turns her sheet to match Jo’s. Now she can show Jo where to look for the tree. **That’s the trick behind Plato’s Key.** Can one computer turn its clues so another computer can use them?

Now hide both drawings. Give a third friend a pile of stories. Children run from the gate to the pond. Birds fly from the tree to the water. A duck walks through the gate. Could the friend use all those little clues to draw a useful map? **That’s the question behind The Platonic Manifold.**

Then a duck runs past. Someone shouts, “Duck!” Does that mean “Look at the bird” or “Get your head down”? You need to know what’s happening. **That’s where Rob comes in.** What can a map tell us, and what do we need to work out each time?

**How to read together.** Play one game at a time and guess before you read on. For a first reading, stop after game 8. The rest is a guide for questions that come up along the way, including the numbers, the math, and the original posts.

* [Play the map game](#the-map-game)
* [Check the evidence](#what-did-the-scientists-count)
* [Look inside the math](#what-makes-the-tricks-work)
* [Try a new experiment](#how-could-we-tell-who-is-right)
* [Find the original posts and sources](#a-guide-to-the-original-conversation)

## The map game

### 1. Where is the missing tree?

Two friends draw the same playground on square paper. One friend turns the paper before drawing. Each little dot is one place to stand.

```text
       Map A                         Map B

       Tree    ·     ·               Gate    ·    ?
        ·      ·     ·                ·      ·    ·
       Gate    ·    Pond             Pond    ·    ·
```

**What belongs at the question mark?** Try turning a copy of Map A a quarter turn to the right.

<details>
<summary>Check your guess</summary>

It’s the tree. From the gate, the pond used to be two steps to the right. Now it’s two steps down. The tree used to be two steps up. Now it’s two steps to the right. The same turn works for every place.

</details>

The gate and pond were clues. They helped you work out the turn. The tree was the test. If you had moved the tree by itself after seeing the answer, the game would have been too easy.

Try turning the paper again. Which two places are farthest apart? The tree and the pond, every time. A change you can make that leaves something important the same is called a **symmetry**. Here the distances stay the same.

The surprise in the research is that a game like this works even when the dots stand for things like *France*, *a telescope*, or *a loaf of bread*.

### 2. How could a word have a place?

Read these tiny stories.

> Pip the pup wags his tail in a basket.
>
> Dot the dog wags her tail in a basket.
>
> A star shines at night. The moon shines at night.

Cover *dog*. What might go there? *Pup* would fit. *Moon* would be a surprise.

You have found two ways words can be related. *Pup* and *tail* turn up near each other. *Pup* and *dog* can sit in much the same place in different stories. Two words can play a similar part even if they never meet.

We could give each word a little card. On it, write how often the word is near *basket* and how often it is near *night*. Count a whole sentence as “near” for this game.

| Word | Near basket | Near night |
| --- | --- | --- |
| pup | 1 | 0 |
| dog | 1 | 0 |
| moon | 0 | 1 |
| star | 0 | 1 |

The two numbers give directions. Start in a corner of a page. Walk right by the first number and up by the second. Make a dot. *Pup* and *dog* land together. So do *star* and *moon*.

**Did we just prove that the moon is a star?** Of course not. We only asked two questions. Add “Does it go around Earth?” and our two sky dots can part company.

A list of numbers like the ones on a card is called a **vector**. Each spot in the list is a **dimension**. You can put two numbers on a page and three in a room. A computer can keep thousands in a list. We can still ask how close two lists are without drawing them. In a real machine a single number rarely has a tidy name like “near basket.” Often many numbers carry a clue together.

### 3. How does a computer read?

Finish this sentence out loud.

> I put my socks on my ___.

You probably said *feet*. The kind of **language model** we’re exploring is a computer program that guesses what piece of text might come next. A piece is called a **token**. It can be a word, part of a word, or even a mark like a comma. LLM is short for **large language model**. GPT-2 is the name of one such model.

Picture a machine with lots of little knobs. Each knob changes how strongly one number affects another. These settings are called **weights**. At first the machine makes many poor guesses. It sees examples, checks what really came next, and adjusts the knobs. That practice is called **training**. A web of little calculations joined by adjustable connections is called a **neural network**. The language models in this story use networks like that.

When the machine reads a new sentence, it writes temporary lists of numbers. It changes them in a series of steps called **layers**. Think of each step as getting another chance to use the clues so far.

> I saw a **bat**.
>
> The cave was full of squeaking wings. I saw a **bat**.
>
> We were playing baseball. I saw a **bat**.

The ink in *bat* stays the same. The clues around it change. Those clues are its **context**. A list inside the machine as it reads *bat* is a **hidden state**. It can change with the story. The weights can stay put the whole time.

That difference lets scientists try a wonderfully odd experiment. They can leave every knob alone, reach in, and replace one temporary list.

### 4. Can one computer borrow another’s clue?

[Vivien Cheng, Jerry Liu, Morris Yau, and Chris Ré](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key) call their experiment **Plato’s Key**. Here is their example. A capital is the city where a country’s government is based. France’s capital is Paris. Germany’s is Berlin.

```text
Machine A reads     The capital of France  is ...     Paris
                                      │
                     copy the list at France
                     turn it and adjust its size
                                      ↓
Machine B reads     The capital of Germany is ...     Berlin
                     with the borrowed list ...       Paris
```

The words in front of B still say *Germany*. The scientists put the changed list into B where B had been working on *Germany*. Then they let B finish.

**Why cheer when B gives the wrong answer to the question on the page?** Because the scientists predicted *which* wrong answer it would give. If B just broke, it might say anything. If it said *Paris*, it acted as though it had picked up the clue *France*.

The clue is like a key that helps open a drawer. B does the rest of the work. The scientists copied a list at the country’s name, before the answer. They did not type *Paris* into B. How much of the answer might already be in that list is a very good question. We’ll come back to it.

Just as in our playground game, the scientists first used many pairs of known places to work out a turn. They also had to get the centers and sizes of the maps to match. Then they tried new places. The trick worked often enough to be useful, and it failed often enough to leave a puzzle.

### 5. Could we make a clue without the first machine?

[Michael Sharpe](https://x.com/whyarethis/status/2133971062170009722) asked where the dots came from in the first place. Perhaps the way people put words together leaves enough clues to draw much of the map. His project is called **[The Platonic Manifold](https://coherence.greenloom.org/labs/the-platonic-manifold/)**.

Imagine that each word is a sticker that can slide around on a ball. Give the stickers two rules.

1. Words that turn up near one another unusually often pull toward one another.
2. Give the stickers room to spread out. A map with every sticker in one heap is useless.

Think about *star*, *moon*, and *tide*. One story puts the star near the moon. Another puts the moon near the tide. When the moon moves, both of its neighbors can feel the change. After many small moves, groups can appear.

This is a **simulation**. A computer works out what would move, a little at a time. The project borrows an idea from clocks that can tug on each other’s hands. Something that repeats a motion, like a swing, is an **oscillator**. When one can affect another they are **coupled**. A clock hand points around a circle. A sticker on a ball can move around the whole curved surface, called a **sphere**. In the computer, each sticker is the tip of an arrow. The arrow can turn in lots of directions while staying the same length.

The researchers then played our game with GPT-2. They used 8,000 known pairs to turn their map into place. They hid the pairings for another 2,000. For **1,791 of those 2,000** the closest choice on GPT-2’s side was the right token. [See the dots and the count.](https://coherence.greenloom.org/labs/the-platonic-manifold/#results)

Now for a harder game. Give a machine a clue made from the new map while it reads. Trying to change its answer in a chosen direction is called **steering**. In the [cartoon](https://x.com/whyarethis/status/2133970996701130762), the question is about Kyoto, a city in Japan. A clue for Venice, a city in Italy, makes the answer change to *Italy*. The researchers tried many real swaps. In one test about **one in four** went the way they wanted. With a clue for the wrong place or thing, about **two in a hundred** did.

### 6. Why does Plato get two titles?

Plato was a thinker who lived long ago in Greece. Think of all the wobbly circles you have drawn. You can imagine a perfect circle even if none of your drawings quite gets there.

Scientists borrowed that idea to ask a question. If many machines learn in different ways, will their maps get closer to one shared shape? A careful guess that we can test is a **hypothesis**. This one is called the [Platonic Representation Hypothesis](https://proceedings.mlr.press/v235/huh24a.html). A **representation** is something that stands for something else, like our dot for a tree.

And a **manifold**? An ant walking on a big ball can take tiny steps forward and sideways as if it were on a flat floor. Walk far enough and the shape bends around. Mathematicians use *manifold* for spaces that look like ordinary flat space in small patches. In Sharpe’s title, the word points to the idea that the useful dots might follow a shared shape in a very big space. We still have to find out what that shape is.

### 7. Rob’s puzzle about the map

Suppose I tell you I am in Italy. **Am I in Venice or Rome?**

You can’t tell. Both cities are in Italy. A machine could say *Italy* after a swap even if all it got was a hint about the country. To check whether the machine picked up *Venice*, ask something that makes the cities give different answers. Which one is famous for gondolas on canals? Which one has the Colosseum?

[Rob Freeman](https://x.com/rob_freeman/status/2134143938265280687) wonders how much a single map can explain. [Sharpe replies](https://x.com/whyarethis/status/2134144845220643006) that having the map and knowing which way to go on it are different achievements.

Try another puzzle, adapted from [a reader’s question and follow-up](https://x.com/sequim_elctrncs/status/2134029748519268828).

| Story | Who ate? |
| --- | --- |
| The ranger fed the hawk. | The hawk. |
| The hawk fed the ranger. | The ranger. |
| The hawk was fed by the ranger. | The hawk. |

The first two have the very same words. The last two mention the hawk first. A list of words alone fails the first puzzle. Always picking the second name fails the second. You have to work out who did what to whom.

Rob goes one step further. Imagine trying to work out what *bat* means. You might keep two ready-made cards, one for the animal and one for baseball, and pick a card. Or you might go back to stories you have heard, gather the ones that fit what is happening now, and build a fresh description from them. **Where did the choices come from?** That is the question Rob wants to test.

### 8. The little tug that teaches

Imagine three toy carts in a row joined by springs. Hold the first cart still. Let the others settle. Now pull the last cart a little toward a red mark on the table. The middle cart moves too.

```text
    held still                                     goal
       [1] ~~~~ spring ~~~~ [2] ~~~~ spring ~~~~ [3]  ★
                                                  → tug
```

An ordinary spring can move a cart. For our game, give each spring a tiny helper who can measure its stretch and change its stiffness.

1. **Wait.** Each helper measures the spring when the carts have settled.
2. **Nudge.** Give the last cart a gentle tug toward the goal. Wait again. Each helper measures again.
3. **Compare.** The two measurements tell each helper how its own spring responded to the tug.
4. **Learn.** In a machine built with the right rules, each helper can use that difference to adjust its connection. Next time the machine may get closer to the goal by itself.

That is the idea of **equilibrium propagation**. The real measurements depend on how the machine is built. The springs are a way to picture how news of the goal could reach a part far from the goal.

The usual way to teach many language models is called **backpropagation**. The computer works backward through its calculations to figure out how changing each knob would affect the mistake. EP can get that information by letting the same connected parts respond to a nudge. Both ways can teach a machine. Rob asks whether the examples themselves could do more of the work each time we ask a question.

**One last game.** Put a marble in a bowl. Tip the bowl a little. The marble rolls a little. Now try a tray with two dips. If the marble rolls over the ridge into the other dip, the same small tip might make it travel a long way. A dip that draws the marble in is a picture of an **attractor**. The whole region that leads into the dip is its **basin**. Rob asks what happens to the little-tug trick when there are many places to settle.

There is a second way to play. Gently shake the tray so the marble sometimes visits both dips. Now measure how much time it spends on each side. A little tilt can change those shares. This is closer to the version in Sharpe’s math. If you watch for only a second, the marble might stay on one side the whole time. A rule about a long-run average can be right and a quick measurement can still be wrong.

**What to remember.** We can sometimes turn one machine’s clue into a clue another machine can use. We can build some of those clues by looking at which words live near each other in stories. Knowing where the dots go still leaves us the job of understanding the story. EP is one idea for how a machine might learn to do better next time.

## What did the scientists count?

**A way to read the numbers.** A percent is a share out of 100. A *median* is the middle score after you line the scores up from small to large, taking the two middle scores together when there’s an even number. A *control* is a second try where you change one important thing to see whether your explanation still works.

Here are four games someone could play with the same set of word cards. Each game needs its own score.

| Game | What earns a point? |
| --- | --- |
| Find a match | The right hidden label comes first among the choices. |
| Change an answer | A machine gives the particular answer we aimed for after a swap. |
| Help a memory | The same question that went wrong before now gets the right answer. |
| Follow a story | The machine does better at guessing what comes next in new text. |

A map can be wonderful at the first game and poor at the fourth. That difference runs through the whole conversation.

### How the key was cut

Cheng and colleagues studied **12 already trained models from eight families**. They made 20 pairs of models. Their collection had 8,800 facts about 16 kinds of relationships, such as a country and its capital, or a book and its author. For the main swap game, each pair played with facts **both machines could already answer**.

Imagine three envelopes. One holds fewer than 5,000 example facts for fitting the turn and size. One holds practice questions for choosing where inside each machine to take out and put in a list. One stays sealed for the final test. The team split by subject, so a subject in the last envelope couldn’t help them fit the turn. Each model used its own way of cutting a name into pieces. The team took the list at the **last piece of the subject’s name**. [Study design](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key#transfer) · [Cheng on tokenization](https://x.com/viviencheng__/status/2126081312754934168)

| What went into the receiving model? | Median share of swaps that got the intended answer |
| --- | ---: |
| Its own list for the other subject, called a *self-swap* | 55% |
| Another model’s list, turned and resized, with layers chosen by practice swaps | 41% |
| A mapped list with layers chosen by how alike the neighborhoods looked | 4.5% |

Even the receiving machine’s own clue worked only a little over half the time. Clues about the original subject can survive in other places. The 41% measures success at changing a particular answer. If the machine just kept giving its usual correct answer, it lost this game.

Why not give the map more freedom to stretch and bend? The team tried more flexible rules at the same layers. They found a clear advantage over the simple turn and resize in only 7% of the comparisons. Across pairs, the simple map kept a median 73% of the self-swap score. That figure comes from comparing each pair with itself first. Dividing the two middle scores in the table would answer a slightly different question.

The **4.5%** is especially revealing. Finding the layers where dots have similar neighbors sounds like a good way to pick a place to swap. Trying actual swaps on the practice set worked much better. You can own two nearly identical street maps and still hand one to the driver too late to make the turn.

### Could three friends share a map?

Suppose you know how to turn Ada’s map to match Ben’s, and Ben’s to match Cam’s. You can put the two turns together and go from Ada to Cam. A small mistake in each turn might add up. That is why the [three-model test](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key#compression-and-chaining) is interesting.

* The researchers combined two maps using the same middle layer in B. Once they had the maps, they could skip running B. Across 47 chains, the median chain kept **99% of the direct route’s success**. Forty kept at least 95%.
* They also shortened the lists. Imagine keeping just the directions along which the dots spread out most. These are called **principal components**. Starting with lists 1,536 to 5,120 numbers long, keeping 16 directions preserved a median 4% of full success. Keeping 256 preserved 74%. Keeping 512 preserved 87%.

**Can you spot the trap?** If the direct way worked 40 times in 100 tries and a shorter list kept three quarters of those successes, how many times would it work?

<details>
<summary>Count the successes</summary>

About 30 times. Three quarters of 40 is 30. In the same way, 99% of a direct score of 40% would be 39.6%. These are made-up examples to explain the units. The researchers’ 99% tells us how much performance survived the extra turn. It would be a mistake to say the machines answered 99 out of 100 questions correctly.

</details>

This supports the possibility that many machines use some of the same directions. A different map for each pair could also succeed by using only the part those two share. A more demanding test would fit one map per machine into a common space and use it on pairs, topics, and tasks left out of the fitting.

### A forgotten answer or a new lesson?

Think of forgetting the name of a movie’s director. A friend gives you a clue and you remember it. Cheng’s [example](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key#dark-memories) is *Interstellar*. With the borrowed clue for the **same movie**, the recipient changes its answer to Christopher Nolan.

The team started with 2,600 cases where the donor succeeded and the recipient missed. They checked whether the recipient could get the answer with three examples, with a differently worded question, or by putting it first among up to 50 possible answers of that kind. Passing any one check qualified a miss as a **dark memory**.

| Step | Count |
| --- | ---: |
| Donor succeeded and recipient missed | 2,600 |
| Recipient passed at least one extra check | 1,463 |
| A borrowed clue rescued the original question among those 1,463 | 267 |

That’s about **18% of 1,463**. The comparison methods each rescued at most 1.1%. The extra checks give reasons to think something useful was already available. A choice test can also be easier than producing an answer from scratch. A borrowed list can carry some answer information itself. The result supports a problem with *access* in at least some cases. It leaves open exactly where each piece of the answer came from. [Cheng’s clarification](https://x.com/viviencheng__/status/2126080528348750206)

The weights stayed fixed. A successful swap on Tuesday gives no guarantee the machine will remember it on Wednesday. The [last clip](https://x.com/viviencheng__/status/2125631059811516481) imagines machines exchanging whole messages using lists instead of words. The experiments tested single clues for factual questions. A conversation would also have to keep track of time, mistakes, references like *she* and *it*, and turns taken by each speaker.

There is a related check in [Sharpe’s small-graph study](https://coherence.greenloom.org/papers/the-platonic-manifold.pdf#page=19). In a separate set of 449 difficult cases, the graph cue scored 29.62%, a random direction scored 17.37%, and a mismatched cue scored 21.60%. The advantage over the mismatched cue was only 8.02 percentage points. A large part of the raw success was possible even with the wrong cue. The group defined and selected these cases differently from Cheng’s team, so these figures cannot rank the two systems.

### How Sharpe made the stickers move

A word like *the* turns up next to almost everything. If it pulled hard on every sticker, the whole map might end up near *the*. So the real experiment asks how often two tokens meet **compared with how often you would expect them to meet by accident**. It looks up to five places ahead, gives nearer pairs more weight, and keeps especially strong associations. For that count, *dog bites* and *bites dog* go into different boxes.

Sharpe’s group used two ways to turn those counts into dots.

* The **oscillator** way moves directions a little at a time, balancing agreement with the connections against crowding. The group calls the score that balances them *Coherence Capital*.
* The **spectral** way looks for big repeated patterns in the whole table of counts. Imagine discovering that lots of rows have a little of the same “night sky” pattern. A mathematical tool called *singular value decomposition*, or **SVD**, finds useful patterns even when nobody has names for them.

Both ways can work. The first can build a map without training a neural network. The team still used a ready-made vocabulary and examples from the target machine to line up the maps. They used SVD in that alignment step even for the map they built without SVD. [Map-building code](https://github.com/project-89/platonic-manifolds/blob/3b47d7660ab53ae518f5d77b8ca8f07566ec881c/experiments/exp_zero_nn_scaling_laws.py#L125-L177) · [Alignment code](https://github.com/project-89/platonic-manifolds/blob/3b47d7660ab53ae518f5d77b8ca8f07566ec881c/experiments/exp_zero_nn_scaling_laws.py#L255-L285)

### What the spinning globes show

Watch the [opening clip](https://x.com/whyarethis/status/2133970951713005731). First, a dot is a **sentence**. Toward the end, a dot in the rectangular tally is a **test token**. Here are the separate games behind those pictures.

| Game | Clues used for alignment | What happened on the test? |
| --- | ---: | --- |
| Two globes with 400 sentences | 280 sentence pairs | The correct sentence was among the nearest ten for 13 of 120 at the start and 117 of 120 at the end. |
| Token map built from 300 million tokens, with 512 numbers per position | 8,000 token pairs | In a pool of 2,000 choices, 1,791 came first and 1,965 came in the first ten. |
| Combine token vectors to represent whole sentences | 1,400 sentence pairs | Against OpenAI’s text-embedding-3-large, 554 of 600 came first and all 600 came in the first ten. |

The globe picture squeezes 128 dimensions into three and uses a chosen view. The token test compares maps in 256 dimensions after preparation. The 2,000 test tokens **were in the text that built the map**. Their pairings with GPT-2 were hidden during alignment. It’s like seeing the tree on both playground maps but covering its name on one. [Recorded globe frames](https://coherence.greenloom.org/labs/the-platonic-manifold/data/manifold_demo_data.json) · [Word and sentence scores](https://coherence.greenloom.org/data/platonic-manifold-oscillators.json) · [Experiment guide](https://coherence.greenloom.org/data/platonic-manifold.json)

A nearest match can win by a hair. Suppose the true dot is five steps away and all its rivals are six steps away. It wins. It would also win if it sat right on top of its partner. In the real token test, 89.55% is a **win rate**, so it can’t tell you what fraction of GPT-2 has been rebuilt.

### Why shuffle the words?

Try cutting up two stories, one about bread and one about the moon. First mix the words inside each story. You can probably still tell which was about baking. Now mix both piles together. Even the topic clue fades. You have the same number of *loaves* and *moons* in the room as before.

Sharpe’s team tried this on about 50 million tokens from 49,026 documents. The [shuffle records](https://coherence.greenloom.org/data/platonic-manifold-shuffle.json) give these first-choice scores.

| What stayed together? | Oscillators, 256 dimensions | Spectral method, 768 dimensions |
| --- | ---: | ---: |
| Original text | 1,619 of 2,000 | 91.60% |
| Same document, shuffled neighbors | 436 of 2,000 | 28.85% |
| Shuffled across documents | 3 of 2,000 | 0.25% |

So the frequency of each token alone can’t explain the result. Both local neighborhoods and broader topics help. Shuffling destroys many clues at once, including familiar phrases. This test alone can’t tell us whether the machine understands grammar or knows about real bread.

There’s a second surprise. Give each word a random list and reuse that list whenever the word appears. Combine the lists for each sentence. In a 768-dimensional control, **71%** of sentences still found their first-choice match after alignment. A rare shared word can act like a name tag. That makes the individual-token shuffle especially helpful. [Sharpe’s reply about this control](https://x.com/whyarethis/status/2134085421768531991)

### Does more reading help? What about a new sentence?

With 256 numbers per dot and the same test tokens, first-choice matches rose from 584 to 1,480 to 1,736 as the team used 1 million, 20 million, then 300 million tokens. Doubling the width to 512 at 300 million gave 1,791. Most of the gain came early. This [scaling study](https://coherence.greenloom.org/labs/the-platonic-manifold/#scaling) mixed books, web text, and WikiText. The shuffle test used a separate collection without WikiText.

Think back to the playground. Imagine adding a new bench. Redrawing the entire map might turn the page. Now the turn you learned yesterday could be wrong. Sharpe kept 1,400 old sentence dots still and let 600 new ones find places. The settling part took **about 0.10 seconds for the batch**, or 0.1714 milliseconds each on average. With the old alignment, 77.5% found the right OpenAI sentence first. Recomputing all 2,000 with another method took 2.61 seconds and badly disrupted the old alignment.

That comparison is useful if you need to keep using yesterday’s map. It compares different jobs. It leaves out building the first map and gives a batch average, so it doesn’t time a machine reading a question and writing an answer. A simpler calculation without repeated settling also recovered much of the benefit in a separate test. [Timing data](https://coherence.greenloom.org/data/platonic-manifold-insertion.json) · [Paper, section 7 and Table 9](https://coherence.greenloom.org/papers/the-platonic-manifold.pdf#page=37)

### Why the post says 27% and the video says 25%

At the end of [Sharpe’s third clip](https://x.com/whyarethis/status/2133970996701130762) the score is 25% against 2%. The text above it says 27% against 2%. The [lab explanation](https://coherence.greenloom.org/labs/the-platonic-manifold/#steering) and [recorded results](https://coherence.greenloom.org/data/platonic-manifold-steering.json) contain **two different experiments** that fit those numbers. The post alone does not specify which method it used.

Each experiment tried 437 pairs of facts on the same five machines, giving 2,185 swaps per row. All five could answer the facts before the swap. The team used 900 examples per model to line up the maps. To count as a hit, the new answer had to appear and the old answer had to disappear. The control substituted a different subject while the scorer kept looking for the original target answer.

| What supplied the clue? | Intended clue | Wrong subject |
| --- | ---: | ---: |
| Oscillators, using a short article with answer clues covered up as well as possible | 25.03% | 1.78% |
| Spectral map, using only the subject’s name | 26.64% | 1.92% |
| Text map combined with a hand-built graph of relationships, clues covered | 26.96% | 2.52% |
| Same combination, clues left visible | 51.58% | 0.55% |

All four rows used 256 dimensions. The last one explains the striking **52%** in [post four](https://x.com/whyarethis/status/2133971011943158098). Imagine a city card that says “Venice is in Italy.” Success with that card answers a different question from success with a card that only says “Venice.” In the name-only test the map still came from reading a lot of text, and the recipient already knew the fact.

Why not declare a winner between 25.03% and 26.64%? Both the map-making method and the clues changed. And comparing 51.58% here with Cheng’s 41% would mix question sets, models, reference scores, and counting rules. Sharpe’s five models scored 57.39% with their own temporary lists on this test. [Paper, Table 7](https://coherence.greenloom.org/papers/the-platonic-manifold.pdf#page=29)

### The Venice problem in the real numbers

Here’s a stronger test than giving the machine a completely wrong clue. Try a clue from a **different city with the same answer**. If the question only checks the country, a hint of *Italy* could do just as well as a detailed description of Venice.

The project ran an [earlier experiment with a smaller graph](https://coherence.greenloom.org/data/platonic-manifold-files/FINDINGS_E6_v4.md). It wrote down the main test rules ahead of time. This one used **438** pairs, one more than the later study because the team rechecked what the machines could recall. On the 438 pairs across five models, the team found several clues.

* A masked clue worked 24.61% of the time. A mismatched clue from the same general subject area worked 2.92%.
* The team grouped similar dots and replaced each dot by the center of its group. Even after losing those fine distinctions, it got 24.84%.
* On the 384 pairs where a different subject shared the answer, the intended clue scored 27.76% and the same-answer substitute scored 24.64%. The uncertainty in the difference included zero. The data leave room for a benefit either too small or too variable to pin down.
* When a whole kind of question was left out of alignment, success dropped to 6.16% overall and to zero for the city questions in that test. Leaving out an entire type of subject gave 3.20%.

There is evidence that fine detail sometimes helps. On the later 437 pairs, one masked spectral map beat its grouped version 24.85% to 19.04%. But grouping also made fitting the turn harder. And across 11 later tests with same-answer substitutes, none cleared the team’s stricter threshold for trying so many comparisons. That’s like making it harder to claim you can predict coin flips if you got to try many different tricks and report the best. [Section 6.4](https://coherence.greenloom.org/papers/the-platonic-manifold.pdf#page=30)

**My reading** is that the map can give a useful push toward a specific answer. These tests don’t yet settle how much detail about the subject traveled with it. Saying there is *no* detail would go beyond the evidence too.

### What Rob’s group tried

Rob linked a [short illustrated essay](https://www.chaoticlanguage.com/papers/circle-sphere-and-context-web-essay.html) and [a longer account](https://www.chaoticlanguage.com/papers/circle-sphere-and-context-full-document.html) called *Circle, sphere and context*. Both credit Claude Opus 5.5, prompted by Robert John Freeman. They describe experiments run with an AI coding assistant under Freeman’s direction. These are two accounts of the same work. Their logs were offered on request. I treat the results as reported measurements.

**What if all the hands on the clocks agree?** Rob’s earlier clocks often ended up pointing the same way. Then you could tell that the clocks agreed but couldn’t tell the words apart. Even two big teams pointing in exactly opposite directions would use only one line. Rob’s response explains why Sharpe has ways to discourage both kinds of bunching. It also suggests trying a different game where the order of the turns matters. Put a sticker on top of a toy block. Tip the block a quarter turn toward you, then a quarter turn to your right. The sticker faces you. Start again with the sticker on top. Tip right first, then toward you. Now it faces right. The same two moves can carry the order of a story if the machine learns which moves go with which words.

**How much of a trained machine’s map can you predict?** The group made a map from nearby words and used it to predict the starting word lists in its own small language model. On 3,839 tokens, the map explained about 26% of the differences in those lists. A second training run of the same kind of model explained 82%. The nearby-word map’s score peaked near 40% early in training and fell, even as a measure of overall shape rose. Imagine getting better at drawing the outline of a town while getting worse at placing the individual houses.

One of Rob’s most useful suggestions is to give a very simple method a turn. Just count how common each token is and take the logarithm, which squeezes very large counts closer together. On a measure of shape called **centered kernel alignment** (CKA), this scored 0.409, beating the nearby-word map’s 0.350. But the count explained only 3.1% of the differences in the actual lists, against 25.6% for the map. A score can reward a shared pattern of common and rare words while telling us little about any one word. This is why the [full account](https://www.chaoticlanguage.com/papers/circle-sphere-and-context-full-document.html) asks to see several scores together.

**Which words can trade places?** Consider *gift* and *present*, then *cat* and *dog*. Both pairs are related. The first pair can often trade places without changing the story. Replacing the cat by a dog may make a sentence about purring very odd. Rob’s group labeled 58 pairs, including 25 near-synonyms, 25 same-kind pairs and eight opposites. They asked how well a score could sort the first two groups.

| What did the score use? | How well did it separate the two groups? |
| --- | ---: |
| Best score from counting nearby words in a collection of stories | 0.56 |
| Qwen2.5-14B’s starting word lists | 0.56 |
| Lists deeper inside Qwen, averaged over 20 uses per word | 0.80–0.82 |
| How much swapping the word changed predictions for the next token | 0.688 |
| How much it changed predictions over the next 16 tokens | 0.938 |

Think of drawing one pair from each group. How often does the score put the more interchangeable pair ahead? That’s the idea of **AUC**, short for *area under the curve*. Ties get half a point. A coin flip gives 0.5. Perfect ordering gives 1. A score of 0.938 here means the system put the pairs in the right order about 94 times out of 100. Predicting future words is a separate test. The small, hand-labeled collection deserves a larger independent test.

**Can the map help finish a new story?** The group tried a million places in held-out children’s stories. One method asked which words often appear together anywhere. Another asked which earlier words help *when the last two words are these particular words*. On top of a simple predictor, the second method gained almost twice as much as the first. Both were well behind the group’s trained model. The extra gain shrank a lot when they began with a stronger predictor. A good test of an idea is to give it a strong rival.

For readers checking the figures, the group rewarded a predictor for putting more of its bets on the token that really came next. They averaged the logarithm of that probability. A score closer to zero is better. The four-token predictor scored −2.610. Adding general word associations gave −2.532, a gain of 0.078. Using associations tied to the two-word frame gave −2.462, a gain of 0.148. The trained model scored −1.277. These scores are in *nats per token*, a unit for measuring surprise. They cannot be read as percentages of right answers.

The full title includes *Kuhn’s counterpoint*. The name refers to Thomas Kuhn. Rob’s essay draws on his idea of an **exemplar**, a concrete problem someone has already solved. A child might work out how to say *walked* by remembering *played* and *jumped*. Remembered cases might guide a new choice even before the child can state a rule.

The [addendum](https://www.chaoticlanguage.com/papers/circle-sphere-and-context-full-document.html#addendum) changes the emphasis. After inspecting the wider project, the authors recognized that Sharpe’s team was already exploring word order, direction, and context. The narrower question is whether the system selects among prepared choices or **forms new choices from the particular examples it recalls**. The group saw 16 prepared arrangements in one routing experiment. That observation concerns that experiment, without settling what every system from the project can do.

For a concrete distinction, a machine can choose one of 16 boxes it filled yesterday, mix the contents of several boxes, or bring back individual stories and work out a grouping it has never used before. All three might answer the same easy question. Seeing the machine choose well in context tells us very little about which of those operations it performed.

## What makes the tricks work?

Here is a closer look for a curious reader and a grown-up. Each formula has a reading in words. You can skip the symbols and follow the examples.

### A turn preserves relationships

Draw arrows from the middle of the playground to the tree and the gate. Turn the whole page. Neither arrow gets longer. The angle between them stays the same. Any number that depends only on lengths and angles stays the same too.

A **dot product** measures how much two arrows point together. For arrows of length one, the score is 1 for the same direction, 0 for a right angle, and −1 for opposite directions. We can make a table of these scores for every pair. It’s called a **Gram matrix**. If two maps have exactly the same table, their arrows agree up to an orthogonal change of coordinates on the spaces they span. You can see why the axes themselves are hard to recover. A whole family of turned maps gives exactly the same clues.

Cheng’s group used a standard fit called **orthogonal Procrustes**. For a donor list $z_A$, the new list is

$$
\widehat z_B = \mu_B + sR(z_A-\mu_A).
$$

Read from the inside out. Subtract the middle of map A. Apply the common turn $R$. Resize by the same number $s$ everywhere. Add the middle of map B. A turn preserves distances, a uniform resize multiplies every distance by the same amount, and sliding the center changes no distances. The operation can also include a mirror flip. A pair of maps with different widths needs a rectangular version, which can lose directions.

For readers checking the algebra, put the centered examples into columns of $X_A$ and $X_B$. Take the thin SVD $X_B X_A^\top=U\Sigma V^\top$. The authors use $R=UV^\top$ and $s=\lVert X_B\rVert_F/\lVert X_A\rVert_F$. The last ratio compares the total spread of the two sets. This gives a direct solution without taking thousands of small training steps. We still used examples to choose the map. The original language models had already gone through training. [Hazy Research, section 1](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key#transfer)

**Why the chain matters.** Two square turns in a row always make another turn or flip. But nobody promised the turn fitted directly from A to C would agree with the two turns fitted separately through B. The scientists tested what *answers* survived. Two different turns could preserve those answers while disagreeing on other directions. One could test that by turning a list from A to B to C and back to A, then measuring how close it came to home on unseen examples.

### How to keep a whole sky of dots from piling up

Imagine a hundred clocks, all pointing at twelve. Their average arrow points straight up. Now point fifty at twelve and fifty at six. The average arrow vanishes, even though all hands are still on one line. We need a way to notice the second kind of crowding. Square the dot products. Both $1^2$ and $(-1)^2$ give 1. The two crowds can no longer hide by canceling one another.

Rob’s circle calculation expresses these two tests with the ordinary clock angles and then **twice** those angles. Twelve and six become the same direction when you double the angles. In the higher-dimensional version, the penalty for using too few directions is called *nematic*. A word can pick up neighbors while the whole collection has reason to spread out.

Take $N$ unit arrows as the rows of $Z$. An effective count of directions, called the **participation ratio**, is

$$
P=\frac{N^2}{\sum_{i,j}(z_i\cdot z_j)^2}.
$$

One line gives $P=1$. Two perpendicular lines with equal numbers on each give $P=2$. If $K_{ij}$ describes how strongly two points are linked, a simple measure of agreement is $I=\sum_{i,j}K_{ij}(z_i\cdot z_j)$. Sharpe’s [section 4](https://coherence.greenloom.org/papers/the-platonic-manifold.pdf#page=14) uses a score $C_p=I P^p$. The headline oscillator study uses $p=1/2$, so it multiplies agreement by the square root of that effective count.

In the region where $I$ is positive, multiplying all link strengths by the same positive number multiplies the score by that number. Taking the logarithm turns the multiplier into an added constant. Adding a constant changes the height on a hill without changing the slope. That explains the scale trick in the demo. Changing *which* words are linked, or changing some links more than others, can change the slope.

There is a useful distinction about direction here. You can record “what came before” and “what came after” with two sets of dots. Put a link between the first role of one token and the second role of another. The original table can carry word order even when the link between those two dots pulls both ways. A system where one clock tugs on another without feeling a return tug is a different mathematical problem.

### How far does the physics comparison go?

**Lean** is a program that checks the steps in a mathematical proof. It can catch a bad step. People still have to check that the starting assumptions describe the machine they built.

In **contrastive learning**, a machine practices telling matching pairs from other pairs. One part of the calculation discourages crowding. [Sharpe’s sixth post](https://x.com/whyarethis/status/2133971046466535749) compares it with the oscillator rule.

The exact match is between two ways of adding up a **simplified** expression. For each pair, call its dot product $d$. Keep the first three terms of the exponential, $1+bd+b^2d^2/2$, where $b$ controls how sharply strong matches count. Average over all ordered pairs. The answer is exactly $1+b\lVert\bar z\rVert^2+b^2/(2P)$ for unit vectors. There are our two crowding tests again.

[The Lean theorem](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/Foundation/Rung0_Substrate/ZeroNNFrontierTheorems.lean#L357-L374) checks that algebra. The full training rule has higher powers and a logarithm. In the paper’s numerical check the approximation error rose from about 1.8% at $b=2$ to about 42% at $b=5$. An exact statement about a short formula can be a poor guide to the longer formula. [Paper, Theorem 3.1](https://coherence.greenloom.org/papers/the-platonic-manifold.pdf#page=10)

Several other methods also favor the strongest patterns in the same relationship table. Picture pouring water over a row of towers. Only the tips above the water show. With a suitable constraint on the total size, one of the paper’s solutions keeps the part of each strength above a common cutoff. This is called **water-filling**. The relationship to other methods depends on the constraints and the cutoff. On the same 199.4 million tokens without WikiText and at width 256, a spectral method found 76.13% of unmasked subjects in the first ten across five models. The oscillator method got 72.63%. That makes the way a new point can join a fixed map particularly interesting, even where a simpler method matches or beats it on accuracy. [Paper, Table 6](https://coherence.greenloom.org/papers/the-platonic-manifold.pdf#page=26)

### Why a little tug can tell a machine how to learn

Suppose the task is to put the last cart at **6** on a ruler. It stops at **4**. You can see the error. What you really want to know is which spring to change and by how much. In a machine with millions of connections that is the hard part.

Here’s a tiny calculation you can try. Let a knob $w$ set where one cart likes to rest. A second weak spring pulls it toward a target $y$. Write $x$ for where the cart is, and $\lambda$ for the strength of the teaching spring. Its total stored energy is

$$
F(x,w,\lambda)=\tfrac12(x-w)^2+\tfrac{\lambda}{2}(x-y)^2.
$$

Each spring pulls more when stretched farther. At rest the pulls balance. With the teaching spring off, $x_0=w$. With it on, $x_\lambda=(w+\lambda y)/(1+\lambda)$. Put $w=4$, $y=6$, and $\lambda=1/9$. The cart stops at **4.2**.

The cart moved 0.2 toward the goal. Divide that move by the tug strength and you get **1.8**. Try a weaker spring of strength $1/99$. The cart stops at 4.02. Divide the move by the strength and you get **1.98**. As the spring gets weaker this ratio gets closer and closer to **2**, the amount by which the knob falls short of the goal. In this example, 2 also gives the slope for improving a score based on the squared mistake. The small move carries useful information because we know how small the tug was.

In general, **loss** means a number measuring how wrong an answer is. A **gradient** lists how the loss changes as you turn each knob a tiny bit. A **potential** is one number for the whole arrangement, like the height of a hillside, whose slopes give the local pushes. In the usual deterministic version of EP, let $E$ be the energy, $L$ the loss, $w$ the knobs and $x$ the temporary state. Let $x_\lambda$ settle near $x_0$ under $E+\lambda L$. When $L$ depends on the knobs only through the state, the rule is

$$
\frac{d}{dw}L(x_0(w)) =
\lim_{\lambda\to 0}
\frac{\partial_w E(w,x_\lambda)-\partial_w E(w,x_0)}{\lambda}.
$$

The expression on the right asks each knob how the energy responds to it before and after the nudge. When the energy is a sum of local interactions, a knob may need only its neighbors’ readings. For the cart, $\partial_w E=w-x$. As the nudge shrinks, the estimate of the loss gradient approaches −2, so a small step in the opposite direction increases $w$. In a whole network the tug reaches a connection through the other moving parts.

This works because two ways of measuring a tiny cross-effect agree for a smooth energy. You can ask how moving a knob changes the loss, or how adding a little loss to the energy changes the reading at that knob. The local argument needs a smoothly trackable equilibrium. A large jump to another basin spoils the comparison. Multiple basins are fine if the nudged state follows the same local solution. [Scellier’s derivation](https://bscellier.github.io/eqprop/eqprop-formula.html) · [Original paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC5415673/) · [Project’s own discussion of basin changes](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/docs/EP_KURAMOTO_2026-07-02.md#L190-L213)

### What the exchange about EP actually says

[Sharpe invited a closer look at the math](https://x.com/whyarethis/status/2134186033722069118). [Rob explained his aim](https://x.com/rob_freeman/status/2134187302947811770) and [asked what Sharpe meant about backpropagation](https://x.com/rob_freeman/status/2134203310215463243). The next [short reply](https://x.com/rob_freeman/status/2134203494282461673) and [longer caution](https://x.com/rob_freeman/status/2134204627935453449) relay Claude’s reading. [Sharpe’s later response](https://x.com/whyarethis/status/2134312930330182115) is attributed to Neon. It matters who said what. Rob explicitly pushes back on the idea that his goal is simply to find a new weight-training rule.

Here are four phrases from that exchange in everyday terms.

| Phrase | How to picture it | What the public source establishes |
| --- | --- | --- |
| Mother primitive | A starting rule for how pairs of clock hands match | [MotherPrimitive](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/Foundation/Rung0_Substrate/MotherPrimitive.lean#L1-L24) gives a common energy. With ordinary circle angles and no extra twist it gives the Kuramoto clock energy. Pair symmetry supplies one ingredient for EP. |
| Phases and couplings | Where the hands point and how strongly connected clocks affect each other | [JointCoherenceAscent](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/Foundation/Rung0_Substrate/JointCoherenceAscent.lean#L1-L24) shows a specific rule where both can change together while one score rises or stays level. The score rewards agreement and charges for strong links. |
| Capital ascent | Walking uphill on a chosen score | The word *capital* names a quantity the project wants to increase. The earlier map score balances agreement and spread. The joint clock score charges for links. The [finite-nudge score](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/Foundation/Rung0_Substrate/FiniteNudge.lean#L1-L32) includes the effect of a reward. Always ask which score is going up. |
| Directed time | What happens first can affect what comes next in a different way from the reverse | [NonreciprocalFlow](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/Foundation/Rung0_Substrate/NonreciprocalFlow.lean#L1-L18) shows exactly where a one-way clock rule fails the ordinary smooth potential test. |

**The word “equilibrium” alone doesn’t imply EP.** Stickers can settle into a good word map without a teacher tugging them toward any particular answer. Cheng’s team fitted a turn directly. Sharpe’s group constructed text maps and then fitted alignments. EP entered the replies during a discussion about how a system could keep learning.

### Where Rob’s objections land

**Can one system have many resting places?** Yes. Even a perfectly ordinary hill can have two valleys. A single potential does not imply a single possible minimum. And a context can change the shape of the hill, the starting point, or both. The concern for the cart-style EP calculation is a nudge taking the system onto a different solution. It would be like using the height of a path in the next valley to estimate the slope under your feet.

**What if we keep the tray shaking?** The theorem Sharpe cites uses a finite collection of possible arrangements. Each gets a share of the total, with more favorable arrangements getting more weight. The rule for those shares is called a **Gibbs distribution**. Changing the temperature changes how much the most favorable arrangements dominate. Averages can change smoothly even when there are two very popular arrangements.

Write $u_K(i)$ for the score of arrangement $i$ at connection strength $K$, $L(i)$ for its loss, and $\beta$ for inverse temperature. The nudge $\lambda$ lowers the scores of high-loss arrangements. Angle brackets mean “average using those shares.”

$$
p_\lambda(i)\ \propto\ e^{\beta(u_K(i)-\lambda L(i))},
\qquad
\partial_K\langle L\rangle_0
=-\left.\partial_\lambda\langle\partial_K u_K\rangle_\lambda\right|_{\lambda=0}.
$$

The left side asks what changing a connection does to average loss. The right side looks at what a nudge does to an average reading at the connection. Both evaluate to $\beta$ times the covariance of loss and the connection reading, a measure of how they vary together. [FiniteTempEP](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/Foundation/Rung0_Substrate/FiniteTempEP.lean#L182-L211) states the identity. [SpineEP](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/Foundation/Rung0_Substrate/SpineEP.lean#L1-L21) applies it to clocks with a finite menu of angles and a single strength scaling a fixed pattern of connections.

Two meanings of *finite* are easy to mix up.

* **Finite temperature** lets several arrangements contribute. The identity above still measures a slope at zero nudge. If a simulation stays stuck in one valley, its samples can give a bad estimate of that average. [The project’s treatment of measurement error](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/Foundation/Rung0_Substrate/LangevinEstimatorRefinement.lean#L1-L27) explicitly leaves that sampling problem open.
* **Finite nudge** means an actual push of measurable size. Try one push each way and compare. This gives a slope across a short stretch of hill. It can be an approximation to the slope at the center and, at the same time, the *exact* slope of a specially averaged hill. That is the point of [FiniteNudge](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/Foundation/Rung0_Substrate/FiniteNudge.lean#L1-L32). Under its assumptions the update follows the gradient of reward averaged over the range of nudges, with a cost for connection strength. The proof uses exact averages and continuous changes. A few noisy observations and a large jump in the knobs need their own check.

**Does direction have to be switched off?** In [one published schedule](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/Foundation/Rung0_Substrate/EPAlternation.lean#L1-L18), yes, during EP measurements. To see why, imagine two clocks pointing up. If turning the first a little affects the second twice as strongly as the reverse, the two cross-effects disagree. They cannot both come from the ordinary slopes of one smooth potential for that direct clock rule.

There’s another possibility. Spin the entire playground while people walk uphill. The spin by itself leaves distances unchanged. [The theorem cited by Sharpe](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/Foundation/Rung0_Substrate/UnifiedGaugeMetriplecticAscent.lean#L105-L121) allows a specially chosen uphill motion together with a shared rotation that cancels out of its score. That supports simultaneous motion and ascent under specific conditions. It gives no general guarantee that arbitrary one-way connections preserve an EP gradient or learn the order of words.

**What about the working machine?** Sharpe’s [reply attributed to Neon](https://x.com/whyarethis/status/2134312930330182115) describes continuously changing links, directed influences, ordered groups of three, a wake/sleep cycle, and context-sensitive selection. It also reports that removing the directed part hurts online learning. The reply describes that system as unpublished. The [public claim record](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/program/claims/LM-EP-LOCAL-LEARNING.json) and [open problems](https://github.com/project-89/Foundation/blob/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b/OPEN_PROBLEMS.md#L97-L106) distinguish a theorem from a test of a running program. Neither establishes what happened inside that private system.

My conclusion is that Rob has identified a real challenge about **how a system uses experience over time**. The blanket statement that EP needs only one possible resting place is too strong. Sharpe gives a good reason to distinguish one resting point from an average over many. A machine that learned by continuously changing its links would still be storing lessons in those links. Rob’s proposal to rebuild the relevant choices from remembered examples makes a different prediction we can test.

## How could we tell who is right?

### Cover every name on the playground

Our map has a little secret. The gate is the corner of a right angle, so you might recognize it without its name. But the tree and pond are each two steps from the gate. **If you’re allowed to flip the paper, can you tell which is which from distances alone?** Try swapping their names. Every distance still works. One trustworthy label on either of those two dots breaks the tie.

This is the puzzle of **anchors**, the matching examples we give two maps. In a map with an unmistakable shape you may infer many matches without labels. In a map with two identical neighborhoods you can line up the shapes beautifully and give the streets the wrong names.

* [Cheng’s group](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key#transfer) tried fitting without paired facts using a method that searches for matches and a turn together. It kept a median 87% of their usual transfer score. That still uses collections of states from both machines.
* [Sharpe’s small-graph experiment](https://coherence.greenloom.org/papers/the-platonic-manifold.pdf#page=19) tried another method without anchors. It scored 3.84% against a 4.11% control. Providing a few labels helped. That task began with a graph built outside the model, used different matching rules, and tested a different set of questions.

These two outcomes can coexist. The hard part is telling which similarities are strong enough to pick out the right *correspondence*. Even the right correspondence for one task may blur a distinction needed for the next.

### Is there one true map?

There are several reasons two machines might draw similar maps.

1. **They read similar stories.** In English, *bark* often goes with *dog* and *tree*. A good count of neighbors can recover that.
2. **They face similar puzzles.** Machines trying to finish sentences need to keep some of the same distinctions, even when they read different books.
3. **The stories come from a shared world.** Dogs and trees existed before our sentences about them. Some relationships might appear in pictures, sounds, and actions too.

All three can help at once. Imagine a library where every story insists the moon is made of cheese. Two careful readers might agree about the moon. Their agreement would tell us something about the library. A piece of moon rock could tell us something else.

The [original 2024 paper](https://arxiv.org/abs/2405.07987) by Minyoung Huh, Brian Cheung, Tongzhou Wang, and Phillip Isola also compares machines that see pictures with machines that read. That widens the question. In [Sharpe’s size comparison](https://coherence.greenloom.org/papers/the-platonic-manifold.pdf#page=33), several measures of overall agreement improved from smaller to larger Pythia models, though some peaked before the largest model. The answer changed with the task and with how the researchers turned a whole sentence into one list.

My strongest conclusion is that **some relationships in text are strong enough to survive a change of coordinates and sometimes guide what another machine says**. The shuffle result gives us a reason for some of that agreement. The intervention gives us a reason to care about it. Neither tells us there must be a unique map of reality, that all machines follow the same steps, or that a single map explains a mind.

### Three experiments worth trying

These are proposals, with predictions spelled out before seeing any new scores.

**1. Ask two questions about the same place.** Collect pairs of cities in the same country, each with a different landmark. First check that the receiving machine can answer both questions for each city. Use place names matched for familiarity. Keep test cities out of the alignment examples. Fit one turn. Take the same city clue before either question reveals which fact will be asked. Test it on both country and landmark questions. Compare it with a clue from the other city, one from another country, and the machine’s own city clue. Remove clues that give away the answers.

If a Venice clue beats a Rome clue on *Venice’s landmark* while both give Italy, there’s evidence for information beyond country. If only the country transfers, the simpler explanation survives. Repeat after keeping all landmark questions out of calibration. That separates a new city from a new kind of question.

**2. Give the library a new story.** Make up a town with a word nobody has seen, like *mip*. In the garden stories, a mip is something you water. At the harbor, a mip is something you tie to a post. Write a new story where an unusual use only makes sense by combining clues from two earlier stories. Try a single fixed map, a choice among prepared maps, and a procedure that retrieves relevant passages and builds a temporary map. Give each access to the same stories and the same time budget. Include a simple method that just looks up similar passages.

Now replace one crucial old story, leave all learned weights fixed, and ask again. Score the next word and the next several words on fresh examples. Also check what happens if the retrieved passages are shuffled or replaced with irrelevant ones. An immediate, specific change that depends on the recalled passages would support Rob’s emphasis on examples. To show that *building a fresh map* helps, it would also have to beat ordinary lookup and selection among the prepared choices.

**3. Watch the marble for longer.** In a small clock system where every arrangement can be counted, calculate the true average loss. Turn one knob slightly each way to measure its slope directly. Compare that with the EP estimate across several nudge sizes, starting valleys, and waiting times. Record how often the marble changes valleys. Separately try reciprocal links, a common rotation, and one-way links. Compare the predicted improvement with the actual change in loss after a small update. A good score on the hill that measures agreement and a bad score on tomorrow’s story can happen together.

For all three, save the rules first. Report failures, uncertainty, time, and memory use alongside the wins. When the same question goes to five machines, keep the five answers together when estimating uncertainty. They still came from one question.

## A guide to the original conversation

Read on 19 December 2026. The following links go to the individual posts. Each numbered group also has a short silent animation for its opening and each numbered post.

### Vivien Cheng, 25 November

[Opening](https://x.com/viviencheng__/status/2125631050319831474) → [1 · Turn and swap](https://x.com/viviencheng__/status/2125631052261855377) → [2 · Chain three maps](https://x.com/viviencheng__/status/2125631053998313588) → [3 · Shorter lists](https://x.com/viviencheng__/status/2125631055940202738) → [4 · Forgotten facts](https://x.com/viviencheng__/status/2125631058096046484) → [5 · Future conversations](https://x.com/viviencheng__/status/2125631059811516481)

The local [source](source) preserves the announcement and repeats the same [Stanford Hazy Research article](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key) twice. The article supplies the test design and denominators behind the clips. Cheng also clarifies [which hidden states move](https://x.com/viviencheng__/status/2126084898725527811), [how the examples were split](https://x.com/viviencheng__/status/2126081961412505656), [why shared geometry can coexist with different internal circuits](https://x.com/viviencheng__/status/2126083663439999305), and [why multi-step reasoning remains open](https://x.com/viviencheng__/status/2126081153908285951). One [reader’s suggested control](https://x.com/JoshuaD10051246/status/2128271093261861046) asks whether another comparable subject could also trigger the answer.

Sharpe had already [replied under Cheng’s opening](https://x.com/whyarethis/status/2125983796009070946) with [The Platonic Rotation](https://github.com/project-89/platonic_rotation). That earlier work matched whole texts between embedding models. Its 99.3% headline is a first-choice match rate for a pair of text encoders. Cheng’s 99% is retention of a direct swap score through a chain. The shared digits hide very different games.

### Michael Sharpe, posting as Parzival, 18 December

[Opening](https://x.com/whyarethis/status/2133970951713005731) → [1 · Attraction and crowding](https://x.com/whyarethis/status/2133970968544788730) → [2 · Shuffle](https://x.com/whyarethis/status/2133970983375777830) → [3 · Steering](https://x.com/whyarethis/status/2133970996701130762) → [4 · More text](https://x.com/whyarethis/status/2133971011943158098) → [5 · Insertion](https://x.com/whyarethis/status/2133971031669031138) → [6 · Shared penalty](https://x.com/whyarethis/status/2133971046466535749) → [7 · Interpretation](https://x.com/whyarethis/status/2133971060542562430)

**The extra post** is [Sharpe’s credit to Cheng](https://x.com/whyarethis/status/2133971062170009722). It is unnumbered, immediately follows 7/7, and quotes Cheng’s original announcement. Follow the quoted post into her five-part series above. The [one direct comment visible under the credit](https://x.com/Moriarty1982de/status/2133984833928057211) is a separate aside. The EP discussion branches from Sharpe’s opening.

In [of-interest](of-interest), the [short URL](https://t.co/zq3jDlnJAo) resolves to the [interactive essay](https://coherence.greenloom.org/labs/the-platonic-manifold/). The [paper](https://coherence.greenloom.org/papers/the-platonic-manifold.pdf), [data guide](https://coherence.greenloom.org/data/platonic-manifold.json) and [scaling study record](https://github.com/project-89/platonic-manifolds/blob/3b47d7660ab53ae518f5d77b8ca8f07566ec881c/audits/FINDINGS_SCALING_AND_CONFOUND_AUDIT_2026-12-10.md) distinguish the earlier planned test from the later exploratory comparisons. Useful replies cover [control scores](https://x.com/whyarethis/status/2134112407614349695), [what the map might reflect](https://x.com/whyarethis/status/2134021092893438409), and [a word-order test Sharpe said he had yet to try](https://x.com/whyarethis/status/2134061426851623220).

### Rob Freeman and Michael Sharpe, 19 December

* [Rob’s opening](https://x.com/rob_freeman/status/2134143938265280687) → [Map and routes](https://x.com/whyarethis/status/2134144845220643006) → [Grammar and everyday speech](https://x.com/rob_freeman/status/2134157333219713455). Rob’s [earlier discussion](https://x.com/rob_freeman/status/1775375805109207171) points to [Pawley and Syder](https://lextutor.ca/rt/pawley_syder_83.pdf). Grammar allows many ways of saying something. Why do fluent speakers pick the few that sound natural?
* [Look at the wider project](https://x.com/whyarethis/status/2134145584793838050) → [Rob reports the addendum](https://x.com/rob_freeman/status/2134184749854011585) → [Sharpe suggests equilibrium](https://x.com/whyarethis/status/2134186033722069118) → [Rob clarifies his goal](https://x.com/rob_freeman/status/2134187302947811770). The [project’s record of experiments](https://github.com/project-89/coherence-lattice/blob/83746c2b3a4020786db6e0759ceb3ac94b07ff99/CONVERGENCE_LEDGER.md#L47-L55) also describes a test in which dividing the representation into parts worked better than a single global sphere.
* [Question about backpropagation](https://x.com/rob_freeman/status/2134203310215463243) → [EP summary](https://x.com/rob_freeman/status/2134203494282461673) → [Cautions about EP](https://x.com/rob_freeman/status/2134204627935453449) → [Sharpe’s follow-up attributed to Neon](https://x.com/whyarethis/status/2134312930330182115). For the foundations, see [Scellier and Bengio](https://arxiv.org/abs/1602.05179) and [Laborieux and colleagues on the size of the nudge](https://arxiv.org/abs/2101.05536).

**What I could check.** I read both local files, checked the posts through X’s public embeds, used public thread views for [Sharpe](https://teapawt.net/whyarethis/status/2133970951713005731), [Cheng](https://teapawt.net/viviencheng__/status/2125631050319831474), and [Freeman](https://teapawt.net/rob_freeman/status/2134143938265280687), and checked expanded text and reply relationships through public post metadata. I sampled frames from all 14 distinct clips. I compared the claims with the linked articles, data, code, and theorem statements at the [Foundation revision cited in the addendum](https://github.com/project-89/Foundation/tree/473996dcf7bd5d5dce297b71534e5a0ba61bdc2b). Public views can omit replies. This is a reading of the evidence. I didn’t rerun model training, rebuild the Lean proofs, or examine unpublished systems.

**Back at the playground.** A friend can draw the pond in a different direction and still give you a map you can use. A pile of stories might even tell you where to draw the pond. But if someone says “Meet me by the bank,” you still need to know whether to bring a fishing rod or a piggy bank. That last little bit of the story is why Rob’s question matters.
