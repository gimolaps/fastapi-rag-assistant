async function readResponse(response) {
    try {
        return await response.json();
    } catch {
        return {
            detail: `HTTP ${response.status}`
        };
    }
}


function getErrorDetail(data) {
    if (!data) {
        return "Unknown error";
    }

    if (typeof data.detail === "string") {
        return data.detail;
    }

    if (data.detail) {
        return JSON.stringify(data.detail);
    }

    return "Unknown error";
}



const chatForm = document.getElementById("chat-form");

if (chatForm) {
    chatForm.addEventListener("submit", handleChat);

    document.getElementById("collection_name")
        .addEventListener("change", function () {
            loadProblemTypes(this.value).catch(error => {
                showChatError(error.message);
            });
        });

    loadCollections().catch(error => {
        showChatError(error.message);
    });
}


async function handleChat(event) {
    event.preventDefault();

    const questionInput = document.getElementById("question");
    const problemTypeInput = document.getElementById("problem_type");
    const accessLevelInput = document.getElementById("access_level");
    const collectionNameInput = document.getElementById("collection_name");
    const topKInput = document.getElementById("top_k");

    const button = document.getElementById("chat-button");

    const statusMessage = document.getElementById(
        "chat-status-message"
    );

    const resultSection = document.getElementById(
        "chat-result"
    );


    const payload = {
        question: questionInput.value.trim(),
        problem_type: problemTypeInput.value.trim(),
        access_level: accessLevelInput.value.trim(),
        collection_name: collectionNameInput.value.trim(),
        top_k: Number(topKInput.value)
    };


    if (!payload.question) {
        showChatError("Question is required.");
        return;
    }


    button.disabled = true;
    button.textContent = "Searching...";

    statusMessage.textContent =
        "Searching knowledge base...";

    statusMessage.className =
        "status-message";

    resultSection.hidden = true;


    try {
        const response = await fetch(
            "/chat/ask-rag",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(payload)
            }
        );


        const data = await readResponse(response);


        if (!response.ok) {
            throw new Error(
                `Request failed: ${getErrorDetail(data)}`
            );
        }


        showChatResult(data);

    } catch (error) {
        showChatError(error.message);

    } finally {
        button.disabled = false;
        button.textContent = "Ask Question";
    }
}


function showChatResult(data) {
    const statusMessage = document.getElementById(
        "chat-status-message"
    );

    const resultSection = document.getElementById(
        "chat-result"
    );

    const answerInfo = document.getElementById(
        "answer-info"
    );

    const answerContent = document.getElementById(
        "answer-content"
    );

    const fallbackInfo = document.getElementById(
        "fallback-info"
    );

    const sourcesSection = document.getElementById(
        "sources-section"
    );

    const sourcesContent = document.getElementById(
        "sources-content"
    );


    /*
    Clear old result
    */

    answerInfo.innerHTML = "";
    answerContent.innerHTML = "";
    fallbackInfo.innerHTML = "";
    sourcesContent.innerHTML = "";

    fallbackInfo.hidden = true;
    sourcesSection.hidden = true;


    /*
    Basic result metadata
    */

    appendResultRow(
        answerInfo,
        "Status",
        data.status
    );

    appendResultRow(
        answerInfo,
        "Confidence",
        data.confidence
    );

    appendResultRow(
        answerInfo,
        "Used chunks",
        data.used_chunks
    );

    appendResultRow(
        answerInfo,
        "Selected problem type",
        data.selected_problem_type
    );

    appendResultRow(
        answerInfo,
        "Used problem type",
        data.used_problem_type ?? "-"
    );


    /*
    not_found
    */

    if (data.status === "not_found") {
        statusMessage.textContent =
            "No relevant information was found.";

        statusMessage.className =
            "status-message warning";


        const text = document.createElement("p");

        text.textContent =
            data.answer ||
            "No relevant information was found in the selected knowledge base.";

        answerContent.appendChild(text);


        if (data.message) {
            appendResultRow(
                answerContent,
                "Message",
                data.message
            );
        }


        resultSection.hidden = false;

        return;
    }


    /*
    answered_with_fallback
    */

    if (data.status === "answered_with_fallback") {
        fallbackInfo.hidden = false;

        fallbackInfo.className =
            "fallback-info warning";


        const title = document.createElement("h3");

        title.textContent =
            "Fallback search used";

        fallbackInfo.appendChild(title);


        appendResultRow(
            fallbackInfo,
            "Selected category",
            data.selected_problem_type
        );

        appendResultRow(
            fallbackInfo,
            "Used category",
            data.used_problem_type
        );


        if (data.message) {
            appendResultRow(
                fallbackInfo,
                "Message",
                data.message
            );
        }
    }


    /*
    Answer
    */

    const answerTitle = document.createElement("h3");

    answerTitle.textContent = "Answer";

    answerContent.appendChild(answerTitle);


    const answerText = document.createElement("p");

    answerText.textContent = data.answer;

    answerContent.appendChild(answerText);


    /*
    Sources
    */

    if (
        Array.isArray(data.sources) &&
        data.sources.length > 0
    ) {
        sourcesSection.hidden = false;


        for (const source of data.sources) {
            const sourceCard = createSourceCard(source);

            sourcesContent.appendChild(sourceCard);
        }
    }


    statusMessage.textContent =
        "Answer generated successfully.";

    statusMessage.className =
        "status-message success";


    resultSection.hidden = false;
}


