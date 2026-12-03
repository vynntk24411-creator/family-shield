'use strict';
const BASE='https://family-shield-backend-xwgs.onrender.com/api';
const $=id=>document.getElementById(id);
let token='',current=null,record=null,busy=false,previewUrl='',serverReady=false;
let requestKind='case';            // 'case' | 'new_request' (khối D1 – lừa đảo lần hai)
const caseKinds={};                // case_id -> kind (trong phiên)
let pendingInvite=null;            // {token, code, case} lấy từ link mời

// Tình huống mẫu để điền nhanh (người dùng vẫn sửa được trước khi gửi).
const SAMPLES={
 suspect:[
  ['Tự xưng công an','Có người gọi tự xưng công an, bảo tôi liên quan vụ án rửa tiền, phải chuyển 20 triệu vào tài khoản tạm giữ để chứng minh tài sản. Họ dặn không được kể với ai.'],
  ['Giả danh ngân hàng – đòi OTP','Một người tự xưng nhân viên ngân hàng yêu cầu cung cấp mã OTP ngay hôm nay.'],
  ['Chuyển trước để nhận thưởng','Người lạ yêu cầu chuyển tiền trước để nhận thưởng.'],
  ['Người quen nhờ chuyển gấp','Tài khoản Zalo của anh họ nhắn mượn gấp 5 triệu, bảo chuyển vào một tài khoản khác tên vì tài khoản của anh đang bị khóa. Tôi gọi thì anh không nghe máy.'],
  ['Chưa rõ nội dung','Tôi nhận một cuộc gọi nhưng không nhớ nội dung.']
 ],
 incident:[
  ['Đã chuyển – bị đòi thêm','Tôi đã chuyển 185.000 đồng qua yêu cầu của người tự xưng là nhân viên giao hàng ngoài ứng dụng đặt hàng. Sau đó tôi thấy đơn hàng vẫn ghi COD. Người lạ yêu cầu chuyển thêm tiền để xử lý. Tôi chưa chuyển thêm tiền.'],
  ['Mạo danh công an – đã chuyển','Sáng nay có người gọi xưng công an, sau đó nhắn Zalo gửi “lệnh tạm giữ”. Tôi chuyển 20.000.000đ lúc 9 rưỡi. 10 giờ họ nhắn đòi thêm “phí hồ sơ”.']
 ],
 new_request:[
  ['Hứa lấy lại tiền','VIỆN KIỂM SÁT – LIÊN KẾT NGÂN HÀNG HỖ TRỢ: Hồ sơ thu hồi của bà đã được duyệt. Vui lòng nộp phí xử lý 2.000.000đ để nhận lại 100% số tiền.'],
  ['Dịch vụ lấy lại tiền','Tôi vừa bị lừa mất 20 triệu. Có một trang Facebook nhận hỗ trợ lấy lại tiền, họ nói cần đặt cọc 3 triệu phí luật sư, lấy lại được trong 48 giờ.']
 ]
};
const risks={very_suspicious:'Rất đáng ngờ',suspicious:'Đáng ngờ',needs_check:'Cần kiểm chứng',insufficient_info:'Chưa đủ thông tin'};
const reasons={disabled:'AI đang tắt',no_input:'chưa có lời kể',input_limit:'lời kể quá dài',output_truncated:'AI trả lời bị cắt',provider_timeout:'AI phản hồi quá lâu',invalid_evidence_quote_or_source:'AI đưa ra nhận định không có trích dẫn đúng nên đã bị loại',invalid_risk_or_missing_signals:'kết quả AI không đủ căn cứ nên đã bị loại',invalid_json:'AI trả sai định dạng',invalid_schema:'AI trả sai cấu trúc'};

