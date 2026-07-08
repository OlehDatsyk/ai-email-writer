/**
 * script.js
 * Frontend logic for the AI Email Writer.
 * Handles: form submission, tone selection, dark mode, copy-to-clipboard,
 * and rendering the structured response returned by /api/generate.
 */

(function () {
  "use strict";

  // ---------------------------------------------------------------------
  // Element references
  // ---------------------------------------------------------------------
  const form = document.getElementById("emailForm");
  const emailTypeSelect = document.getElementById("emailType");
  const customPromptGroup = document.getElementById("customPromptGroup");
  const customPromptInput = document.getElementById("customPrompt");

  const toneGrid = document.getElementById("toneGrid");
  const toneInput = document.getElementById("tone");

  const temperatureSlider = document.getElementById("temperature");
  const temperatureValueLabel = document.getElementById("temperatureValue");

  const generateBtn = document.getElementById("generateBtn");
  const generateBtnText = document.getElementById("generateBtnText");
  const generateSpinner = document.getElementById("generateSpinner");
  const errorMessage = document.getElementById("errorMessage");

  const emptyState = document.getElementById("emptyState");
  const resultContent = document.getElementById("resultContent");
  const subjectBox = document.getElementById("subjectBox");
  const fullEmailBox = document.getElementById("fullEmailBox");
  const toneBadge = document.getElementById("toneBadge");
  const typeBadge = document.getElementById("typeBadge");

  const copyBtn = document.getElementById("copyBtn");
  const copyBtnText = document.getElementById("copyBtnText");

  const darkModeToggle = document.getElementById("darkModeToggle");
  const darkModeIcon = document.getElementById("darkModeIcon");

  // ---------------------------------------------------------------------
  // Dark mode
  // ---------------------------------------------------------------------
  function applyDarkModePreference() {
    const stored = localStorage.getItem("aiEmailWriter.darkMode");
    const prefersDark =
      stored === "true" ||
      (stored === null && window.matchMedia("(prefers-color-scheme: dark)").matches);

    document.body.classList.toggle("dark-mode", prefersDark);
    darkModeIcon.textContent = prefersDark ? "☀️" : "🌙";
  }

  darkModeToggle.addEventListener("click", () => {
    const isDark = document.body.classList.toggle("dark-mode");
    darkModeIcon.textContent = isDark ? "☀️" : "🌙";
    localStorage.setItem("aiEmailWriter.darkMode", String(isDark));
  });

  applyDarkModePreference();

  // ---------------------------------------------------------------------
  // Email type -> show/hide custom prompt field
  // ---------------------------------------------------------------------
  function syncCustomPromptVisibility() {
    const isCustom = emailTypeSelect.value === "custom";
    customPromptGroup.hidden = !isCustom;
    customPromptInput.required = isCustom;
  }

  emailTypeSelect.addEventListener("change", syncCustomPromptVisibility);
  syncCustomPromptVisibility();

  // ---------------------------------------------------------------------
  // Tone selector buttons
  // ---------------------------------------------------------------------
  toneGrid.addEventListener("click", (event) => {
    const button = event.target.closest(".tone-btn");
    if (!button) return;

    toneGrid.querySelectorAll(".tone-btn").forEach((btn) => btn.classList.remove("active"));
    button.classList.add("active");
    toneInput.value = button.dataset.tone;
  });

  // ---------------------------------------------------------------------
  // Temperature slider label
  // ---------------------------------------------------------------------
  temperatureSlider.addEventListener("input", () => {
    temperatureValueLabel.textContent = parseFloat(temperatureSlider.value).toFixed(1);
  });

  // ---------------------------------------------------------------------
  // Helpers
  // ---------------------------------------------------------------------
  function showError(message) {
    errorMessage.textContent = message;
    errorMessage.hidden = false;
  }

  function clearError() {
    errorMessage.hidden = true;
    errorMessage.textContent = "";
  }

  function setLoading(isLoading) {
    generateBtn.disabled = isLoading;
    generateSpinner.hidden = !isLoading;
    generateBtnText.textContent = isLoading ? "Generating..." : "Generate email";
  }

  function humanize(label) {
    return label.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
  }

  function renderResult(data) {
    subjectBox.textContent = data.subject || "";
    fullEmailBox.textContent = data.full_email || "";
    toneBadge.textContent = humanize(data.tone_used || "");
    typeBadge.textContent = humanize(data.email_type_used || "");

    emptyState.hidden = true;
    resultContent.hidden = false;
    copyBtn.hidden = false;
  }

  // ---------------------------------------------------------------------
  // Copy to clipboard
  // ---------------------------------------------------------------------
  copyBtn.addEventListener("click", async () => {
    const textToCopy = fullEmailBox.textContent || "";
    try {
      await navigator.clipboard.writeText(textToCopy);
      copyBtnText.textContent = "Copied!";
      setTimeout(() => {
        copyBtnText.textContent = "Copy";
      }, 1800);
    } catch (err) {
      console.error("Clipboard copy failed:", err);
      showError("Could not copy to clipboard. Please copy the text manually.");
    }
  });

  // ---------------------------------------------------------------------
  // Form submission
  // ---------------------------------------------------------------------
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearError();

    const payload = {
      email_type: emailTypeSelect.value,
      tone: toneInput.value,
      recipient_name: document.getElementById("recipientName").value.trim(),
      sender_name: document.getElementById("senderName").value.trim(),
      key_points: document.getElementById("keyPoints").value.trim(),
      custom_prompt: customPromptInput.value.trim(),
      temperature: parseFloat(temperatureSlider.value),
    };

    if (payload.email_type === "custom" && !payload.custom_prompt) {
      showError("Please enter custom instructions for a custom email.");
      return;
    }

    setLoading(true);

    try {
      const response = await fetch("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      const result = await response.json();

      if (!response.ok || !result.success) {
        throw new Error(result.error || "Failed to generate email.");
      }

      renderResult(result.data);
    } catch (err) {
      console.error("Email generation failed:", err);
      showError(err.message || "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  });
})();