function createSourceCard(source) {
    const card = document.createElement("div");

    card.className = "source-card";


    appendResultRow(
        card,
        "Chunk ID",
        source.chunk_id
    );


    let score = source.score;

    if (typeof score === "number") {
        score = score.toFixed(3);
    }


    appendResultRow(
        card,
        "Score",
        score
    );

    appendResultRow(
        card,
        "Source file",
        source.source_file
    );

    appendResultRow(
        card,
        "Problem type",
        source.problem_type
    );


    return card;
}


function appendResultRow(container, label, value) {
    const row = document.createElement("p");

    const strong = document.createElement("strong");

    strong.textContent = `${label}: `;


    row.appendChild(strong);

    row.appendChild(
        document.createTextNode(
            value ?? "-"
        )
    );


    container.appendChild(row);
}


function showChatError(message) {
    const statusMessage = document.getElementById(
        "chat-status-message"
    );

    const resultSection = document.getElementById(
        "chat-result"
    );


    statusMessage.textContent = message;

    statusMessage.className =
        "status-message error";


    resultSection.hidden = true;
}


const uploadForm = document.getElementById("upload-form");

if (uploadForm) {
    uploadForm.addEventListener("submit", handleUpload);
}


async function handleUpload(event) {
    event.preventDefault();

    const fileInput = document.getElementById("file");
    const documentTypeInput = document.getElementById("document_type");
    const problemTypeInput = document.getElementById("problem_type");
    const accessLevelInput = document.getElementById("access_level");
    const collectionNameInput = document.getElementById("collection_name");

    const button = document.getElementById("upload-button");
    const statusMessage = document.getElementById("status-message");
    const resultSection = document.getElementById("ingest-result");

    const file = fileInput.files[0];

    if (!file) {
        showUploadError("Please select a file.");
        return;
    }

    button.disabled = true;
    button.textContent = "Processing...";

    statusMessage.textContent = "Uploading document...";
    statusMessage.className = "status-message";

    resultSection.hidden = true;

    try {
        // STEP 1 — upload
        const formData = new FormData();
        formData.append("file", file);

        const uploadResponse = await fetch(
            "/documents/upload",
            {
                method: "POST",
                body: formData
            }
        );

        const uploadData = await readResponse(uploadResponse);

        if (!uploadResponse.ok) {
            throw new Error(
                `Upload failed: ${getErrorDetail(uploadData)}`
            );
        }

        if (!uploadData.file_path) {
            throw new Error(
                "Upload failed: backend did not return file_path"
            );
        }

        statusMessage.textContent =
            "Upload completed. Starting ingestion...";

        // STEP 2 — ingest
        const ingestPayload = {
            file_path: uploadData.file_path,
            document_type: documentTypeInput.value.trim(),
            problem_type: problemTypeInput.value.trim(),
            access_level: accessLevelInput.value.trim(),
            collection_name: collectionNameInput.value.trim()
        };

        const ingestResponse = await fetch(
            "/documents/ingest",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(ingestPayload)
            }
        );

        const ingestData = await readResponse(ingestResponse);

        if (!ingestResponse.ok) {
            throw new Error(
                `Ingestion failed: ${getErrorDetail(ingestData)}`
            );
        }

        statusMessage.textContent =
            "Document successfully uploaded and ingested.";

        statusMessage.className =
            "status-message success";

        showIngestResult(ingestData);

    } catch (error) {
        showUploadError(error.message);

    } finally {
        button.disabled = false;
        button.textContent = "Upload and Ingest";
    }
}


function showUploadError(message) {
    const statusMessage = document.getElementById(
        "status-message"
    );

    const resultSection = document.getElementById(
        "ingest-result"
    );

    statusMessage.textContent = message;
    statusMessage.className = "status-message error";

    resultSection.hidden = true;
}


function showIngestResult(data) {
    const resultSection = document.getElementById(
        "ingest-result"
    );

    const resultContent = document.getElementById(
        "result-content"
    );

    resultContent.innerHTML = "";

    const fields = [
        ["Filename", data.filename],
        ["Document type", data.document_type],
        ["Problem type", data.problem_type],
        ["Access level", data.access_level],
        ["Chunks created", data.chunks_created],
        ["Chunks indexed", data.chunks_indexed],
        ["Embedding model", data.embedding_model],
        ["Embedding size", data.embedding_size],
        ["Collection name", data.collection_name],
        ["Status", data.status]
    ];

    for (const [label, value] of fields) {
        appendResultRow(
            resultContent,
            label,
            value
        );
    }

    resultSection.hidden = false;
}

async function loadCollections() {
    const response = await fetch("/documents/collections");
    const data = await readResponse(response);

    if (!response.ok) {
        throw new Error(getErrorDetail(data));
    }

    const select = document.getElementById("collection_name");

    select.replaceChildren(
        new Option("Select collection", "")
    );

    for (const collection of data.collections) {
        select.add(new Option(collection, collection));
    }
}

async function loadProblemTypes(collectionName) {
    const select = document.getElementById("problem_type");

    select.replaceChildren(
        new Option("Select problem type", "")
    );

    select.disabled = true;

    if (!collectionName) {
        return;
    }

    const response = await fetch(
        `/documents/problem-types?collection_name=${encodeURIComponent(collectionName)}`
    );

    const data = await readResponse(response);

    if (!response.ok) {
        throw new Error(getErrorDetail(data));
    }

    if (document.getElementById("collection_name").value !== collectionName) {
        return;
    }

    for (const problemType of data.problem_types) {
        select.add(new Option(problemType, problemType));
    }

    select.disabled = false;
}