"""Ending detector: for one word of a clip, CTC log-likelihood of the clip text with that word ending in tanween / a short vowel,
minus the text with a bare ending (wav2vec2-large-xlsr-53-arabic, which has vowel marks in its vocabulary)."""
import re, math, torch, soundfile as sf, torchaudio
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
N = "jonatasgrosman/wav2vec2-large-xlsr-53-arabic"
P = Wav2Vec2Processor.from_pretrained(N); M = Wav2Vec2ForCTC.from_pretrained(N).eval(); V = P.tokenizer.get_vocab(); SEP = V["|"]; PAD = P.tokenizer.pad_token_id
TAN = ("\u064c", "\u064d", "\u064f\u0646", "\u0650\u0646", "\u0646"); SHORT = ("\u064f", "\u0650", "\u064e")
def logp(path):
    a, sr = sf.read(path, dtype="float32"); a = a if a.ndim == 1 else a.mean(1)
    a = torchaudio.functional.resample(torch.tensor(a), sr, 16000).numpy()
    with torch.no_grad(): return M(**P(a, sampling_rate=16000, return_tensors="pt")).logits.log_softmax(-1)[0]
def ids(words): return [x for n, w in enumerate(words) for x in ([SEP] if n else []) + [V[c] for c in w if c in V]]
def score(L, words):
    y = [ids(w) for w in words]; T = L.shape[0]
    return -torch.nn.functional.ctc_loss(L[:, None].expand(-1, len(y), -1), torch.cat([torch.tensor(q) for q in y]), torch.full((len(y),), T), torch.tensor([len(q) for q in y]), blank=PAD, reduction="none", zero_infinity=True)
def word(L, w, i):
    """w: bare words. -> (tanween LLR, short-vowel LLR)"""
    v = [w] + [w[:i] + [w[i] + e] + w[i+1:] for e in TAN + SHORT]; s = score(L, v)
    return (torch.logsumexp(s[1:1+len(TAN)], 0) - s[0]).item(), (torch.logsumexp(s[1+len(TAN):], 0) - s[0]).item()
