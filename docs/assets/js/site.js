(function () {
  'use strict';

  var doc = document;
  var body = doc.body;
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Header shadow once the page is scrolled */
  var header = doc.querySelector('[data-header]');
  var hero = doc.querySelector('.hero');
  if (header) {
    var onScroll = function () {
      header.classList.toggle('is-scrolled', window.scrollY > 8);
      body.classList.toggle('past-hero', !hero || window.scrollY > hero.offsetTop + hero.offsetHeight * 0.6);
    };
    window.requestAnimationFrame(onScroll);
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  /* Mobile menu */
  var toggle = doc.querySelector('[data-menu-toggle]');
  var menu = doc.querySelector('[data-menu]');
  if (toggle && menu) {
    var label = toggle.querySelector('[data-menu-label]');
    var setMenu = function (open, restoreFocus) {
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (label) label.textContent = open ? toggle.getAttribute('data-label-close') : toggle.getAttribute('data-label-open');
      body.classList.toggle('menu-open', open);
      if (open) {
        menu.hidden = false;
        window.requestAnimationFrame(function () { menu.classList.add('is-open'); });
        var first = menu.querySelector('a');
        if (first) first.focus({ preventScroll: true });
      } else {
        menu.classList.remove('is-open');
        menu.hidden = true;
        if (restoreFocus) toggle.focus();
      }
    };
    toggle.addEventListener('click', function () {
      setMenu(toggle.getAttribute('aria-expanded') !== 'true', true);
    });
    menu.addEventListener('click', function (event) {
      if (event.target.closest('a')) setMenu(false, false);
    });
    doc.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') setMenu(false, true);
    });
    menu.addEventListener('keydown', function (event) {
      if (event.key !== 'Tab') return;
      var focusables = Array.prototype.slice.call(menu.querySelectorAll('a, button'));
      focusables.unshift(toggle);
      var index = focusables.indexOf(doc.activeElement);
      if (event.shiftKey && index <= 0) { event.preventDefault(); focusables[focusables.length - 1].focus(); }
      if (!event.shiftKey && index === focusables.length - 1) { event.preventDefault(); toggle.focus(); }
    });
    window.matchMedia('(min-width: 1200px)').addEventListener('change', function (query) {
      if (query.matches) setMenu(false, false);
    });
  }

  /* Hero slideshow: further slides load after the page, then cross-fade every 7 s; the timer never waits for the window load event */
  var heroSlides = Array.prototype.slice.call(doc.querySelectorAll('[data-hero-slides] .hero-slide'));
  if (heroSlides.length > 1 && !reduceMotion) {
    var heroIndex = 0;
    var loadSlide = function (slide) {
      if (slide.loading) return slide.loading;
      Array.prototype.forEach.call(slide.querySelectorAll('[data-srcset]'), function (element) {
        element.setAttribute('srcset', element.getAttribute('data-srcset'));
        element.removeAttribute('data-srcset');
      });
      var img = slide.querySelector('img');
      if (img && img.hasAttribute('data-src')) {
        img.setAttribute('src', img.getAttribute('data-src'));
        img.removeAttribute('data-src');
      }
      slide.loading = new Promise(function (resolve) {
        if (!img || img.complete) { resolve(); return; }
        img.addEventListener('load', resolve, { once: true });
        img.addEventListener('error', resolve, { once: true });
        window.setTimeout(resolve, 4000);
      });
      return slide.loading;
    };
    var heroInterval = 7000;
    var nextSlide = function () {
      var current = heroSlides[heroIndex];
      var nextIndex = (heroIndex + 1) % heroSlides.length;
      var next = heroSlides[nextIndex];
      loadSlide(next).then(function () {
        if (doc.hidden) { window.setTimeout(nextSlide, 2000); return; }
        current.classList.add('is-leaving');
        current.classList.remove('is-active');
        next.classList.add('is-active');
        heroIndex = nextIndex;
        window.setTimeout(function () { current.classList.remove('is-leaving'); }, 1600);
        loadSlide(heroSlides[(nextIndex + 1) % heroSlides.length]);
        window.setTimeout(nextSlide, heroInterval);
      });
    };
    /* The second photo is fetched once the page has settled (decoding it competes with start-up work),
       at the latest after 5 s; the first photo stays a little longer than the rest. */
    var preloadSecond = function () { loadSlide(heroSlides[1]); };
    var settled = function () { window.setTimeout(preloadSecond, 2500); };
    if (doc.readyState === 'complete') settled();
    else window.addEventListener('load', settled, { once: true });
    window.setTimeout(preloadSecond, 5000);
    window.setTimeout(nextSlide, Math.max(1500, 8000 - (window.performance ? performance.now() : 0)));
  }

  /* Reveal on scroll – only for elements that start below the fold; data-reveal="left|right|step" sets the direction */
  var revealItems = doc.querySelectorAll('[data-reveal]');
  var steps = doc.querySelector('[data-steps]');
  if (!reduceMotion && 'IntersectionObserver' in window) {
    /* The first callback reports where each element starts, without forcing a synchronous layout:
       elements already in view stay as they are, the others wait hidden until they scroll in. */
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        var element = entry.target;
        if (element !== steps && !element.revealChecked) {
          element.revealChecked = true;
          if (entry.boundingClientRect.top <= window.innerHeight * 0.92) {
            observer.unobserve(element);
          } else {
            element.classList.add('reveal-pending');
          }
          return;
        }
        if (!entry.isIntersecting) return;
        element.classList.add('reveal-in', 'is-visible');
        element.classList.remove('reveal-pending');
        observer.unobserve(element);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    Array.prototype.forEach.call(revealItems, function (element) { observer.observe(element); });
    if (steps) observer.observe(steps);
  } else if (steps) {
    steps.classList.add('is-visible');
  }

  /* Carousels: native horizontal scrolling (swipe) with arrow buttons */
  var carousels = Array.prototype.slice.call(doc.querySelectorAll('[data-carousel]')).map(function (carousel) {
    var track = carousel.querySelector('[data-carousel-track]');
    var prev = carousel.querySelector('[data-carousel-prev]');
    var next = carousel.querySelector('[data-carousel-next]');
    var controls = prev && prev.parentNode;
    var frame = null;
    var update = function () {
      frame = null;
      var max = track.scrollWidth - track.clientWidth;
      if (controls) controls.hidden = max <= 4;
      if (prev) prev.disabled = track.scrollLeft <= 4;
      if (next) next.disabled = track.scrollLeft >= max - 4;
    };
    var schedule = function () {
      if (frame === null) frame = window.requestAnimationFrame(update);
    };
    var step = function (direction) {
      var item = track.querySelector('li:not([hidden])');
      var gap = parseFloat(window.getComputedStyle(track).columnGap) || 0;
      var width = item ? item.getBoundingClientRect().width + gap : track.clientWidth;
      var perPage = Math.max(1, Math.floor((track.clientWidth + gap) / width));
      track.scrollBy({ left: direction * width * perPage, behavior: reduceMotion ? 'auto' : 'smooth' });
    };
    if (prev) prev.addEventListener('click', function () { step(-1); });
    if (next) next.addEventListener('click', function () { step(1); });
    track.addEventListener('scroll', schedule, { passive: true });
    window.addEventListener('resize', schedule);
    schedule();
    return { track: track, update: update };
  });

  /* Gallery filter */
  var grid = doc.querySelector('[data-gallery-grid]');
  var pairs = doc.querySelector('[data-pairs]');
  var chips = doc.querySelectorAll('[data-filter]');
  var galleryItems = grid ? Array.prototype.slice.call(grid.children) : [];

  function applyFilter(filter) {
    galleryItems.forEach(function (item) {
      item.hidden = filter !== 'all' && item.getAttribute('data-category') !== filter;
    });
    var visibleCount = galleryItems.filter(function (item) { return !item.hidden; }).length;
    if (grid) {
      grid.closest('[data-carousel]').hidden = visibleCount === 0;
      grid.scrollLeft = 0;
    }
    if (pairs) {
      var pairCards = pairs.querySelectorAll('.pair');
      var visiblePairs = 0;
      Array.prototype.forEach.call(pairCards, function (pair) {
        pair.hidden = filter !== 'all' && pair.getAttribute('data-category') !== filter;
        if (!pair.hidden) visiblePairs++;
      });
      pairs.hidden = visiblePairs === 0;
    }
    carousels.forEach(function (carousel) { carousel.update(); });
    Array.prototype.forEach.call(chips, function (chip) {
      var active = chip.getAttribute('data-filter') === filter;
      chip.classList.toggle('is-active', active);
      chip.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
  }

  Array.prototype.forEach.call(chips, function (chip) {
    chip.addEventListener('click', function () {
      applyFilter(chip.getAttribute('data-filter'));
      // Revealed items that were hidden during the filter change must stay visible.
      doc.querySelectorAll('#galerie .reveal-pending').forEach(function (element) {
        element.classList.remove('reveal-pending');
        element.classList.add('reveal-in');
      });
    });
  });

  /* Reviews: "Weiterlesen" only where the text is actually cut off */
  var reviewButtons = Array.prototype.slice.call(doc.querySelectorAll('[data-review-more]'));
  var checkReviews = function () {
    reviewButtons.forEach(function (button) {
      var card = button.closest('.review-card');
      if (card.classList.contains('is-expanded')) return;
      var text = card.querySelector('.review-text');
      button.hidden = text.scrollHeight <= text.clientHeight + 2;
    });
  };
  reviewButtons.forEach(function (button) {
    button.addEventListener('click', function () {
      var card = button.closest('.review-card');
      var expanded = card.classList.toggle('is-expanded');
      button.setAttribute('aria-expanded', expanded ? 'true' : 'false');
      button.textContent = button.getAttribute(expanded ? 'data-label-less' : 'data-label-more');
    });
  });
  if (reviewButtons.length) {
    checkReviews();
    window.addEventListener('resize', checkReviews);
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(checkReviews);
  }

  /* Lightbox */
  var lightbox = doc.querySelector('[data-lightbox-root]');
  if (lightbox) {
    var image = lightbox.querySelector('[data-lightbox-image]');
    var caption = lightbox.querySelector('[data-lightbox-caption]');
    var counter = lightbox.querySelector('[data-lightbox-counter]');
    var closeButton = lightbox.querySelector('[data-lightbox-close]');
    var prevButton = lightbox.querySelector('[data-lightbox-prev]');
    var nextButton = lightbox.querySelector('[data-lightbox-next]');
    var slides = [];
    var current = 0;
    var opener = null;

    var isVisible = function (link) {
      return !link.closest('[hidden]');
    };

    var show = function (index) {
      if (!slides.length) return;
      current = (index + slides.length) % slides.length;
      var link = slides[current];
      image.classList.add('is-loading');
      var src = link.getAttribute('data-lightbox') || link.getAttribute('href');
      var preload = new Image();
      preload.onload = preload.onerror = function () {
        if (slides[current] !== link) return;
        image.src = src;
        image.alt = link.getAttribute('data-caption') || '';
        image.classList.remove('is-loading');
      };
      preload.src = src;
      caption.textContent = link.getAttribute('data-caption') || '';
      counter.textContent = (current + 1) + ' / ' + slides.length;
      var single = slides.length < 2;
      prevButton.hidden = single;
      nextButton.hidden = single;
      [slides[current + 1], slides[current - 1]].forEach(function (neighbour) {
        if (neighbour) { var warm = new Image(); warm.src = neighbour.getAttribute('data-lightbox'); }
      });
    };

    var open = function (link) {
      var scope = link.closest('[data-lightbox-group]') || doc;
      slides = Array.prototype.slice.call(scope.querySelectorAll('[data-lightbox]')).filter(isVisible);
      opener = link;
      lightbox.hidden = false;
      body.classList.add('lightbox-open');
      show(slides.indexOf(link));
      window.requestAnimationFrame(function () { lightbox.classList.add('is-open'); });
      closeButton.focus({ preventScroll: true });
    };

    var close = function () {
      lightbox.classList.remove('is-open');
      lightbox.hidden = true;
      body.classList.remove('lightbox-open');
      if (opener) opener.focus({ preventScroll: true });
    };

    doc.addEventListener('click', function (event) {
      var link = event.target.closest('[data-lightbox]');
      if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.button !== 0) return;
      event.preventDefault();
      open(link);
    });
    closeButton.addEventListener('click', close);
    prevButton.addEventListener('click', function () { show(current - 1); });
    nextButton.addEventListener('click', function () { show(current + 1); });
    lightbox.addEventListener('click', function (event) {
      if (event.target === lightbox) close();
    });
    doc.addEventListener('keydown', function (event) {
      if (lightbox.hidden) return;
      if (event.key === 'Escape') { event.preventDefault(); close(); }
      if (event.key === 'ArrowRight') { event.preventDefault(); show(current + 1); }
      if (event.key === 'ArrowLeft') { event.preventDefault(); show(current - 1); }
      if (event.key === 'Tab') {
        var focusables = [closeButton, prevButton, nextButton].filter(function (button) { return !button.hidden; });
        var index = focusables.indexOf(doc.activeElement);
        event.preventDefault();
        focusables[(index + (event.shiftKey ? -1 : 1) + focusables.length) % focusables.length].focus();
      }
    });

    var touchStartX = null;
    var touchStartY = null;
    lightbox.addEventListener('touchstart', function (event) {
      if (event.touches.length !== 1) return;
      touchStartX = event.touches[0].clientX;
      touchStartY = event.touches[0].clientY;
    }, { passive: true });
    lightbox.addEventListener('touchend', function (event) {
      if (touchStartX === null) return;
      var dx = event.changedTouches[0].clientX - touchStartX;
      var dy = event.changedTouches[0].clientY - touchStartY;
      touchStartX = null;
      if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.3) {
        show(current + (dx < 0 ? 1 : -1));
      } else if (dy > 90 && Math.abs(dy) > Math.abs(dx) * 1.5) {
        close();
      }
    }, { passive: true });
  }

  /* Google Maps: the iframe is only created after a click (two-click solution) */
  Array.prototype.forEach.call(doc.querySelectorAll('[data-map]'), function (map) {
    var button = map.querySelector('[data-map-load]');
    if (!button) return;
    button.addEventListener('click', function () {
      var frame = doc.createElement('iframe');
      frame.src = map.getAttribute('data-map-src');
      frame.title = map.getAttribute('data-map-title') || '';
      frame.loading = 'lazy';
      frame.referrerPolicy = 'no-referrer-when-downgrade';
      frame.setAttribute('allowfullscreen', '');
      map.innerHTML = '';
      map.appendChild(frame);
      map.classList.add('is-loaded');
    });
  });

  /* Language menu: closes on outside click and Escape */
  var langMenu = doc.querySelector('details.lang');
  if (langMenu) {
    doc.addEventListener('click', function (event) {
      if (langMenu.open && !langMenu.contains(event.target)) langMenu.open = false;
    });
    doc.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && langMenu.open) {
        langMenu.open = false;
        langMenu.querySelector('summary').focus();
      }
    });
  }

  /* "Fotos ansehen" on a room card: shows that room in the gallery */
  doc.addEventListener('click', function (event) {
    var jump = event.target.closest('[data-room]');
    if (!jump) return;
    applyFilter(jump.getAttribute('data-room'));
    doc.querySelectorAll('#galerie .reveal-pending').forEach(function (element) {
      element.classList.remove('reveal-pending');
      element.classList.add('reveal-in');
    });
  });

  /* Availability calendar: booked nights come from assets/availability.json as [first night, departure day].
     Without that file the calendar stays hidden and the form works as before. */
  var calendar = doc.querySelector('[data-calendar]');
  var busy = [];
  function rangeBusy(from, to) {
    return busy.some(function (range) { return range[0] < to && range[1] > from; });
  }
  if (calendar && window.fetch) {
    var pad = function (number) { return ('0' + number).slice(-2); };
    var key = function (y, m, d) { return y + '-' + pad(m + 1) + '-' + pad(d); };
    var now = new Date();
    var todayKey = key(now.getFullYear(), now.getMonth(), now.getDate());
    var offset = 0;
    var minNights = Number(doc.querySelector('[data-enquiry-form]').dataset.minNights || 1);
    var LAST = 17;
    var lang = calendar.dataset.lang;
    var months = calendar.querySelector('[data-cal-months]');
    var prev = calendar.querySelector('[data-cal-prev]');
    var next = calendar.querySelector('[data-cal-next]');
    var fArrival = doc.querySelector('[data-enquiry-form] [name="arrival"]');
    var fDeparture = doc.querySelector('[data-enquiry-form] [name="departure"]');
    var nightBusy = function (day) {
      return busy.some(function (range) { return range[0] <= day && day < range[1]; });
    };
    var draw = function () {
      var from = fArrival.value;
      var to = fDeparture.value;
      var picking = from && !to;
      var title = new Intl.DateTimeFormat(lang, { month: 'long', year: 'numeric' });
      var short = new Intl.DateTimeFormat(lang, { weekday: 'short' });
      var full = new Intl.DateTimeFormat(lang, { day: 'numeric', month: 'long', year: 'numeric' });
      months.textContent = '';
      for (var i = 0; i < 2; i++) {
        var first = new Date(now.getFullYear(), now.getMonth() + offset + i, 1);
        var y = first.getFullYear();
        var m = first.getMonth();
        var box = doc.createElement('div');
        box.className = 'cal-month';
        var head = doc.createElement('h3');
        head.textContent = title.format(first);
        box.appendChild(head);
        var grid = doc.createElement('div');
        grid.className = 'cal-grid';
        for (var w = 0; w < 7; w++) {
          var name = doc.createElement('span');
          name.className = 'cal-wd';
          name.textContent = short.format(new Date(2024, 0, 1 + w));
          grid.appendChild(name);
        }
        var count = new Date(y, m + 1, 0).getDate();
        for (var d = 1; d <= count; d++) {
          var day = key(y, m, d);
          var cell = doc.createElement('button');
          cell.type = 'button';
          cell.textContent = d;
          if (d === 1) cell.style.gridColumnStart = (first.getDay() + 6) % 7 + 1;
          var taken = nightBusy(day);
          var tooShort = picking && day > from && (Date.parse(day) - Date.parse(from)) / 864e5 < minNights;
          var canLeave = picking && day > from && !tooShort && !rangeBusy(from, day);
          if (taken) cell.classList.add('is-busy');
          if (day < todayKey) cell.classList.add('is-past');
          if (day === from || day === to) cell.classList.add('is-sel');
          else if (from && to && day > from && day < to) cell.classList.add('is-range');
          cell.disabled = day < todayKey || (taken && !canLeave) || tooShort;
          cell.setAttribute('data-day', day);
          cell.setAttribute('aria-label', full.format(new Date(y, m, d)) + ', ' + (taken ? calendar.dataset.busy : calendar.dataset.free));
          cell.setAttribute('aria-pressed', String(day === from || day === to));
          grid.appendChild(cell);
        }
        box.appendChild(grid);
        months.appendChild(box);
      }
      prev.disabled = offset === 0;
      next.disabled = offset >= LAST;
    };
    prev.addEventListener('click', function () { offset--; draw(); });
    next.addEventListener('click', function () { offset++; draw(); });
    months.addEventListener('click', function (event) {
      var cell = event.target.closest('[data-day]');
      if (!cell || cell.disabled) return;
      var day = cell.getAttribute('data-day');
      if (fArrival.value && !fDeparture.value && day > fArrival.value && !rangeBusy(fArrival.value, day)) {
        fDeparture.value = day;
      } else {
        fArrival.value = day;
        fDeparture.value = '';
        fDeparture.min = day;
      }
      draw();
      var again = months.querySelector('[data-day="' + day + '"]');
      if (again) again.focus({ preventScroll: true });
    });
    [fArrival, fDeparture].forEach(function (input) { input.addEventListener('change', draw); });
    fetch(calendar.dataset.src, { cache: 'no-cache' }).then(function (answer) {
      if (!answer.ok) throw new Error('no calendar');
      return answer.json();
    }).then(function (data) {
      busy = data.busy;
      calendar.querySelector('[data-cal-updated]').textContent = data.updated.split('-').reverse().join('.');
      draw();
      calendar.hidden = false;
    }).catch(function () { busy = []; });
  }

  /* Enquiry form: nothing is stored or sent from this page. It prepares a message
     that the guest sends from WhatsApp or the mail program. */
  var form = doc.querySelector('[data-enquiry-form]');
  if (form) {
    var field = function (name) { return form.querySelector('[name="' + name + '"]'); };
    var errorBox = form.querySelector('[data-form-error]');
    var okBox = form.querySelector('[data-form-ok]');
    var today = new Date();
    var iso = function (date) {
      return date.getFullYear() + '-' + ('0' + (date.getMonth() + 1)).slice(-2) + '-' + ('0' + date.getDate()).slice(-2);
    };
    field('arrival').min = iso(today);
    field('departure').min = iso(today);
    field('arrival').addEventListener('change', function () {
      if (field('arrival').value) field('departure').min = field('arrival').value;
    });

    form.addEventListener('submit', function (event) {
      event.preventDefault();
      var data = form.dataset;
      var arrival = field('arrival').value;
      var departure = field('departure').value;
      var name = field('name').value.trim();
      [field('arrival'), field('departure'), field('name')].forEach(function (input) { input.removeAttribute('aria-invalid'); });
      var problem = '';
      var culprit = null;
      if (!arrival || !departure) { problem = data.errDates; culprit = field(arrival ? 'departure' : 'arrival'); }
      else if (departure <= arrival) { problem = data.errOrder; culprit = field('departure'); }
      else if ((Date.parse(departure) - Date.parse(arrival)) / 864e5 < Number(data.minNights || 1)) { problem = data.errMin; culprit = field('departure'); }
      else if (rangeBusy(arrival, departure)) { problem = calendar.dataset.err; culprit = field('arrival'); }
      else if (!name) { problem = data.errName; culprit = field('name'); }
      if (problem) {
        errorBox.textContent = problem;
        errorBox.hidden = false;
        okBox.hidden = true;
        culprit.setAttribute('aria-invalid', 'true');
        culprit.focus();
        return;
      }
      errorBox.hidden = true;

      var day = function (value) { var parts = value.split('-'); return parts[2] + '.' + parts[1] + '.' + parts[0]; };
      var lines = [data.msg, '',
        data.lArrival + ': ' + day(arrival),
        data.lDeparture + ': ' + day(departure),
        data.lAdults + ': ' + field('adults').value,
        data.lChildren + ': ' + field('children').value,
        data.lName + ': ' + name];
      var extra = field('message').value.trim();
      if (extra) lines.push('', extra);
      var text = lines.join('\n');

      var via = event.submitter && event.submitter.getAttribute('data-via');
      var useMail = data.mail && (via === 'mail' || !data.wa);
      var url = useMail
        ? 'mailto:' + data.mail + '?subject=' + encodeURIComponent(data.subject) + '&body=' + encodeURIComponent(text)
        : 'https://wa.me/' + (data.wa || '') + '?text=' + encodeURIComponent(text);

      var link = okBox.querySelector('a');
      link.href = url;
      link.textContent = useMail ? data.openMail : data.openWa;
      if (useMail) link.removeAttribute('target'); else link.target = '_blank';
      okBox.hidden = false;
      try { link.click(); } catch (error) { /* the visible link stays as the way out */ }
    });
  }
})();
