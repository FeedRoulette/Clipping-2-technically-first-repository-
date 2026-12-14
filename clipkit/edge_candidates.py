import sys,json
sys.path.insert(0,'/tmp/claude-0/v2/mypip')
from edges import audio
from faster_whisper import WhisperModel
m=WhisperModel("large-v3-turbo",device="cpu",compute_type="int8")
for a,b in json.loads(sys.argv[1]):
    segs,_=m.transcribe(audio(a,b),language="en",word_timestamps=True,beam_size=5,condition_on_previous_text=False,
        initial_prompt="Umm, so, uh, I- I don't, like, it's, it's not a- hmm.")
    print(f"[{a},{b}]"," ".join((w.word.strip() if w.probability>=0.6 else f"?{w.word.strip()}?") for s in segs for w in s.words))
