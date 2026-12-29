# The cake that talks

*How I looked inside GPT-2, and what I saw there*

*[Русская версия](inside-gpt.ru.md) · [Wersja polska](inside-gpt.pl.md)*

I have spent more than fifteen years working with electronics and teaching hardware to think. The job taught me one simple belief. If a device does something, there is a place inside where it happens. A register, a buffer, a line of code. You can connect to it, look, and understand.

With AI, that didn't work. I used it like everyone else does. I asked questions, got answers, and was sometimes amazed. I took courses and looked at diagrams where a box called "Attention" had an arrow to a box called "Feed Forward". I remembered the words, but I was too lazy to really look at what was going on inside.

And I need to see. I'm a visual person. Once a picture comes together in my head, it stays there forever. If it doesn't, no formula will help.

So at the end of December I decided to draw that picture myself.

## Why GPT-2

If you want to learn how engines work, start with one that fits on your desk. Modern models are huge, and the weights of many of them are closed. GPT-2 small can be downloaded whole, as one file of about 500 MB. By today's standards it's a tiny ant, but at heart it is the same transformer idea its big relatives grew from.

Best of all, you can calculate it. Every number inside is there for you to take out and touch.

I only had to choose what to say to it. I picked three words.

> I like dogs

To be honest, I'm probably more of a cat person myself, but this seemed more interesting.

The rest of this story is about what happened to those three words.

## First there was a cake

I opened draw.io and started drawing the model the way an engineer would want to see it. I wanted parts with real sizes, not circles and arrows. Each matrix became a tile, the tiles made a layer, and the layers stacked up. When I finished, there was a cake on my screen.

<img src="img/gpt2-as-cake.png" alt="The cake of GPT-2 parameters" width="100%">

At the bottom is a thick grey base, the model's vocabulary. Above it is an almost empty layer, where only a small lavender piece is filled. That is the position table, and it tells the model the order of the words. Higher up are twelve layers of the same shape, each with a blue part and a green part. Together they hold 124 million numbers, all found by training.

This is where my profession helped. I looked at the cake and saw **ROM**. Constants, written once. The model can compose a poem or solve a problem, and not one number in the cake will change.

But if the cake never moves, what in there is doing the "thinking"?

A firmware engineer knows the answer to that one too. Next to ROM there is **RAM**. Something has to enter the cake, travel through it, and change on the way. That something was what I wanted to see.

## Three words turn into numbers

For the calculations I teamed up with Claude. We agreed from the start that there would be no toy numbers. We downloaded the real weights and wrote the whole model in plain Python, with no neural network libraries. The model itself took about forty lines. Then we counted the parameters, and they matched to the last one, 124,439,808.

Forty lines of code and a cake made of numbers. There is nothing else inside.

The first step turned out to be almost funny, it was so familiar. The text is cut into pieces called **tokens**. Each of our words became one token, but a long word can break into several. Each token gets a number, and the model uses that number to read a row from a table. An ordinary array with an ordinary index. This is where the words end. From here on only tokens live in the cake, and each of them is a row of numbers.

![How text becomes a matrix](img/en/3-input.png)

The lavender piece, though, I missed at first. A friend who was reading this story pointed it out to me. It is the table `P`, and it answers a single question. Where does the token stand?

Tokens don't know that on their own. We checked it on the real weights. Without `P`, the token "dogs" comes out of the first layer exactly the same after "I like" as after "like I". So the row of a token gets the row of its place added to it. The first token gets `P[0]`, the second gets `P[1]`, and so on. The same "dogs" at the start and at the end of a phrase enters the cake with different numbers.

This table has only 1024 rows. Any firmware engineer will recognise the size of a buffer. This is the **context window** everyone talks about, and in GPT-2 both the question and the answer have to fit into it. Row `P[1024]` simply does not exist, and reading it would mean running past the end of the array. Many newer models do without such a table and compute the position on the fly.

Now every token has its own row of 768 numbers. Three tokens, three rows. The matrix they form is called `X`, and it is the hero of our story.

In the pictures, `X` looks like three thin bars lying side by side. The yellow one is "I", followed by "like" and "dogs". Remember them, because they are about to set off.

## An elevator through twelve floors

<img src="img/en/1-journey.gif" alt="X rises through the cake" width="100%">

Watch the animation go round a couple of times, there's no hurry. The bars come in at the bottom and rise floor by floor. On each floor they visit the blue part, then the green part, and ride on.

