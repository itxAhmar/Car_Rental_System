// ============================================================
//   LuxeDrive — 3D Premium interactions
//   Vanilla JS: scroll reveals, hero parallax, 3D card tilt,
//   glass navbar, mobile nav, flash auto-dismiss.
// ============================================================

document.documentElement.classList.add('js');

document.addEventListener('DOMContentLoaded', function () {

    // ---------- Flash auto-dismiss ----------
    document.querySelectorAll('.flash').forEach(function (flash) {
        setTimeout(function () {
            flash.style.opacity = '0';
            flash.style.transform = 'translateX(60px)';
            flash.style.transition = 'all .45s ease';
            setTimeout(function () { flash.remove(); }, 450);
        }, 4500);
    });

    // ---------- Navbar state + mobile toggle ----------
    var navbar = document.querySelector('.navbar');
    var toggle = document.querySelector('.nav-toggle');
    var links = document.querySelector('.nav-links');

    function onScrollNav() {
        if (navbar) navbar.classList.toggle('scrolled', window.scrollY > 24);
    }
    window.addEventListener('scroll', onScrollNav, { passive: true });
    onScrollNav();

    if (toggle && links) {
        toggle.addEventListener('click', function () {
            var open = links.classList.toggle('open');
            toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
        });
        links.querySelectorAll('a').forEach(function (a) {
            a.addEventListener('click', function () { links.classList.remove('open'); });
        });
    }

    // ---------- Booking date minimums ----------
    var today = new Date().toISOString().split('T')[0];
    document.querySelectorAll('input[type="date"]').forEach(function (input) {
        if (!input.getAttribute('min')) input.setAttribute('min', today);
    });

    // ---------- Scroll reveals ----------
    var revealEls = document.querySelectorAll('.reveal');
    if ('IntersectionObserver' in window && revealEls.length) {
        var io = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add('in');
                    io.unobserve(entry.target);
                }
            });
        }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
        revealEls.forEach(function (el) { io.observe(el); });
    } else {
        revealEls.forEach(function (el) { el.classList.add('in'); });
    }
    // Safety net: anything already in view must never stay hidden
    // (e.g. if the observer fires late in a headless/slow render).
    setTimeout(function () {
        revealEls.forEach(function (el) {
            if (!el.classList.contains('in')) {
                var r = el.getBoundingClientRect();
                if (r.top < window.innerHeight && r.bottom > 0) el.classList.add('in');
            }
        });
    }, 1000);

    // ---------- Hero parallax (media + headline drift) ----------
    var heroMedia = document.querySelector('.hero-media');
    var heroTitle = document.querySelector('.hero-title');
    var heroContent = document.querySelector('.hero-content');
    var showcaseImg = document.querySelector('.showcase-media img');
    var ticking = false;

    function parallax() {
        var y = window.scrollY;
        if (heroMedia && y < window.innerHeight * 1.2) {
            heroMedia.style.transform = 'translate3d(0,' + (y * 0.28) + 'px,0)';
            if (heroTitle) heroTitle.style.transform = 'translate3d(0,' + (y * -0.06) + 'px,0)';
            if (heroContent) heroContent.style.opacity = String(Math.max(0, 1 - y / (window.innerHeight * 0.85)));
        }
        if (showcaseImg) {
            var rect = showcaseImg.parentElement.getBoundingClientRect();
            if (rect.top < window.innerHeight && rect.bottom > 0) {
                var progress = (window.innerHeight - rect.top) / (window.innerHeight + rect.height);
                showcaseImg.style.transform = 'translate3d(0,' + ((progress - 0.5) * -46) + 'px,0) scale(1.04)';
            }
        }
        ticking = false;
    }
    function onScroll() {
        if (!ticking) {
            window.requestAnimationFrame(parallax);
            ticking = true;
        }
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    parallax();

    // ---------- 3D tilt on car cards ----------
    var fine = window.matchMedia('(pointer:fine)').matches;
    if (fine) {
        document.querySelectorAll('.tilt').forEach(function (wrap) {
            var card = wrap.querySelector('.car-card');
            if (!card) return;
            wrap.addEventListener('mousemove', function (e) {
                var r = wrap.getBoundingClientRect();
                var px = (e.clientX - r.left) / r.width - 0.5;
                var py = (e.clientY - r.top) / r.height - 0.5;
                card.style.transform =
                    'perspective(1100px) rotateY(' + (px * 7).toFixed(2) + 'deg)' +
                    ' rotateX(' + (-py * 7).toFixed(2) + 'deg) translateY(-6px)';
            });
            wrap.addEventListener('mouseleave', function () {
                card.style.transform = '';
            });
        });
    }

    // ---------- Virtual showroom : live car swapping ----------
    var showroom = document.getElementById('showroom');
    if (showroom) {
        var stageFrame = document.getElementById('stageFrame');
        var stageImg = document.getElementById('showroomImg');
        var stageBadge = document.getElementById('stageBadge');
        var word = document.getElementById('showroomWord');
        var barName = document.getElementById('barName');
        var barSpecs = document.getElementById('barSpecs');
        var barPrice = document.getElementById('barPrice');
        var barBook = document.getElementById('barBook');
        var loggedIn = showroom.getAttribute('data-logged-in') === '1';
        var cards = Array.prototype.slice.call(showroom.querySelectorAll('.show-card'));
        var pills = Array.prototype.slice.call(showroom.querySelectorAll('.pill'));
        var current = null;
        var swapTimer = null;

        function visibleCards() {
            return cards.filter(function (c) { return c.style.display !== 'none'; });
        }
        function paint(card) {
            stageImg.src = card.getAttribute('data-img');
            stageImg.alt = card.getAttribute('data-name');
            stageBadge.textContent = card.getAttribute('data-type');
            word.textContent = card.getAttribute('data-model').toUpperCase();
            barName.textContent = card.getAttribute('data-name');
            barSpecs.innerHTML = card.getAttribute('data-specs');
            barPrice.textContent = 'PKR ' + card.getAttribute('data-price');
            if (barBook) {
                if (card.getAttribute('data-available') === '1') {
                    barBook.textContent = 'Book Now';
                    barBook.removeAttribute('disabled');
                    barBook.classList.remove('btn-disabled');
                    barBook.classList.add('btn-primary');
                    barBook.href = loggedIn ? card.getAttribute('data-book') : card.getAttribute('data-login');
                } else {
                    barBook.textContent = 'Unavailable';
                    barBook.removeAttribute('href');
                    barBook.classList.add('btn-disabled');
                    barBook.classList.remove('btn-primary');
                }
            }
            cards.forEach(function (c) { c.classList.toggle('active', c === card); });
            current = card;
        }
        function selectCard(card, animate) {
            if (!card || card === current) return;
            if (!animate) { paint(card); return; }
            clearTimeout(swapTimer);
            stageFrame.classList.add('swapping');
            if (word) word.classList.add('fading');
            swapTimer = setTimeout(function () {
                paint(card);
                stageFrame.classList.remove('swapping');
                if (word) word.classList.remove('fading');
            }, 200);
        }
        cards.forEach(function (card) {
            card.addEventListener('click', function () { selectCard(card, true); });
        });
        pills.forEach(function (pill) {
            pill.addEventListener('click', function () {
                pills.forEach(function (p) { p.classList.remove('active'); });
                pill.classList.add('active');
                var f = pill.getAttribute('data-filter');
                cards.forEach(function (card) {
                    var show = f === 'all'
                        || card.getAttribute('data-type') === f
                        || (f === 'Electric' && card.getAttribute('data-fuel') === 'Electric');
                    card.style.display = show ? '' : 'none';
                });
                var vis = visibleCards();
                if (vis.length && vis.indexOf(current) === -1) selectCard(vis[0], true);
            });
        });
        function step(dir) {
            var vis = visibleCards();
            if (!vis.length) return;
            var i = vis.indexOf(current);
            selectCard(vis[(i + dir + vis.length) % vis.length], true);
        }
        var prevBtn = document.getElementById('prevCar');
        var nextBtn = document.getElementById('nextCar');
        if (prevBtn) prevBtn.addEventListener('click', function () { step(-1); });
        if (nextBtn) nextBtn.addEventListener('click', function () { step(1); });

        // Deep link: ?showroom=<car_id> preselects that car (also used for testing)
        var params = new URLSearchParams(window.location.search);
        var wanted = params.get('showroom');
        var initial = null;
        if (wanted) {
            initial = cards.filter(function (c) { return c.getAttribute('data-id') === wanted; })[0] || null;
        }
        if (initial) { paint(initial); }
        else if (cards.length) { current = cards[0]; }

        // Gentle 3D tilt on the stage frame
        if (fine && stageFrame) {
            stageFrame.addEventListener('mousemove', function (e) {
                var r = stageFrame.getBoundingClientRect();
                var px = (e.clientX - r.left) / r.width - 0.5;
                var py = (e.clientY - r.top) / r.height - 0.5;
                stageFrame.style.transform =
                    'perspective(1200px) rotateY(' + (px * 4).toFixed(2) + 'deg)' +
                    ' rotateX(' + (-py * 4).toFixed(2) + 'deg)';
            });
            stageFrame.addEventListener('mouseleave', function () {
                stageFrame.style.transform = '';
            });
        }
    }
});

// Confirm before delete / cancel actions
function confirmAction(message) {
    return confirm(message || 'Are you sure?');
}
