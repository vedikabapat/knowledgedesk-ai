
document.addEventListener("DOMContentLoaded", () => {
    const questionInput = document.getElementById("questionInput");
    const askButton = document.getElementById("askQuestionBtn");
    const chatMessages = document.getElementById("chatMessages");
    const chatLoading = document.getElementById("chatLoading");

    const token = localStorage.getItem("access_token");

    if (!questionInput || !askButton) {
        return;
    }

    askButton.addEventListener("click", askQuestion);

    // Enter submits; Shift + Enter adds a new line.
    questionInput.addEventListener("keydown", (event) => {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            askQuestion();
        }
    });

    async function askQuestion() {
        const question = questionInput.value.trim();

        const documentId = new URLSearchParams(
            window.location.search
        ).get("document_id");

        if (!question) {
            alert("Please enter a question.");
            return;
        }

        if (question.length < 3) {
            alert("Question must contain at least 3 characters.");
            return;
        }

        if (!documentId || !Number.isInteger(Number(documentId))) {
            alert("Document ID is missing or invalid.");
            return;
        }

        if (!token) {
            window.location.href = "/login";
            return;
        }

        addMessage(question, "user");

        questionInput.value = "";
        askButton.disabled = true;
        chatLoading.style.display = "block";

        try {
            const response = await fetch("/api/v1/rag/ask", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },
                body: JSON.stringify({
                    question: question,
                    limit: 5,
                    document_id: parseInt(documentId, 10)
                })
            });

            if (!response.ok) {
                const error = await response.text();
                throw new Error(error);
            }

            const result = await response.json();

            // Display AI answer
            addMessage(result.answer, "assistant");

            // Display retrieved sources
            if (result.sources && result.sources.length > 0) {
                addSources(result);
            }

        } catch (error) {
            console.error("RAG API error:", error);

            addMessage(
                "Sorry, something went wrong: " + error.message,
                "error"
            );
        } finally {
            chatLoading.style.display = "none";
            askButton.disabled = false;
            questionInput.focus();
        }
    }

    function addMessage(message, type) {
        const messageDiv = document.createElement("div");
        messageDiv.className = `chat-message ${type}`;

        const text = document.createElement("div");
        text.className = "message-text";
        text.textContent = message;

        messageDiv.appendChild(text);
        chatMessages.appendChild(messageDiv);

        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function addSources(result) {
        const sourceDiv = document.createElement("div");
        sourceDiv.className = "chat-source-link";

        const heading = document.createElement("h6");
        heading.textContent = "Sources";
        sourceDiv.appendChild(heading);

        // Keep track of duplicate sources.
        const uniqueSources = new Set();

        result.sources.forEach((source) => {

            // VIDEO SOURCE
            if (
                source.source_type === "video" ||
                source.source_type === "video_url"
            ) {
                const startTime = source.start_time;

                const sourceKey = `${source.document_id}-${startTime}`;

                if (uniqueSources.has(sourceKey)) {
                    return;
                }

                uniqueSources.add(sourceKey);

                const link = document.createElement("a");

                link.href = source.video_url || "#";
                link.className = "d-block source-link mb-2";

                link.textContent =
                    `${source.filename} - ${source.timestamp_label || "Video reference"}`;

                link.dataset.sourceType = source.source_type;
                link.dataset.startTime = startTime ?? "";

                sourceDiv.appendChild(link);
            }

            // PDF / DOCUMENT SOURCE
            else {
                const pageNumber = source.page_number;

                const sourceKey = `${source.document_id}-${pageNumber}`;

                if (uniqueSources.has(sourceKey)) {
                    return;
                }

                uniqueSources.add(sourceKey);

                const link = document.createElement("a");

                link.dataset.pageNumber = pageNumber ?? "";
                link.href = source.page_url || "#";

                link.textContent = pageNumber
                    ? `${source.filename} - Page ${pageNumber}`
                    : source.filename;

                link.className = "d-block source-link mb-2";

                sourceDiv.appendChild(link);
            }
        });

        // Handle clicks on source links.
        sourceDiv.addEventListener("click", function(event) {
            const link = event.target.closest(".source-link");

            if (!link) return;

            // VIDEO TIMESTAMP CLICK
            if (link.dataset.sourceType === "video") {
                const startTime = Number(link.dataset.startTime);
                const videoPlayer = document.getElementById("videoPlayer");

                if (videoPlayer && Number.isFinite(startTime)) {
                    event.preventDefault();

                    videoPlayer.currentTime = startTime;
                    videoPlayer.play();
                }

                // For video_url (YouTube), allow the URL to open
                // at the timestamp in a new page.
                return;
            }

            if (link.dataset.sourceType === "video_url") {
                event.preventDefault();

                const videoPlayer = document.getElementById("youtubePlayer");

                const embedUrl = getYouTubeEmbedUrl(
                    link.href,
                    link.dataset.startTime
                );

                if (videoPlayer && embedUrl) {
                    videoPlayer.src = embedUrl;
                    videoPlayer.style.display = "block";
                }

                return;
            }

            // PDF PAGE CLICK
            event.preventDefault();

            const pageNumber = link.dataset.pageNumber;

            if (!pageNumber) return;

            const targetPage = document.getElementById(
                `pdf-page-${pageNumber}`
            );

            if (targetPage) {
                targetPage.scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });
            }
        });

        chatMessages.appendChild(sourceDiv);

        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
});

function getYouTubeEmbedUrl(videoUrl, startTime) {
    try {
        const url = new URL(videoUrl);

        let videoId = "";

        if (url.hostname.includes("youtu.be")) {
            videoId = url.pathname.substring(1);
        } else if (url.searchParams.has("v")) {
            videoId = url.searchParams.get("v");
        } else if (url.pathname.includes("/embed/")) {
            videoId = url.pathname.split("/embed/")[1];
        } else if (url.pathname.includes("/shorts/")) {
            videoId = url.pathname.split("/shorts/")[1];
        }

        if (!videoId) {
            console.error("Could not extract YouTube video ID");
            return null;
        }

        const start = Math.max(0, Math.floor(Number(startTime) || 0));

        return `https://www.youtube.com/embed/${videoId}?start=${start}&autoplay=1`;

    } catch (error) {
        console.error("Invalid YouTube URL:", error);
        return null;
    }
}