function status(s,error=false){$('status').textContent=s;$('status').classList.toggle('error',error)}
async function api(path,method='GET',body){
 const headers={};if(token)headers.Authorization='Bearer '+token;
 if(body!==undefined&&!(body instanceof FormData)){headers['Content-Type']='application/json';body=JSON.stringify(body)}
 const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),150000);
 try{
  let r;
  try{r=await fetch(BASE+path,{method,headers,body,signal:controller.signal,cache:'no-store'})}
  catch(e){if(e.name==='AbortError')throw e;throw new Error('Không kết nối được máy chủ. Máy chủ miễn phí có thể đang khởi động – chờ khoảng 30 giây rồi thử lại.')}
  if(!r.ok){let d;try{d=await r.json()}catch{}if(r.status===401&&token){clearSession()}throw new Error(friendly(r.status,d))}
  if(r.status===204)return null;return await r.json()
 }finally{clearTimeout(timer)}
}
function friendly(code,d){
 const detail=typeof d?.detail==='string'?d.detail:'';
 if(code===429)return 'Đã dùng hết lượt phân tích AI của hồ sơ này hoặc của hôm nay. Hãy tạo hồ sơ mới hoặc thử lại sau. Việc khẩn cấp vẫn xem được ở Trang chủ.';
 if(code===503)return 'Trợ lý AI đang bận. Lời kể của bạn đã được lưu, không mất gì. Bạn vẫn có thể làm ngay các việc khẩn cấp.';
 if(code===403&&/permission|revoked|expired/i.test(detail))return 'Bạn không còn quyền xem hồ sơ này: link đã hết hạn hoặc người chia sẻ đã ngừng chia sẻ.';
 if(code===403&&/consent/i.test(detail))return 'Cần đồng ý gửi nội dung cho AI trước khi phân tích.';
 if(code===404&&/Invitation/i.test(detail))return 'Không tìm thấy lời mời cho tài khoản này. Kiểm tra bạn đang đăng nhập đúng tài khoản người thân.';
 if(code===403&&/code/i.test(detail))return 'Mã xác thực không đúng.';
 return 'Lỗi '+code+(detail?' — '+detail:'');
}
function run(fn){return async e=>{e?.preventDefault();if(busy)return;busy=true;document.querySelectorAll('button').forEach(b=>b.disabled=true);status('Đang xử lý…');try{const message=await fn();status(message||'Hoàn thành.')}catch(e){status(e.name==='AbortError'?'Hết thời gian chờ. Kiểm tra hồ sơ đã lưu trước khi thử lại.':e.message||'Không kết nối được API.',true)}finally{busy=false;document.querySelectorAll('button').forEach(b=>b.disabled=false)}}}
function bind(id,fn){$(id).onclick=run(fn)}function clear(id){$(id).replaceChildren()}
function node(tag,text,parent,cls){const n=document.createElement(tag);if(text!=null)n.textContent=text;if(cls)n.className=cls;parent.append(n);return n}
function path(){if(!current)throw Error('Chọn hồ sơ trước.');return '/cases/'+encodeURIComponent(current.case_id)}

// ---------- Đánh thức máy chủ (Render free ngủ sau ~15 phút) ----------
async function warmUp(){
 const t0=Date.now();
 for(let i=0;i<4;i++){
  const ctrl=new AbortController();const timer=setTimeout(()=>ctrl.abort(),60000);
  try{
   if(i===0)setTimeout(()=>{if(!serverReady&&!busy)status('Đang khởi động máy chủ (bản demo dùng máy chủ miễn phí, lần đầu mất khoảng 30–50 giây)…')},1500);
   const r=await fetch(BASE+'/health',{cache:'no-store',signal:ctrl.signal});
   if(r.ok){serverReady=true;if(!busy&&!token)status(Date.now()-t0>3000?'Máy chủ đã sẵn sàng. Bạn có thể đăng nhập.':'Chưa đăng nhập.');return}
  }catch{}finally{clearTimeout(timer)}
  await new Promise(r=>setTimeout(r,3000));
 }
 if(!busy)status('Máy chủ chưa phản hồi. Bạn vẫn xem được “Việc cần làm ngay”. Thử tải lại trang sau 1 phút.',true);
}

