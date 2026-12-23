// Sets the formulas of a drawn deck (data-tex, from read/tex.tsv) with MathJax when they come near the screen. It is the
// file and the version that the chapter pages use, so a reader fetches it once. The letters stay in the page: they are
// the formula until MathJax has come, and after that the text for searching, copying and screen readers.
;(function () {
  var all = [].slice.call(document.querySelectorAll('.rd [data-tex]'))
  if (!all.length || !window.IntersectionObserver || !window.Promise) return
  var SRC = 'https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.min.js'
  var CONFIG = {
    tex: {
      inlineMath: [['\\(', '\\)']],
      displayMath: [['\\[', '\\]']],
      processEscapes: false,
      processEnvironments: false,
      processRefs: false,
    },
    svg: { fontCache: 'local', mtextInheritFont: true },
    options: { menuOptions: { settings: { inTabOrder: false } } },
    startup: { typeset: false },
  }
  var coming, sheet
  var queue = Promise.resolve()

  function mathJax() {
    coming =
      coming ||
      new Promise(function (done) {
        function started() {
          var M = window.MathJax
          var ready = M && M.startup && M.startup.promise
          if (!ready) return done(null)
          ready.then(
            function () {
              done(M)
            },
            function () {
              done(null)
            }
          )
        }
        if (window.MathJax && window.MathJax.startup && window.MathJax.startup.promise) return started()
        var script = document.querySelector('script[src*="mathjax" i]')
        if (!script) {
          window.MathJax = window.MathJax || CONFIG
          script = document.createElement('script')
          script.src = SRC
          script.async = true
          document.head.appendChild(script)
        }
        script.addEventListener('load', started, { once: true })
        script.addEventListener(
          'error',
          function () {
            done(null)
          },
          { once: true }
        )
      })
    return coming
  }

  // The width the formula may take: that of the text around it, measured while the letters still stand there.
  function room(el) {
    var box = el.tagName === 'P' ? el : el.parentNode
    while (!box.clientWidth && box.parentNode !== document.body) box = box.parentNode // a term runs in its line
    var s = getComputedStyle(box)
    return box.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight)
  }

  function undo(el) {
    var old = el.querySelector('.tx-m')
    if (old) old.remove()
    el.classList.remove('ok')
  }

  function set(el) {
    queue = queue
      .then(function () {
        return document.fonts && document.fonts.ready // Korean in a formula is measured in the page's font
      })
      .then(mathJax)
      .then(function (M) {
        if (!M || !M.tex2svgPromise || el.classList.contains('ok')) return
        var alone = el.tagName === 'P'
        var wide = room(el)
        var how = M.getMetricsFor(el, alone)
        how.display = alone
        return M.tex2svgPromise(el.getAttribute('data-tex'), how).then(function (node) {
          if (node.querySelector('[data-mml-node="merror"]')) return
          if (!sheet) document.head.appendChild((sheet = M.svgStylesheet()))
          var m = document.createElement('span')
          m.className = 'tx-m'
          m.setAttribute('aria-hidden', 'true')
          m.appendChild(node)
          el.appendChild(m)
          el.classList.add('ok')
          var is = node.querySelector('svg').getBoundingClientRect().width
          if (is <= wide) return
          // Too wide: smaller, down to a size that still reads. Beyond that the letters, which can break, are better.
          var part = wide / is
          if (part >= (alone ? 0.6 : 0.8)) m.style.fontSize = (100 * part).toFixed(1) + '%'
          else undo(el)
        })
      })
      .catch(function () {})
  }

  var seen = new IntersectionObserver(
    function (entries) {
      var last = new Map()
      entries.forEach(function (e) {
        last.set(e.target, e)
      })
      last.forEach(function (e, el) {
        if (!e.isIntersecting) return
        seen.unobserve(el)
        set(el)
      })
    },
    { rootMargin: '600px 0px' }
  )
  all.forEach(function (el) {
    seen.observe(el)
  })

  var width = window.innerWidth
  var later
  window.addEventListener('resize', function () {
    if (window.innerWidth === width) return
    width = window.innerWidth
    clearTimeout(later)
    later = setTimeout(function () {
      queue = queue.then(function () {
        all.forEach(function (el) {
          undo(el)
          seen.unobserve(el)
          seen.observe(el)
        })
      })
    }, 250)
  })
})()
