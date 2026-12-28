"""GPT-2 small, the whole forward pass in plain numpy.

Usage:  python src/gpt2.py <model folder> [text] [new tokens] [temperature] [seed] [--details]

    python src/gpt2.py model "I like dogs"                      8 steps, always the most likely token
    python src/gpt2.py model "I like dogs" 8 0.8                the same, but the token is drawn at random
    python src/gpt2.py model "My cat looked at me and" 100 0.8  a longer text
    python src/gpt2.py model "I like dogs" --details            a table: the chance of every token and its rivals

Temperature 0 = no randomness, 0.8 = lively, above 1 = wild. A random run prints
its seed, add it to the command to get the same text again. The model reads at
most 1024 tokens in total, that is the size of its position table.

No tokenizer training or BPE merges here: the text is split greedily into the
longest vocabulary entries, which is enough for simple English sentences.
Shapes in comments: n = number of tokens.
"""
import codecs
import json
import os
import struct
import sys
from pathlib import Path

import numpy as np

LAYERS, HEADS, D = 12, 12, 768
HEAD = D // HEADS  # 64
TOP_K = 40  # random choice: only among the 40 most likely tokens, as OpenAI did


# ---------- ROM: load the constants ----------
def load(folder):
    folder = Path(folder)
    with open(folder / "model.safetensors", "rb") as f:
        size = struct.unpack("<Q", f.read(8))[0]
        header = json.loads(f.read(size))
    data = np.memmap(folder / "model.safetensors", np.uint8, "r", offset=8 + size)
    w = {}
    for name, t in header.items():
        if name == "__metadata__" or name.endswith(".attn.bias"):  # stored mask, not a weight
            continue
        a, b = t["data_offsets"]
        w[name] = np.array(data[a:b]).view(np.float32).reshape(t["shape"])
    vocab = json.loads((folder / "vocab.json").read_text(encoding="utf-8"))
    return w, vocab


def encode(text, vocab):
    text, ids = text.replace(" ", "Ġ").replace("\n", "Ċ"), []
    while text:
        n = next((n for n in range(len(text), 0, -1) if text[:n] in vocab), 0)
        if not n:
            sys.exit(f"This simple tokenizer can't read {text[0]!r}. Please use plain English text.")
        ids.append(vocab[text[:n]])
        text = text[n:]
    return ids


def decode(i, names):
    return names[i].replace("Ġ", " ").replace("Ċ", "\\n")


# ---------- CODE: the operations ----------
def layernorm(x, g, b):
    mean = x.mean(-1, keepdims=True)
    var = x.var(-1, keepdims=True)
    return (x - mean) / np.sqrt(var + 1e-5) * g + b


def softmax(x):
    e = np.exp(x - x.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True)


def gelu(x):
    return 0.5 * x * (1 + np.tanh((2 / np.pi) ** 0.5 * (x + 0.044715 * x * x * x)))


def forward(ids, w):
    """Return logits (n x 50257) and a trace of every intermediate matrix."""
    n = len(ids)
    trace = {"E": w["wte.weight"][ids], "P": w["wpe.weight"][:n], "blocks": []}
    x = trace["E"] + trace["P"]                                    # n x 768
    for i in range(LAYERS):
        p = lambda name: w[f"h.{i}.{name}"]
        t = {"x_in": x}

        # Attention: tokens exchange information
        y = layernorm(x, p("ln_1.weight"), p("ln_1.bias"))         # n x 768
        qkv = y @ p("attn.c_attn.weight") + p("attn.c_attn.bias")  # n x 2304
        q, k, v = np.split(qkv, 3, axis=-1)                        # 3 times n x 768
        split = lambda m: m.reshape(n, HEADS, HEAD).swapaxes(0, 1)  # 12 x n x 64
        s = split(q) @ split(k).swapaxes(1, 2) / HEAD ** 0.5       # 12 x n x n
        masked = np.where(np.tri(n, dtype=bool), s, -np.inf)       # hide the future
        a = softmax(masked)                                        # 12 x n x n
        heads = a @ split(v)                                       # 12 x n x 64
        joined = heads.swapaxes(0, 1).reshape(n, D)                # n x 768
        o = joined @ p("attn.c_proj.weight") + p("attn.c_proj.bias")
        x = x + o                                                  # residual
        t |= dict(y=y, q=q, k=k, v=v, s=s, a=a, joined=joined, o=o, x_mid=x)

        # MLP: every token on its own
        y2 = layernorm(x, p("ln_2.weight"), p("ln_2.bias"))
        pre = y2 @ p("mlp.c_fc.weight") + p("mlp.c_fc.bias")       # n x 3072
        h = gelu(pre)
        z = h @ p("mlp.c_proj.weight") + p("mlp.c_proj.bias")      # n x 768
        x = x + z                                                  # residual
        t |= dict(y2=y2, pre=pre, h=h, z=z, x_out=x)
        trace["blocks"].append(t)

    x = layernorm(x, w["ln_f.weight"], w["ln_f.bias"])
    trace["final"] = x
    return x @ w["wte.weight"].T, trace                            # n x 50257


