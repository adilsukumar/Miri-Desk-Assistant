import os
from pathlib import Path
import csv, io, threading, sys
import numpy as np
import onnxruntime as ort
ROOT=Path(__file__).resolve().parent
DIR=ROOT/'multilingual'
sys.path.insert(0,str(ROOT.parent/'vendor'))
from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio
guard=threading.Lock()
stt=classifier=indic=None
classes=[]
def recognize(raw,ambient=False,hint='auto'):
    global stt,classifier,classes
    with guard:
        samples=raw if isinstance(raw,np.ndarray) else decode_audio(io.BytesIO(raw),sampling_rate=16000)
        if len(samples)>16000*70:raise ValueError
        blank={'text':'','language':'','sounds':[]}
        if len(samples)<3200 or np.max(np.abs(samples))<.003:return blank
        sounds=[]
        if ambient:
            if classifier is None:
                opts=ort.SessionOptions()
                opts.intra_op_num_threads=2
                classifier=ort.InferenceSession(str(DIR/'yamnet.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
                with (DIR/'yamnet_class_map.csv').open(encoding='utf-8-sig') as f:
                    classes=[row['display_name'] for row in csv.DictReader(f)]
            scores=classifier.run(['output_0'],{'waveform':samples})[0]
            high=scores.max(axis=0)
            sounds=[{'label':classes[i],'score':round(float(high[i]),2)} for i in np.argsort(-high)[:8] if high[i]>=.32 and classes[i] not in ('Silence','Speech','Inside, small room','Inside, large room or hall','Inside, public space')][:3]
            if high[0]<.14:return dict(blank,sounds=sounds)
        load_ear()
        segments,meta=stt.transcribe(samples,language=None if hint=='auto' else hint,beam_size=4,hotwords='Miri',vad_filter=True,
            condition_on_previous_text=False,vad_parameters={'min_silence_duration_ms':450})
        text=' '.join(s.text.strip() for s in segments if not ambient or (s.avg_logprob> -1 and s.no_speech_prob<.6)).strip()
        translation=''
        if ambient and text and meta.language!='en':
            pieces,_=stt.transcribe(samples,task='translate',language=meta.language,
                beam_size=2,condition_on_previous_text=False,vad_filter=True)
            translation=' '.join(p.text.strip() for p in pieces if p.avg_logprob>-1 and p.no_speech_prob<.6).strip()
        return dict(text=text,language=meta.language if text else '',sounds=sounds,translation=translation)


def load_ear():
    global stt
    if stt is None:
        stt=WhisperModel(str(DIR),device='cpu',compute_type='int8',local_files_only=True,cpu_threads=6 if (os.cpu_count() or 1)>=12 else 4)

def load_indic():
    global indic
    directory = DIR/'small'
    if indic is None and all((directory/file).is_file() for file in
                             ('config.json','model.bin','tokenizer.json','vocabulary.txt')):
        from indic_speech import ShortSpeech
        indic=ShortSpeech(str(directory),device='cpu',compute_type='int8',
                          local_files_only=True,cpu_threads=6 if (os.cpu_count() or 1)>=12 else 4)
    return indic


def room(raw,language,path):
    if path=='/warm-ear':
        with guard:
            if language in ('hi','ml','auto'):load_indic()
            cold = stt is None
            load_ear()
            if cold:
                # Compile the first inference before listening starts. No microphone input.
                segments,_=stt.transcribe(np.zeros(8000,dtype=np.float32),language='en',
                    beam_size=1,temperature=0,condition_on_previous_text=False)
                list(segments)
            return {'ready':True}
    if len(raw)>32*32000 or len(raw)%2:raise ValueError
    samples=np.frombuffer(raw,dtype='<i2').astype(np.float32)/32768
    if path=='/notes-pcm':return recognize(samples,True,language)
    if len(samples)<3200 or np.max(np.abs(samples))<.008:return {'text':''}
    with guard:
        load_ear()
        if language in ('hi','ml','auto') and load_indic():
            if language=='auto':
                language=indic.detect_language(audio=samples)[0]
            if language in ('hi','ml'):
                from indic_speech import translate
                text=translate(indic,samples,language)
                return dict(text=text,language=language,translated=True)
        # The worklet already segmented the utterance. Avoid a second VAD and translation pass.
        def decode(width):
            segments,meta=stt.transcribe(samples,language=None if language=='auto' else language,
                beam_size=width,temperature=0,condition_on_previous_text=False,
                initial_prompt='Miri, hello. Good morning. Thanks for asking. How are you?' if language=='en' else None,
                hotwords=None if language=='en' else 'Miri')
            return list(segments),meta
        # Keep the wider decode for uncertain, long and multilingual speech.
        fast=language=='en' and len(samples)<=16000*10
        parts,meta=decode(1 if fast else 3)
        if fast and (not parts or any(s.avg_logprob < -.45 or s.no_speech_prob>.35 for s in parts)):
            parts,meta=decode(3)
        if not parts or parts[0].avg_logprob < -1 or parts[0].no_speech_prob>=.55:
            return {'text':''}
        return {'text':' '.join(p.text.strip() for p in parts).strip(),'language':meta.language}
