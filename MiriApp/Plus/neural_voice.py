"""English speech on CPU. Never loads model paths supplied by a client."""
import ctypes as ct
import io
import os
import json
from pathlib import Path
import re
import sys
import threading
import wave
import numpy as np
import onnxruntime as ort

BASE=Path(__file__).with_name('voice')
sys.path.insert(0,str(BASE/'lib'))
import espeakng_loader as es

VOICES=('af_heart','af_bella','af_sky','bf_emma')
lock=threading.Lock()
session=None
fast_session=None
fast_ids=None
vocab=json.loads((BASE/'tokenizer.json').read_text('utf8'))['model']['vocab']
styles={v:np.fromfile(BASE/(v+'.bin'),dtype='<f4').reshape(-1,256) for v in VOICES}
lib=es.load_library()
lib.espeak_Initialize.argtypes=[ct.c_int,ct.c_int,ct.c_char_p,ct.c_int]
lib.espeak_SetVoiceByName.argtypes=[ct.c_char_p]
lib.espeak_TextToPhonemes.argtypes=[ct.POINTER(ct.c_void_p),ct.c_int,ct.c_int]
lib.espeak_TextToPhonemes.restype=ct.c_char_p
if lib.espeak_Initialize(2,0,es.get_data_path().encode(),0x8000)<0:
    raise RuntimeError('Cannot load pronunciation data')

def phonemes(text,voice):
    if lib.espeak_SetVoiceByName(b'en' if voice.startswith('bf') else b'en-us'):
        raise ValueError
    text=re.sub(r'\bMiri\b','Meery',text,flags=re.I)
    text=text.replace('’',"'").replace('—',', ').replace('…',', ')
    out=''
    for part in re.split(r'([,;:!?.]+)(?=\s|$)',text):
        if not part.strip():continue
        if re.fullmatch(r'[,;:!?.]+',part):
            out+=part[-1]+' '
            continue
        buf=ct.create_string_buffer(part.strip().encode())
        ptr=ct.cast(buf,ct.c_void_p)
        while ptr.value:
            before=ptr.value
            ph=lib.espeak_TextToPhonemes(ct.byref(ptr),1,2)
            if ph:out+=ph.decode().strip()
            if ptr.value==before:break
    if voice=='lessac':return out.strip()
    return out.replace('ɹ̩','əɹ').replace('ɚ','əɹ').replace('ɝ','ɜɹ').replace('ɫ','l').replace('g','ɡ').strip()

def warm_fast():
    global fast_session,fast_ids
    with lock:
        if fast_session is None:
            opts=ort.SessionOptions()
            opts.intra_op_num_threads=6 if (os.cpu_count() or 1)>=12 else 4
            opts.inter_op_num_threads=1
            opts.add_session_config_entry('session.intra_op.allow_spinning','0')
            fast_ids=json.loads((BASE/'lessac.json').read_text('utf8'))['phoneme_id_map']
            fast_session=ort.InferenceSession(str(BASE/'lessac.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])

def fast_audio(text,rate):
    warm_fast()
    with lock:
        ids=[1,0]
        for char in phonemes(text,'lessac'):
            if char in fast_ids:ids.extend(fast_ids[char]+[0])
        if len(ids)<=2 or len(ids)>1300:raise ValueError
        ids.append(2)
        data={'input':np.array([ids],dtype=np.int64),'input_lengths':np.array([len(ids)],dtype=np.int64),
              'scales':np.array([.55,1/rate,.65],dtype=np.float32)}
        samples=fast_session.run(None,data)[0].reshape(-1)
    # Trim leading silence while retaining the attack of the first consonant.
    active=np.flatnonzero(np.abs(samples)>.004)
    if not active.size:raise ValueError
    return wav_bytes(samples[max(0,active[0]-440):active[-1]+2000],22050)

_prime_lock = threading.Lock()
_primed = False

def prime_fast():
    global _primed
    with _prime_lock:
        if not _primed:
            fast_audio("Ready.",1.0)
            _primed=True

def warm():
    global session
    with lock:
        if session is None:
            opts=ort.SessionOptions()
            opts.intra_op_num_threads=5
            opts.inter_op_num_threads=1
            opts.enable_cpu_mem_arena=False
            opts.add_session_config_entry('session.intra_op.allow_spinning','0')
            session=ort.InferenceSession(str(BASE/'model_quantized.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])

def synthesize(text,voice='af_heart',rate=1.0):
    if voice not in (*VOICES,'lessac') or not isinstance(text,str) or not 0<len(text)<=240 or not .5<=rate<=1.65:
        raise ValueError
    if voice=='lessac':return fast_audio(text,rate)
    import hashlib
    fixed=BASE/('line-'+hashlib.sha256(text.strip().encode()).hexdigest()+'.wav')
    if voice=='af_heart' and .93<=rate<=1.04 and fixed.is_file():
        return fixed.read_bytes()
    warm()
    with lock:
        ph=phonemes(text,voice)
        ids=[vocab[c] for c in ph if c in vocab]
        if not 1<=len(ids)<510:raise ValueError
        style=styles[voice][len(ids)-1:len(ids)]
        samples=session.run(None,{'input_ids':np.array([[0,*ids,0]],dtype=np.int64),
            'style':style,'speed':np.array([rate],dtype=np.float32)})[0].reshape(-1)
    return wav_bytes(samples,24000)

def wav_bytes(samples,sr):
    if not np.isfinite(samples).all() or np.max(np.abs(samples))<.001:raise ValueError
    audio=io.BytesIO()
    with wave.open(audio,'wb') as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sr)
        wav.writeframes((np.clip(samples,-1,1)*32767).astype('<i2').tobytes())
    return audio.getvalue()

if __name__=='__main__':
    import hashlib
    for line in ["I’m thinking about that.","Let’s make the most of that time.",
                 "I’m listening. Take your time.","Let’s take it one idea at a time.",
                 "You can feel proud and nervous at the same time.",
                 "You sound worn out. Let’s keep this gentle.",
                 "Hey, you. Tell me one tiny thing that made you smile today."]:
        (BASE/('line-'+hashlib.sha256(line.encode()).hexdigest()+'.wav')).write_bytes(synthesize(line))
    (BASE/'bf_emma.wav').write_bytes(synthesize("Hey, it's Miri. How was your day? Tell me one little thing that made you smile.",'bf_emma',.98))
