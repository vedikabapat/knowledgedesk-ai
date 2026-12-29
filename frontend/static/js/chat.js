
document.addEventListener("DOMContentLoaded", async () => {
    const documentId = new URLSearchParams(window.location.search)
        .get("document_id");

    const token = localStorage.getItem("access_token");

    const pdfLoading = document.getElementById("pdfLoading");
    const pdfPages = document.getElementById("pdfPages");

    if (!documentId || !token) {
        pdfLoading.textContent = "Document ID or login token missing.";
        return;
    }

    // Configure PDF.js worker
    pdfjsLib.GlobalWorkerOptions.workerSrc =
        "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";

    try {
        // Fetch PDF with JWT authentication
        const response = await fetch(
            `/api/v1/documents/${documentId}/download`,
            {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        );

        if (!response.ok) {
            throw new Error("Unable to load PDF document.");
        }

        const pdfBlob = await response.blob();
        const pdfUrl = URL.createObjectURL(pdfBlob);

        const pdf = await pdfjsLib.getDocument(pdfUrl).promise;

        pdfLoading.style.display = "none";

        // Render PDF pages
        for (let pageNumber = 1; pageNumber <= pdf.numPages; pageNumber++) {
            const page = await pdf.getPage(pageNumber);

            const viewport = page.getViewport({ scale: 1.2 });

            const canvas = document.createElement("canvas");
            const context = canvas.getContext("2d");

            canvas.width = viewport.width;
            canvas.height = viewport.height;

            canvas.className = "pdf-page";
            canvas.id = 'pdf-page-'+pageNumber;
            pdfPages.appendChild(canvas);

            await page.render({
                canvasContext: context,
                viewport: viewport
            }).promise;
        }

    } catch (error) {
        console.error("PDF loading error:", error);
        pdfLoading.textContent = error.message;
    }
});
