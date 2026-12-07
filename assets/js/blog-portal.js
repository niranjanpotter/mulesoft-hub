// MuleSoft Hub Engineering Blog Portal — Search, Filters, Theme, Flow Animator, ARIA Tabs & Checklists
(function () {
  var THEME_KEY = 'mulesoft_blog_theme';

  function applyTheme(theme) {
    var t = theme === 'dark' ? 'dark' : 'light';
    if (document.documentElement.getAttribute('data-theme') !== t) {
      document.documentElement.setAttribute('data-theme', t);
    }
    var btn = document.getElementById('theme-toggle-btn');
    if (btn) {
      var expectedPressed = t === 'dark' ? 'true' : 'false';
      if (btn.getAttribute('aria-pressed') !== expectedPressed) {
        btn.setAttribute('aria-pressed', expectedPressed);
      }
      var lbl = btn.querySelector('.btn-txt');
      var expectedText = t === 'dark' ? 'Light' : 'Dark';
      if (lbl) { if (lbl.textContent !== expectedText) lbl.textContent = expectedText; } else if (btn.textContent !== expectedText) { btn.textContent = expectedText; }
    }
    try { localStorage.setItem(THEME_KEY, t); } catch (e) {}
  }

  function initTheme() {
    var saved = 'light';
    try { saved = localStorage.getItem(THEME_KEY) || 'light'; } catch (e) {}
    if (saved === 'dark' || document.documentElement.getAttribute('data-theme') !== saved) {
      applyTheme(saved);
    }
    var btn = document.getElementById('theme-toggle-btn');
    if (btn) {
      btn.addEventListener('click', function () {
        var cur = document.documentElement.getAttribute('data-theme');
        applyTheme(cur === 'dark' ? 'light' : 'dark');
      });
    }
  }

  function initSearchAndFilters() {
    var topInput = document.getElementById('portal-global-search');
    var heroInput = document.getElementById('blog-search');
    var cards = null;
    function getCards() {
      if (!cards) cards = Array.prototype.slice.call(document.querySelectorAll('.post-card'));
      return cards;
    }
    var pills = Array.prototype.slice.call(document.querySelectorAll('.filter-pill'));
    var countEl = document.getElementById('portal-result-count');
    var emptyEl = document.getElementById('portal-empty-state');
    var isHome = !!(heroInput || pills.length);

    function tokensMatch(haystack, query) {
      var q = (query || '').toLowerCase().trim();
      if (!q) return true;
      var parts = q.split(/\s+/);
      for (var i = 0; i < parts.length; i++) {
        if (parts[i] && haystack.indexOf(parts[i]) === -1) return false;
      }
      return true;
    }

    // Instant autocomplete dropdown for topbar #portal-global-search on ALL pages (home + 47 guides)
    if (topInput) {
      var wrap = topInput.closest('.portal-topbar-search') || topInput.parentElement;
      if (wrap) {
        if (getComputedStyle(wrap).position === 'static') wrap.style.position = 'relative';
        if (!document.getElementById('portal-search-dd-style')) {
          var st = document.createElement('style');
          st.id = 'portal-search-dd-style';
          st.textContent =
            '.portal-search-dd{position:absolute;top:calc(100% + 6px);left:0;right:0;min-width:300px;max-height:420px;overflow-y:auto;background:var(--surface,#0f172a);color:var(--text,#f8fafc);border:1px solid rgba(56,189,248,0.35);border-radius:12px;box-shadow:0 18px 44px rgba(2,6,23,0.42);z-index:9999;padding:6px;display:none;}' +
            'html[data-theme="light"] .portal-search-dd{background:#ffffff;color:#0f172a;border-color:#cbd5e1;box-shadow:0 16px 38px rgba(15,23,42,0.16);}' +
            '.portal-search-dd.open{display:block;}' +
            '.portal-search-dd-item{display:block;padding:9px 11px;border-radius:8px;text-decoration:none;color:inherit;border:1px solid transparent;}' +
            '.portal-search-dd-item:hover,.portal-search-dd-item.active{background:rgba(14,165,233,0.14);border-color:rgba(56,189,248,0.35);}' +
            '.portal-search-dd-title{font-weight:700;font-size:0.86rem;line-height:1.3;display:block;margin-bottom:2px;}' +
            '.portal-search-dd-meta{font-size:0.74rem;opacity:0.78;display:flex;gap:8px;align-items:center;}' +
            '.portal-search-dd-cat{color:#0284c7;font-weight:700;}html[data-theme="dark"] .portal-search-dd-cat{color:#38bdf8;}' +
            '.portal-search-dd-empty{padding:12px;font-size:0.83rem;opacity:0.78;text-align:center;}' +
            '.portal-search-dd-foot{padding:7px 10px 4px;font-size:0.73rem;opacity:0.7;border-top:1px solid rgba(148,163,184,0.2);margin-top:4px;display:flex;justify-content:space-between;}';
          document.head.appendChild(st);
        }
        var dd = document.createElement('div');
        dd.className = 'portal-search-dd';
        dd.setAttribute('role', 'listbox');
        dd.setAttribute('aria-label', 'Matching MuleSoft guides');
        wrap.appendChild(dd);

        var indexCache = null;
        var indexPromise = null;
        var activeIdx = -1;

        function loadGuideIndex() {
          if (indexCache) return Promise.resolve(indexCache);
          if (isHome) {
            indexCache = getCards().map(function (c) {
              var h3 = c.querySelector('h3');
              var p = c.querySelector('p');
              var cat = c.querySelector('.cat-pill');
              return {
                t: h3 ? h3.textContent.trim() : (c.getAttribute('data-slug') || ''),
                u: c.getAttribute('href') || '/',
                d: p ? p.textContent.trim() : '',
                c: cat ? cat.textContent.trim() : 'MuleSoft Guide',
                hay: (c.textContent + ' ' + (c.getAttribute('data-slug') || '')).toLowerCase()
              };
            });
            return Promise.resolve(indexCache);
          }
          if (!indexPromise) {
            indexPromise = fetch('/assets/data/guides-index.json')
              .then(function (r) { return r.ok ? r.json() : []; })
              .then(function (arr) {
                indexCache = (arr || []).map(function (it) {
                  return {
                    t: it.t || '',
                    u: it.u || '/',
                    d: it.d || '',
                    c: it.c || 'MuleSoft Guide',
                    hay: ((it.t || '') + ' ' + (it.d || '') + ' ' + (it.c || '') + ' ' + (it.s || '')).toLowerCase()
                  };
                });
                return indexCache;
              })
              .catch(function () { return []; });
          }
          return indexPromise;
        }

        function closeDd() {
          dd.classList.remove('open');
          activeIdx = -1;
        }

        function escHtml(s) {
          return String(s).replace(/[&<>"']/g, function (ch) {
            return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[ch];
          });
        }

        function renderDd(query) {
          var q = (query || '').trim();
          if (!q) { closeDd(); return; }
          loadGuideIndex().then(function (items) {
            if ((topInput.value || '').trim() !== q) return;
            var matches = items.filter(function (it) { return tokensMatch(it.hay, q); });
            activeIdx = -1;
            if (!matches.length) {
              dd.innerHTML = '<div class="portal-search-dd-empty">No guides matched &ldquo;' + escHtml(q) + '&rdquo;. Try Kafka, Splunk, DataWeave, IDP, or MCP.</div>';
              dd.classList.add('open');
              return;
            }
            var top = matches.slice(0, 8);
            var html = top.map(function (it, idx) {
              return '<a class="portal-search-dd-item" role="option" data-idx="' + idx + '" href="' + escHtml(it.u) + '">' +
                '<span class="portal-search-dd-title">' + escHtml(it.t) + '</span>' +
                '<span class="portal-search-dd-meta"><span class="portal-search-dd-cat">' + escHtml(it.c) + '</span><span>' + escHtml((it.d || '').slice(0, 78)) + '</span></span>' +
                '</a>';
            }).join('');
            html += '<div class="portal-search-dd-foot"><span>' + matches.length + ' matching guide' + (matches.length === 1 ? '' : 's') + '</span><span>↑↓ select · Enter open</span></div>';
            dd.innerHTML = html;
            dd.classList.add('open');
          });
        }

        topInput.addEventListener('focus', function () {
          loadGuideIndex();
          if (topInput.value.trim()) renderDd(topInput.value);
        });
        topInput.addEventListener('input', function () { renderDd(topInput.value); });
        topInput.addEventListener('keydown', function (e) {
          var items = dd.querySelectorAll('.portal-search-dd-item');
          if (e.key === 'Escape') { closeDd(); return; }
          if (e.key === 'ArrowDown' && items.length) {
            e.preventDefault();
            activeIdx = (activeIdx + 1) % items.length;
            items.forEach(function (el, i) { el.classList.toggle('active', i === activeIdx); });
            items[activeIdx].scrollIntoView({ block: 'nearest' });
            return;
          }
          if (e.key === 'ArrowUp' && items.length) {
            e.preventDefault();
            activeIdx = (activeIdx - 1 + items.length) % items.length;
            items.forEach(function (el, i) { el.classList.toggle('active', i === activeIdx); });
            items[activeIdx].scrollIntoView({ block: 'nearest' });
            return;
          }
          if (e.key === 'Enter') {
            if (activeIdx >= 0 && items[activeIdx]) {
              e.preventDefault();
              window.location.href = items[activeIdx].getAttribute('href');
              return;
            }
            var val = topInput.value.trim();
            if (!val) return;
            e.preventDefault();
            if (isHome) {
              closeDd();
              var target = document.querySelector('.docs-filter-console') || heroInput || countEl;
              if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            } else {
              var rootUrl = topInput.getAttribute('data-root') || '/';
              window.location.href = rootUrl + '?q=' + encodeURIComponent(val);
            }
          }
        });
        document.addEventListener('click', function (e) {
          if (!wrap.contains(e.target)) closeDd();
        });
      }
    }

    if (!isHome) {
      return;
    }

    var activeCat = 'all';
    var SAVED_KEY = 'mulesoft_saved_guides';
    function getSavedSlugs() {
      try { return JSON.parse(localStorage.getItem(SAVED_KEY) || '[]'); } catch (e) { return []; }
    }
    var savedChip = document.getElementById('filter-saved-chip');
    function updateSavedChipCount() {
      if (!savedChip) return;
      var n = getSavedSlugs().length;
      var lbl = savedChip.querySelector('.btn-txt');
      var nextTxt = 'Saved (' + n + ')';
      if (lbl) { if (lbl.textContent !== nextTxt) lbl.textContent = nextTxt; } else if (n > 0) { savedChip.textContent = nextTxt; }
    }
    if (getSavedSlugs().length > 0) updateSavedChipCount();

    var initialQuery = '';
    try {
      var params = new URLSearchParams(window.location.search);
      var qParam = params.get('q') || '';
      if (qParam) {
        initialQuery = qParam;
        if (topInput) topInput.value = qParam;
        if (heroInput) heroInput.value = qParam;
      }
    } catch (e) {}

    var trackSections = Array.prototype.slice.call(document.querySelectorAll('section')).filter(function (sec) {
      return !!sec.querySelector('.card-grid');
    });

    function filterCards(sourceVal) {
      var list = getCards();
      var q = (sourceVal || '').toLowerCase().trim();
      var savedSlugs = activeCat === 'saved' ? getSavedSlugs() : [];
      var visible = 0;
      list.forEach(function (card) {
        var cats = (card.getAttribute('data-cat') || '').split(/\s+/);
        var slug = card.getAttribute('data-slug') || '';
        var matchCat = activeCat === 'all'
          ? true
          : (activeCat === 'saved' ? savedSlugs.indexOf(slug) !== -1 : cats.indexOf(activeCat) !== -1);
        var hay = (card.textContent + ' ' + slug).toLowerCase();
        var matchQ = tokensMatch(hay, q);
        var show = matchCat && matchQ;
        card.style.display = show ? '' : 'none';
        if (show) visible++;
      });
      trackSections.forEach(function (sec) {
        var secCards = sec.querySelectorAll('.post-card');
        var anyVis = false;
        for (var i = 0; i < secCards.length; i++) {
          if (secCards[i].style.display !== 'none') { anyVis = true; break; }
        }
        sec.style.display = anyVis ? '' : 'none';
      });
      if (countEl) {
        countEl.textContent = 'Showing ' + visible + ' of ' + list.length + ' guides';
      }
      if (emptyEl) {
        emptyEl.hidden = visible > 0;
      }
    }

    function syncInputs(val, origin) {
      if (topInput && origin !== topInput) topInput.value = val;
      if (heroInput && origin !== heroInput) heroInput.value = val;
      filterCards(val);
    }

    if (topInput) topInput.addEventListener('input', function () { syncInputs(topInput.value, topInput); });
    if (heroInput) heroInput.addEventListener('input', function () { syncInputs(heroInput.value, heroInput); });

    if (initialQuery) {
      setTimeout(function () {
        var target = document.querySelector('.docs-filter-console') || heroInput || countEl;
        if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }, 120);
    }

    pills.forEach(function (pill) {
      pill.addEventListener('click', function () {
        activeCat = pill.getAttribute('data-cat') || 'all';
        pills.forEach(function (p) { p.setAttribute('aria-pressed', p === pill ? 'true' : 'false'); });
        filterCards(heroInput ? heroInput.value : (topInput ? topInput.value : ''));
      });
    });

    filterCards(heroInput ? heroInput.value : (topInput ? topInput.value : ''));
  }

  function addCopyButtons() {
    document.querySelectorAll('.post-body pre').forEach(function (pre) {
      if (pre.querySelector('.copy-btn')) return;
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'copy-btn';
      btn.textContent = 'Copy';
      btn.setAttribute('aria-label', 'Copy code snippet to clipboard');
      btn.addEventListener('click', function () {
        var code = pre.querySelector('code');
        var text = (code || pre).innerText;
        var done = function () {
          btn.textContent = 'Copied ✓';
          setTimeout(function () { btn.textContent = 'Copy'; }, 1800);
        };
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(done).catch(function () {});
        }
      });
      pre.appendChild(btn);
    });
  }

  function initTabs() {
    document.querySelectorAll('.setup-tabs-box').forEach(function (box) {
      var tabs = Array.prototype.slice.call(box.querySelectorAll('[role="tab"]'));
      var panels = Array.prototype.slice.call(box.querySelectorAll('[role="tabpanel"]'));

      function activateTab(tab) {
        var targetId = tab.getAttribute('aria-controls');
        tabs.forEach(function (t) {
          var active = t === tab;
          t.setAttribute('aria-selected', active ? 'true' : 'false');
          t.setAttribute('tabindex', active ? '0' : '-1');
        });
        panels.forEach(function (p) {
          p.hidden = p.id !== targetId;
        });
      }

      tabs.forEach(function (tab, idx) {
        tab.addEventListener('click', function () { activateTab(tab); });
        tab.addEventListener('keydown', function (e) {
          var nextIdx = null;
          if (e.key === 'ArrowRight') nextIdx = (idx + 1) % tabs.length;
          else if (e.key === 'ArrowLeft') nextIdx = (idx - 1 + tabs.length) % tabs.length;
          else if (e.key === 'Home') nextIdx = 0;
          else if (e.key === 'End') nextIdx = tabs.length - 1;
          if (nextIdx !== null) {
            e.preventDefault();
            tabs[nextIdx].focus();
            activateTab(tabs[nextIdx]);
          }
        });
      });
    });
  }

  function initFlowSimulators() {
    document.querySelectorAll('.flow-sim').forEach(function (sim) {
      var dataScript = sim.querySelector('.flow-sim-data');
      if (!dataScript) return;
      var flowData;
      try { flowData = JSON.parse(dataScript.textContent); } catch (e) { return; }

      var nodes = Array.prototype.slice.call(sim.querySelectorAll('.flow-node'));
      var dot = sim.querySelector('.flow-pulse-dot');
      var railWrap = sim.querySelector('.flow-rail-wrap');
      var statusEl = sim.querySelector('.flow-sim-status');
      var inspTitle = sim.querySelector('.insp-node-title');
      var inspWhat = sim.querySelector('.insp-node-what');
      var inspCfg = sim.querySelector('.insp-node-config');
      var inspProps = sim.querySelector('.studio-props-tbody');
      var playBtn = sim.querySelector('.btn-play-flow');
      var copyXmlBtn = sim.querySelector('.btn-copy-xml');
      var timer = null;

      function moveDotTo(node) {
        if (!dot || !railWrap || !node) return;
        var left = node.offsetLeft + node.offsetWidth / 2 - 7;
        dot.style.transform = 'translateX(' + Math.max(0, left - 24) + 'px)';
      }

      function selectNode(idx) {
        var n = (flowData.nodes || [])[idx];
        if (!n) return;
        nodes.forEach(function (el, i) {
          el.setAttribute('aria-pressed', i === idx ? 'true' : 'false');
          el.classList.toggle('is-active', i === idx);
        });
        if (inspTitle) inspTitle.textContent = (idx + 1) + '. ' + n.label + ' (' + n.type + ')';
        if (inspWhat) inspWhat.textContent = n.what || '';
        if (inspCfg) inspCfg.textContent = n.config_values || '';
        if (inspProps) {
          inspProps.innerHTML = '';
          (n.studio_props || []).forEach(function (pair) {
            var tr = document.createElement('tr');
            var th = document.createElement('th');
            th.scope = 'row';
            th.textContent = pair[0];
            var td = document.createElement('td');
            td.textContent = pair[1];
            tr.appendChild(th);
            tr.appendChild(td);
            inspProps.appendChild(tr);
          });
        }
        moveDotTo(nodes[idx]);
      }

      nodes.forEach(function (nodeEl, idx) {
        nodeEl.addEventListener('click', function () {
          if (timer) { clearInterval(timer); timer = null; }
          if (dot) dot.classList.remove('is-running');
          if (playBtn) playBtn.textContent = '▶ Play Flow Animation';
          selectNode(idx);
          if (statusEl) statusEl.textContent = 'Inspecting Step ' + (idx + 1) + ' of ' + nodes.length;
        });
      });

      if (playBtn) {
        playBtn.addEventListener('click', function () {
          if (timer) {
            clearInterval(timer);
            timer = null;
            if (dot) dot.classList.remove('is-running');
            playBtn.textContent = '▶ Play Flow Animation';
            if (statusEl) statusEl.textContent = 'Animation paused';
            return;
          }
          var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
          var idx = 0;
          if (dot && !reduced) dot.classList.add('is-running');
          playBtn.textContent = '⏸ Pause Animation';
          selectNode(0);
          if (statusEl) statusEl.textContent = 'Running step 1 of ' + nodes.length + '...';
          timer = setInterval(function () {
            idx++;
            if (idx >= nodes.length) {
              clearInterval(timer);
              timer = null;
              if (dot) dot.classList.remove('is-running');
              playBtn.textContent = '▶ Replay Flow';
              if (statusEl) statusEl.textContent = 'Flow completed (' + nodes.length + '/' + nodes.length + ' processors)';
              return;
            }
            selectNode(idx);
            if (statusEl) statusEl.textContent = 'Running step ' + (idx + 1) + ' of ' + nodes.length + '...';
          }, reduced ? 400 : 900);
        });
      }

      if (copyXmlBtn && flowData.flow_xml) {
        copyXmlBtn.addEventListener('click', function () {
          var done = function () {
            copyXmlBtn.textContent = '✓ XML Copied';
            setTimeout(function () { copyXmlBtn.textContent = '📋 Copy XML'; }, 2000);
          };
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(flowData.flow_xml).then(done).catch(function () {});
          }
        });
      }

      selectNode(0);
    });
  }

  function initSetupChecklists() {
    document.querySelectorAll('.setup-checklist-box').forEach(function (box) {
      var slug = box.getAttribute('data-slug') || 'default';
      var key = 'mulesoft_checklist_' + slug;
      var btns = Array.prototype.slice.call(box.querySelectorAll('.setup-cl-btn'));
      var fill = box.querySelector('.setup-cl-fill');
      var countEl = box.querySelector('.setup-cl-count');
      var state = [];
      try { state = JSON.parse(localStorage.getItem(key) || '[]'); } catch (e) {}

      function render() {
        var checked = 0;
        btns.forEach(function (b, i) {
          var on = !!state[i];
          if (on) checked++;
          b.setAttribute('aria-pressed', on ? 'true' : 'false');
          var tick = b.querySelector('.cl-tick');
          if (tick) tick.textContent = on ? '✓' : '';
        });
        if (fill) fill.style.width = Math.round((checked / Math.max(1, btns.length)) * 100) + '%';
        if (countEl) countEl.textContent = checked + ' / ' + btns.length + ' done';
      }

      btns.forEach(function (b, i) {
        b.addEventListener('click', function () {
          state[i] = !state[i];
          try { localStorage.setItem(key, JSON.stringify(state)); } catch (e) {}
          render();
        });
      });

      render();
    });
  }

  function initHelpfulWidgets() {
    document.querySelectorAll('.helpful-box').forEach(function (box) {
      var slug = box.getAttribute('data-slug') || 'page';
      var key = 'mulesoft_helpful_' + slug;
      var yesBtn = box.querySelector('[data-vote="yes"]');
      var fixBtn = box.querySelector('[data-vote="fix"]');
      var reply = box.querySelector('.helpful-reply');

      function apply(vote) {
        if (yesBtn) yesBtn.setAttribute('aria-pressed', vote === 'yes' ? 'true' : 'false');
        if (fixBtn) fixBtn.setAttribute('aria-pressed', vote === 'fix' ? 'true' : 'false');
        if (reply) {
          if (vote === 'yes') {
            reply.textContent = 'Thanks for the feedback! Feel free to share what you built in the LinkedIn comments below.';
            reply.hidden = false;
          } else if (vote === 'fix') {
            reply.textContent = 'Appreciate it! Click Comment on LinkedIn below with the step or error to improve.';
            reply.hidden = false;
          }
        }
      }

      try {
        var saved = localStorage.getItem(key);
        if (saved) apply(saved);
      } catch (e) {}

      [yesBtn, fixBtn].forEach(function (b) {
        if (!b) return;
        b.addEventListener('click', function () {
          var vote = b.getAttribute('data-vote');
          try { localStorage.setItem(key, vote); } catch (e) {}
          apply(vote);
        });
      });
    });
  }

  function copyTextSafe(txt, onOk) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt).then(onOk).catch(function () { fallbackCopy(txt, onOk); });
    } else {
      fallbackCopy(txt, onOk);
    }
  }
  function fallbackCopy(txt, onOk) {
    try {
      var ta = document.createElement('textarea');
      ta.value = txt;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.left = '-9999px';
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      document.body.removeChild(ta);
      if (onOk) onOk();
    } catch (e) {}
  }

  function initReadProgress() {
    var bar = document.querySelector('.read-progress-bar');
    if (!bar) return;
    function updateBar() {
      var doc = document.documentElement;
      var max = (doc.scrollHeight - window.innerHeight);
      var ratio = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
      bar.style.transform = 'scaleX(' + ratio.toFixed(4) + ')';
    }
    window.addEventListener('scroll', updateBar, { passive: true });
  }

  function initViralShareAndBookmarks() {
    var SAVED_KEY = 'mulesoft_saved_guides';
    function getSaved() {
      try { return JSON.parse(localStorage.getItem(SAVED_KEY) || '[]'); } catch (e) { return []; }
    }
    function setSaved(arr) {
      try { localStorage.setItem(SAVED_KEY, JSON.stringify(arr)); } catch (e) {}
    }

    document.querySelectorAll('.viral-share-bar').forEach(function (bar) {
      var slug = bar.getAttribute('data-slug') || '';
      var canonical = bar.getAttribute('data-url') || window.location.href;
      var copyLiBtn = bar.querySelector('.btn-copy-li-post');
      var copyUrlBtn = bar.querySelector('.btn-copy-article-url');
      var saveBtn = bar.querySelector('.btn-bookmark-guide');

      if (copyLiBtn) {
        copyLiBtn.addEventListener('click', function () {
          var h1 = document.querySelector('h1');
          var desc = document.querySelector('meta[name="description"]');
          var title = h1 ? h1.textContent.trim() : 'MuleSoft Hands-On Guide';
          var summary = desc ? desc.getAttribute('content') : '';
          var post = '🚀 ' + title + '\n\n' + summary + '\n\nIncludes Real Anypoint View, animated Mule 4 flow simulator & 3-tab setup guide:\n👉 ' + canonical + '\n\nWhat do you think — drop your thoughts in the comments! #MuleSoft #Anypoint #MuleSoft2026 #IntegrationArchitect';
          copyTextSafe(post, function () {
            var cl = copyLiBtn.querySelector('.btn-txt'); if (cl) cl.textContent = 'LinkedIn Post Copied!'; else copyLiBtn.textContent = 'LinkedIn Post Copied!';
            setTimeout(function () { if (cl) cl.textContent = 'Copy LinkedIn Post'; else copyLiBtn.textContent = 'Copy LinkedIn Post'; }, 2400);
          });
        });
      }

      if (copyUrlBtn) {
        copyUrlBtn.addEventListener('click', function () {
          copyTextSafe(canonical, function () {
            var cu = copyUrlBtn.querySelector('.btn-txt'); if (cu) cu.textContent = 'Link Copied!'; else copyUrlBtn.textContent = 'Link Copied!';
            setTimeout(function () { if (cu) cu.textContent = 'Copy Link'; else copyUrlBtn.textContent = 'Copy Link'; }, 2000);
          });
        });
      }

      if (saveBtn && slug) {
        function syncSaveBtn() {
          var isSaved = getSaved().indexOf(slug) !== -1;
          saveBtn.setAttribute('aria-pressed', isSaved ? 'true' : 'false');
          var sl = saveBtn.querySelector('.btn-txt'); if (sl) sl.textContent = isSaved ? 'Saved ✓' : 'Save Guide'; else saveBtn.textContent = isSaved ? 'Saved ✓' : 'Save Guide';
        }
        syncSaveBtn();
        saveBtn.addEventListener('click', function () {
          var cur = getSaved();
          var i = cur.indexOf(slug);
          if (i === -1) cur.push(slug); else cur.splice(i, 1);
          setSaved(cur);
          syncSaveBtn();
        });
      }
    });
  }

  function initSearchShortcut() {
    document.addEventListener('keydown', function (e) {
      var target = e.target;
      var inField = target && (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || target.isContentEditable);
      var isCmdK = (e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k';
      var isSlash = !inField && e.key === '/';
      if (!isCmdK && !isSlash) return;
      var box = document.getElementById('blog-search') || document.getElementById('portal-global-search');
      if (box) {
        e.preventDefault();
        box.focus();
        if (box.select) box.select();
      }
    });
  }

  function initBackToTopAndReset() {
    var resetBtn = document.getElementById('btn-reset-filters');
    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        var search = document.getElementById('blog-search');
        var allPill = document.querySelector('.filter-pill[data-cat="all"]');
        if (search) search.value = '';
        if (allPill) allPill.click();
        else if (search) search.dispatchEvent(new Event('input'));
      });
    }
    var created = false;
    window.addEventListener('scroll', function () {
      if (created) return;
      created = true;
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'back-to-top-btn';
      btn.setAttribute('aria-label', 'Back to top');
      btn.textContent = '↑';
      document.body.appendChild(btn);
      var sync = function () {
        btn.classList.toggle('is-visible', (window.scrollY || document.documentElement.scrollTop || 0) > 420);
      };
      window.addEventListener('scroll', sync, { passive: true });
      btn.addEventListener('click', function () {
        var red = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches; window.scrollTo({ top: 0, behavior: red ? 'auto' : 'smooth' });
      });
      sync();
    }, { once: true, passive: true });
  }

  document.addEventListener('DOMContentLoaded', function () {
    initTheme();
    initSearchAndFilters();
    initSearchShortcut();
    initBackToTopAndReset();
    addCopyButtons();
    initTabs();
    initFlowSimulators();
    initSetupChecklists();
    initHelpfulWidgets();
    initReadProgress();
    initViralShareAndBookmarks();
  });
})();
