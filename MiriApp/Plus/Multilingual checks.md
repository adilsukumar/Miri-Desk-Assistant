# Multilingual conversation checks

Run from MiriApp/Plus in PowerShell with Node and Python available.

~~~powershell
node test_multilingual_memory.js
Push-Location mirilm
python -B -m unittest test_multilingual test_empathy test_recall_tools
Pop-Location
~~~

The browser selects candidates from permitted rows. The local tools match a limited vocabulary and return verbatim supporting records when known. They do not train model weights or save a second copy of the conversation. The browser skips archive lookup if more than 100 candidates match. The preceding user turn can still supply context.

Examples observed through the desktop /ground endpoint with fictional conversations and supplied evidence

| Evidence or first turn | Follow-up | Result |
| --- | --- | --- |
| എന്റെ ബാഗ് നീലയാണ്. | मेरे बैग का रंग क्या है? | The colour is blue. |
| मेरा बैग हरा है। | എന്റെ ബാഗിന്റെ നിറം എന്താണ്? | The colour is green. |
| Both bag statements above | What colour is my bag? | I found conflicting notes about the colour. Which is right? |
| I renamed my green ukulele from Lime to Clover. What do I call it now? | Which colour is it, and where did I buy it? Don't guess. | The colour is green. I don't know the purchase location. |
| എനിക്ക് സന്തോഷവും പേടിയുമുണ്ട്. വെറുതെ കേൾക്കൂ. | രണ്ടും പറയൂ | You said you felt both happy and scared. |

These are text checks. They do not measure speech recognition, audio latency or general fluency. Listening responses use explicit disclosures. They cannot infer an unspoken mood. Some languages have listening patterns only. Unmatched requests continue to the other enabled routes, whose availability depends on configuration and quota.
