const assert=require('node:assert/strict');
const {memoryCandidates}=require('./skills.js');
const note={type:'You',text:'എന്റെ ബാഗ് നീലയാണ്.'};
const unrelated={type:'You',text:'मेरा फोन हरा है।'};
const blocked=[{...note,enabled:false},{...note,type:'Miri'},{...note,type:'Feedback'}];
const records=[...blocked,...Array(110).fill(unrelated),note];
for(const q of ['मेरे बैग का रंग क्या है?','എന്റെ ബാഗിന്റെ നിറം എന്താണ്?', 'என் பையின் நிறம் என்ன?', 'What colour is my bag?']){
 const matches=memoryCandidates(q,null,records);
 assert.deepEqual(matches,[note]);
 assert.equal(matches[0],note);
}
assert.deepEqual(memoryCandidates('What colour is it?',note,records),[note]);
assert.deepEqual(memoryCandidates('What colour is it?',note,blocked),[]);
assert.deepEqual(memoryCandidates('मेरे फोन का रंग क्या है?',null,[unrelated,note]),[unrelated]);
console.log('Multilingual memory selection passed');
