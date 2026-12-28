# The cake that talks

What happens inside GPT-2 when it reads three words, **"I like dogs"**. Told in pictures, with real numbers from the real model.

<p align="center">
  <img src="img/model-as-cake.png" width="420" alt="GPT-2 small drawn as a cake of its parameters">
</p>

<p align="center"><em>GPT-2 small, 124 million numbers drawn as a cake</em></p>

## Read the story

How I looked inside GPT-2, and what I saw there. No maths needed.

- [English](inside-gpt.en.md)
- [Polski](inside-gpt.pl.md)
- [Русский](inside-gpt.ru.md)

## Slides (work in progress)

The slides go with the story and take a closer look at the two hardest parts of the model, **Attention** and the **MLP**. They follow the numbers of the first layer step by step, with formulas and short pieces of C code. More slides are coming, and these may still change.

Swipe through them on a phone, or use the arrow keys on a computer:

- [English](https://justgaberil.github.io/inside-gpt/slides/?lang=en)
- [Polski](https://justgaberil.github.io/inside-gpt/slides/?lang=pl)
- [Русский](https://justgaberil.github.io/inside-gpt/slides/?lang=ru)

## What is in the repository

- `src/gpt2.py` runs GPT-2 small in plain numpy, with no neural network libraries
- `img/` holds the pictures in English, Polish and Russian (the two cakes were drawn by hand in draw.io)
- `slides/` holds the slides on Attention and the MLP, still in progress, and the page that shows them

## Try the model yourself

You can run the real GPT-2 on your own computer and give it your own words. You need [Python 3](https://www.python.org/downloads/), [Git](https://git-scm.com/downloads) and about 700 MB of disk space. No graphics card, no account, and after the download no internet either.

The model is not stored in this repository. The commands below download it from its [page on Hugging Face](https://huggingface.co/openai-community/gpt2), where OpenAI's GPT-2 is published under the MIT licence.

**1. Get the code and the model**

Windows (PowerShell):

```powershell
git clone https://github.com/justgaberil/inside-gpt.git
cd inside-gpt
py -m venv .venv
.venv\Scripts\python.exe -m pip install numpy
mkdir model
curl.exe -L -o model\vocab.json https://huggingface.co/openai-community/gpt2/resolve/main/vocab.json
curl.exe -L -o model\model.safetensors https://huggingface.co/openai-community/gpt2/resolve/main/model.safetensors
```

Linux or macOS:

```bash
git clone https://github.com/justgaberil/inside-gpt.git
cd inside-gpt
python3 -m venv .venv
.venv/bin/python -m pip install numpy
mkdir model
curl -L -o model/vocab.json https://huggingface.co/openai-community/gpt2/resolve/main/vocab.json
curl -L -o model/model.safetensors https://huggingface.co/openai-community/gpt2/resolve/main/model.safetensors
```

`vocab.json` is the list of tokens, and `model.safetensors` (548 MB) holds all 124 million numbers of the cake.

**2. Run it**

```powershell
.venv\Scripts\python.exe src\gpt2.py model "I like dogs"
```

On Linux or macOS, write `.venv/bin/python src/gpt2.py model "I like dogs"`.

You should see this:

```
GPT-2 small, 124,439,808 parameters
Your text is 3 tokens: I (40)  like (588)  dogs (6844)

step   model adds            it also considered
   1   ,             20.1%    . 18.2%   ," 9.3%   and 7.8%   ." 4.5%
   2   but           17.1%    I 12.9%   and 10.9%   so 5.0%   too 4.1%
   3   I             32.0%    they 11.2%   we 3.9%   not 2.9%   it 2.9%
   4   don           20.5%    'm 13.4%   like 8.3%   also 6.3%   think 4.3%
   5   't            99.9%    ' 0.0%   ↵ 0.0%   � 0.0%   ` 0.0%
   6   like          38.3%    think 14.7%   want 9.0%   know 4.5%   really 3.1%
   7   cats          19.6%    dogs 12.2%   to 4.0%   people 3.4%   them 2.9%
   8   .             30.6%    ," 23.7%   ." 17.0%   , 7.7%   or 1.7%

Result: I like dogs, but I don't like cats.
```

Each row is one trip through the cake. On the left is the token the model added to the text, on the right are the ones it also considered. Read the "model adds" column from top to bottom and you get the sentence.

**3. Play with it**

Change one word and see what happens. With `"I like cats"` the full stop beats the comma by 0.1%, and the model goes round in circles:

```
Result: I like cats. I like cats. I like cats
```

That's because it always takes the most likely token. Let it roll the dice instead. The two extra numbers are how many tokens to add and the temperature, which sets how bold the dice are:

```powershell
.venv\Scripts\python.exe src\gpt2.py model "My cat looked at me and said," 45 0.7
```

You'll get a different text every time. Here are some that made us smile. The last number is the seed. Add it, and you should get the same text again.

`"My cat looked at me and said," 45 0.7 1`

> My cat looked at me and said, "How do you know I'm not a cat?" And I said, "Well, I'm a baby cat, you know." And he looked at me like, "Oh, look at you and your cat!" And

`"The first thing the computer said was" 45 0.9 1`

> The first thing the computer said was "The computer is not working."
>
> "We'll try another time, and it will be up. It'll come down. It'll probably be a reboot."
>
> That reboot was an allusion to a recent

`"The secret of a good engineer is" 45 0.7 2`

> The secret of a good engineer is that he is always working on the right thing. The most important thing is that you don't let him get away with it.
>
> "You can't say that he's just trying to do better than he's ever

A few hints:

- Temperature 0 means no dice at all, 0.7 to 0.9 is lively, and above 1 gets wild.
- The start of a story works better than a request. This small model from 2019 doesn't follow instructions, it only continues your text.
- It makes things up and doesn't know what is true. It learned from web pages, so now and then it can also be rude.
- Keep it to simple English. Our tokenizer is a simplified one, and rare words may be split differently than in the original GPT-2.
- Your text and the answer together can have up to 1024 tokens. The longer the text, the slower each step.

## Licence

The code in `src/` is ours and is under the [MIT licence](LICENSE). The texts and pictures are under [CC BY 4.0](LICENSE-CC-BY-4.0.txt), so you can share and adapt them as long as you credit `justgaberil` and link to this repository.

---

Made together with Claude. GPT-2 was created and released by OpenAI.
