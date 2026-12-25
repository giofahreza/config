// Plays <song>/song.strudel in a headless browser and records it to <song>/out/backing.webm.
// Usage: node render_backing.js <song-folder>      (the song's video project must have its Chrome: npx remotion browser ensure)
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const lib = process.env.HOME + '/.local/share/strudel-render/node_modules/';
const { chromium } = require(lib + 'playwright-core');
const dir = path.resolve(process.argv[2]);
const song = JSON.parse(fs.readFileSync(path.join(dir, 'song.json')));
const bars = song.intro_bars + song.verses.length * 10 + song.outro_bars;
const secs = bars * 240 / song.bpm + 3;
const shell = process.env.CHROME || execFileSync('find', [path.join(dir, 'video/node_modules/.remotion'), '-type', 'f',
  '(', '-name', 'chrome-headless-shell', '-o', '-name', 'headless_shell', ')']).toString().split('\n')[0];
(async () => {
  const browser = await chromium.launch({ executablePath: shell, args: ['--autoplay-policy=no-user-gesture-required'] });
  const page = await browser.newPage();
  page.on('console', m => /error/i.test(m.type()) && console.log('page:', m.text()));
  await page.route('https://strudel.local/', r => r.fulfill({ contentType: 'text/html', body: '<!DOCTYPE html>' }));
  await page.goto('https://strudel.local/');
  // copy everything sent to the speakers into a recorder
  await page.evaluate(() => {
    const connect = AudioNode.prototype.connect;
    AudioNode.prototype.connect = function (to, ...a) {
      if (to instanceof AudioDestinationNode) {
        if (window.tap?.context !== this.context) window.tap = this.context.createMediaStreamDestination();
        connect.call(this, window.tap);
      }
      return connect.call(this, to, ...a);
    };
  });
  await page.addScriptTag({ path: lib + '@strudel/web/dist/index.js' });
  const code = fs.readFileSync(path.join(dir, 'song.strudel'), 'utf8');
  const b64 = await page.evaluate(async ([code, secs]) => {
    // pass a context in: without one this Strudel version closes its own context on start (silent recording)
    await strudel.initStrudel({ audioContext: new AudioContext() });
    await strudel.initAudio?.();
    await new Promise(r => setTimeout(r, 1500));
    await strudel.evaluate(code);
    for (let i = 0; !window.tap; i++) { if (i > 1000) throw new Error('the pattern played no sound'); await new Promise(r => setTimeout(r, 10)); }
    const rec = new MediaRecorder(window.tap.stream, { audioBitsPerSecond: 256000 }), parts = [];
    rec.ondataavailable = e => parts.push(e.data);
    rec.start();
    await new Promise(r => setTimeout(r, secs * 1000));
    rec.stop(); await new Promise(r => rec.onstop = r); strudel.hush();
    return await new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result.split(',')[1]); f.readAsDataURL(new Blob(parts)); });
  }, [code, secs]);
  fs.mkdirSync(path.join(dir, 'out'), { recursive: true });
  fs.writeFileSync(path.join(dir, 'out/backing.webm'), Buffer.from(b64, 'base64'));
  await browser.close();
  console.log('BACKING OK', Math.round(secs), 's');
})().catch(e => { console.error(e.message); process.exit(1); });