// ---------- Điều hướng ----------
let requestedView='cases';
function showView(view){
 if(['cases','helper'].includes(view)&&!token){requestedView=view;view='login'}
 if(view==='login'&&token)view='cases';
 for(const [key,id] of Object.entries({home:'homeView',login:'login',emergency:'emergencyView',cases:'casesView',helper:'helperView'}))$(id).hidden=key!==view;
 $('workspace').hidden=!token||!['cases','helper'].includes(view);$('session').hidden=!token;$('loginNav').hidden=!!token;
 for(const b of document.querySelectorAll('.app-nav [data-go]')){if(b.dataset.go===view)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')}
 window.scrollTo(0,0);
}
const TITLES={case:{suspect:'Kiểm tra trước chuyển tiền',incident:'Hỗ trợ sau sự cố'},new_request:{incident:'Kiểm tra tin “lấy lại tiền”',suspect:'Kiểm tra tin “lấy lại tiền”'}};
function flowTitle(mode,kind){return (TITLES[kind]||TITLES.case)[mode]}
function chooseMode(mode,kind='case'){
 requestKind=kind;current=null;record=null;$('casePanel').hidden=true;$('cases').value='';$('file').value='';$('preview').hidden=true;
 if(previewUrl){URL.revokeObjectURL(previewUrl);previewUrl=''};['result','inviteData','evidence','invites'].forEach(clear);
 $('mode').value=mode;$('flowTitle').textContent=flowTitle(mode,kind);
 $('title').value=kind==='new_request'?'Kiểm tra tin nhắn hứa lấy lại tiền':mode==='incident'?'Tôi đã chuyển tiền':'Có người yêu cầu chuyển tiền';
 showView('cases');
 if(token)status('Bấm “Tạo hồ sơ mới” để bắt đầu.');
}
function navigate(view){if(busy)return;showView(view)}
function urgent(){if(busy)return;$('urgentTitle').textContent='Tôi đã chuyển tiền';$('urgentNote').textContent='Làm ngay các việc trên. Sau đó lập hồ sơ: kể lại chuyện đã xảy ra để AI sắp xếp các mốc và chỉ ra thông tin còn thiếu.';showView('emergency')}
for(const b of document.querySelectorAll('[data-go]'))b.addEventListener('click',()=>navigate(b.dataset.go));
for(const a of document.querySelectorAll('#homeView a[href^="#"]'))a.addEventListener('click',e=>{e.preventDefault();if(busy)return;if(a.hash==='#prevention')chooseMode('suspect');else if(a.hash==='#new-request')chooseMode('incident','new_request');else urgent()});
$('startRecovery').onclick=()=>{if(!busy)chooseMode('incident')};
for(const b of document.querySelectorAll('[data-jump]'))b.onclick=()=>{const t=$(b.dataset.jump);if(t&&!t.closest('[hidden]'))t.scrollIntoView({block:'start',behavior:'smooth'});else status('Mục này không khả dụng với hồ sơ đã đóng.',true)};
$('mode').onchange=()=>{requestKind='case';$('flowTitle').textContent=flowTitle($('mode').value,'case')};

// ---------- Đăng nhập ----------
function clearSession(){token='';current=null;record=null;$('login').hidden=false;$('session').hidden=true;$('workspace').hidden=true;$('casePanel').hidden=true;['result','shared','inviteData','evidence','invites','cases'].forEach(clear);['password','inviteToken','inviteCode','sharedId'].forEach(id=>$(id).value='');$('shared').hidden=true;$('inviteData').hidden=true;$('file').value='';if(previewUrl)URL.revokeObjectURL(previewUrl);$('preview').hidden=true;requestedView='cases';showView('home');status('Đã đăng xuất.');}
$('loginForm').onsubmit=run(async()=>{
 const pw=$('password').value;$('password').value='';
 const d=await api('/auth/login','POST',{email:$('email').value,password:pw});token=d.access_token;
 $('who').textContent='Xin chào, '+d.user.display_name;
 $('login').hidden=true;$('session').hidden=false;$('workspace').hidden=false;
 if(pendingInvite){showView('helper');return await acceptPending()}
 await list();showView(requestedView);requestedView='cases';
 return 'Đăng nhập thành công.';
});
bind('logout',async()=>clearSession());

// ---------- Hồ sơ ----------
async function list(){const d=await api('/cases');clear('cases');$('cases').append(new Option('Chọn hồ sơ',''));for(const c of d.items||[])$('cases').append(new Option(c.title+' · '+c.status,c.case_id));if(current)$('cases').value=current.case_id}
bind('refresh',list);
bind('create',async()=>{const title=$('title').value.trim();if(!title)throw Error('Nhập tên hồ sơ.');const c=await api('/cases','POST',{mode:$('mode').value,title});caseKinds[c.case_id]=requestKind;await load(c.case_id);await list();$('analysisCard').scrollIntoView({block:'start',behavior:'smooth'});return 'Đã tạo hồ sơ. Kể lại chuyện đã xảy ra rồi bấm “Phân tích giúp tôi”.'});
bind('open',async()=>{if(!$('cases').value)throw Error('Chọn hồ sơ.');await load($('cases').value)});
async function load(id){
 $('file').value='';$('preview').hidden=true;if(previewUrl)URL.revokeObjectURL(previewUrl);
 current=await api('/cases/'+encodeURIComponent(id));record=null;
 const kind=caseKinds[id]||(/lấy lại tiền/i.test(current.title||'')?'new_request':'case');requestKind=kind;
 $('casePanel').hidden=false;$('flowTitle').textContent=flowTitle(current.mode,kind);
 $('caseTitle').textContent=current.title;$('caseMeta').textContent=(current.mode==='incident'?'Sau sự cố':'Trước chuyển tiền')+' · '+current.status+' · tự xóa sau 7 ngày';
 $('rename').value=current.title;$('recovery').hidden=current.mode!=='incident';$('editPanel').hidden=current.status==='closed';$('consent').checked=false;
 setupStory(current.mode,kind);clear('result');clear('inviteData');$('inviteData').hidden=true;
 await evidence();await invites();
 try{const a=await api(path()+'/analysis');if(a&&a.result_json){record=a;render(a)}}catch{}
}
function setupStory(mode,kind){
 const isD1=kind==='new_request';
 $('d1Banner').hidden=!isD1;
 $('storyHeading').textContent=isD1?'Dán tin nhắn hoặc kể lại cuộc gọi mới':mode==='incident'?'Kể lại chuyện đã xảy ra':'Kể lại chuyện đang xảy ra';
 $('storyLabel').textContent=isD1?'Họ hứa gì, yêu cầu bạn làm gì?':mode==='incident'?'Chuyện gì đã xảy ra, bạn đã chuyển bao nhiêu, qua kênh nào?':'Ai đang yêu cầu bạn làm gì?';
 $('story').value='';updateCount();
 clear('samples');
 for(const [label,text] of SAMPLES[isD1?'new_request':mode]){const b=node('button',label,$('samples'),'chip');b.type='button';b.onclick=()=>{$('story').value=text;updateCount();$('story').focus()}}
}
function updateCount(){$('storyCount').textContent=$('story').value.length+'/1500'}
$('story').addEventListener('input',updateCount);
bind('saveTitle',async()=>{await api(path(),'PATCH',{title:$('rename').value.trim()});await load(current.case_id);await list()});

// ---------- Bằng chứng ----------
$('file').onchange=()=>{if(previewUrl)URL.revokeObjectURL(previewUrl);const f=$('file').files[0];$('preview').hidden=true;if(f&&['image/png','image/jpeg'].includes(f.type)&&f.size<=5*1024*1024){previewUrl=URL.createObjectURL(f);$('preview').src=previewUrl;$('preview').hidden=false;status('Ảnh hợp lệ để xem trước. Nhấn Lưu ảnh bằng chứng để tải lên.')}else if(f)status('Chỉ nhận ảnh PNG hoặc JPG, tối đa 5 MB.',true)};
async function evidence(){const d=await api(path()+'/evidence');clear('evidence');(d.items||[]).forEach((f,i)=>node('p','Ảnh '+(i+1)+' · '+f.type+' · '+f.status,$('evidence')))}
bind('upload',async()=>{const f=$('file').files[0];if(!f||!['image/png','image/jpeg'].includes(f.type)||f.size>5*1024*1024)throw Error('Chỉ nhận ảnh PNG hoặc JPG, tối đa 5 MB.');const form=new FormData();form.append('file',f);await api(path()+'/evidence','POST',form);$('file').value='';$('preview').hidden=true;if(previewUrl)URL.revokeObjectURL(previewUrl);await evidence();return 'Đã lưu ảnh. Ảnh chỉ dùng cho hồ sơ, tự xóa sau 7 ngày.'});

// ---------- Phân tích AI ----------
bind('analyze',async()=>{
 const text=$('story').value.trim();
 if(!$('consent').checked)throw Error('Cần đánh dấu đồng ý trước khi phân tích.');
 const p=path();
 const n=await api(p+'/narratives').catch(()=>({items:[]}));
 const items=n.items||[];
 if(!text&&!items.length)throw Error('Hãy kể lại chuyện hoặc chạm một tình huống mẫu.');
 await api(p+'/consent','POST',{agreed:true});
 if(text&&!(items.length&&items[items.length-1].text_masked===text))await api(p+'/narratives','POST',{text});
 status('AI đang đọc lời kể (khoảng 10–20 giây). Trong lúc chờ: đừng trả lời người lạ, đừng bấm đường link nào.');
 record=await api(p+'/analyze','POST',{synthetic_only:true,kind:requestKind});
 render(record);$('resultCard').scrollIntoView({block:'start'});
 return record.result_json?.status==='completed'&&record.status==='completed'?'AI đã phân tích xong. Đây là dấu hiệu cần kiểm tra, không phải kết luận.':'AI chưa đủ căn cứ để đánh giá. Xem lý do và hướng dẫn bên dưới.';
});
bind('withdraw',async()=>{await api(path()+'/consent','POST',{agreed:false});$('consent').checked=false;return 'Đã thu hồi đồng ý. AI sẽ không xử lý hồ sơ này cho tới khi bạn đồng ý lại.'});
bind('read',async()=>{record=await api(path()+'/analysis');render(record);$('resultCard').scrollIntoView({block:'start'})});

function render(d){
 clear('result');const root=$('result');const r=d.result_json;
 if(!r){node('p','Chưa có kết quả phân tích.',root);return}
 const danger=['very_suspicious','suspicious'].includes(r.risk);
 node('h3',risks[r.risk]||'Chưa đủ thông tin',root,'fs-badge '+(danger?'tone-danger':'tone-warning'));
 if(r.kind==='new_request'&&danger)node('p','Đây giống chiêu “lừa đảo lần hai”. Đừng chuyển, đừng trả lời. Cơ quan chức năng không thu phí để lấy lại tiền qua tin nhắn hay mạng xã hội.',root,'d1-banner');
 else if(danger)node('p','Bạn chưa nên chuyển tiền hoặc làm theo yêu cầu. Hãy nhờ người thân xem giúp và tự kiểm chứng qua kênh chính thức.',root,'d1-banner');
 node('p',r.status==='completed'&&d.status==='completed'?'AI tổng hợp · không phải kết luận, không bao giờ xác nhận “an toàn”.':'AI chưa hoàn thành: '+(reasons[r.reason]||r.reason||'chưa đủ dữ liệu'),root,'ai-label');
 if(r.summary)node('p',r.summary,root);
 const src=r.sources||{};
 const quote=(x,parent)=>{if(x.evidence)node('p','Căn cứ: “'+x.evidence.quote+'”',parent,'src')};
 if(r.requester){node('h3','Ai đang yêu cầu',root);node('p',r.requester.text,root);quote(r.requester,root)}
 if((r.signals||[]).length){node('h3',(r.signals.length)+' dấu hiệu cần kiểm tra',root);r.signals.forEach((x,i)=>{const t=node('div','',root,'fs-task');node('span',String(i+1),t,'sig__n tone-danger');const b=node('div','',t);node('p',x.text,b,'fs-task__title');quote(x,b)})}
 if((r.actions||[]).length){node('h3','Họ yêu cầu bạn làm gì',root);const ul=node('ul','',root,'sig-list');for(const x of r.actions){const li=node('li',x.text,ul);quote(x,li)}}
 if((r.timeline||[]).length){
  node('h3','Dòng thời gian',root);const ol=node('ol','',root,'tl');
  r.timeline.forEach((x,i)=>{
   const li=node('li','',ol);node('p',x.user_correction||x.text,li,'tl-text');
   if(x.user_correction)node('p','Bạn đã sửa · AI ban đầu: '+x.text,li,'src');else quote(x,li);
   if(current&&current.status!=='closed'&&d.analysis_id){const row=node('div','',li,'tl-edit');const input=node('input','',row);input.value=x.user_correction||x.text;input.maxLength=500;input.setAttribute('aria-label','Sửa mốc '+(i+1));const b=node('button','Lưu',row,'secondary');b.onclick=run(async()=>{d.result_json=await api(path()+'/analysis/'+encodeURIComponent(d.analysis_id)+'/timeline/'+i,'PATCH',{text:input.value.trim()});render(d);return 'Đã lưu. Mốc bạn sửa được giữ nguyên, AI không ghi đè.'})}
  });
 }
 if((r.missing||[]).length){node('h3','Thông tin còn thiếu',root);const ul=node('ul','',root,'sig-list');for(const x of r.missing)node('li',x,ul)}
 node('h3','Tự kiểm chứng (từ nguồn chính thức đã duyệt)',root);
 if(!(r.checklist||[]).length)node('p','Chưa có hướng dẫn phù hợp từ nguồn đã duyệt. Không coi đây là kết luận an toàn.',root);
 for(const x of r.checklist||[]){const t=node('div','',root,'fs-task');const b=node('div','',t);node('p',x.text,b,'fs-task__title');try{const u=new URL(x.url);if(u.protocol==='https:'&&['momo.vn','www.momo.vn','mps.gov.vn','www.mps.gov.vn'].includes(u.hostname)){const a=node('a','Xem nguồn',b);a.href=u.href;a.target='_blank';a.rel='noopener noreferrer'}}catch{}}
 const keys=Object.keys(src);if(keys.length){node('h3','Nội dung đã che được gửi cho AI',root);for(const k of keys)node('p',src[k],root,'src')}
}

// ---------- Người thân ----------
async function invites(){const d=await api(path()+'/invites');clear('invites');for(const x of d){const div=node('div','',$('invites'),'item');node('p',x.helper_name+' · '+(x.scope==='full'?'Đầy đủ':'Tóm tắt')+' · '+(x.revoked_at?'Đã thu hồi':x.accepted_at?'Đã nhận':'Chờ mở'),div);if(!x.revoked_at){const b=node('button','Thu hồi',div,'secondary');b.onclick=run(async()=>{await api(path()+'/invites/'+encodeURIComponent(x.invite_id),'DELETE');await invites();return 'Đã thu hồi. Người thân mở link sẽ thấy “không còn quyền xem”.'})}}}
bind('invite',async()=>{
 const sel=$('helperEmail');
 const d=await api(path()+'/invites','POST',{helper_email:sel.value,helper_name:sel.options[sel.selectedIndex].text.split(' –')[0],relation:'Con gái',scope:$('scope').value,allow_pdf:false});
 const link=location.origin+location.pathname+'?invite='+encodeURIComponent(d.token)+'&code='+encodeURIComponent(d.code)+'&case='+encodeURIComponent(current.case_id);
 const box=$('inviteData');clear('inviteData');box.hidden=false;
 node('p','Gửi link này cho Chị Lan qua Zalo/SMS. Link hết hạn sau 24 giờ.',box);
 node('code',link,box);
 const row=node('div','',box,'row');
 const copy=node('button','Sao chép link',row);copy.type='button';copy.onclick=async()=>{try{await navigator.clipboard.writeText(link);status('Đã sao chép link mời.')}catch{status('Không sao chép tự động được, hãy chọn và sao chép link.',true)}};
 const open=node('a','Mở thử ở tab mới',row);open.href=link;open.target='_blank';open.rel='noopener';
 node('p','Mã xác thực (đã có sẵn trong link): '+d.code,box,'muted');
 await invites();return 'Đã tạo link mời.';
});
async function acceptPending(){
 const p=pendingInvite;if(!p)return;
 $('inviteToken').value=p.token;$('inviteCode').value=p.code;$('sharedId').value=p.case||'';
 try{const d=await api('/invites/'+encodeURIComponent(p.token)+'/accept','POST',{code:p.code});$('sharedId').value=d.case_id}
 catch(e){if(!/409|already/i.test(e.message)){pendingInvite=null;throw e}}
 pendingInvite=null;$('inviteToken').value='';$('inviteCode').value='';
 await shared();return 'Đã nhận lời mời. Đây là thẻ tóm tắt mẹ chia sẻ.';
}
bind('accept',async()=>{const d=await api('/invites/'+encodeURIComponent($('inviteToken').value.trim())+'/accept','POST',{code:$('inviteCode').value.trim()});$('sharedId').value=d.case_id;$('inviteToken').value='';$('inviteCode').value='';await shared();return 'Đã nhận lời mời.'});
async function shared(){
 const box=$('shared');box.hidden=true;clear('shared');
 const d=await api('/shared/cases/'+encodeURIComponent($('sharedId').value.trim()));
 node('h3',d.mode==='incident'?'Mẹ đã gặp sự cố, cần con hỗ trợ':'Mẹ nhờ con xem giúp trước khi chuyển tiền',box);
 const c=d.ai_card;const lvl=c?.risk||d.risk_level;
 if(lvl)node('p',risks[lvl]||lvl,box,'fs-badge '+(['very_suspicious','suspicious'].includes(lvl)?'tone-danger':'tone-warning'));
 if(c){
  if(c.summary)node('p',c.summary,box);
  if((c.signals||[]).length){node('p','Dấu hiệu:',box,'fs-task__title');const ul=node('ul','',box,'sig-list');for(const s of c.signals)node('li',s,ul)}
  if((c.timeline||[]).length){node('p','Dòng thời gian:',box,'fs-task__title');const ol=node('ol','',box,'tl');for(const t of c.timeline)node('p',t,node('li','',ol),'tl-text')}
  if((c.missing||[]).length){node('p','Còn thiếu:',box,'fs-task__title');const ul=node('ul','',box,'sig-list');for(const s of c.missing)node('li',s,ul)}
  node('p',c.label,box,'ai-label');
 }else node('p','Mẹ chưa chạy phân tích AI cho hồ sơ này.',box,'muted');
 if(d.scope==='full'){if(d.amount_vnd!=null)node('p','Số tiền khai báo: '+Number(d.amount_vnd).toLocaleString('vi-VN')+'đ',box);if(d.title)node('p','Hồ sơ: '+d.title,box,'muted')}
 node('p','Phạm vi: '+(d.scope==='full'?'Đầy đủ':'Tóm tắt')+'. Con chỉ xem được phần mẹ chia sẻ, không xem ảnh và không có quyền với tài khoản của mẹ.',box,'muted');
 box.hidden=false;
}
bind('viewShared',shared);
bind('close',async()=>{if(!confirm('Đóng hồ sơ này?'))return 'Đã hủy thao tác.';await api(path()+'/close','POST');await load(current.case_id);await list()});
bind('delete',async()=>{if(!confirm('Xóa hồ sơ này và dữ liệu liên quan?'))return 'Đã hủy thao tác.';await api(path(),'DELETE');current=null;record=null;$('casePanel').hidden=true;clear('result');clear('inviteData');await list();return 'Đã xóa hồ sơ.'});

// ---------- Khởi động ----------
(function init(){
 const q=new URLSearchParams(location.search);
 if(q.get('invite')){
  pendingInvite={token:q.get('invite'),code:q.get('code')||'',case:q.get('case')||''};
  history.replaceState(null,'',location.pathname);   // không để token nằm trên thanh địa chỉ
  $('email').value='helper@example.com';$('inviteHint').hidden=false;
  requestedView='helper';showView('login');
 }else showView('home');
 warmUp();
})();
