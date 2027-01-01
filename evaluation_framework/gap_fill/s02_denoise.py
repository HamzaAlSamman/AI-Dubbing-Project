"""s02_denoise.py weights.pth out_dir in1.wav [in2.wav ...]
S02 denoiser, copied unchanged from arabic-video-dubbing notebooks/graduation-1/AI_Dubbing_System.ipynb cell 2.2
(2 s segments, 50% overlap, 16 kHz). Writes out_dir/<name>.wav; skips files that exist. Inputs are never modified."""
import sys, os, time, numpy as np, soundfile as sf
import torch, torch.nn as nn, torch.nn.functional as F
from pathlib import Path
device_t = torch.device("cuda" if torch.cuda.is_available() else "cpu")
overlap_ratio = 0.5; segment_seconds = 2.0

def match_size(x, ref):
    _, _, H, W = x.shape
    _, _, Hr, Wr = ref.shape
    if H > Hr: x = x[:, :, :Hr, :]
    if W > Wr: x = x[:, :, :, :Wr]
    if x.shape[2] < Hr or x.shape[3] < Wr:
        pad_h = Hr - x.shape[2]
        pad_w = Wr - x.shape[3]
        x = F.pad(x, (0, pad_w, 0, pad_h))
    return x

class ResBlock(nn.Module):
    def __init__(self, in_ch, out_ch):
        super().__init__()
        self.c1 = nn.Conv2d(in_ch, out_ch, 3, padding=1, bias=False)
        self.n1 = nn.InstanceNorm2d(out_ch, affine=True)
        self.c2 = nn.Conv2d(out_ch, out_ch, 3, padding=1, bias=False)
        self.n2 = nn.InstanceNorm2d(out_ch, affine=True)
        self.act = nn.LeakyReLU(0.2)
        self.skip = nn.Conv2d(in_ch, out_ch, 1, bias=False) if in_ch != out_ch else None

    def forward(self, x):
        i = x if self.skip is None else self.skip(x)
        x = self.act(self.n1(self.c1(x)))
        x = self.n2(self.c2(x))
        return self.act(x + i)

class Down(nn.Module):
    def __init__(self, in_ch, out_ch):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(in_ch, out_ch, 3, stride=2, padding=1, bias=False),
            nn.InstanceNorm2d(out_ch, affine=True),
            nn.LeakyReLU(0.2),
            ResBlock(out_ch, out_ch),
        )
    def forward(self, x):
        return self.net(x)

class Up(nn.Module):
    def __init__(self, in_ch, skip_ch, out_ch):
        super().__init__()
        self.up = nn.ConvTranspose2d(in_ch, out_ch, 4, 2, 1, bias=False)
        self.norm = nn.InstanceNorm2d(out_ch, affine=True)
        self.act = nn.LeakyReLU(0.2)
        self.res = ResBlock(out_ch + skip_ch, out_ch)

    def forward(self, x, skip):
        x = self.act(self.norm(self.up(x)))
        x = match_size(x, skip)
        x = torch.cat([x, skip], dim=1)
        return self.res(x)

class DualStreamResUNet(nn.Module):
    def __init__(self, base=32):
        super().__init__()
        self.enc1 = ResBlock(1, base)
        self.enc2 = Down(base, base*2)
        self.enc3 = Down(base*2, base*4)
        self.enc4 = Down(base*4, base*8)
        self.bot = ResBlock(base*8, base*8)

        self.up3s = Up(base*8, base*4, base*4)
        self.up2s = Up(base*4, base*2, base*2)
        self.up1s = Up(base*2, base, base)

        self.up3n = Up(base*8, base*4, base*4)
        self.up2n = Up(base*4, base*2, base*2)
        self.up1n = Up(base*2, base, base)

        self.speech_head = nn.Sequential(nn.Conv2d(base, 1, 1), nn.Sigmoid())
        self.noise_head  = nn.Sequential(nn.Conv2d(base, 1, 1), nn.Sigmoid())

    def forward(self, x):
        e1 = self.enc1(x)
        e2 = self.enc2(e1)
        e3 = self.enc3(e2)
        e4 = self.enc4(e3)
        b = self.bot(e4)

        xs = self.up3s(b, e3)
        xs = self.up2s(xs, e2)
        xs = self.up1s(xs, e1)

        xn = self.up3n(b, e3)
        xn = self.up2n(xn, e2)
        xn = self.up1n(xn, e1)

        return self.speech_head(xs), self.noise_head(xn)

