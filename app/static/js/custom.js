// Loader
function showLoader(message = "Loading...") {
    document.getElementById("loader-text").textContent = message;
    document.getElementById("loader-overlay").style.display = "flex";
}

// SweetAlert2 confirmation for all Delete buttons
document.querySelectorAll(".delete-button").forEach((btn) => {
    btn.addEventListener("click", function (e) {
        e.preventDefault();
        const deleteUrl = this.getAttribute("href");
        const postTitle = this.getAttribute("data-title") || "this post";

        if (typeof Swal !== "undefined") {
            Swal.fire({
                title: "Are you sure?",
                text: `Do you really want to delete "${postTitle}"?`,
                icon: "warning",
                showCancelButton: true,
                confirmButtonColor: "#d33",
                cancelButtonColor: "#6c757d",
                confirmButtonText: "Yes, delete it!"
            }).then((result) => {
                if (result.isConfirmed) {
                    showLoader("Deleting...");
                    window.location.href = deleteUrl;
                }
            });
        } else if (confirm(`Do you really want to delete "${postTitle}"?`)) {
            showLoader("Deleting movie...");
            window.location.href = deleteUrl;
        }
    });
});

// Toast message disappear
setTimeout(() => {
    const container = document.getElementById('toast-container');
    if (container) {
            container.style.opacity = '0';
            setTimeout(() => container.remove(), 500);
        }
}, 4000); // Fades out after 4 seconds