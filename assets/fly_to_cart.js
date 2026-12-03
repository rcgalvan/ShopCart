/* Phase 4: 60fps Web Animations API Fly-to-Cart animation */
(function () {
  const DURATION_MS = 780;

  function popCartBadge() {
    const badges = document.querySelectorAll("[data-sc-cart-badge='true']");
    badges.forEach((el) => {
      el.classList.remove("sc-badge-pop");
      void el.offsetWidth;
      el.classList.add("sc-badge-pop");
    });
  }

  function findVisibleCartTarget() {
    const candidates = [
      document.getElementById("sc-cart-target-header"),
      document.getElementById("sc-cart-target-mobile"),
    ];
    for (const el of candidates) {
      if (!el) continue;
      const rect = el.getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0) {
        return el;
      }
    }
    return null;
  }

  window.shopcartFlyToCart = function (productId) {
    const reduced =
      window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduced) {
      popCartBadge();
      return;
    }

    const sourceContainer = document.querySelector(
      `[data-product-img-id="${productId}"]`
    );
    const targetEl = findVisibleCartTarget();
    if (!sourceContainer || !targetEl) {
      popCartBadge();
      return;
    }

    const srcRect = sourceContainer.getBoundingClientRect();
    const dstRect = targetEl.getBoundingClientRect();
    if (srcRect.width <= 0 || dstRect.width <= 0) {
      popCartBadge();
      return;
    }

    const imgEl = sourceContainer.querySelector("img");
    const clone = document.createElement(imgEl ? "img" : "div");
    if (imgEl && imgEl.src) {
      clone.src = imgEl.src;
      clone.alt = "";
    } else {
      clone.style.background = "#e6edf8";
    }

    const startSize = Math.min(80, Math.max(60, srcRect.width * 0.45));
    const startX = srcRect.left + srcRect.width / 2 - startSize / 2;
    const startY = srcRect.top + srcRect.height / 2 - startSize / 2;

    const endX = dstRect.left + dstRect.width / 2 - startSize / 2;
    const endY = dstRect.top + dstRect.height / 2 - startSize / 2;

    const dx = endX - startX;
    const dy = endY - startY;
    const arcLift = Math.min(-42, -Math.abs(dy) * 0.25 - 32);

    clone.style.position = "fixed";
    clone.style.left = `${startX}px`;
    clone.style.top = `${startY}px`;
    clone.style.width = `${startSize}px`;
    clone.style.height = `${startSize}px`;
    clone.style.objectFit = "contain";
    clone.style.backgroundColor = "#ffffff";
    clone.style.borderRadius = "12px";
    clone.style.border = "1px solid #dbe1ea";
    clone.style.boxShadow = "0 10px 24px rgba(15, 31, 58, 0.22)";
    clone.style.pointerEvents = "none";
    clone.style.zIndex = "9999";
    clone.style.willChange = "transform, opacity";

    document.body.appendChild(clone);

    const anim = clone.animate(
      [
        {
          transform: "translate3d(0px, 0px, 0) scale(1)",
          opacity: 0.96,
        },
        {
          transform: `translate3d(${dx * 0.52}px, ${dy * 0.42 + arcLift}px, 0) scale(0.58)`,
          opacity: 0.9,
          offset: 0.48,
        },
        {
          transform: `translate3d(${dx}px, ${dy}px, 0) scale(0.22)`,
          opacity: 0.2,
        },
      ],
      {
        duration: DURATION_MS,
        easing: "cubic-bezier(0.22, 1, 0.36, 1)",
        fill: "forwards",
      }
    );

    const cleanup = () => {
      if (clone.parentNode) {
        clone.parentNode.removeChild(clone);
      }
      popCartBadge();
    };

    anim.onfinish = cleanup;
    anim.oncancel = cleanup;
  };
})();