def load_weights(model, path: Path):
    try:
        sd = torch.load(str(path), map_location="cpu", weights_only=True)
    except TypeError:
        sd = torch.load(str(path), map_location="cpu")

    if any(k.startswith("module.") for k in sd.keys()):
        sd = {k.replace("module.", ""): v for k, v in sd.items()}

    model.load_state_dict(sd, strict=True)
    return model

CONFIG = {"SR": 16000, "SEG_SEC": float(segment_seconds), "N_FFT": 512, "HOP": 128, "WIN": 512}
STFT_WINDOW_CACHE = {}

def stft_mag_phase(wav: torch.Tensor):
    win_key = (wav.device.type, CONFIG["WIN"])
    if win_key not in STFT_WINDOW_CACHE:
        STFT_WINDOW_CACHE[win_key] = torch.hann_window(CONFIG["WIN"], device=wav.device)
    S = torch.stft(
        wav, n_fft=CONFIG["N_FFT"], hop_length=CONFIG["HOP"], win_length=CONFIG["WIN"],
        window=STFT_WINDOW_CACHE[win_key], return_complex=True
    )
    mag_log = torch.log1p(torch.abs(S))
    phase = torch.angle(S)
    return mag_log, phase

def istft_from_logmag_phase(mag_log: torch.Tensor, phase: torch.Tensor, length: int):
    win_key = (mag_log.device.type, CONFIG["WIN"])
    if win_key not in STFT_WINDOW_CACHE:
        STFT_WINDOW_CACHE[win_key] = torch.hann_window(CONFIG["WIN"], device=mag_log.device)
    mag = torch.expm1(mag_log).clamp_min(0.0)
    S = torch.polar(mag, phase)
    wav = torch.istft(
        S, n_fft=CONFIG["N_FFT"], hop_length=CONFIG["HOP"], win_length=CONFIG["WIN"],
        window=STFT_WINDOW_CACHE[win_key], length=length
    )
    return wav

@torch.no_grad()
def denoise_waveform(model, wav_1d: torch.Tensor):
    seg_len = int(CONFIG["SR"] * CONFIG["SEG_SEC"])
    hop = int(seg_len * (1.0 - float(overlap_ratio)))
    hop = max(1, hop)

    T0 = wav_1d.numel()
    wav = wav_1d

    if wav.numel() < seg_len:
        wav = F.pad(wav, (0, seg_len - wav.numel()))
    else:
        remainder = (wav.numel() - seg_len) % hop
        if remainder != 0:
            wav = F.pad(wav, (0, hop - remainder))

    T = wav.numel()
    win = torch.hann_window(seg_len, periodic=True)
    win = win / (win.max() + 1e-8)

    out = torch.zeros(T, dtype=torch.float32)
    wsum = torch.zeros(T, dtype=torch.float32)

    for start in range(0, T - seg_len + 1, hop):
        chunk = wav[start:start+seg_len].unsqueeze(0).to(device_t)
        mag_log, phase = stft_mag_phase(chunk)
        Ms, _ = model(mag_log.unsqueeze(1))
        mag_hat_log = torch.log1p(torch.expm1(mag_log) * Ms.squeeze(1))
        pred = istft_from_logmag_phase(mag_hat_log, phase, length=seg_len).squeeze(0).cpu()
        out[start:start+seg_len] += pred * win
        wsum[start:start+seg_len] += win

    out = out / (wsum + 1e-8)
    return out[:T0]


if __name__ == "__main__":
    weights, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    model = load_weights(DualStreamResUNet(base=32), weights).to(device_t).eval()
    for f in map(Path, sys.argv[3:]):
        dst = out / (f.stem + ".wav")
        if dst.exists(): continue
        x, sr = sf.read(str(f)); x = x.mean(1) if x.ndim == 2 else x
        w = torch.from_numpy(np.ascontiguousarray(x)).float()
        if sr != 16000:
            import torchaudio.functional as taf
            w = taf.resample(w[None], sr, 16000)[0]
        t = time.time(); y = denoise_waveform(model, w.contiguous())
        sf.write(str(dst) + ".tmp", y.numpy(), 16000, subtype="PCM_16", format="WAV"); os.replace(str(dst) + ".tmp", dst)
        print("DONE", f.name, "RTF", round((time.time() - t) / (len(w) / 16000), 3), flush=True)
