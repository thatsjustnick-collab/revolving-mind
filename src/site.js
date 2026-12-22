(function(){
  var PREVIEW = document.body.getAttribute('data-preview') === '1';

  // Mobile menu
  var mb = document.querySelector('.menu-btn'), menu = document.getElementById('menu');
  if (mb && menu) mb.addEventListener('click', function(){
    var open = menu.classList.toggle('open');
    mb.setAttribute('aria-expanded', open ? 'true' : 'false');
    mb.textContent = open ? 'Close' : 'Menu';
  });

  // Copy buttons
  function sel(el){var r=document.createRange();r.selectNodeContents(el);var s=getSelection();s.removeAllRanges();s.addRange(r)}
  document.querySelectorAll('.copy').forEach(function(b){
    b.addEventListener('click', function(){
      var el=document.getElementById(b.dataset.copy);
      try{navigator.clipboard.writeText(el.textContent).then(function(){b.textContent='Copied';setTimeout(function(){b.textContent='Copy'},1600)},function(){sel(el)})}catch(e){sel(el)}
    });
  });

  // Contact form: prefill from links like contact?type=Athlete&package=Growth%20Site
  var f = document.getElementById('f');
  if (!f) return;
  var pd = document.getElementById('pd');
  if (pd) { var d = new Date(); pd.min = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
  try {
    var q = new URLSearchParams(location.search);
    var t = q.get('type'), pk = q.get('package'), nt = q.get('note');
    if (nt && f.elements.message && !f.elements.message.value) f.elements.message.value = nt.slice(0, 900);
    if (t) f.querySelectorAll('input[name="inquiry_type"]').forEach(function(r){ if (r.value.toLowerCase() === t.toLowerCase()) r.checked = true; });
    if (pk) { var ps = document.getElementById('pk'); if (ps) { for (var i=0;i<ps.options.length;i++){ if (ps.options[i].value === pk) ps.selectedIndex = i; } } }
  } catch(e){}

  f.addEventListener('submit', async function(ev){
    ev.preventDefault();
    var msg=document.getElementById('msg'), btn=f.querySelector('button[type=submit]');
    var n=f.elements.name.value.trim(), e=f.elements.email.value.trim();
    if(!n || !/^\S+@\S+\.\S+$/.test(e)){ msg.textContent='Add your name and a valid email so we can reply.'; return; }
    if (PREVIEW){ msg.textContent='Preview only. On the live site, '+n.split(' ')[0]+' would get a confirmation email at '+e+'.'; return; }
    btn.disabled=true; msg.textContent='Sending...';
    try{
      var r=await fetch('/',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams(new FormData(f)).toString()});
      if(!r.ok) throw 0;
      if (window.rmmTrack) rmmTrack('generate_lead', { form: 'contact' });
      location.href = f.getAttribute('action');
    }catch(_){ msg.textContent="That didn't go through. Email us at info@revolvingmindmedia.com."; btn.disabled=false; }
  });
})();
