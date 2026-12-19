'use strict';
const Routine=(()=>{
 const clean=s=>s.trim().toLowerCase().replace(/[’]/g,"'").replace(/\s+/g,' ');
 const night=h=>h>=22||h<5;
 function intent(line){
  const t=clean(line);
  if(/^(?:what(?:'s| is) the time|what time is it|time now|कितने बजे हैं|സമയം എത്ര)[?.! ]*$/u.test(t))return 'clock';
  if(/^(?:how much time is left|timer status|show (?:my )?timer|time left|how (?:long|much longer) (?:is )?left)[?.! ]*$/.test(t))return 'status';
  if(/^(?:tell me about my day|recap (?:my day|today)|what did i (?:say|tell you|do) today|my day so far|आज मैंने क्या कहा)[?.! ]*$/.test(t))return 'day';
  if(/^(?:give me (?:some )?motivation|motivate me|pep talk|cheer me up|hype me up|थोड़ा मोटिवेट करो)[!.? ]*$/.test(t))return 'pep';
  if(/^(?:please )?(?:stop|end|cancel) (?:my |the )?(?:timer|pomodoro|focus session)[!. ]*$/.test(t))return 'end';
  if(/^(?:please )?(?:pause|resume|start)(?: my| the| a)?(?: (?:focus|pomodoro|timer|focus timer|pomodoro timer))?[!. ]*$/.test(t)&&!/^start[!. ]*$/.test(t))return t.replace(/^please /,'').split(' ')[0];
  if(/^(?:can you |please )?(?:start|set) (?:my |the |a )?(?:pomodoro|focus)(?: timer| session)?[?.! ]*$/.test(t))return 'start';
  if(/^(?:timer chalao|टाइमर शुरू करो|പഠനം തുടങ്ങാം|டைமர் தொடங்கு|టైమర్ ప్రారంభించు)[!. ]*$/.test(t))return 'start';
  if(/^(?:टाइमर रोको|timer roko|ടൈമർ നിർത്തൂ|டைமரை நிறுத்து)[!. ]*$/.test(t))return 'pause';
  if(/[?"“”]|\b(?:don'?t|didn'?t|not|never|might|maybe|if|tomorrow|yesterday|said|later|was|should|want to|going to)\b/.test(t))return '';
  if(/^(?:(?:hey |okay )?miri[,! ]+)?(?:i(?:'m| am|m) (?:now )?(?:relaxing|resting|taking a break|chilling|done for today|watching a movie)|let'?s (?:relax|take a break)|break le raha hu|मैं आराम कर रहा हूँ|मैं आराम कर रही हूँ|ഞാൻ വിശ്രമിക്കുകയാണ്|நான் ஓய்வெடுக்கிறேன்)[. !]*$/u.test(t))return 'resting';
  if(/^(?:(?:hey |okay )?miri[,! ]+)?(?:i(?:'m| am|m) (?:now )?(?:studying|focusing|coding|working|grinding|back to work)(?: (?:now|on .+|late|tonight))?|let'?s (?:focus|study|work)|back to work|padhai shuru|main padh raha hu|मैं पढ़ रहा हूँ|मैं पढ़ रही हूँ|ഞാൻ പഠിക്കുകയാണ്|நான் படிக்கிறேன்|నేను చదువుతున్నాను)[. !]*$/u.test(t))return 'working';
  return ''
 }
 class Cycle{
  constructor(){this.reset()}
  reset(){Object.assign(this,{phase:'idle',running:false,due:0,left:0,rounds:0,pausedBy:'',why:'Ready when you are.'})}
  start(cfg,now,why='Started by you'){
   if(this.running)return;
   if(this.phase==='idle'){this.cfg={...cfg};this.phase='focus';this.left=cfg.focus*60000}
   this.due=now+this.left;this.running=true;this.pausedBy='';this.why=why
  }
  pause(now,by='manual'){
   if(!this.running)return;
   this.left=Math.max(0,this.due-now);this.running=false;this.pausedBy=by;
   this.why=by==='manual'?'Paused by you.':by==='app'?'Relaxation app stayed active.':'You said you were resting.'
  }
  tick(now){
   if(!this.running)return '';
   this.left=Math.max(0,this.due-now);if(this.left>0)return '';
   const work=this.phase==='focus';
   if(work)this.rounds++;
   this.phase=work?(this.rounds%4===0?'long':'break'):'focus';
   this.left=this.cfg[this.phase]*60000;
   this.running=work||this.cfg.repeat;
   this.due=now+this.left;this.pausedBy=this.running?'':'waiting';
   this.why=work?'Focus finished. Rest a little.':this.running?'Break finished. A new round has started.':'Break finished. Ready for another round?';
   return this.why
  }
  label(){
   const seconds=Math.ceil(this.left/1000),time=String(Math.floor(seconds/60)).padStart(2,'0')+':'+String(seconds%60).padStart(2,'0');
   return this.phase==='idle'?'Pomodoro':({focus:'Focus',break:'Break',long:'Long break'}[this.phase]+' · '+time+(this.running?'':' · paused'))
  }
 }
 function signal(text,base){
  const t=clean(text);
  if(/just listen|no advice|बस सुनो|ഒന്നു കേൾക്കൂ/.test(t))return 'Calm';
  if(/(?:happy|proud|excited|खुश).{0,60}(?:sad|nervous|scared|worried|डर)|(?:afraid|nervous|scared).{0,60}(?:proud|happy|excited)/.test(t))return 'Bittersweet';
  if(/not (?:feeling )?(?:tired|dull|sad|lonely|overwhelmed)|no longer (?:tired|sad|worried)/.test(t))return 'Curious';
  if(/too much (?:to do|going on)|overwhelm|can't keep up|too many deadlines|बहुत तनाव/.test(t))return 'Overloaded';
  if(/feel (?:so |very )?alone|lonely|miss my|अकेला|अकेली|ഒറ്റപ്പെട|தனிமை/.test(t))return 'Tender';
  if(/dull|unmotivated|no motivation|no energy|burnt out|burned out|worn out|low energy|meh today|feeling flat|feeling low|mann nahi|man nahi|मन नहीं|थक|thak gaya|thak gayi|ക്ഷീണ|മടുത്തു|சோர்வ|அலுப்ப|అలసి|ಸುಸ್ತು|ਕੱਕ ਗਿਆ|थकल|ক্লান্ত|થાકી|تھک/.test(t))return 'Drained';
  if(/embarrass|ashamed|i messed up|let everyone down|it.s my fault/.test(t))return 'Compassionate';
  if(/homesick|missing home|घर की याद|നാടിനെ/.test(t))return 'Homesick';
  if(/grateful|thankful|means a lot|धन्यवाद|നന്ദി|நன்றி/.test(t))return 'Grateful';
  if(/खुश|मज़ा आ गया|സന്തോഷ|மகிழ்ச்சி|வெற்றி|సంతోష|খুশি|ಸಂತೋಷ|ખુશ|ਖੁਸ਼/.test(t))return 'Delighted';
  if(/उदास|दुखी|വിഷമം|சோகம்|బాధ|দুঃখ|ದುಃಖ|દુઃખ|اداس/.test(t))return 'Gentle';
  return base
 }
 const lines={
  Drained:['A tiny step is enough.','low energy','You can stop here. Or pick one small thing and give it five minutes. Which feels kinder right now?'],
  Overloaded:['Let’s untangle one thing.','too much at once','Want to put everything in a messy list? We can find the one thing that actually needs you today.'],
  Tender:['I can keep you company.','missing someone','I’m here to listen. What do you wish someone understood about today?'],
  Compassionate:['A little kindness, please.','self-criticism','Can we separate what happened from what you’re telling yourself about it?'],
  Homesick:['A little piece of home.','missing home','What’s one sound or smell from home you’d love to have here right now?'],
  Grateful:['That’s worth keeping.','appreciation','What made that moment stay with you?']
 };
 const pep={
  en:['Choose one tiny finish line. One paragraph, one test, one sketch. I’ll keep you company.','It’s late. Leave a one-line note for tomorrow and let yourself rest. If you want to finish one thing, make it small.'],
  hi:['बस एक छोटा कदम। एक पन्ना या एक सवाल। मैं यहीं हूँ।','रात काफ़ी हो गई है। कल कहाँ से शुरू करना है, लिख लो। अब आराम कर सकते हो।'],
  ml:['ഒരു ചെറിയ ചുവടു മതി. ഒരു പേജോ ഒരു ചോദ്യമോ. ഞാൻ കൂടെയുണ്ട്.','വൈകിയല്ലോ. നാളെ എവിടെ തുടങ്ങണമെന്ന് കുറിച്ചിട്ട് ഒന്ന് വിശ്രമിക്കാം.'],
  ta:['ஒரு சிறிய படி போதும். ஒரு பக்கம் அல்லது ஒரு கேள்வி. நான் உன்னுடன் இருக்கிறேன்.','நேரமாகிவிட்டது. நாளை எங்கே தொடங்குவது என்று எழுதிவிட்டு ஓய்வெடுக்கலாம்.'],
  te:['ఒక్క చిన్న అడుగు చాలు. ఒక పేజీ లేదా ఒక ప్రశ్న. నేను నీతోనే ఉన్నాను.','రాత్రి అయింది. రేపు ఎక్కడ మొదలుపెట్టాలో రాసుకుని విశ్రాంతి తీసుకుందాం.'],
  kn:['ಒಂದು ಸಣ್ಣ ಹೆಜ್ಜೆ ಸಾಕು. ಒಂದು ಪುಟ ಅಥವಾ ಒಂದು ಪ್ರಶ್ನೆ. ನಾನು ಜೊತೆಗಿದ್ದೇನೆ.','ತಡವಾಗಿದೆ. ನಾಳೆ ಎಲ್ಲಿಂದ ಶುರು ಮಾಡಬೇಕು ಎಂದು ಬರೆದು ಸ್ವಲ್ಪ ವಿಶ್ರಾಂತಿ ತೆಗೆದುಕೊಳ್ಳೋಣ.'],
  bn:['একটা ছোট পদক্ষেপই যথেষ্ট। এক পাতা বা একটা প্রশ্ন। আমি আছি।','অনেক রাত হয়েছে। কাল কোথা থেকে শুরু করবে লিখে রেখে একটু বিশ্রাম নাও।'],
  mr:['एक छोटं पाऊल पुरेसं आहे. एक पान किंवा एक प्रश्न. मी सोबत आहे.','रात्र झाली आहे. उद्या कुठून सुरुवात करायची ते लिहून ठेव आणि थोडा आराम कर.'],
  gu:['એક નાનું પગલું પૂરતું છે. એક પાનું કે એક પ્રશ્ન. હું તારી સાથે છું.','રાત થઈ ગઈ છે. કાલે ક્યાંથી શરૂ કરવું તે લખી રાખ અને થોડો આરામ કર.'],
  pa:['ਇੱਕ ਛੋਟਾ ਕਦਮ ਕਾਫ਼ੀ ਹੈ। ਇੱਕ ਸਫ਼ਾ ਜਾਂ ਇੱਕ ਸਵਾਲ। ਮੈਂ ਤੇਰੇ ਨਾਲ ਹਾਂ।','ਰਾਤ ਹੋ ਗਈ ਹੈ। ਕੱਲ੍ਹ ਕਿੱਥੋਂ ਸ਼ੁਰੂ ਕਰਨਾ ਹੈ ਲਿਖ ਲੈ ਤੇ ਥੋੜ੍ਹਾ ਆਰਾਮ ਕਰ।'],
  ur:['ایک چھوٹا سا قدم کافی ہے۔ ایک صفحہ یا ایک سوال۔ میں تمہارے ساتھ ہوں۔','رات ہو گئی ہے۔ کل کہاں سے شروع کرنا ہے لکھ لو اور آرام کرو۔'],
  hinglish:['Bas ek chhota step. Ek page ya ek sawaal. Main yahin hoon.','Kaafi raat ho gayi. Kal kahan se start karna hai likh lo, phir aaram karo.']
 };
 function coach(lang,h){return (pep[lang]||pep.en)[Number(night(h))]}
 function requestAdvice(t){
  if(/\b(?:what did|what was|did i|remember|recall|told you|remind me|last time)\b/i.test(t))return false;
  return /\b(?:how (?:can|should|could|do|would) (?:i|we)|what (?:can|should|could|would) (?:i|we)|should i|could you help|give me (?:a |some )?(?:tip|advice|plan)|suggest|help me|any advice|how to|what do you suggest)\b|क्या करूँ|क्या करूं|कैसे करूँ|എന്ത് ചെയ്യണം|என்ன செய்ய|ఏం చేయాలి/iu.test(t)
 }
 function studyPlan(text,lang){
  if(!/\b(?:exam|study|studying|revision|revise|preparing for a test)\b|परीक्षा|पढ़ाई/i.test(text)||!/\b(?:how|plan|suggest|use it|help|advice|schedule)\b|कैसे|योजना|सलाह/i.test(text))return '';
  const m=text.match(/\b(\d{1,3})\s*(minutes?|mins?|hours?|hrs?|मिनट|घंटे)/i);
  const time=m?Number(m[1])*(/hour|hr|घंटे/i.test(m[2])?60:1):/\b(?:one|an) hour\b|एक घंट/i.test(text)?60:0;
  if(time<10||time>120||!['en','hi','hinglish'].includes(lang))return '';
  const first=Math.max(1,Math.round(time/12)),check=Math.round(time/4),last=Math.round(time/6),work=time-first-check-last;
  if(lang==='hi')return 'इन '+time+' मिनटों में एक ही ज़रूरी विषय पर ध्यान दो।\n\n• '+first+' मिनट — एक मुश्किल सवाल चुनो।\n• '+work+' मिनट — बिना नोट्स देखे उसे हल करो। अटक जाओ तो उस जगह निशान लगा दो।\n• '+check+' मिनट — नोट्स से मिलाकर गलतियाँ सुधारो।\n• '+last+' मिनट — किताब बंद करके वही सवाल फिर से हल करो।\n\nअगर बहुत थक गए हो, तो आखिरी कुछ मिनट आराम के लिए रख लो।';
  if(lang==='hinglish')return time+' minute ka plan: '+first+' min ek tough sawaal chuno, '+work+' min bina notes ke solve karo, '+check+' min galtiyan check karo aur '+last+' min phir se try karo. Thak gaye ho toh end mein thoda rest le lena.';
  return 'I’d spend the '+time+' minutes on one difficult topic.\n\n• '+first+' min — Pick one likely question.\n• '+work+' min — Try it without notes. Mark where you get stuck.\n• '+check+' min — Check your work and fix mistakes.\n• '+last+' min — Try again from memory, or use the last few minutes for a breather.'
 }
 const reflection={
  hi:['मैं सुन रही हूँ। आराम से बताओ।','आज का कौन सा छोटा सा पल तुम्हें याद रहेगा?','आज सबसे मुश्किल क्या लगा?','उस पल की सबसे अच्छी बात क्या थी?'],
  ml:['ഞാൻ കേൾക്കുന്നുണ്ട്. പതുക്കെ പറഞ്ഞാൽ മതി.','ഇന്നത്തെ ഏത് ചെറിയ നിമിഷമാണ് ഓർത്തുവെക്കാൻ തോന്നുന്നത്?','ഇന്ന് ഏറ്റവും ബുദ്ധിമുട്ടായി തോന്നിയത് എന്തായിരുന്നു?','ആ നിമിഷത്തിൽ ഏറ്റവും ഇഷ്ടപ്പെട്ടത് എന്തായിരുന്നു?'],
  ta:['நான் கேட்கிறேன். நிதானமாகச் சொல்லுங்கள்.','இன்று எந்தச் சிறிய தருணத்தை நினைவில் வைத்துக்கொள்ள விரும்புகிறீர்கள்?','இன்று எது மிகவும் கடினமாக இருந்தது?','அந்தத் தருணத்தில் உங்களுக்கு மிகவும் பிடித்தது என்ன?'],
  te:['నేను వింటున్నాను. నెమ్మదిగా చెప్పు.','ఈ రోజులో ఏ చిన్న క్షణాన్ని గుర్తుంచుకోవాలనుకుంటున్నావు?','ఈ రోజు ఏది కష్టంగా అనిపించింది?','ఆ క్షణంలో నీకు బాగా నచ్చింది ఏంటి?'],
  bn:['আমি শুনছি। ধীরে ধীরে বলো।','আজকের কোন ছোট্ট মুহূর্তটা মনে রাখতে চাও?','আজ সবচেয়ে কঠিন কী লেগেছে?','সেই মুহূর্তের কোন দিকটা সবচেয়ে ভালো লেগেছে?'],
  mr:['मी ऐकतेय. सावकाश सांग.','आजचा कोणता छोटासा क्षण लक्षात ठेवावासा वाटतो?','आज सगळ्यात कठीण काय वाटलं?','त्या क्षणी सगळ्यात जास्त काय आवडलं?'],
  kn:['ನಾನು ಕೇಳುತ್ತಿದ್ದೇನೆ. ನಿಧಾನವಾಗಿ ಹೇಳು.','ಇವತ್ತಿನ ಯಾವ ಪುಟ್ಟ ಕ್ಷಣವನ್ನು ನೆನಪಿಟ್ಟುಕೊಳ್ಳಲು ಇಷ್ಟಪಡುತ್ತೀಯ?','ಇವತ್ತು ಯಾವುದು ಹೆಚ್ಚು ಕಷ್ಟ ಅನ್ನಿಸಿತು?','ಆ ಕ್ಷಣದಲ್ಲಿ ನಿನಗೆ ಹೆಚ್ಚು ಇಷ್ಟವಾಗಿದ್ದು ಏನು?'],
  gu:['હું સાંભળું છું. આરામથી કહે.','આજની કઈ નાની ક્ષણ યાદ રાખવી છે?','આજે સૌથી અઘરું શું લાગ્યું?','એ ક્ષણમાં સૌથી વધુ શું ગમ્યું?'],
  pa:['ਮੈਂ ਸੁਣ ਰਹੀ ਹਾਂ। ਆਰਾਮ ਨਾਲ ਦੱਸੋ।','ਅੱਜ ਦਾ ਕਿਹੜਾ ਛੋਟਾ ਜਿਹਾ ਪਲ ਯਾਦ ਰੱਖਣਾ ਚਾਹੋਗੇ?','ਅੱਜ ਸਭ ਤੋਂ ਔਖਾ ਕੀ ਲੱਗਿਆ?','ਉਸ ਪਲ ਵਿੱਚ ਸਭ ਤੋਂ ਵਧੀਆ ਕੀ ਲੱਗਿਆ?'],
  ur:['میں سن رہی ہوں۔ آرام سے بتاؤ۔','آج کا کون سا چھوٹا سا لمحہ یاد رکھنا چاہو گے؟','آج سب سے مشکل کیا لگا؟','اس لمحے میں سب سے اچھا کیا لگا؟'],
  hinglish:['Main sun rahi hoon. Aaram se batao.','Aaj ka kaunsa chhota sa moment yaad rakhna chahoge?','Aaj sabse mushkil kya laga?','Us moment ki sabse achhi baat kya thi?']
 };
 return {night,intent,signal,lines,coach,Cycle,requestAdvice,studyPlan,reflection}
})();
if(typeof module!=='undefined')module.exports=Routine;
