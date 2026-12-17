/* Standalone quote controls for the offline copy. No framework, storage or delivery. */
(() => {
  "use strict";

  const french = document.documentElement.lang.toLowerCase().split("-")[0] === "fr";
  const text = french ? {
    required: "Veuillez remplir ce champ.",
    email: "Veuillez entrer une adresse courriel valide.",
    phone: "Veuillez entrer un numéro de téléphone valide.",
    message: "Veuillez écrire au moins 10 caractères.",
    notice: "Aperçu hors ligne. Utilisez des données fictives. Aucune demande ne sera envoyée.",
    offline: "Formulaire valide. Votre demande n’a pas été envoyée ni enregistrée."
  } : {
    required: "Please fill in this field.",
    email: "Please enter a valid email address.",
    phone: "Please enter a valid phone number.",
    message: "Please write at least 10 characters.",
    notice: "Offline preview. Use test data only. No quote requests will be sent.",
    offline: "Form validated. Your request was not sent or saved."
  };

  // The captured hero buttons use English data-hq-surface keys in both languages.
  // Keep these pairs in the order of the six options in archive/content/quote-form.json.
  const products = [
    ["skate-stoppers", "bloque-skate"],
    ["skateboard-deterrents-for-ledges", "dissuasifs-skateboard-pour-rebords"],
    ["skateboard-deterrents-for-handrails", "dissuasifs-skateboard-pour-mains-courantes"],
    ["skateboard-deterrents-for-benches", "dissuasifs-skateboard-pour-bancs"],
    ["skateboard-deterrents-for-concrete", "dissuasifs-skateboard-pour-beton"],
    ["skateboard-deterrents-for-sidewalks", "dissuasifs-skateboard-pour-trottoirs"]
  ];
  const slug = pair => pair[french ? 1 : 0];

  function bindPicker(picker) {
    const link = picker.querySelector('[data-cta-id="hero-quote-continue"]');
    const contact = link.getAttribute("href");
    const buttons = picker.querySelectorAll("[data-hq-surface]");
    for (const button of buttons) {
      const product = products.find(pair => pair[0] === button.dataset.hqSurface);
      if (!product) continue;
      button.addEventListener("click", () => {
        const select = button.getAttribute("aria-pressed") !== "true";
        for (const chip of buttons) {
          chip.setAttribute("aria-pressed", String(select && chip === button));
        }
        link.setAttribute("href", select ? contact + "?service=" + slug(product) : contact);
      });
    }
  }

  function preselect(select) {
    const query = (new URLSearchParams(location.search).get("service") || "").trim();
    if (!query) return;
    const options = Array.from(select.options).filter(option => option.value);
    const match = options.find((option, index) =>
      (products[index] && slug(products[index]) === query) ||
      option.value.toLowerCase() === query.toLowerCase()
    );
    if (match) select.value = match.value;
  }

  function validPhone(value) {
    const number = value.trim();
    if (!number) return true;
    const digits = number.replace(/\D/g, "");
    if (number.startsWith("+")) return digits.length >= 8 && digits.length <= 15;
    return digits.length === 10 || (digits.length === 11 && digits.startsWith("1"));
  }

  function fieldError(field) {
    if (field.name === "phone") return validPhone(field.value) ? "" : text.phone;
    const validity = field.validity;
    if (validity.valueMissing) return text.required;
    if (validity.typeMismatch) return text.email;
    if (validity.tooShort || (field.minLength > 0 && field.value.length < field.minLength)) {
      return text.message;
    }
    return validity.valid ? "" : text.required;
  }

  function showError(field, message) {
    const id = field.id + "-error";
    let error = document.getElementById(id);
    if (!message) {
      if (error) error.remove();
      field.removeAttribute("aria-invalid");
      field.removeAttribute("aria-describedby");
      return;
    }
    if (!error) {
      error = document.createElement("p");
      error.id = id;
      error.className = "text-red-500 text-sm mt-2";
      error.setAttribute("role", "alert");
      field.after(error);
    }
    if (error.textContent !== message) error.textContent = message;
    field.setAttribute("aria-invalid", "true");
    field.setAttribute("aria-describedby", id);
  }

  function bindForm(form) {
    form.noValidate = true;
    form.autocomplete = "off";
    const fields = ["name", "email", "phone", "city", "message"].map(name =>
      form.elements.namedItem(name)
    );
    const note = document.createElement("p");
    note.id = "cf-offline";
    note.className = "text-sm text-[var(--text)]";
    note.setAttribute("role", "status");
    note.setAttribute("aria-atomic", "true");
    note.textContent = text.notice;

    form.addEventListener("submit", event => {
      event.preventDefault();
      let firstInvalid;
      for (const field of fields) {
        const error = fieldError(field);
        showError(field, error);
        if (error && !firstInvalid) firstInvalid = field;
      }
      note.textContent = firstInvalid ? text.notice : text.offline;
      if (firstInvalid) firstInvalid.focus();
    });

    const submit = form.querySelector('[type="submit"]');
    submit.before(note);
    submit.setAttribute("aria-describedby", note.id);
    form.setAttribute("aria-describedby", note.id);
    preselect(form.elements.namedItem("service"));
    for (const field of fields) {
      field.autocomplete = "off";
      field.addEventListener("blur", () => {
        if (field.name !== "phone" && field.value) showError(field, fieldError(field));
      });
      field.addEventListener("input", () => {
        if (field.hasAttribute("aria-invalid")) {
          showError(field, field.name === "phone" ? "" : fieldError(field));
        }
      });
    }
    form.addEventListener("input", () => {
      if (note.textContent !== text.notice) note.textContent = text.notice;
    });
  }

  const service = document.getElementById("cf-service");
  if (service && service.form) bindForm(service.form);
  document.querySelectorAll("[data-hq-root]").forEach(bindPicker);
})();
