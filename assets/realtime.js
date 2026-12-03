/* Phase 5: SSE Real-Time Stock Sync client + "/" search keyboard shortcut */
(function () {
  const BASE_BACKOFF_MS = 1000;
  const MAX_BACKOFF_MS = 30000;
  const POLL_FALLBACK_MS = 12000;

  let es = null;
  let activeToken = "";
  let backoffMs = BASE_BACKOFF_MS;
  let reconnectTimer = null;
  let pollTimer = null;
  let isClosing = false;

  function setStatusIndicator(statusText) {
    const dot = document.getElementById("sc-live-dot");
    const label = document.getElementById("sc-live-label");
    if (label) label.textContent = statusText;
    if (dot) {
      if (statusText === "Live") {
        dot.style.backgroundColor = "#1f7a58";
      } else if (statusText === "Polling") {
        dot.style.backgroundColor = "#0d7490";
      } else {
        dot.style.backgroundColor = "#b45309";
      }
    }
  }

  function triggerSync(payloadStr) {
    const btn = document.getElementById("sc-realtime-sync-btn");
    if (btn) {
      btn.setAttribute("data-payload", payloadStr || "");
      btn.click();
    }
  }

  function startPollingFallback() {
    if (pollTimer) return;
    setStatusIndicator("Polling");
    pollTimer = window.setInterval(() => {
      triggerSync("");
    }, POLL_FALLBACK_MS);
  }

  function stopPollingFallback() {
    if (pollTimer) {
      window.clearInterval(pollTimer);
      pollTimer = null;
    }
  }

  function connect(token) {
    if (!token || isClosing) return;
    if (es && activeToken === token && es.readyState !== EventSource.CLOSED) {
      return;
    }
    disconnect(false);
    activeToken = token;
    isClosing = false;

    if (typeof EventSource === "undefined") {
      startPollingFallback();
      return;
    }

    const url = `/api/events/products?token=${encodeURIComponent(token)}`;
    es = new EventSource(url);

    es.addEventListener("connected", () => {
      const wasReconnect = backoffMs > BASE_BACKOFF_MS;
      backoffMs = BASE_BACKOFF_MS;
      stopPollingFallback();
      setStatusIndicator("Live");
      if (wasReconnect) {
        triggerSync("");
      }
    });

    const handleUpdate = (e) => {
      triggerSync(e.data || "");
      try {
        const data = JSON.parse(e.data || "{}");
        if (data.productId) {
          const card = document.querySelector(
            `[data-product-card-id="${data.productId}"]`
          );
          if (card) {
            card.classList.remove("sc-card-flash");
            void card.offsetWidth;
            card.classList.add("sc-card-flash");
          }
        }
      } catch (_) {}
    };

    es.addEventListener("product:updated", handleUpdate);
    es.addEventListener("stock:updated", handleUpdate);

    es.onerror = () => {
      if (es) {
        es.close();
        es = null;
      }
      if (isClosing) return;
      setStatusIndicator("Reconnecting...");
      startPollingFallback();
      if (!reconnectTimer) {
        const wait = backoffMs;
        backoffMs = Math.min(MAX_BACKOFF_MS, backoffMs * 2);
        reconnectTimer = window.setTimeout(() => {
          reconnectTimer = null;
          connect(activeToken);
        }, wait);
      }
    };
  }

  function disconnect(markClosing = true) {
    isClosing = markClosing;
    if (reconnectTimer) {
      window.clearTimeout(reconnectTimer);
      reconnectTimer = null;
    }
    stopPollingFallback();
    if (es) {
      es.close();
      es = null;
    }
  }

  window.shopcartRealtime = {
    connect,
    disconnect,
  };

  window.addEventListener("beforeunload", () => disconnect(true));

  // "/" keyboard shortcut to focus storefront search
  document.addEventListener("keydown", (e) => {
    if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey) return;
    const tag = (document.activeElement && document.activeElement.tagName) || "";
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
    const searchInput = document.getElementById("sc-search-input");
    if (searchInput) {
      e.preventDefault();
      searchInput.focus();
    }
  });
})();
