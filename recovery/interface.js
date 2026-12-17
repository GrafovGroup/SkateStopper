/* Browser controls for the recovered HTML. All destinations come from the saved header. */
(() => {
  "use strict";

  const french = document.documentElement.lang.startsWith("fr");
  const header = document.querySelector("header");
  const desktop = header?.querySelector("nav");
  const toggle = header?.querySelector('button[aria-label="Menu"]');

  // Native details/summary elements already work. The other FAQ layout uses
  // buttons sharing one open answer per list, with the first answer open.
  function expandAnswer(button, open) {
    const panel = button.nextElementSibling;
    button.setAttribute("aria-expanded", String(open));
    panel.inert = !open;
    panel.classList.toggle("grid-rows-[0fr]", !open);
    panel.classList.toggle("grid-rows-[1fr]", open);
    panel.classList.toggle("pb-6", open);
  }

  for (const [index, button] of document.querySelectorAll("main li > button[aria-expanded]").entries()) {
    const panel = button.nextElementSibling;
    const list = button.closest("ul");
    if (!panel || !list) continue;
    panel.id = "answer-" + (index + 1);
    button.setAttribute("aria-controls", panel.id);
    button.querySelector("span")?.setAttribute("aria-hidden", "true");

    expandAnswer(button, button.getAttribute("aria-expanded") === "true");
    button.addEventListener("click", () => {
      const previous = list.querySelector('li > button[aria-expanded="true"]');
      if (previous && previous !== button) expandAnswer(previous, false);
      expandAnswer(button, previous !== button);
    });
  }

  for (const table of document.querySelectorAll("article.prose table")) {
    table.tabIndex = 0;
  }

  if (!header || !desktop || !toggle) return;
  desktop.setAttribute("aria-label", french ? "Navigation principale" : "Main navigation");
  const phone = header.querySelector('a[href^="tel:"]');
  const quote = header.querySelector("a.btn-primary");
  const wide = window.matchMedia("(min-width: 64rem)");

  // A mouse can hover over a group. A button click pins it open until dismissed.
  let active = null;
  let pinned = false;
  function showMenu(button, pin = false) {
    active?.setAttribute("aria-expanded", "false");
    active = button;
    pinned = pin;
    active?.setAttribute("aria-expanded", "true");
  }

  for (const button of desktop.querySelectorAll("button[aria-controls]")) {
    const group = button.parentElement;
    const menu = document.getElementById(button.getAttribute("aria-controls"));
    const items = Array.from(menu.querySelectorAll("a"));
    menu.setAttribute("aria-label", button.getAttribute("aria-label"));
    button.setAttribute("aria-haspopup", "menu");
    group.removeAttribute("aria-haspopup");
    group.addEventListener("pointerenter", event => {
      if (event.pointerType === "mouse" && active !== button) showMenu(button);
    });
    group.addEventListener("pointerleave", () => {
      if (active === button && !pinned && !menu.contains(document.activeElement)) showMenu(null);
    });
    group.addEventListener("focusout", event => {
      if (active === button && !group.contains(event.relatedTarget)) showMenu(null);
    });
    button.addEventListener("click", () => {
      if (active === button && pinned) showMenu(null);
      else showMenu(button, true);
    });
    group.addEventListener("keydown", event => {
      const index = items.indexOf(event.target);
      if (event.key === "Escape" && active === button) {
        showMenu(null);
        button.focus();
      } else if (index >= 0 || event.target === button) {
        const positions = {
          ArrowDown: (index + 1) % items.length,
          ArrowUp: (index < 0 ? items.length : index) - 1,
          Home: 0,
          End: items.length - 1
        };
        if (!Object.hasOwn(positions, event.key)) return;
        event.preventDefault();
        showMenu(button, true);
        items[(positions[event.key] + items.length) % items.length].focus();
      }
    });
  }
  document.addEventListener("pointerdown", event => {
    if (active && !active.parentElement.contains(event.target)) showMenu(null);
  });

  function copyLink(source, classes, label = source.textContent.trim()) {
    const link = document.createElement("a");
    link.href = source.getAttribute("href");
    link.textContent = label;
    link.className = classes;
    return link;
  }

  // The captured mobile menu was rendered only when expanded. Derive its
  // localized labels, routes and language switch from the desktop links.
  const mobile = document.createElement("nav");
  mobile.id = "mobile-menu";
  mobile.hidden = true;
  mobile.setAttribute("aria-label", desktop.getAttribute("aria-label"));
  for (const link of desktop.querySelectorAll(":scope > div > a, :scope > a")) {
    mobile.append(copyLink(link, link.parentElement === desktop ? "language" : ""));
  }
  mobile.append(copyLink(quote, "btn btn-primary btn-pill"));
  header.append(mobile);
  toggle.setAttribute("aria-controls", mobile.id);
  toggle.setAttribute("aria-expanded", "false");

  function showMobile(open) {
    mobile.hidden = !open;
    toggle.setAttribute("aria-expanded", String(open));
    header.classList.toggle("menu-open", open);
    document.documentElement.classList.toggle("mobile-menu-open", open);
    if (open) {
      mobile.scrollTop = 0;
      mobile.firstElementChild.focus({ preventScroll: true });
    }
  }

  toggle.addEventListener("click", () => showMobile(mobile.hidden));
  mobile.addEventListener("click", event => {
    if (event.target.closest("a")) showMobile(false);
  });
  header.addEventListener("keydown", event => {
    if (mobile.hidden) return;
    if (event.key === "Escape") {
      showMobile(false);
      toggle.focus();
    } else if (event.key === "Tab") {
      const first = header.querySelector("a");
      const last = mobile.lastElementChild;
      if ((event.shiftKey && event.target === first) || (!event.shiftKey && event.target === last)) {
        event.preventDefault();
        (event.shiftKey ? last : first).focus();
      }
    }
  });
  function closeAll() {
    showMenu(null);
    showMobile(false);
  }
  wide.addEventListener("change", closeAll);
  window.addEventListener("pagehide", closeAll);

  const actions = document.createElement("div");
  actions.id = "mobile-contact";
  // The saved phone href already includes its country code.
  if (phone) actions.append(copyLink(phone, "phone"));
  actions.append(copyLink(quote, "quote", french ? "Obtenir un devis" : "Get a Quote"));
  document.body.append(actions);
  function updateScroll() {
    header.classList.toggle("scrolled", window.scrollY > 20);
    actions.hidden = window.scrollY <= 600;
  }
  window.addEventListener("scroll", updateScroll, { passive: true });
  window.addEventListener("pageshow", updateScroll);
  updateScroll();
})();
