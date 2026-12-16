/* Hero Carousel (auto-advance 4s, pause on hover, dots, arrows, keyboard) & Product Carousel */
(function () {
  const HERO_INTERVAL_MS = 4000;

  function initHeroCarousel() {
    const root = document.getElementById("sc-hero-carousel");
    if (!root || root.dataset.scInit === "true") return;
    root.dataset.scInit = "true";

    const slides = Array.from(root.querySelectorAll(".sc-hero-slide"));
    const dots = Array.from(root.querySelectorAll("[data-hero-dot]"));
    const prevBtn = document.getElementById("sc-hero-prev");
    const nextBtn = document.getElementById("sc-hero-next");
    if (slides.length === 0) return;

    let current = 0;
    let timer = null;
    let paused = false;

    const reducedMotion =
      window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    function render(idx) {
      current = (idx + slides.length) % slides.length;
      slides.forEach((slide, i) => {
        const active = i === current;
        slide.classList.toggle("is-active", active);
        slide.setAttribute("aria-hidden", active ? "false" : "true");
      });
      dots.forEach((dot, i) => {
        const active = i === current;
        dot.classList.toggle("is-active", active);
        dot.setAttribute("aria-current", active ? "true" : "false");
      });
    }

    function startAuto() {
      if (reducedMotion || timer) return;
      timer = window.setInterval(() => {
        if (!paused) render(current + 1);
      }, HERO_INTERVAL_MS);
    }

    function stopAuto() {
      if (timer) {
        window.clearInterval(timer);
        timer = null;
      }
    }

    function go(idx) {
      render(idx);
      stopAuto();
      startAuto();
    }

    if (prevBtn) prevBtn.addEventListener("click", () => go(current - 1));
    if (nextBtn) nextBtn.addEventListener("click", () => go(current + 1));

    dots.forEach((dot) => {
      dot.addEventListener("click", () => {
        const idx = parseInt(dot.getAttribute("data-hero-dot") || "0", 10);
        if (!Number.isNaN(idx)) go(idx);
      });
    });

    root.addEventListener("mouseenter", () => {
      paused = true;
    });
    root.addEventListener("mouseleave", () => {
      paused = false;
    });

    root.addEventListener("keydown", (e) => {
      if (e.key === "ArrowLeft") {
        e.preventDefault();
        go(current - 1);
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        go(current + 1);
      }
    });

    render(0);
    startAuto();
  }

  function initProductCarousel() {
    const root = document.getElementById("sc-product-carousel");
    if (!root || root.dataset.scInit === "true") return;
    root.dataset.scInit = "true";

    const track = document.getElementById("sc-product-carousel-track");
    const prevBtn = document.getElementById("sc-prod-prev");
    const nextBtn = document.getElementById("sc-prod-next");
    if (!track) return;

    function getStep() {
      return Math.max(260, track.clientWidth * 0.85);
    }

    if (prevBtn) {
      prevBtn.addEventListener("click", () => {
        track.scrollBy({ left: -getStep(), behavior: "smooth" });
      });
    }
    if (nextBtn) {
      nextBtn.addEventListener("click", () => {
        track.scrollBy({ left: getStep(), behavior: "smooth" });
      });
    }

    root.addEventListener("keydown", (e) => {
      const tag = (document.activeElement && document.activeElement.tagName) || "";
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      if (e.key === "ArrowLeft") {
        e.preventDefault();
        track.scrollBy({ left: -getStep(), behavior: "smooth" });
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        track.scrollBy({ left: getStep(), behavior: "smooth" });
      }
    });
  }

  function boot() {
    initHeroCarousel();
    initProductCarousel();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }

  // Re-initialize after client-side route transitions in Reflex
  const observer = new MutationObserver(boot);
  observer.observe(document.documentElement, { childList: true, subtree: true });
})();
