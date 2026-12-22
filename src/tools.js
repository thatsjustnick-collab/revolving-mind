// Tracking, scroll reveal, plan builder, website grader, and client portal demo.
(function () {
  var RMM = window.RMM || {}, PREVIEW = document.body.getAttribute('data-preview') === '1';
  var $ = function (id) { return document.getElementById(id); };
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---- Analytics (only when an ID is set, and never against a privacy signal)
  if (RMM.ga && !PREVIEW && !navigator.globalPrivacyControl && navigator.doNotTrack !== '1') {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { dataLayer.push(arguments); };
    gtag('js', new Date());
    gtag('config', RMM.ga, { allow_google_signals: false, allow_ad_personalization_signals: false });
    var g = document.createElement('script'); g.async = true; g.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(RMM.ga); document.head.appendChild(g);
  }
  window.rmmTrack = function (name, data) { if (window.gtag) gtag('event', name, data || {}); };
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a.btn, a.mini, a.strip, a.try-card');
    if (a) rmmTrack('cta_click', { label: a.textContent.trim().slice(0, 60), to: a.getAttribute('href') });
  });

  // ---- Reveal sections as they scroll in. Content is visible without this script.
  if (!calm && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (list) { list.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    document.querySelectorAll('.sec-head, .try-grid > *, .sgrid > *, .minis > *, .why > *, .quotes > *, .steps-row > li, .prices > *').forEach(function (n) {
      if (n.getBoundingClientRect().top > innerHeight) { n.style.setProperty('--d', Math.min([].indexOf.call(n.parentNode.children, n), 5) * 60 + 'ms'); n.classList.add('rv'); io.observe(n); }
    });
  }

  // ---- Plan builder
  var plan = $('plan');
  if (plan) (function () {
    var P = JSON.parse($('plan-data').textContent), usd = function (n) { return '$' + n.toLocaleString('en-US'); };
    var SITE = { small: 'launch-site', mid: 'growth-site', big: 'custom-build' };
    function pick() {
      var need = [].map.call(plan.querySelectorAll('[name=need]:checked'), function (x) { return x.value; });
      var size = plan.querySelector('[name=size]:checked').value, care = plan.querySelector('[name=care]:checked').value;
      var has = function (n) { return need.indexOf(n) > -1; }, ids = [], notes = [];
      $('q-size').hidden = !has('site');
      if (has('unsure')) ids.push('journey-roadmap');
      var site = has('site') ? SITE[size] : null;
      if (has('brand')) ids.push('brand-identity');
      if (site) ids.push(site);
      if (has('follow')) { if (site && site !== 'launch-site') notes.push('CRM setup and automated follow-up are already included in ' + P[site].n + '.'); else ids.push('crm-automation'); }
      if (has('answer')) ids.push('ai-assistant');
      if (has('portal')) ids.push('client-portal');
      if (has('found') && care !== 'growth-plan' && care !== 'full-engine') notes.push(site ? 'Search and AI search setup is included with your website. Ongoing work to get found is part of the Growth plan.' : 'Getting found online is ongoing work. Choose "Bring in steady leads" to add the Growth plan.');
      if (care !== 'none') ids.push(care);
      return { ids: ids, notes: notes, site: site, care: care };
    }
    function draw() {
      var r = pick(), once = 0, mo = 0, from = false, lo = 0, hi = 0, lines = $('q-lines'), tot = $('q-tot'), names = [];
      lines.textContent = ''; tot.textContent = '';
      r.ids.forEach(function (id) {
        var i = P[id], row = el('div', 'q-row'), n = el('div');
        n.append(el('b', '', i.n), el('span', '', (i.e.indexOf('Starts') === 0 ? '' : 'About ') + i.e));
        row.append(n, el('strong', '', (i.f ? 'from ' : '') + usd(i.p) + i.u + (i.x ? ' ' + i.x : ''))); lines.append(row); names.push(i.n);
        if (i.u === '/mo') mo += i.p; else once += i.p;
        if (id === 'ai-assistant') mo += 197;
        if (i.f) from = true;
        if (i.w) { lo = Math.max(lo, i.w[0]); hi = Math.max(hi, i.w[1]); }
      });
      var off = r.site && (r.care === 'growth-plan' || r.care === 'full-engine') ? Math.round(P[r.site].p * 0.1) : 0;
      if (off) { var d = el('div', 'q-row save'); d.append(el('div', '', '10% off your website with a monthly plan'), el('strong', '', '-' + usd(off))); lines.append(d); once -= off; }
      r.notes.forEach(function (t) { lines.append(el('p', 'q-note', t)); });
      var go = $('q-go');
      if (!r.ids.length) { lines.append(el('p', 'q-note', 'Choose something on the left and your plan appears here.')); go.hidden = true; return; }
      go.hidden = false;
      var add = function (k, v) { var x = el('div'); x.append(el('span', '', k), el('b', '', v)); tot.append(x); };
      if (once) add('One-time', (from ? 'from ' : '') + usd(once));
      if (mo) add('Monthly', usd(mo) + '/mo');
      if (hi) add('Timeline', 'About ' + (lo === hi ? lo : lo + ' to ' + hi) + ' weeks');
      var note = 'I used the plan builder. My plan: ' + names.join(', ') + '.' + (once ? ' One-time: ' + (from ? 'from ' : '') + usd(once) + '.' : '') + (mo ? ' Monthly: ' + usd(mo) + '.' : '');
      go.href = RMM.contact + '?package=' + encodeURIComponent(names.length ? P[r.site || r.ids[0]].n : '') + '&note=' + encodeURIComponent(note);
    }
    plan.addEventListener('change', function () { draw(); rmmTrack('plan_change'); });
    plan.addEventListener('submit', function (e) { e.preventDefault(); });
    draw();
  })();

  // ---- Website grader
  var gf = $('grade');
  var qg = $('qg');
  if (qg) qg.addEventListener('submit', function (e) { e.preventDefault(); var v = $('qg-url').value.trim(); if (!v) { $('qg-url').focus(); return; } location.href = RMM.grader + '?url=' + encodeURIComponent(v); });
  var SAMPLE = { host: 'a small business site', overall: 61, cats: { speed: 75, seo: 71, ai: 38 }, top: ['Business details for machines', 'Search description', 'Questions answered'], checks: [
    { cat: 'speed', name: 'Server response', status: 'part', detail: 'The server answered in 0.9 seconds.', fix: 'Faster hosting or page caching gets the first response under 0.6 seconds.' },
    { cat: 'speed', name: 'Compression', status: 'pass', detail: "The page is compressed when it's sent.", fix: '' },
    { cat: 'speed', name: 'Scripts', status: 'part', detail: 'The page loads 19 script files.', fix: 'Remove plugins and trackers you no longer use.' },
    { cat: 'seo', name: 'Secure connection', status: 'pass', detail: 'The site uses HTTPS.', fix: '' },
    { cat: 'seo', name: 'Search description', status: 'fail', detail: 'The page has no search description.', fix: 'Add a 70 to 165 character summary that gives people a reason to click.' },
    { cat: 'seo', name: 'Works on phones', status: 'pass', detail: 'The page is set up for phone screens.', fix: '' },
    { cat: 'ai', name: 'AI assistants allowed', status: 'pass', detail: "The site doesn't block the main AI assistants.", fix: '' },
    { cat: 'ai', name: 'Business details for machines', status: 'fail', detail: 'The page has no labeled business data.', fix: 'Add LocalBusiness schema with your name, services, and location.' },
    { cat: 'ai', name: 'Questions answered', status: 'fail', detail: 'No headings are written as customer questions.', fix: 'Add a short FAQ that answers what customers ask most.' }] };
  if (gf) (function () {
    var msg = $('g-msg'), btn = gf.querySelector('button'), CAT = { speed: 'Speed signals', seo: 'Google search', ai: 'AI search' }, WORD = { pass: 'Good', part: 'Could be better', fail: 'Needs work' };
    var tone = function (n) { return n >= 80 ? 'hi' : n >= 55 ? 'mid' : 'lo'; };
    function dial(n, label) { var d = el('div', 'dial ' + tone(n)); d.style.setProperty('--v', n); d.append(el('b', '', n)); d.setAttribute('role', 'img'); d.setAttribute('aria-label', label + ': ' + n + ' out of 100'); return d; }
    function show(r, sample) {
      $('g-out').hidden = false; $('g-score').replaceChildren(dial(r.overall, 'Overall score'));
      $('g-title').textContent = (sample ? 'Sample: ' : '') + r.host + ' scored ' + r.overall + ' out of 100';
      $('g-sum').textContent = r.top.length ? 'Start with ' + r.top.map(function (t) { return t.toLowerCase().replace(/\bai\b/g, 'AI'); }).join(', ').replace(/, ([^,]*)$/, ', and $1') + '.' : 'The basics are in great shape. Nice work.';
      $('g-cats').replaceChildren(); $('g-list').replaceChildren();
      ['speed', 'seo', 'ai'].forEach(function (c) {
        var k = el('div', 'g-cat'); k.append(dial(r.cats[c], CAT[c]), el('b', '', CAT[c])); $('g-cats').append(k);
        var s = el('section'); s.append(el('h3', '', CAT[c]));
        r.checks.filter(function (x) { return x.cat === c; }).sort(function (a, b) { return (b.impact || 0) - (a.impact || 0); }).forEach(function (x) {
          var li = el('div', 'g-item ' + x.status), t = el('p', 'g-name'); t.append(el('b', '', x.name), el('span', '', WORD[x.status]));
          li.append(t, el('p', '', x.detail)); if (x.fix) li.append(el('p', 'g-fix', x.fix)); s.append(li);
        });
        $('g-list').append(s);
      });
      $('g-site').value = r.host;
      $('g-title').focus({ preventScroll: true }); $('g-out').scrollIntoView({ behavior: calm ? 'auto' : 'smooth' });
    }
    async function run() {
      var v = $('g-url').value.trim();
      if (!v) { msg.textContent = 'Enter a website address first.'; $('g-url').focus(); return; }
      if (PREVIEW) { msg.textContent = 'Preview: this is a sample result. The live grader checks real websites once the site is published.'; show(SAMPLE, true); return; }
      btn.disabled = true; msg.textContent = 'Checking ' + v + '. This can take up to 20 seconds.';
      try {
        var r = await fetch('/api/grade', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url: v }) });
        if (r.status === 429) throw new Error('That was a lot of checks. Wait a minute and try again.');
        var d = await r.json().catch(function () { return {}; });
        if (!r.ok) throw new Error(d.error || 'The grader is taking a break. Try again in a minute.');
        msg.textContent = ''; show(d); rmmTrack('website_graded', { score: d.overall });
      } catch (e) { msg.textContent = e instanceof TypeError ? "We couldn't connect. Check your internet and try again." : e.message; }
      btn.disabled = false;
    }
    gf.addEventListener('submit', function (e) { e.preventDefault(); run(); });
    var u = new URLSearchParams(location.search).get('url'); if (u) { $('g-url').value = u.slice(0, 300); run(); }
    var gm = $('g-mail');
    gm.addEventListener('submit', async function (e) {
      e.preventDefault(); var m = $('g-mmsg'), em = $('g-em').value.trim(), b = gm.querySelector('button');
      if (!/^\S+@\S+\.\S+$/.test(em)) { m.textContent = 'Enter a valid email address.'; $('g-em').focus(); return; }
      if (PREVIEW) { m.textContent = 'Preview only. On the live site, the report would go to ' + em + '.'; return; }
      b.disabled = true; m.textContent = 'Sending...';
      try { var r = await fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(new FormData(gm)).toString() }); if (!r.ok) throw 0; m.textContent = 'Your report is on its way to ' + em + '.'; rmmTrack('generate_lead', { form: 'grader' }); }
      catch (_) { m.textContent = "That didn't go through. Try again in a minute."; b.disabled = false; }
    });
  })();

  // ---- Client portal demo
  var body = $('p-body');
  if (body) (function () {
    var S = { approved: false, paid: false, tasks: [['Send your logo files', true], ['Review the homepage design', false], ['Confirm your launch date', false]], chat: [['them', 'Hi! The homepage design is ready for you to review. It\'s in Files.'], ['me', 'Great, looking now.']] };
    var tabs = [].slice.call(document.querySelectorAll('.p-tabs button')), now = 'home';
    function btn(text, fn, cls) { var b = el('button', cls || 'p-btn', text); b.type = 'button'; b.addEventListener('click', fn); return b; }
    function pct() { return 40 + (S.approved ? 20 : 0) + S.tasks.filter(function (t) { return t[1]; }).length * 10; }
    var V = {
      home: function () {
        var h = el('h2', '', 'Good to see you, Jordan'), bar = el('div', 'p-bar'), i = el('i'); i.style.width = Math.min(pct(), 100) + '%'; bar.append(i); bar.setAttribute('role', 'img'); bar.setAttribute('aria-label', 'Project ' + pct() + ' percent complete');
        var c = el('div', 'p-card'); c.append(el('b', '', 'New website: ' + pct() + '% complete'), bar, el('p', '', S.approved ? 'Next up: building your approved design.' : 'Waiting on you: approve the homepage design.'));
        if (!S.approved) c.append(btn('Review the design', function () { go('files'); }));
        var t = el('div', 'p-card'); t.append(el('b', '', 'Your to-do list'));
        S.tasks.forEach(function (x, n) { var l = el('label', 'p-check'), k = document.createElement('input'); k.type = 'checkbox'; k.checked = x[1]; k.id = 'ptask' + n; k.addEventListener('change', function () { x[1] = k.checked; draw(); $('ptask' + n).focus(); }); l.append(k, el('span', '', x[0])); t.append(l); });
        var m = el('div', 'p-card'); m.append(el('b', '', 'Invoice 1042'), el('p', '', S.paid ? 'Paid. Thank you!' : '$2,498 due Friday')); if (!S.paid) m.append(btn('View invoice', function () { go('bills'); }));
        var g = el('div', 'p-grid'); g.append(c, t, m); return [h, g];
      },
      files: function () {
        var w = el('div', 'p-file'), art = el('div', 'p-art'); art.append(el('i'), el('i'), el('i')); art.setAttribute('role', 'img'); art.setAttribute('aria-label', 'Thumbnail of a homepage design');
        var d = el('div'); d.append(el('b', '', 'Homepage design, version 2'), el('p', '', S.approved ? 'You approved this design.' : 'Ready for your review'));
        if (S.approved) d.append(btn('Undo approval', function () { S.approved = false; S.tasks[1][1] = false; draw(); }, 'p-btn line')); else d.append(btn('Approve design', function () { S.approved = true; S.tasks[1][1] = true; draw(); }), btn('Ask for a change', function () { go('chat'); }, 'p-btn line'));
        w.append(art, d); var l = el('div', 'p-list');
        [['Signed proposal.pdf', 'Nov 30'], ['Site map.pdf', 'Dec 4'], ['Photo selects.zip', 'Dec 9']].forEach(function (f) { var r = el('div'); r.append(el('span', '', f[0]), el('span', '', f[1])); l.append(r); });
        return [el('h2', '', 'Files'), w, l];
      },
      bills: function () {
        var l = el('div', 'p-list bills');
        [['Invoice 1042', 'Final payment', '$2,498', S.paid], ['Invoice 1031', 'Deposit', '$2,499', true]].forEach(function (f, n) {
          var r = el('div'), a = el('span'); a.append(el('b', '', f[0]), document.createTextNode(' ' + f[1])); r.append(a, el('span', '', f[2]));
          if (f[3]) r.append(el('span', 'p-tag', 'Paid')); else r.append(btn('Pay now', function () { S.paid = true; draw(); })); l.append(r);
        });
        return [el('h2', '', 'Invoices'), l, el('p', 'p-hint', S.paid ? 'Marked as paid in this demo. No money moved.' : 'A real portal takes cards and bank payments securely. This button only changes the demo.')];
      },
      chat: function () {
        var l = el('div', 'p-chat'); l.setAttribute('role', 'log'); S.chat.forEach(function (m) { l.append(el('p', m[0], m[1])); });
        var f = el('form', 'p-send'), i = document.createElement('input'), lab = el('label', 'sr', 'Message'); i.id = 'p-msg'; lab.htmlFor = 'p-msg'; i.placeholder = 'Write a message'; i.maxLength = 300; i.autocomplete = 'off'; var b = el('button', 'p-btn', 'Send'); b.type = 'submit'; f.append(lab, i, b);
        f.addEventListener('submit', function (e) { e.preventDefault(); var t = i.value.trim(); if (!t) return; S.chat.push(['me', t]); draw(); $('p-msg').focus(); setTimeout(function () { S.chat.push(['them', "Got it! I'll take a look and reply here. (This is an automatic demo reply.)"]); if (now === 'chat') { var typed = $('p-msg').value; draw(); $('p-msg').value = typed; $('p-msg').focus(); } }, 900); });
        return [el('h2', '', 'Messages'), l, f];
      }
    };
    function draw() { body.replaceChildren.apply(body, V[now]()); var c = body.querySelector('.p-chat'); if (c) c.scrollTop = c.scrollHeight; }
    function go(t) { now = t; tabs.forEach(function (b) { var on = b.dataset.tab === t; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1; if (on) body.setAttribute('aria-labelledby', b.id); }); draw(); rmmTrack('portal_demo', { tab: t }); }
    tabs.forEach(function (b, n) { b.addEventListener('click', function () { go(b.dataset.tab); }); b.addEventListener('keydown', function (e) { var d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (!d) return; e.preventDefault(); var x = tabs[(n + d + tabs.length) % tabs.length]; go(x.dataset.tab); x.focus(); }); });
    go('home');
  })();
})();
