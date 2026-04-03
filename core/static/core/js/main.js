document.addEventListener("DOMContentLoaded", () => {

  /* -------------------------------
     CSRF TOKEN HELPER (Django)
  -------------------------------- */
  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== "") {
      const cookies = document.cookie.split(";");
      for (let cookie of cookies) {
        cookie = cookie.trim();
        if (cookie.startsWith(name + "=")) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }

  const csrftoken = getCookie("csrftoken");

  /* -------------------------------
     LOAD SERVICES DROPDOWN
  -------------------------------- */
  fetch("/api/services/")
    .then(res => res.json())
    .then(data => {
      const select = document.getElementById("service");
      if (!select) return;

      select.innerHTML = '<option value="">Select Service</option>';

      data.forEach(service => {
        const opt = document.createElement("option");
        opt.value = service.id;
        opt.textContent = `${service.name} (${service.category})`;
        select.appendChild(opt);
      });
    })
    .catch(err => console.error("Service load failed", err));


  /* -------------------------------
     GENERIC LEAD FORM (if present)
  -------------------------------- */
  const leadForm = document.getElementById("leadForm");
  if (leadForm) {
    leadForm.addEventListener("submit", function (e) {
      e.preventDefault();

      fetch("/api/lead/create/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrftoken
        },
        body: JSON.stringify({
          full_name: document.getElementById("name").value.trim(),
          mobile: document.getElementById("mobile").value.trim(),
          city: document.getElementById("city").value.trim(),
          service_id: document.getElementById("service").value
        })
      })
        .then(res => res.json())
        .then(data => {
          alert(`Lead created successfully. ID: ${data.lead_id}`);
          leadForm.reset();
        })
        .catch(() => alert("Failed to submit lead"));
    });
  }


  /* -------------------------------
     LOAN APPLICATION FORM
  -------------------------------- */
  const loanForm = document.getElementById("loanForm");
  if (!loanForm) return;

  loanForm.addEventListener("submit", async function (e) {
    e.preventDefault();

    const messages = document.getElementById("form-messages");
    const submitBtn = loanForm.querySelector("button[type='submit']");

    messages.style.display = "none";
    messages.className = "form-messages";

    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const phone = document.getElementById("phone").value.trim();

    if (!name || !email || !phone) {
      messages.classList.add("error");
      messages.innerText = "Please fill in all required fields.";
      messages.style.display = "block";
      return;
    }

    submitBtn.classList.add("loading");
    submitBtn.innerText = "Submitting...";

    try {
      const response = await fetch("/api/lead/create/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrftoken
        },
        body: JSON.stringify({
          full_name: name,
          email: email,
          mobile: phone,
          service_type: "Loan Application"
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Submission failed");
      }

      messages.classList.add("success");
      messages.innerHTML = `
        Application submitted successfully.<br>
        Reference ID: <b>${data.lead_id}</b>
      `;
      messages.style.display = "block";

      loanForm.reset();

    } catch (err) {
      messages.classList.add("error");
      messages.innerText = err.message || "Something went wrong. Please try again.";
      messages.style.display = "block";
    } finally {
      submitBtn.classList.remove("loading");
      submitBtn.innerText = "Submit";
    }
  });

});
