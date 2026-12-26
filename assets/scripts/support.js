const form = document.querySelector("#support-form");
if (form) {
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (!form.reportValidity()) return;
    const data = new FormData(form);
    const subject = "[Kinest Website] " + data.get("topic");
    const body = [
      data.get("message").trim(),
      data.get("device").trim() && "Device / OS: " + data.get("device").trim()
    ].filter(Boolean).join("\n\n");
    window.location.href = "mailto:emreesrc@gmail.com?subject=" +
      encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
    document.querySelector("#support-status").textContent =
      "Email draft requested. Review and send it in your email app.";
  });
}
