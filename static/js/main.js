document.addEventListener("DOMContentLoaded", () => {
    // Bootstrap client-side validation styling
    const forms = document.querySelectorAll(".needs-validation");
    forms.forEach((form) => {
        form.addEventListener("submit", (event) => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add("was-validated");
        });
    });

    // Live character counter on contact message field
    const messageInput = document.getElementById("message");
    const counter = document.getElementById("message-counter");
    if (messageInput && counter) {
        const updateCounter = () => {
            counter.textContent = `${messageInput.value.length} / 2000`;
        };
        updateCounter();
        messageInput.addEventListener("input", updateCounter);
    }

    // Category filter buttons on the Projects page
    const filterButtons = document.querySelectorAll(".filter-btn");
    const projectItems = document.querySelectorAll(".project-item");
    if (filterButtons.length > 0 && projectItems.length > 0) {
        filterButtons.forEach((button) => {
            button.addEventListener("click", () => {
                const selected = button.getAttribute("data-filter");

                filterButtons.forEach((btn) => {
                    btn.classList.remove("btn-primary", "active");
                    btn.classList.add("btn-outline-primary");
                });
                button.classList.remove("btn-outline-primary");
                button.classList.add("btn-primary", "active");

                projectItems.forEach((item) => {
                    const category = item.getAttribute("data-category");
                    item.style.display = selected === "all" || category === selected ? "" : "none";
                });
            });
        });
    }
});
