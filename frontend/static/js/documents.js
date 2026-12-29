
document.addEventListener("DOMContentLoaded", () => {

    const documentList = document.getElementById("documentList");
    const documentLoading = document.getElementById("documentLoading");
    const emptyDocuments = document.getElementById("emptyDocuments");
    const documentMessage = document.getElementById("documentMessage");

    const token = localStorage.getItem("access_token");

    if (!token) {
        window.location.href = "/login";
        return;
    }

    loadDocuments();

    // Load all documents belonging to the logged-in user
    async function loadDocuments() {

        documentLoading.style.display = "block";
        documentList.innerHTML = "";
        emptyDocuments.style.display = "none";

        try {

            const response = await fetch("/api/v1/documents/", {
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            });

            if (!response.ok) {
                throw new Error("Unable to load documents.");
            }

            const documents = await response.json();

            documentLoading.style.display = "none";

            if (!documents || documents.length === 0) {
                emptyDocuments.style.display = "block";
                return;
            }

            documents.forEach(document => {
                renderDocument(document);
            });

        } catch (error) {

            documentLoading.style.display = "none";

            showMessage(error.message, "danger");

            console.error("Document loading error:", error);
        }
    }


    // Display one document row
    function renderDocument(document) {
console.log(document);
        const row = documentList.insertRow();

        const filenameCell = row.insertCell();
        const statusCell = row.insertCell();
        const uploadedCell = row.insertCell();
        const actionsCell = row.insertCell();

        filenameCell.innerHTML = `
            <div class="d-flex align-items-center">
                <i class="bi bi-file-earmark-pdf text-danger fs-4 me-2"></i>
                <span class="fw-medium"></span>
            </div>
        `;

        // Use textContent for filenames to avoid inserting untrusted HTML
        filenameCell.querySelector("span").textContent =
    document.title
        ? `${document.title} (${document.filename})`
        : document.filename;
        const status = document.status || "Unknown";

        statusCell.innerHTML = `
            <span class="badge bg-secondary"></span>
        `;

        statusCell.querySelector("span").textContent = status;

        uploadedCell.textContent = document.created_at
            ? new Date(document.created_at).toLocaleDateString()
            : "-";

        actionsCell.className = "text-end";

        actionsCell.innerHTML = `
            <a href="/chat?source=pdf&document_id=${encodeURIComponent(document.id)}"
               class="btn btn-sm btn-outline-primary me-2">
                <i class="bi bi-chat-dots me-1"></i>
                Search
            </a>

            <button class="btn btn-sm btn-outline-danger delete-document">
                <i class="bi bi-trash me-1"></i>
                Delete
            </button>
        `;

        actionsCell
            .querySelector(".delete-document")
            .addEventListener("click", () => {
                deleteDocument(document.id, document.filename);
            });
    }


    // Delete a document
    async function deleteDocument(documentId, filename) {

        const confirmed = confirm(
            `Are you sure you want to delete "${filename}"?`
        );

        if (!confirmed) {
            return;
        }

        try {

            const response = await fetch(
                `/api/v1/documents/${documentId}`,
                {
                    method: "DELETE",
                    headers: {
                        "Authorization": `Bearer ${token}`
                    }
                }
            );

            if (!response.ok) {
                throw new Error("Unable to delete document.");
            }

            showMessage("Document deleted successfully.", "success");

            // Reload the list after deletion
            loadDocuments();

        } catch (error) {

            showMessage(error.message, "danger");

            console.error("Document deletion error:", error);
        }
    }


    // Display success or error message
    function showMessage(message, type) {

        documentMessage.innerHTML = "";

        const alert = document.createElement("div");
        alert.className = `alert alert-${type}`;
        alert.textContent = message;

        documentMessage.appendChild(alert);
    }

});