What struck me most is that `X` never changes its size. Three rows of 768 numbers go in, and three rows of 768 numbers come out. Only what is written in them changes.

So what is written in them? There is a trick that lets you peek. You can stop the elevator at any floor and ask the model which token it would name right now.

At the very bottom it answers "dogs" and is 100% sure. Of course it is, it has just read that token. By the third floor, "dog" and "barking" show up. On the sixth, "bite" is in the lead. Dogs do bite, after all. On the eighth, "and" moves ahead, as if the model remembered it was in the middle of a sentence. And at the very top, the comma wins.

The last row entered the cake saying "I am dogs" and left it saying "here is what comes next". **A token slowly turned into a prediction.** To me, this is the most beautiful thing that happens inside the model.

## The blue room, where they pay attention

Now let's stop the elevator and step into a single floor. This is where I used to get stuck in every course. They told me "a matrix is multiplied by a matrix", and I nodded and saw nothing.

So we made the matrices move.

<img src="img/en/9-inside-attention.gif" alt="What happens inside Attention" width="100%">

When I first saw this animation, I realised that no course had ever shown me anything like it.

The blue part is called **Attention**. The matrix `X` has three rows, one for each token. At the start of the animation it is copied three times, and each copy comes down onto its own slab. A slab is a matrix of weights, and the copy is multiplied by it. What rises back up is three new matrices, each in the colour of its slab.

These are three views of the same tokens, and each has its own job. The blue `Q` and the lilac `K` are there to compare the tokens with each other. The pink `V` is what the tokens will pass on. The names come from database search, Query, Key and Value. That is why people often say that in `Q` a token asks, in `K` it shows how to recognise it, and in `V` it hands over the content. But nobody ever wrote those questions in there. They are just numbers, found by training. Meanwhile the matrix `X` itself stands aside and waits, because it will be needed at the end.

But there is more than one comparison here. The slabs are "cut" into twelve strips, and on every floor the tokens are compared in twelve different ways at once. Each of these ways is called a head. Nobody cuts the token itself, though. Every head reads all 768 of its numbers and gives back twelve times fewer, its own 64. So each head has its own small `Q`, `K` and `V`.

From here on, all twelve heads do the same thing. A head takes the `Q` row of one token and compares it with the `K` row of another. The numbers are multiplied pair by pair, everything is added up, and two rows become a single number. The bigger it is, the better the two tokens match. And so on for every pair. Then these scores are turned into shares of attention, exactly 100% for each token.

In the animation it looks like a small miracle. A blue piece comes down onto a lilac one, their 64 numbers disappear, and a tiny 3 × 3 table is left. It records just one thing, who is looking at whom and how closely. There are twelve of these tables, one for each head, and no two are the same.

It is three by three only because we have three tokens. Write a prompt of a hundred tokens, and every table becomes 100 × 100, which is already ten thousand numbers. Make the text twice as long, and the table gets four times bigger. Fill the whole context window, and you get 1024 × 1024, more than a million numbers in every head.

Take the first head of the first layer and the token "dogs". It gave a little over half of its attention to "I", a fifth to "like", and kept a quarter for itself. Those are the proportions in which "dogs" collects information from the pink `V`. After this meeting, its row already knows a little about who it is that likes dogs.

"dogs" is lucky, it comes last and sees everyone. But "like" sees only "I" and itself, and "dogs" is hidden from it. You may look back, but you may not look ahead. The reason is simple. The model was trained to guess the next token, and if you show it that token, there is nothing left to guess. So in every table the cells of the future are closed, and in the picture below they are marked with crosses.

And each head has its own character. Here are four of the twelve, all from the first floor. The higher the tower, the more attention.

![Four different heads](img/en/5-heads.png)

The first one listens to everybody a little. In the second, every token cares only about itself. In the fifth, each has a habit of its own, "like" looks at "I", and "dogs" almost only at itself. And in the eighth it is the other way round, they look at the others and hardly notice themselves.

And that is just one floor. There are twelve of them with twelve heads on each, which makes 144. On the fifth, for example, there is a head that looks exactly one token back. And on the sixth, one stares at the first token, which is probably its way of saying "nothing interesting for me here".

Nobody programmed these habits! They appeared on their own while the model was learning to guess the next token.

When all the heads have finished, the twelve short answers grow to the full 768 numbers and add up into one. Twelve voices become one correction, and it lands on top of `X`.

