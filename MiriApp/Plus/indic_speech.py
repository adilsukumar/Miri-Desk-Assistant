"""Local translation for Hindi-English and Malayalam hands-free speech.

Optional setup from this folder with the Hugging Face CLI (one line):
hf download Systran/faster-whisper-small config.json model.bin tokenizer.json vocabulary.txt --revision 536b0662742c02347bc0e980a01041f333bce120 --local-dir multilingual/small

Select Automatic, Hindi or Malayalam in the room microphone language menu.
"""
import re
import numpy as np
from faster_whisper import WhisperModel


class ShortSpeech(WhisperModel):
    def encode(self, features):
        # Preserve all speech frames. Trim only the encoder's trailing zero
        # padding, leaving a silence margin and whole-second frame boundaries.
        if getattr(self, "trim_padding", True) and features.ndim == 2 and features.shape[1] == 3000:
            used = np.flatnonzero(np.any(features != 0, axis=0))
            if used.size:
                end = min(3000, ((int(used[-1]) + 175)//100)*100)
                features = np.ascontiguousarray(features[:, :end])
        return super().encode(features)


_WAKE = re.compile(r'^(?:miri|meery|meere|मीरी|मिरी|മിരി)(?=$|[\s,.!?:;।-])[\s,.!?:;।-]*',re.I)
_REPEAT = re.compile(r'(.{2,30}?)\1{3,}',re.I)


def translate(model, samples, language):
    """Translate on device without a wake-word prompt."""
    opts = dict(temperature=0, beam_size=1, condition_on_previous_text=False,
                without_timestamps=True)
    parts = list(model.transcribe(samples, task='translate', language=language,
                                  max_new_tokens=min(200, max(54, len(samples)//2100)), **opts)[0])
    if not parts or any(p.avg_logprob < -1 or p.no_speech_prob >= .55
                        or _REPEAT.search(p.text) for p in parts):
        return ''
    text = ' '.join(p.text.strip() for p in parts).strip()
    if not text:
        return ''
    if _WAKE.match(text):
        return 'Miri, ' + _WAKE.sub('', text, count=1)
    # Translation can omit a name. Check the opening independently before
    # restoring it. The normal client wake gate still applies.
    # The browser keeps up to 300 ms of pre-roll. Align the independent
    # check to the first audible sample, retaining 40 ms for consonants.
    onset = np.flatnonzero(np.abs(samples[:6400]) > .012)
    if onset.size:
        samples = samples[max(0, int(onset[0]) - 640):]
    for n in (16500,21000):
        if len(samples)<=n:
            break
        start=list(model.transcribe(samples[:n], language='en',task='transcribe',
                                    max_new_tokens=12,**opts)[0])
        if start and start[0].no_speech_prob<.5 and start[0].avg_logprob>=-1.4:
            prefix=start[0].text.strip()
            if _WAKE.match(prefix) and not _REPEAT.search(prefix):
                # Only remove an ambiguous transliteration after the audio check.
                return 'Miri, ' + re.sub(r'^(?:Meeri|My),\s+', '', text, count=1)
    return text
