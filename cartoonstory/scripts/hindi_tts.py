#!/usr/bin/env python3
"""CartoonStory Hindi/Multilingual Neural TTS (edge-tts) with exact per-line timings.
Usage:
  python3 hindi_tts.py <project> [--voice hi-IN-MadhurNeural] [--rate +8%] [--gap 0.12]
Reads <project>/script.json ({"lines":[{"text":"..."}, ...]})
Writes:
  <project>/audio/lines/s01.wav ...
  <project>/audio/voice.wav (48kHz mono PCM)
  <project>/audio/timings.json ([{"id":"s01","text":"...","start":0.0,"end":1.85,"duration":1.85}, ...])
"""
import argparse, asyncio, json, os, subprocess, sys, wave
import numpy as np

SR = 48000

async def synth_line(text, mp3_path, voice, rate):
    import edge_tts
    comm = edge_tts.Communicate(text, voice=voice, rate=rate)
    await comm.save(mp3_path)

def trim_silence(samples, sr, thresh=0.008, pad_ms=40):
    mag = np.abs(samples)
    idx = np.where(mag > thresh)[0]
    if len(idx) == 0:
        return samples
    pad = int(sr * pad_ms / 1000)
    s0 = max(0, idx[0] - pad)
    s1 = min(len(samples), idx[-1] + pad)
    return samples[s0:s1]

def wav_write(path, arr, sr=SR):
    arr = np.clip(arr, -1.0, 1.0)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((arr * 32767).astype('<i2').tobytes())

async def main_async():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('--voice', default='hi-IN-MadhurNeural', help='e.g. hi-IN-MadhurNeural, hi-IN-SwaraNeural, en-US-AndrewNeural')
    ap.add_argument('--rate', default='+8%', help='Speaking rate adjustment, e.g. +0%, +8%, +12%')
    ap.add_argument('--gap', type=float, default=0.12, help='Pause between lines in seconds (default 0.12)')
    a = ap.parse_args()

    P = a.project
    script = json.load(open(os.path.join(P, 'script.json'), encoding='utf-8'))
    lines = [l['text'] if isinstance(l, dict) else l for l in script['lines']]

    out_dir = os.path.join(P, 'audio')
    lines_dir = os.path.join(out_dir, 'lines')
    os.makedirs(lines_dir, exist_ok=True)

    all_chunks = []
    timings = []
    t = 0.0

    for i, txt in enumerate(lines, 1):
        lid = f's{i:02d}'
        mp3 = os.path.join(lines_dir, f'{lid}.mp3')
        wav = os.path.join(lines_dir, f'{lid}.wav')
        await synth_line(txt, mp3, a.voice, a.rate)
        pcm = subprocess.run(
            ['ffmpeg', '-y', '-v', 'error', '-i', mp3, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
            capture_output=True, check=True
        ).stdout
        arr = np.frombuffer(pcm, dtype=np.float32).copy()
        arr = trim_silence(arr, SR)
        wav_write(wav, arr, SR)
        os.remove(mp3)

        dur = len(arr) / SR
        gap_arr = np.zeros(int(SR * a.gap), dtype=np.float32) if i < len(lines) else np.zeros(0, dtype=np.float32)
        timings.append({
            'id': lid,
            'spoken': txt,
            'start': round(t, 3),
            'end': round(t + dur, 3),
            'duration': round(dur, 3)
        })
        all_chunks.append(arr)
        if len(gap_arr):
            all_chunks.append(gap_arr)
        t += dur + (len(gap_arr) / SR)
        print(f'  {lid} [{timings[-1]["start"]:5.2f} -> {timings[-1]["end"]:5.2f}] ({dur:.2f}s): {txt}')

    full = np.concatenate(all_chunks)
    wav_write(os.path.join(out_dir, 'voice.wav'), full, SR)
    json.dump(timings, open(os.path.join(out_dir, 'timings.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'voice.wav: {len(full)/SR:.2f}s total, {len(timings)} lines -> {out_dir}/timings.json')

if __name__ == '__main__':
    asyncio.run(main_async())
