import { useEffect, useRef, forwardRef, useImperativeHandle } from "react";

const SCRIPT_SRC = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
const SITE_KEY = process.env.REACT_APP_TURNSTILE_SITE_KEY;

const loadScript = () => {
  return new Promise((resolve) => {
    if (window.turnstile) {
      return resolve();
    }
    const script = document.createElement("script");
    script.src = SCRIPT_SRC;
    script.async = true;
    script.addEventListener("load", () => resolve());
    document.head.appendChild(script);
  });
};

export const TurnstileWidget = forwardRef(function TurnstileWidget({ onToken }, ref) {
  const box = useRef(null);
  const id = useRef(null);

  useImperativeHandle(ref, () => ({
    reset: () => {
      if (window.turnstile && id.current !== null) {
        window.turnstile.reset(id.current);
      }
      onToken("");
    },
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
      if (window.turnstile && id.current !== null) {
        window.turnstile.remove(id.current);
      }
      id.current = null;
    };
  }, [onToken]);

  return <div ref={box} className="flex justify-center my-6 min-h-[65px]" data-testid="turnstile-widget" />;
});