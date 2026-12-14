import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("large-v3-turbo",device="cpu",compute_type="int8")
for f in sys.argv[1:]:
    raw=subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
    au=np.frombuffer(raw,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(au,language="en",word_timestamps=True,beam_size=5,condition_on_previous_text=False,
        initial_prompt="Umm, so, uh, I- I don't, like, it's, it's not a- hmm.")
    print("==",f.split('/')[-1]); print(" ".join(w.word.strip() if w.probability>=0.5 else f"?{w.word.strip()}?[{w.start:.1f}]" for s in segs for w in s.words))
