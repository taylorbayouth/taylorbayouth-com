// Videos with no player controls. A click (or Enter / Space) plays and pauses,
// and starting one with sound pauses any other that is playing.
//
//   Trailer:  <div class="yt" data-title="..." data-yt="VIDEO_ID"> <a href="YouTube link">poster</a> </div>
//   Clip:     <div class="yt clip" data-title="..."> <video></video> <a href="YouTube link or the MP4">icon</a> </div>
//             data-loop: silent, plays while it's on screen, loops.
//
// Short clips are our own MP4s because YouTube shows its title, logo and "More videos" for
// about 3 seconds at the start of every play and every loop, whatever the settings.
// Without JavaScript each one is a plain link.
(function () {
  var HOST = 'https://www.youtube-nocookie.com';
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var withSound = []; // starting one of these pauses the others

  function setup(box, play, pause) {
    var link = box.querySelector('a');
    var sound = !box.hasAttribute('data-loop');
    if (sound) withSound.push({ box: box, pause: pause });
    function show(on) {
      box.classList.toggle('on', on);
      link.setAttribute('aria-label', (on ? 'Pause: ' : 'Play: ') + box.dataset.title);
      if (on && sound) withSound.forEach(function (other) {
        if (other.box !== box && other.box.classList.contains('on')) other.pause();
      });
    }
    link.setAttribute('role', 'button');
    link.addEventListener('click', function (event) {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      if (box.classList.contains('on')) pause(); else play();
    });
    link.addEventListener('keydown', function (event) {
      if (event.key === ' ') { event.preventDefault(); link.click(); }
    });
    return show;
  }

  function clip(box) {
    var video = box.querySelector('video');
    var stopped = false;
    function play() { video.play().catch(function () {}); }
    var show = setup(box, function () { stopped = false; play(); }, function () { stopped = true; video.pause(); });
    video.addEventListener('play', function () { show(true); });
    video.addEventListener('pause', function () { show(false); });
    video.addEventListener('ended', function () { video.load(); show(false); });
    if (box.hasAttribute('data-loop') && 'IntersectionObserver' in window && !reduced) {
      new IntersectionObserver(function (entries) {
        if (!entries[entries.length - 1].isIntersecting) video.pause(); else if (!stopped) play();
      }, { threshold: 0.35 }).observe(box);
    }
  }

  function youtube(box) {
    var link = box.querySelector('a');
    var frame, ready, state;
    function send(message) { frame.contentWindow.postMessage(JSON.stringify(message), HOST); }
    function command(func, args) { send({ event: 'command', func: func, args: args || [] }); }
    function close() { if (frame) frame.remove(); frame = null; ready = false; state = undefined; box.classList.remove('direct'); show(false); }
    var show = setup(box, function () {
      if (frame) return command('playVideo');
      var mine = frame = document.createElement('iframe');
      frame.title = box.dataset.title;
      frame.allow = 'autoplay; encrypted-media';
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      frame.tabIndex = -1;
      frame.src = HOST + '/embed/' + box.dataset.yt + '?autoplay=1&controls=0&disablekb=1&fs=0&iv_load_policy=3&rel=0&playsinline=1&enablejsapi=1&origin=' + encodeURIComponent(location.origin);
      frame.addEventListener('load', function () {
        var tries = 0;
        var hello = setInterval(function () {
          if (ready || frame !== mine || ++tries > 40) return clearInterval(hello);
          send({ event: 'listening', id: box.dataset.yt });
        }, 250);
      });
      box.insertBefore(frame, link);
      // Some phones won't start sound from our button. Let taps reach the player instead.
      setTimeout(function () { if (frame === mine && (state === undefined || state === -1 || state === 5)) box.classList.add('direct'); }, 5000);
    }, function () { command('pauseVideo'); });

    window.addEventListener('message', function (event) {
      if (!frame || event.origin !== HOST || event.source !== frame.contentWindow) return;
      var data;
      try { data = JSON.parse(event.data); } catch (err) { return; }
      ready = true;
      var info = data.info;
      if (!info || typeof info.playerState !== 'number' || info.playerState === state) return;
      state = info.playerState;
      if (state === 1) {
        box.classList.remove('direct');
        command('unloadModule', ['captions']);
        show(true);
      } else if (state === 2) {
        show(false); // the poster covers YouTube's paused screen
      } else if (state === 0) {
        close(); // back to the poster before YouTube suggests other videos
      }
    });
  }

  document.querySelectorAll('.yt').forEach(function (box) {
    if (box.dataset.yt) youtube(box); else clip(box);
  });
})();
