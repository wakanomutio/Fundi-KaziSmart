// ===============================
// Fundi KaziSmart Main JS
// ===============================

// Page loaded
document.addEventListener("DOMContentLoaded", function () {

    // ===============================
    // 1. Auto dismiss alerts
    // ===============================
    setTimeout(() => {
        document.querySelectorAll(".alert").forEach(alert => {
            alert.style.transition = "opacity 0.5s ease";
            alert.style.opacity = "0";
            setTimeout(() => alert.remove(), 500);
        });
    }, 4000);


    // ===============================
    // 2. Button loading state
    // ===============================
    document.querySelectorAll("form").forEach(form => {
        form.addEventListener("submit", function () {
            const btn = form.querySelector("button[type='submit']");
            if (btn) {
                btn.disabled = true;
                btn.innerHTML = "Processing...";
            }
        });
    });


    // ===============================
    // 3. Smooth scroll
    // ===============================
    document.querySelectorAll("a[href^='#']").forEach(anchor => {
        anchor.addEventListener("click", function (e) {
            const target = document.querySelector(this.getAttribute("href"));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: "smooth" });
            }
        });
    });


    // ===============================
    // 4. Highlight active navbar link
    // ===============================
    const currentPath = window.location.pathname;
    document.querySelectorAll(".nav-link").forEach(link => {
        if (link.getAttribute("href") === currentPath) {
            link.classList.add("active");
        }
    });


    // ===============================
    // 5. Confirm delete actions
    // ===============================
    document.querySelectorAll(".btn-delete").forEach(btn => {
        btn.addEventListener("click", function (e) {
            if (!confirm("Are you sure you want to delete this item?")) {
                e.preventDefault();
            }
        });
    });


    // ===============================
    // 6. Preview image before upload
    // ===============================
    const fileInputs = document.querySelectorAll("input[type='file']");
    fileInputs.forEach(input => {
        input.addEventListener("change", function () {
            const file = this.files[0];
            if (!file) return;

            const preview = document.createElement("img");
            preview.style.maxWidth = "100%";
            preview.style.marginTop = "10px";
            preview.classList.add("rounded");

            preview.src = URL.createObjectURL(file);

            // remove previous preview
            const existing = this.parentElement.querySelector("img");
            if (existing) existing.remove();

            this.parentElement.appendChild(preview);
        });
    });


    // ===============================
    // 7. Simple toast notification
    // ===============================
    window.showToast = function (message) {
        const toast = document.createElement("div");
        toast.innerText = message;

        toast.style.position = "fixed";
        toast.style.bottom = "20px";
        toast.style.right = "20px";
        toast.style.background = "#0d6efd";
        toast.style.color = "#fff";
        toast.style.padding = "10px 15px";
        toast.style.borderRadius = "8px";
        toast.style.boxShadow = "0 5px 15px rgba(0,0,0,0.2)";
        toast.style.zIndex = "9999";

        document.body.appendChild(toast);

        setTimeout(() => {
            toast.remove();
        }, 3000);
    };


    // ===============================
    // 8. Input focus effect
    // ===============================
    document.querySelectorAll(".form-control, .form-select").forEach(input => {
        input.addEventListener("focus", () => {
            input.parentElement.classList.add("focused");
        });
        input.addEventListener("blur", () => {
            input.parentElement.classList.remove("focused");
        });
    });

});