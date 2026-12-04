async function dismissYouTubeConsent(tab) {
  var result = await tab.automation.evaluateScript(`() => {
    const nodes = Array.from(document.querySelectorAll('button, tp-yt-paper-button, [role="button"]'));
    const label = el => (el.innerText || '') + ' ' + (el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('title') || '');
    const btn = nodes.find(el => /ablehnen|reject all|reject non-essential|nur notwendige|only required/i.test(label(el)));
    if (!btn) return { clicked: false };
    btn.click();
    return { clicked: true, label: label(btn).trim().slice(0, 160) };
  }`);
  if (result && result.clicked) {
    await new Promise(resolve => setTimeout(resolve, 800));
  }
  return result || { clicked: false };
}

async function openYouTubeTranscript(tab) {
  var direct = await tab.automation.evaluateScript(`() => {
    const nodes = Array.from(document.querySelectorAll('button, tp-yt-paper-button, [role="button"]'));
    const label = el => (el.innerText || '') + ' ' + (el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('title') || '');
    const btn = nodes.find(el => /transkript anzeigen|show transcript|^transcript$/i.test(label(el).trim()));
    if (!btn) return { clicked: false, reason: 'transcript control not found' };
    btn.click();
    return { clicked: true, label: label(btn).trim().slice(0, 160) };
  }`);

  if (direct && direct.clicked) {
    await new Promise(resolve => setTimeout(resolve, 1000));
    return direct;
  }

  var moreActions = await tab.automation.evaluateScript(`() => {
    const nodes = Array.from(document.querySelectorAll('button, tp-yt-paper-button, [role="button"]'));
    const label = el => (el.innerText || '') + ' ' + (el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('title') || '');
    const btn = nodes.find(el => /mehr aktionen|more actions/i.test(label(el)));
    if (!btn) return { clicked: false };
    btn.click();
    return { clicked: true, label: label(btn).trim().slice(0, 160) };
  }`);

  if (!moreActions || !moreActions.clicked) {
    return direct || { clicked: false, reason: 'transcript control not found' };
  }

  await new Promise(resolve => setTimeout(resolve, 500));
  var retry = await tab.automation.evaluateScript(`() => {
    const nodes = Array.from(document.querySelectorAll('button, tp-yt-paper-button, [role="button"], ytd-menu-service-item-renderer'));
    const label = el => (el.innerText || '') + ' ' + (el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('title') || '');
    const btn = nodes.find(el => /transkript anzeigen|show transcript|^transcript$/i.test(label(el).trim()));
    if (!btn) return { clicked: false, reason: 'transcript control not found after opening menu' };
    btn.click();
    return { clicked: true, label: label(btn).trim().slice(0, 160) };
  }`);
  await new Promise(resolve => setTimeout(resolve, 1000));
  return retry;
}

async function extractYouTubeTranscript(tab) {
  var warnings = [];
  var consent = await dismissYouTubeConsent(tab);
  if (consent && consent.clicked) {
    warnings.push('Dismissed cookie consent.');
  }

  var panelVisible = await tab.automation.evaluateScript(`() => {
    const panel = document.querySelector('ytd-transcript-renderer');
    return !!(panel && panel.getClientRects().length > 0);
  }`);
  if (!panelVisible) {
    var opened = await openYouTubeTranscript(tab);
    if (!opened || !opened.clicked) {
      warnings.push('Could not find or click the transcript control.');
    }
  }

  var metadata = await tab.automation.evaluateScript(`() => {
    const meta = name => {
      const selector = name.startsWith('og:')
        ? 'meta[property="' + name + '"]'
        : 'meta[name="' + name + '"]';
      return document.querySelector(selector)?.content || '';
    };
    return {
      title: meta('og:title') || document.title,
      description: meta('og:description'),
      canonical: document.querySelector('link[rel="canonical"]')?.href || location.href,
      channel: document.querySelector('link[itemprop="name"]')?.textContent?.trim() || ''
    };
  }`);

  var domSegments = await tab.automation.evaluateScript(`() => {
    const nodes = Array.from(document.querySelectorAll('ytd-transcript-segment-renderer'));
    return nodes.map(node => {
      const timeNode = node.querySelector('#segment-timestamp, .timestamp, [class*="timestamp"]');
      const textNode = node.querySelector('.segment-text, #text, [class*="segment-text"]');
      return {
        time: (timeNode?.innerText || '').trim(),
        text: (textNode?.innerText || '').trim()
      };
    }).filter(item => item.text);
  }`);

  var segments = domSegments;
  var method = segments.length ? 'dom' : 'none';

  if (!segments.length) {
    var ax = await tab.ax.get('state');
    var lines = String(ax || '').split('\n');
    var axSegments = [];
    for (var line of lines) {
      var match = line.match(/button\s+"([^"]+)"\s+focusable/i);
      if (!match) continue;
      var label = match[1].trim();
      var timed = label.match(/^(\d{1,3}:\d{2}(?::\d{2})?|\d+\s+(?:Sekunden?|Minuten?|Stunden?|seconds?|minutes?|hours?))\s*(.*)$/i);
      if (timed && timed[2]) {
        axSegments.push({ time: timed[1], text: timed[2].trim() });
      }
    }
    if (axSegments.length) {
      segments = axSegments;
      method = 'ax';
    }
  }

  if (!segments.length) {
    var panelText = await tab.automation.evaluateScript(`() => {
      const panel = document.querySelector('ytd-transcript-renderer');
      return panel ? (panel.innerText || '').trim() : '';
    }`);
    var panelLines = String(panelText || '').split('\n').map(s => s.trim()).filter(Boolean);
    var panelSegments = [];
    for (var panelLine of panelLines) {
      var panelTimed = panelLine.match(/^(\d{1,3}:\d{2}(?::\d{2})?|\d+\s+(?:Sekunden?|Minuten?|Stunden?|seconds?|minutes?|hours?))\s*(.*)$/i);
      if (panelTimed && panelTimed[2]) {
        panelSegments.push({ time: panelTimed[1], text: panelTimed[2].trim() });
      }
    }
    if (panelSegments.length) {
      segments = panelSegments;
      method = 'panel-text';
    }
  }

  var deduped = [];
  var previous = '';
  for (var segment of segments) {
    var key = segment.time + ' ' + segment.text;
    if (key !== previous) {
      deduped.push(segment);
      previous = key;
    }
  }
  segments = deduped;

  if (!segments.length) {
    warnings.push('No transcript segments were found. The video may have no transcript, or the page structure may have changed.');
  }

  return {
    metadata: metadata,
    segments: segments,
    text: segments.map(segment => (segment.time ? segment.time + ' ' : '') + segment.text).join('\n'),
    method: method,
    warnings: warnings
  };
}
