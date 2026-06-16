// TruthLens – Frontend Logic

const API_URL = window.location.origin + '/api/predict';
const history = [];

// Char counter
const textarea = document.getElementById('news-input');
const charNum  = document.getElementById('char-num');
textarea.addEventListener('input', () => {
  charNum.textContent = textarea.value.length;
});

// Ctrl+Enter shortcut
textarea.addEventListener('keydown', e => {
  if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) analyzeNews();
});

async function analyzeNews() {
  const text = textarea.value.trim();
  hideResult();
  hideError();

  if (!text) { showError('Please paste a headline or article text first.'); return; }
  if (text.length < 10) { showError('Text is too short. Please enter at least 10 characters.'); return; }

  setLoading(true);

  try {
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text })
    });

    let data;
    try { data = await response.json(); } catch(_) { data = {}; }

    if (!response.ok) {
      throw new Error(data.error || `Server error ${response.status}. Make sure Flask is running.`);
    }

    renderResult(data, text);
    addToHistory(data, text);

  } catch (err) {
    if (err.message.includes('Failed to fetch') || err.message.includes('NetworkError')) {
      showError('Cannot connect to server. Run: cd flask_app && python app.py');
    } else {
      showError(err.message || 'Something went wrong. Please try again.');
    }
  } finally {
    setLoading(false);
  }
}

function renderResult(data, text) {
  const isFake   = data.label === 'FAKE';
  const fakeProb = Math.round(data.fake_probability * 100);
  const realProb = Math.round(data.real_probability * 100);

  const icon  = document.getElementById('verdict-icon');
  const label = document.getElementById('verdict-label');
  const desc  = document.getElementById('verdict-desc');

  icon.textContent = isFake ? '⚠' : '✓';
  icon.className   = `verdict-icon ${isFake ? 'fake' : 'real'}`;
  label.textContent = isFake ? 'Likely Fake' : 'Likely Real';
  label.className   = `verdict-label ${isFake ? 'fake' : 'real'}`;
  desc.textContent  = isFake
    ? `${fakeProb}% probability this content is misleading or fabricated.`
    : `${realProb}% probability this content is credible reporting.`;

  // Animate confidence bars
  setTimeout(() => {
    document.getElementById('conf-real').style.width = realProb + '%';
    document.getElementById('conf-fake').style.width = fakeProb + '%';
  }, 50);
  document.getElementById('conf-real-val').textContent = realProb + '% Real';
  document.getElementById('conf-fake-val').textContent = fakeProb + '% Fake';

  renderSignals(data.signals || computeSignals(text));
  document.getElementById('result-panel').style.display = 'block';
}

function renderSignals(signals) {
  const grid = document.getElementById('signal-grid');
  grid.innerHTML = '';
  signals.forEach(s => {
    const card = document.createElement('div');
    card.className = 'signal-card';
    card.innerHTML = `<div class="signal-name">${s.name}</div><div class="signal-value ${s.level}">${s.value}</div>`;
    grid.appendChild(card);
  });
}

function computeSignals(text) {
  const upper        = (text.match(/[A-Z]/g)||[]).length / Math.max(text.length,1);
  const exclamations = (text.match(/!/g)||[]).length;
  const questions    = (text.match(/\?/g)||[]).length;
  const words        = text.trim().split(/\s+/).length;
  const alarmWords   = ['secret','shocking','exposed','cover-up','conspiracy','banned','censored','suppressed'];
  const sourceWords  = ['study','research','according','published','report','journal','university','scientists'];
  const alarmCount   = alarmWords.filter(w => text.toLowerCase().includes(w)).length;
  const sourceCount  = sourceWords.filter(w => text.toLowerCase().includes(w)).length;
  return [
    { name:'Word count',        value:`${words} words`,                      level: words<5?'warn':'neutral' },
    { name:'All-caps ratio',    value:`${Math.round(upper*100)}%`,           level: upper>0.15?'warn':'ok' },
    { name:'Exclamation marks', value:`${exclamations} found`,               level: exclamations>2?'warn':'ok' },
    { name:'Alarm language',    value: alarmCount?`${alarmCount} detected`:'None found', level: alarmCount?'warn':'ok' },
    { name:'Source indicators', value: sourceCount?`${sourceCount} found`:'None found',  level: sourceCount?'ok':'warn' },
    { name:'Question marks',    value:`${questions} found`,                  level: questions>3?'warn':'neutral' },
  ];
}

function addToHistory(data, text) {
  history.unshift({ data, text });
  const list = document.getElementById('history-list');
  list.innerHTML = '';
  history.slice(0,10).forEach(item => {
    const isFake = item.data.label === 'FAKE';
    const conf   = Math.round((isFake ? item.data.fake_probability : item.data.real_probability)*100);
    const div    = document.createElement('div');
    div.className = 'history-item';
    div.onclick   = () => {
      textarea.value = item.text;
      charNum.textContent = item.text.length;
      renderResult(item.data, item.text);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    };
    div.innerHTML = `
      <span class="history-badge ${isFake?'fake':'real'}">${isFake?'Fake':'Real'}</span>
      <span class="history-text">${escHtml(item.text.slice(0,120))}</span>
      <span class="history-conf">${conf}%</span>
    `;
    list.appendChild(div);
  });
}

function setLoading(on) {
  const btn = document.getElementById('analyze-btn');
  btn.classList.toggle('loading', on);
  btn.querySelector('.btn-text').textContent = on ? 'Analysing…' : 'Analyse';
  btn.disabled = on;
}

function hideResult() { document.getElementById('result-panel').style.display = 'none'; }
function hideError()  { document.getElementById('error-panel').style.display  = 'none'; }
function showError(msg) {
  document.getElementById('error-message').textContent = msg;
  document.getElementById('error-panel').style.display = 'flex';
}
function escHtml(s) {
  return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}
