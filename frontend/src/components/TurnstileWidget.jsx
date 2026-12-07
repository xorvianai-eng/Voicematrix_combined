import { useEffect, useRef, forwardRef, useImperativeHandle } from "react";

const SCRIPT_SRC = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
const SITE_KEY = (process.env.REACT_APP_TURNSTILE_SITE_KEY || "").trim();

const loadScript = () =>
  new Promise((resolve) => {
    if (window.turnstile) return resolve();
    let s = document.querySelector(`script[src="${SCRIPT_SRC}"]`);
    if (!s) {
      s = document.createElement("script");
      s.src = SCRIPT_SRC;
      s.async = true;
      document.head.appendChild(s);
    }
    s.addEventListener("load", () => resolve());
  });

export const TurnstileWidget = forwardRef(function TurnstileWidget({ onToken }, ref) {
  const box = useRef(null);
  const id = useRef(null);

  useImperativeHandle(ref, () => ({
    reset: () => { if (window.turnstile && id.current !== null) window.turnstile.reset(id.current); onToken(""); },
  }));

  useEffect(() => {
    let cancelled = false;
    loadScript().then(() => {
      if (cancelled || !box.current || id.current !== null) return;
      id.current = window.turnstile.render(box.current, {
        sitekey: SITE_KEY,
        action: "free_scan",
        theme: "dark",
        callback: (t) => onToken(t),
        "expired-callback": () => onToken(""),
        "error-callback": () => onToken(""),
      });
    });
    return () => {
      cancelled = true;
      if (window.turnstile && id.current !== null) window.turnstile.remove(id.current);
      id.current = null;
    };
  }, [onToken]);

  return <div ref={box} className="flex justify-center my-6 min-h-[65px]" data-testid="turnstile-widget" />;
});
