// Site assistant. Uses /api/chat when the AI is on. Otherwise it answers from the site's own FAQ and price list.
(function () {
  var RMM = window.RMM || {}, PREVIEW = document.body.getAttribute('data-preview') === '1', calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  var live = null, QA = null, log = [], busy = false, opener = null;
  try { log = JSON.parse(sessionStorage.getItem('rmm-chat') || '[]').filter(function (m) { return m && typeof m.content === 'string'; }); } catch (e) { log = []; }

  var fab = el('button', 'fab'); fab.type = 'button'; fab.setAttribute('aria-expanded', 'false'); fab.setAttribute('aria-controls', 'chat');
  var fi = new Image(22, 22); fi.src = RMM.mark; fi.alt = ''; fab.append(fi, el('span', '', 'Ask us'));
  var box = el('section', 'chat'); box.id = 'chat'; box.hidden = true; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'Website assistant');
  var top = el('div', 'chat-top'), tt = el('div'), sub = el('span', '', 'Quick answers from our site'); tt.append(el('b', '', 'Ask Revolving Mind'), sub);
  var x = el('button', 'chat-x', 'Close'); x.type = 'button'; top.append(tt, x);
  var out = el('div', 'chat-log'); out.setAttribute('role', 'log'); out.setAttribute('aria-live', 'polite');
  var chips = el('div', 'chat-chips');
  var form = el('form', 'chat-form'), lab = el('label', 'sr', 'Your question'), inp = document.createElement('input'), send = el('button', 'btn btn-gold', 'Send');
  inp.id = 'chat-in'; lab.htmlFor = 'chat-in'; inp.placeholder = 'Ask about prices, timelines, services'; inp.maxLength = 800; inp.autocomplete = 'off'; send.type = 'submit'; form.append(lab, inp, send);
  var foot = el('div', 'chat-foot'), human = el('button', '', 'Talk to a person'); human.type = 'button'; var fine = el('span', '', 'Please don\'t share sensitive information.'); foot.append(human, fine);
  box.append(top, out, chips, form, foot); document.body.append(fab, box);

  function save() { try { sessionStorage.setItem('rmm-chat', JSON.stringify(log.slice(-20))); } catch (e) {} }
  // Page paths such as /pricing become links. Everything else stays plain text.
  var PATHS = { '/pricing': 1, '/plan-builder': 1, '/website-grader': 1, '/client-portal-demo': 1, '/contact': 1, '/services': 1, '/athletes': 1, '/investments': 1, '/how-it-works': 1, '/website-design': 1, '/ux-design': 1, '/crm-automation': 1, '/client-portals': 1, '/ai-assistants': 1, '/digital-strategy': 1, '/seo-ads-social': 1, '/brand-design': 1, '/print-design': 1 };
  function bubble(role, text) {
    var p = el('p', role === 'user' ? 'me' : 'them');
    text.split(/(\/[a-z][a-z-]+)/).forEach(function (t) { if (role !== 'user' && PATHS[t]) { var a = el('a', '', t.slice(1).replace(/-/g, ' ')); a.href = PREVIEW ? t.slice(1) + '.html' : t; p.append(a); } else p.append(document.createTextNode(t)); });
    out.append(p); out.scrollTop = out.scrollHeight; return p;
  }
  function suggest(list) { chips.replaceChildren(); list.forEach(function (t) { var b = el('button', '', t); b.type = 'button'; b.addEventListener('click', function () { ask(t); }); chips.append(b); }); }

  // ---- built-in answers
  var STOP = ' a an and are at be can do does for from get have how i in is it me my of on or our the to us we what when which who will with you your much many long should need want tell about please there'.split(' ');
  function toks(s) { return (s.toLowerCase().replace(/web ?site|web ?page/g, 'website').replace(/chat ?bot|receptionist/g, 'assistant').match(/[a-z0-9]+/g) || []).map(function (w) { return w.replace(/(ing|es|s)$/, function (m, a, i) { return i > 3 ? '' : m; }); }).filter(function (w) { return w.length > 1 && STOP.indexOf(w) < 0; }); }
  async function quick(q) {
    if (!QA) QA = await fetch(RMM.qa).then(function (r) { return r.json(); }).catch(function () { return []; });
    var l = q.toLowerCase();
    if (/^(hi|hello|hey|hola|good (morning|afternoon|evening))\b/.test(l)) return 'Hi! Ask me about prices, timelines, or which package fits.';
    if (/which (package|plan|one)|right for me|not sure|where.*start|recommend/.test(l)) return "It depends on what you need to fix. Our /plan-builder shows your package, price, and timeline after a few questions. If you're still not sure, a Customer Journey Roadmap is " + '$997' + ' and is credited toward any build within 60 days.';
    if (/athlete|nil\b|endorse/.test(l)) return 'We work with high school, college, and professional athletes on branding, NIL and endorsement deals, media training, and appearances. See /athletes, or tell our team about your sport on /contact.';
    if (/invest/.test(l)) return 'Revolving Mind Investments makes long-term investments in small businesses with up to $2 million in annual earnings. That\'s general information, not an offer. See /investments.';
    if (/phone number|email|contact|call you|talk to|human|person|book/.test(l)) return 'You can book a free 30-minute strategy call on /contact, or email info@revolvingmindmedia.com. We reply within one business day.';
    if (/ai assistant work|assistant work for/.test(l)) return "We load it with your services, prices, and common questions, set what it can and can't answer, and connect it to your calendar and team. It answers, qualifies, books, and hands off to a person when it should. It's $1,497 plus $197 a month. See /ai-assistants.";
    if (/portal/.test(l)) return 'Client portals start at $7,500 and take 6 to 10 weeks. You can click through a sample at /client-portal-demo.';
    if (/grade|score|audit my/.test(l)) return 'Our free /website-grader scores your site for speed, Google, and AI search in about 20 seconds.';
    if (!/how (soon|long)|guarantee/.test(l) && /\bseo\b|\bads?\b|social media|google|rank/.test(l)) return 'Yes. Search, ads, social, email, and reviews are part of our monthly plans, from $1,497 a month for Growth. Search and AI search setup is included with every website. See /seo-ads-social.';
    if (/\bcrm\b|automat|follow.?up/.test(l) && !/which crm|sound/.test(l)) return 'Yes. A CRM & Automation Build-out is $2,497 and takes 2 to 3 weeks. It covers setup or migration, lead routing, follow-up, and training. See /crm-automation.';
    if (/print|business card|brochure|flyer|sign(s|age)\b/.test(l)) return 'Print starts at $197 per piece and usually takes 3 to 5 business days, designed and delivered. See /print-design.';
    var t = toks(q), best = null, top = 0;
    QA.forEach(function (x) { var k = toks(x.q), a = toks(x.a), s = 0; t.forEach(function (w) { if (k.indexOf(w) > -1) s += 2; else if (a.indexOf(w) > -1) s += 0.5; }); s = s / (t.length * 2 || 1) + s / (k.length * 6 || 1); if (s > top) { top = s; best = x; } });
    return best && top >= 0.55 ? best.a : "I don't have a good answer for that one. Our team does: use Talk to a person below, or book a free call on /contact.";
  }

  async function ask(q) {
    q = q.trim(); if (!q || busy) return; busy = true; send.disabled = true; inp.value = ''; chips.replaceChildren();
    log.push({ role: 'user', content: q }); bubble('user', q); save(); if (window.rmmTrack) rmmTrack('assistant_question');
    var w = el('p', 'them wait'); w.append(el('i'), el('i'), el('i')); w.setAttribute('aria-label', 'Writing a reply'); out.append(w); out.scrollTop = out.scrollHeight;
    var a = null;
    if (live) {
      try {
        var r = await fetch('/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ messages: log.slice(-12) }) });
        if (r.status === 429) a = 'You\'re faster than I am. Give me a minute, or use Talk to a person below.';
        else if (r.ok) a = (await r.json()).reply; else { live = false; label(); }
      } catch (e) {}
    }
    if (!a) a = await quick(q);
    w.remove(); log.push({ role: 'assistant', content: a }); bubble('assistant', a); save(); busy = false; send.disabled = false;
  }
  function label() { sub.textContent = live ? 'AI assistant. It can make mistakes.' : 'Quick answers from our site'; }

  // ---- hand-off to a person, using the same contact form the site already has
  function handoff() {
    var old = box.querySelector('.chat-lead'); if (old) { old.querySelector('input').focus(); return; }
    var f = el('form', 'chat-lead'); f.append(el('b', '', 'Leave your details and we\'ll reply within one business day.'));
    [['Name', 'name', 'name', 'text'], ['Email', 'email', 'email', 'email']].forEach(function (d) { var l = el('label', '', d[0]), i = document.createElement('input'); i.name = d[1]; i.autocomplete = d[2]; i.type = d[3]; i.id = 'cl-' + d[1]; i.required = true; l.append(i); f.append(l); });
    f.noValidate = true; var b = el('button', 'btn btn-gold', 'Send'), m = el('p', 'note'); b.type = 'submit'; m.setAttribute('role', 'status'); f.append(el('p', 'note', 'We\'ll include this chat so you don\'t have to repeat yourself.'), b, m); out.append(f); out.scrollTop = out.scrollHeight; f.elements.name.focus();
    f.addEventListener('submit', async function (e) {
      e.preventDefault(); var n = f.elements.name.value.trim(), em = f.elements.email.value.trim();
      if (!n || !/^\S+@\S+\.\S+$/.test(em)) { m.textContent = 'Add your name and a valid email so we can reply.'; return; }
      if (PREVIEW) { m.textContent = 'Preview only. On the live site this goes to your inbox with the chat attached.'; return; }
      b.disabled = true; m.textContent = 'Sending...';
      var t = 'Sent from the website assistant.\n\n' + log.map(function (x) { return (x.role === 'user' ? 'Visitor: ' : 'Assistant: ') + x.content; }).join('\n');
      try { var r = await fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams({ 'form-name': 'contact', inquiry_type: 'Not sure yet', name: n, email: em, message: t.slice(0, 5000) }).toString() }); if (!r.ok) throw 0; f.replaceChildren(el('b', '', 'Thanks, ' + n.split(' ')[0] + '. We\'ll be in touch within one business day.')); if (window.rmmTrack) rmmTrack('generate_lead', { form: 'assistant' }); }
      catch (_) { m.textContent = "That didn't go through. Email info@revolvingmindmedia.com."; b.disabled = false; }
    });
  }

  function open(q) {
    opener = document.activeElement; box.hidden = false; fab.setAttribute('aria-expanded', 'true'); document.body.classList.add('chat-on');
    if (!out.childNodes.length) {
      bubble('assistant', 'Hi! Ask me about prices, timelines, or which package fits your business.'); log.forEach(function (m) { bubble(m.role, m.content); });
      if (!log.length) suggest(['How much is a website?', 'Which package is right for me?', 'How long does it take?']);
    }
    if (live === null) { live = false; if (!PREVIEW) fetch('/api/chat').then(function (r) { return r.json(); }).then(function (d) { live = !!d.live; label(); if (q) ask(q); }).catch(function () { if (q) ask(q); }); else if (q) ask(q); }
    else if (q) ask(q);
    label(); if (matchMedia('(min-width: 700px)').matches) inp.focus(); else x.focus();
  }
  function close() { box.hidden = true; fab.setAttribute('aria-expanded', 'false'); document.body.classList.remove('chat-on'); (opener && opener.isConnected && opener !== document.body ? opener : fab).focus(); }
  fab.addEventListener('click', function () { box.hidden ? open() : close(); }); x.addEventListener('click', close); human.addEventListener('click', handoff);
  box.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
  form.addEventListener('submit', function (e) { e.preventDefault(); ask(inp.value); });
  document.addEventListener('click', function (e) { var b = e.target.closest('[data-chat]'); if (b) { e.preventDefault(); open(b.dataset.chat); } });
})();
