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

## Watch the film (work in progress)

A cake with 124 million numbers in it really wants to be 3D, and it really wants to move. With the tools we have today, the best way to show it is a video. So we tried to make one :)

**Inside GPT-2, version 2** (6 minutes, music and captions)

- [English](https://justgaberil.github.io/inside-gpt/visualization/video/inside-gpt2-v02-en.mp4)
- [Polski](https://justgaberil.github.io/inside-gpt/visualization/video/inside-gpt2-v02-pl.mp4)
- [Русский](https://justgaberil.github.io/inside-gpt/visualization/video/inside-gpt2-v02-ru.mp4)

It is the same "I like dogs", from the keyboard to the next word, and the numbers on the screen come from a real run of the model. There was no video editor and no 3D program: the picture and even the key clicks are made by Python code. The music is the one thing that is not ours (see below).

New in version 2: livelier music. Sound is still the hardest part for me, harder than matrix maths, but I'm catching up :)

Music by Kevin MacLeod ([incompetech.com](https://incompetech.com)): "Beauty Flow", "Killing Time" and "Super Power Cool Dude", licensed under [Creative Commons: By Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). The tracks are shortened, faded and mixed with the sounds of the film.

I'm also experimenting with a voice. Here is the [Russian version with narration](https://justgaberil.github.io/inside-gpt/visualization/video/inside-gpt2-v02-ru-voice.mp4). The voice is obviously weak, but what I value in it is that a tiny model ([Silero](https://github.com/snakers4/silero-models), MIT) generated it locally, right on my own computer :)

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
- `visualization/video/` holds the film in English, Polish and Russian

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

Result: I like dogs, but I don't like cats.
```

The model adds one token at a time, and every token is one trip through the whole cake. In your terminal the result is green.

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
- Curious what else the model wanted to say? Add `--details` at the end of any command, and you will see how sure it was of each token and which ones it also considered.
- The start of a story works better than a request. This small model from 2019 doesn't follow instructions, it only continues your text.
- It makes things up and doesn't know what is true. It learned from web pages, so now and then it can also be rude.
- Keep it to simple English. Our tokenizer is a simplified one, and rare words may be split differently than in the original GPT-2.
- Your text and the answer together can have up to 1024 tokens. The longer the text, the slower each step.

## Licence

The code in `src/` is ours and is under the [MIT licence](LICENSE). The texts, pictures and the film are under [CC BY 4.0](LICENSE-CC-BY-4.0.txt), so you can share and adapt them as long as you credit `justgaberil` and link to this repository. The music in the film belongs to Kevin MacLeod, also under CC BY 4.0, so credit him too.

---

Made together with Claude. GPT-2 was created and released by OpenAI.