# ---------- run it and show the result ----------
def raw(i, names):
    """The bytes of a token. GPT-2 stores them as printable characters."""
    plain = [*range(33, 127), *range(161, 173), *range(174, 256)]
    rest = [b for b in range(256) if b not in plain]
    table = {chr(b): b for b in plain} | {chr(256 + k): b for k, b in enumerate(rest)}
    return bytes(table[c] for c in names[i])


def label(i, names):
    """A token for the table: without the leading space, line break as an arrow."""
    text = raw(i, names).decode("utf-8", "replace").replace("\n", "↵")
    return text.strip() or "(space)"


def choose(logits, temperature):
    if temperature <= 0:
        return int(logits.argmax())
    best = np.argsort(-logits)[:TOP_K]
    return int(np.random.choice(best, p=softmax(logits[best].astype(np.float64) / temperature)))


def green(on):
    """Switch the terminal to green or back. Does nothing when the output goes to a file."""
    if sys.stdout.isatty() and "NO_COLOR" not in os.environ:
        if on and os.name == "nt":
            os.system("")  # lets older Windows consoles understand colour codes
        print("\033[32m" if on else "\033[0m", end="", flush=True)


def main(folder, text="I like dogs", count=8, temperature=0, seed=None, details=False):
    count, temperature = int(count), float(temperature)
    seed = int(seed) if seed else int(np.random.randint(1, 10000))
    np.random.seed(seed)
    w, vocab = load(folder)
    names = {i: t for t, i in vocab.items()}
    ids = encode(text, vocab)
    print(f"GPT-2 small, {sum(a.size for a in w.values()):,} parameters")
    print(f"Your text is {len(ids)} tokens:", "  ".join(f"{label(i, names)} ({i})" for i in ids))
    if temperature > 0:
        print(f"Temperature {temperature}, seed {seed}")
    print()

    utf8 = codecs.getincrementaldecoder("utf-8")("replace")  # one letter can take several tokens
    result = text
    if details:
        print(f"{'step':>4}   {'model adds':<20}  it also considered")
    else:
        print("Result: ", end="")
        green(True)
        print(text, end="", flush=True)
    try:
        for step in range(1, min(count, len(w["wpe.weight"]) - len(ids)) + 1):
            logits = forward(ids, w)[0][-1]
            probs = softmax(logits)
            new = choose(logits, temperature)
            if names[new] == "<|endoftext|>":  # the model says the text is finished
                break
            ids.append(new)
            piece = utf8.decode(raw(new, names))
            result += piece
            if details:
                others = [i for i in np.argsort(-probs)[:5] if i != new][:4]
                print(f"{step:>4}   {label(new, names):<12} {probs[new]:>6.1%}   ",
                      "   ".join(f"{label(i, names)} {probs[i]:.1%}" for i in others))
            else:
                print(piece, end="", flush=True)
        if details:
            print("\nResult: ", end="")
            green(True)
            print(result, end="")
    finally:
        green(False)  # also after Ctrl+C
        print()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if a != "--details"]
    if not 1 <= len(args) <= 5:
        sys.exit(__doc__)
    main(*args, details="--details" in sys.argv)