## The green room, where they think alone

Having looked at the others, each token goes off to think. This is the green part, the **MLP** (Multilayer Perceptron). Here the tokens can't see each other.

This part is much older than the blue one. The perceptron itself was invented back in 1958, and in the 80s people learned how to train multilayer ones properly. But with text, as far as I know, things didn't work out for a long time. There wasn't enough computing power or data, and there wasn't enough attention either. A perceptron saw only the last few words, and everything before them simply didn't exist for it. The blue room fixed that. First the tokens collect information from each other, and only then does the good old perceptron think it over.

<img src="img/en/10-inside-mlp.gif" alt="What happens inside the MLP" width="100%">

In the animation a single token, "dogs", goes through the slabs. It lies down along the short side of `W1`, stretches over the whole slab, and a forest of little columns grows on it. These are the token's 768 numbers multiplied by the weights that lie under them.

I used to picture a neuron as a little ball with wires. It is really a small function, and here it is one row of columns across the slab. A neuron takes all 768 numbers of the token, multiplies each by its own weight, adds everything up and, in a way, asks "is the thing I'm looking for here?". The answer is a single number. There are 3072 of these rows, one for each neuron, and all that is left of the forest is a thin line of 3072 answers.

Whether a neuron lights up or stays quiet is decided by one more function, **GELU**. In the animation its threshold is marked with a red line. Those that rise above zero light up, the others go out. GELU lets a large positive number through almost unchanged and turns a negative one into almost zero. An electronics engineer will recognise a diode here. It conducts one way and not the other, only instead of a sharp threshold it has a smooth bend. In the picture below it is the green curve between the two maps.

It looks like a small thing, but without it the whole green room would lose its point. Its two matrices, `W1` and `W2`, could be multiplied in advance and replaced by one, and the 3072 neurons would add nothing. With it, every token lights up neurons of its own.

![The neurons of the token dogs](img/en/6-mlp.png)

At the top is one neuron, close up. The green columns pull its sum up, the light blue ones pull it down, and the dark blue line shows how the sum builds up. The grey plane is zero. This neuron ended up at 0.75, so it lit up.

At the bottom are all 3072 neurons of the token "dogs", before GELU on the left and after it on the right. Almost everything has gone dark, and 21% are still on. It looks like a city at night, where most windows are dark and only in a few somebody is still awake. A different token would light up different windows.

Why do we need the second slab? Every neuron has its own weights in both. **A column of `W1` is what the neuron looks for in the token. A row of `W2` is what it writes into the token if it lights up.** The brighter it burns, the more strongly it writes, while the dark ones stay almost silent. That is why in the animation only the rows of the lit neurons rise on `W2`. Then all of them are added up, and 3072 numbers become 768 again.

This is the correction for "dogs". The tokens "I" and "like" go the same way, each on its own. Together the three corrections are called `Z`, and each one lands on its own token and is added to `X`. Added is the important word. No room erases what was written before, it only writes something more. To me it looks like a shared bus with two devices on it. Each one reads, computes, and adds its own correction.

Look at the others, then think for yourself. Twelve times over.

