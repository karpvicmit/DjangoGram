document.querySelectorAll(".toggle-password").forEach(item => {
    item.addEventListener("click", function () {
        let input = this.previousElementSibling;
        let icon = this.querySelector("i");

        if (input.type === "password") {
            input.type = "text";
            icon.classList.replace("bi-eye", "bi-eye-slash");
        } else {
            input.type = "password";
            icon.classList.replace("bi-eye-slash", "bi-eye");
        }
    });
});