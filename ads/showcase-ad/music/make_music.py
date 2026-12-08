# Builds music/music.wav from the user's "Touch the Sky" track: starts quiet and slowly gets louder
# over the whole ad, then fades out at the very end. render.js mixes it under the voice (and ducks it while she talks).
# Usage: python make_music.py <path to Touch_The_Sky.mp3> <ad duration in seconds>
import sys, subprocess, numpy as np, soundfile as sf, os
src, dur = sys.argv[1], float(sys.argv[2]); sr = 48000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '1.0', '-t', str(dur), '-i', src, '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
t = np.arange(len(a)) / sr
gain_db = -12 + 12 * (t / dur) ** 1.3            # -12 dB at the start, rising to full volume at the end
g = 10 ** (gain_db / 20)
g *= np.clip(t / 1.0, 0, 1) ** 2                 # 1 s fade in
g *= np.clip((dur - t) / 1.8, 0, 1)              # 1.8 s fade out
a *= g[:, None]
sf.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'music.wav'), a, sr)
print('music.wav', round(len(a) / sr, 2), 's')