The animations show what happens to the matrices, but they hide the details and the maths. Where each number comes from and what gets multiplied by what, you can work out step by step with the [slides we made](https://justgaberil.github.io/inside-gpt/slides/?lang=en). They use the same three words, with formulas and a little code, and you can swipe through them on your phone.

## At the top

![How the last row becomes a token](img/en/7-output.png)

The elevator has arrived. Out of the whole matrix we need only the last row. The model compares it with each of the 50,257 tokens in its vocabulary and hands out probabilities.

The comma got 20.1%, the full stop 18.2%.

Stay with those numbers for a moment. The model doesn't know the answer. It is almost evenly torn between "the thought goes on" and "the thought is finished". When you read a confident text written by AI, there is a table of percentages like this behind every word.

We took the comma, the most likely option. In the pictures the new token is coral. It joins the text, and everything starts again, now with four rows.

<img src="img/en/8-generation.gif" alt="The model writes token by token" width="100%">

Eight times the elevator went from the bottom to the top. Eight times the model read the whole text as if for the first time and added one small piece. And this is what came out.

> I like dogs, but I don't like cats.

I never asked it about cats. That sentence wasn't in any line of our code. It rose through the cake, one token at a time.

And if you're like me and code is easier to read, here is the whole trip in something close to C.

```c
// Tokens become numbers, X is n x 768
for (int i = 0; i < n; i++)
{
    X[i] = E[ids[i]] + P[i];                  // what the token is + where it stands
}                                             // E[40] + P[0], E[588] + P[1], E[6844] + P[2]

for (int layer = 0; layer < 12; layer++)
{
    // The blue room, where they pay attention
    Y = layernorm(X);
    Q = Y * Wq;                               // what I am looking for
    K = Y * Wk;                               // how to find me
    V = Y * Wv;                               // what I will share

    for (int head = 0; head < 12; head++)
    {
        S = Q[head] * transpose(K[head]) / 8; // who looks at whom, n x n
        hide_future(S);                       // no looking ahead
        out[head] = softmax(S) * V[head];     // collect what was heard
    }

    X += concat(out) * Wo;                    // add it to X

    // The green room, where they think alone
    Y = layernorm(X);
    H = gelu(Y * W1);                         // 3072 neurons for each token
    X += H * W2;                              // squeeze and add to X
}

// At the top
last = layernorm(X)[n - 1];                   // only the last row

for (int t = 0; t < 50257; t++)
{
    logits[t] = dot(last, E[t]);              // how well it matches token t
}

next = pick(softmax(logits));                 // and here is the comma
```

The whole comparison with the vocabulary hides in `dot`. It multiplies the 768 numbers of one array by the 768 numbers of the other, pair by pair, and adds up the results. A firmware engineer will recognise the MAC operation that digital filters are built on. The better the two arrays match, the bigger the sum. And so on 50,257 times, once for every token in the vocabulary. In the blue room, the tokens compared their `Q` with the `K` of the others in exactly the same way.

There are no percentages yet, only scores. The comma has -93.3, the full stop -93.4. It is `softmax` that turns them into probabilities. It takes the exponential of every score, which makes all the numbers positive. Then it divides each one by their total, so that together they make 100%. That is how a difference of one tenth became the difference between 20.1% and 18.2%.

## What I took away

The main thing I came to understand is not the numbers, and not even the formulas or the code. It is the limits of imagination.

You can't look into a space of 768 dimensions. You can't picture it, and you can't draw it. Our eyes are used to three, physics taught us four, while vectors and tensors live where there are hundreds and thousands. You can learn a formula by heart, you can take it on trust, but you can't see it. So we tried to translate it into a language that people understand long before they learn to read. The language of colour, shape and movement. That is how vectors became bars and matrices became slabs, and the slabs stacked up into layers and floors. A bar lies down on a slab, and the slab gives it a new, longer side. A side of 64 numbers vanishes, and all that is left is a small table of who is looking at whom. Colour became a memory of what the numbers have been through. A weight matrix gives up its paint, the bars soak it up from the slab like a sponge and carry it away. Where there are no weights, there is nowhere for new paint to come from. It can only be mixed, added up or put out. And our whole bar, the matrix `X`, leaves the blue room a little bluer and the green room a little greener, and beneath those layers you can still see where "I" was. Nothing is erased. Everything is written on top.

Of course, we made the colours up. There is no blue in the numbers themselves, and no pink. But people made up formulas too, and for the same reason, to make out the invisible. Maybe that is what understanding is, finding a space where a thing can finally be seen.

And there is one more thing I now know for certain. You can't draw with care what you don't understand. So while we were searching for the shape and the colour of the maths, little by little it was becoming mine.

Now, when I write a prompt for some model, I see this cake. I see my words turn into vectors, gather into a matrix, settle as bars on the grey base and ride upwards, blending on every floor by the logic that mathematics has laid down. I understand why every word in a prompt matters, and the order of the words, and even the mood I'm in when I ask or answer. All of it will end up in that same room, the others will look at it, and any connection may grow stronger or lead to something new.

There is less magic now, and more wonder. Inside there is only mathematics. Multiplications, additions, one simple switch and a few filters. And that is enough to hear "I like dogs" and think of cats. Or to be asked about the meaning of life, and to answer.

And if you can see this cake now too, then we did it.

---

*Would you like to try it yourself? The whole model is in [src/gpt2.py](src/gpt2.py), and you can give it three words of your own. The [README](README.md) explains how to run it.*

*All the numbers here come from the real GPT-2 small. The rooms and the city at night are ours, made up so that the numbers are easier to see.*
