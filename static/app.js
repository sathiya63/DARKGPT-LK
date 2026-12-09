const form=document.getElementById('chat-form');
const input=document.getElementById('message');
const send=document.getElementById('send');
const welcome=document.getElementById('welcome');
const chat=document.getElementById('chat');
const langButton=document.getElementById('lang-toggle');
let history=[];
let language='en';
const sessionTag=(()=>{let id=localStorage.getItem('darkgpt-session');if(!id){id='web-'+Math.random().toString(36).slice(2);localStorage.setItem('darkgpt-session',id)}return id})();
function addMessage(role,text,extra=''){
  const row=document.createElement('div');row.className='message '+role;
  const avatar=document.createElement('div');avatar.className='avatar';avatar.textContent=role==='user'?'YOU':'D';
  const bubble=document.createElement('div');bubble.className='bubble '+extra;bubble.textContent=text;
  row.append(avatar,bubble);chat.append(row);chat.scrollTop=chat.scrollHeight;return bubble;
}
async function sendMessage(text){
  text=text.trim();if(!text||send.disabled)return;
  welcome.classList.add('hidden');chat.classList.remove('hidden');
  addMessage('user',text);input.value='';input.style.height='auto';send.disabled=true;
  const waiting=addMessage('assistant','DARKGPT-LK is thinking…','typing');
  try{
    const res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:text,history})});
    const data=await res.json();
    if(!res.ok)throw new Error(data.error||'Request failed');
    waiting.classList.remove('typing');waiting.textContent=data.reply||'No response received.';
    history.push({role:'user',text},{role:'model',text:data.reply||''});history=history.slice(-10);
  }catch(err){waiting.classList.remove('typing');waiting.classList.add('error');waiting.textContent=err.message;}
  finally{send.disabled=false;input.focus();chat.scrollTop=chat.scrollHeight;}
}
form.addEventListener('submit',e=>{e.preventDefault();sendMessage(input.value)});
input.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();form.requestSubmit()}});
input.addEventListener('input',()=>{input.style.height='auto';input.style.height=Math.min(input.scrollHeight,160)+'px'});
document.querySelectorAll('[data-prompt]').forEach(el=>el.addEventListener('click',()=>{sendMessage(el.dataset.prompt)}));
document.getElementById('new-chat').addEventListener('click',()=>{history=[];chat.replaceChildren();chat.classList.add('hidden');welcome.classList.remove('hidden');input.focus()});
langButton.addEventListener('click',()=>{
  language=language==='en'?'si':'en';langButton.textContent=language==='en'?'සිංහල':'English';
  document.querySelectorAll('[data-en][data-si]').forEach(el=>{el.textContent=el.dataset[language]});
  input.placeholder=language==='si'?'ඔබේ තාක්ෂණික ප්‍රශ්නය මෙතැන ලියන්න...':'Ask DARKGPT-LK anything about technology...';
});
