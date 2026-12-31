const assert=require("node:assert/strict");
const s=require("./skills.js");
for(const text of ["Miri, why is the sky dark at night?", "Miri, tell me about it. Explain why.", "Miri, no advice."])assert.equal(s.finishedTurn(text),true,text);
for(const text of ["What is the answer here?", "Miri, can you send this message?", "Miri, which one should I go with?", "Miri, does it matter if?", "Miri, I haven't finished."])assert.equal(s.finishedTurn(text),false,text);
