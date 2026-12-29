
document.addEventListener("DOMContentLoaded", () => {
    const fileInput = document.getElementById("documentFile");
    const browseButton = document.getElementById("browseFiles");
    const uploadArea = document.getElementById("uploadArea");

    const progress = document.getElementById("uploadProgress");
    const statusTitle = document.getElementById("uploadStatusTitle");
    const statusMessage = document.getElementById("uploadStatusMessage");

    const successMessage = document.getElementById("uploadSuccess");
    const errorMessage = document.getElementById("uploadError");

    const askButton = document.getElementById("askDocumentQuestions");

    let uploadedDocumentId = null;

    const token = localStorage.getItem("access_token");

    browseButton.addEventListener("click", () => {
        fileInput.click();
    });

    fileInput.addEventListener("change", () => {
        if (fileInput.files.length > 0) {
            uploadDocument(fileInput.files[0]);
        }
    });

    async function uploadDocument(file) {
        // Validate file
        if (file.type !== "application/pdf") {
            showError("Please select a valid PDF file.");
            return;
        }

        if (!token) {
            window.location.href = "/login";
            return;
        }

        hideMessages();
        progress.style.display = "block";
        uploadArea.style.display = "none";

        try {
            // 1. Upload document
            statusTitle.textContent = "Uploading document...";
            statusMessage.textContent = "Saving your PDF document.";
            const file_name = document.getElementById("file_name").value;
            console.log("File name:", file_name);
            const formData = new FormData();
            formData.append("file", file);
            formData.append("file_name", file_name)
            const uploadResponse = await fetch(
                "/api/v1/documents/upload",
                {
                    method: "POST",
                    headers: {
                        Authorization: `Bearer ${token}`
                    },
                    body: formData
                }
            );

            if (!uploadResponse.ok) {
                throw new Error(await uploadResponse.json());
            }

            const uploadResult = await uploadResponse.json();

            // 2. Process document
            uploadedDocumentId = uploadResult.id;

            statusTitle.textContent = "Processing document...";
            statusMessage.textContent =
                "Extracting text and generating embeddings. This may take a moment.";

            const processResponse = await fetch(
                '/api/v1/documents/'+uploadedDocumentId+'/process',
                {
                    method: "POST",
                    headers: {
                        Authorization: `Bearer ${token}`
                    }
                }
            );

            if (!processResponse.ok) {
                throw new Error(await processResponse.json());
            }

            // 3. Processing completed
            statusTitle.textContent = "Document processed successfully!";

            progress.style.display = "none";
            successMessage.style.display = "block";

        } catch (error) {
            console.error("Document upload error:", error);
            showError(error.message || "Something went wrong.");
        }
    }

    function showError(message) {
        progress.style.display = "none";
        uploadArea.style.display = "block";
        errorMessage.textContent = message;
        errorMessage.style.display = "block";
    }

    function hideMessages() {
        successMessage.style.display = "none";
        errorMessage.style.display = "none";
    }

    askButton.addEventListener("click", () => {
        if (uploadedDocumentId) {
            window.location.href =
                `/chat?document_id=${encodeURIComponent(uploadedDocumentId)}`;
        }
    });
});
