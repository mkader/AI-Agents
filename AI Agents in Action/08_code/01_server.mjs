import express from "express";
import dotenv from "dotenv";

dotenv.config();

const app = express();
app.use(express.static("public"));
app.use(express.json());

const endpoint = process.env.AZURE_OPENAI_ENDPOINT_LLM?.replace(/\/+$/, "");
const apiKey = process.env.AZURE_OPENAI_API_KEY;
const deployment = process.env.AZURE_OPENAI_REALTIME_DEPLOYMENT || "gpt-realtime-2.1-mini";

if (!endpoint || !apiKey) {
    throw new Error("Set AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY in .env");
}

const allowedVoices = new Set(["alloy", "verse", "coral"]);

app.post("/api/realtime-token", async (req, res) => {
    try {
        const voice = allowedVoices.has(req.body?.voice) ? req.body.voice : "alloy";
        const realtimeBase = `${endpoint}/openai/v1/realtime`;

        const response = await fetch(`${realtimeBase}/client_secrets`, {
            method: "POST",
            headers: {
                "api-key": apiKey,
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                session: {
                    type: "realtime",
                    model: deployment,
                    instructions: "You are a helpful, concise voice assistant. Speak naturally and keep replies brief unless asked for detail.",
                    audio: {
                        input: {
                            transcription: { model: "gpt-4o-mini-transcribe" },
                            turn_detection: {
                                type: "semantic_vad",
                                eagerness: "medium",
                                create_response: true,
                                interrupt_response: true
                            }
                        },
                        output: {
                            voice
                        }
                    }
                }
            })
        });

        const data = await response.json();
        if (!response.ok) {
            console.error("Azure client secret error:", data);
            return res.status(response.status).json({
                error: data.error?.message || "Azure could not create a Realtime client secret."
            });
        }

        if (!data.value) {
            return res.status(502).json({ error: "Azure response did not include a client secret." });
        }

        res.set("Cache-Control", "no-store").json({
            token: data.value,
            callsUrl: `${realtimeBase}/calls`
        });
    } catch (error) {
        console.error(error);
        res.status(500).json({ error: "Unable to create Azure Realtime session." });
    }
});

app.post("/api/realtime-token-only", async (req, res) => {
    try {
        const requestedModel = req.body?.model;
        if (requestedModel && requestedModel !== deployment) {
            return res.status(400).json({ error: "The requested model does not match the configured Azure deployment." });
        }

        const voice = allowedVoices.has(req.body?.voice) ? req.body.voice : "alloy";
        const realtimeBase = `${endpoint}/openai/v1/realtime`;

        const response = await fetch(`${realtimeBase}/client_secrets`, {
            method: "POST",
            headers: {
                "api-key": apiKey,
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                session: {
                    type: "realtime",
                    model: deployment,
                }
            })
        });

        const data = await response.json();
        if (!response.ok) {
            console.error("Azure client secret error:", data);
            return res.status(response.status).json({
                error: data.error?.message || "Azure could not create a Realtime client secret."
            });
        }

        if (!data.value) {
            return res.status(502).json({ error: "Azure response did not include a client secret." });
        }

        res.set("Cache-Control", "no-store").json({
            token: data.value,
            model: deployment,
            callsUrl: `${realtimeBase}/calls`
        });
    } catch (error) {
        console.error(error);
        res.status(500).json({ error: "Unable to create Azure Realtime session." });
    }
});

app.post("/api/realtime-token-only-mcp", async (req, res) => {
    try {
        const requestedModel = req.body?.model;
        if (requestedModel && requestedModel !== deployment) {
            return res.status(400).json({ error: "The requested model does not match the configured Azure deployment." });
        }

        const voice = allowedVoices.has(req.body?.voice) ? req.body.voice : "alloy";
        const realtimeBase = `${endpoint}/openai/v1/realtime`;

        const response = await fetch(`${realtimeBase}/client_secrets`, {
            method: "POST",
            headers: {
                "api-key": apiKey,
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                session: {
                    type: "realtime",
                    model: deployment,
                    instructions: `
                        You are a helpful coding assistant.

                        You have access to the OpenAI Codex GitHub repository
                        through the Codex MCP server.

                        When the user asks about Codex, its source code,
                        documentation, or architecture, use the MCP tools
                        to retrieve information before answering.

                        Base your answers on actual MCP tool results.
                    `,

                    tools: [
                        {
                            type: "mcp",
                            server_label: "codex",
                            server_url: "https://gitmcp.io/openai/codex",
                            require_approval: "never",
                            allowed_tools: [
                                "fetch_codex_documentation",
                                "search_codex_documentation",
                                "search_codex_code",
                                "fetch_generic_url_content"
                            ],
                        }
                    ],
                    // Force this specific MCP tool for testing
                    tool_choice: "auto"
                }
            })
        });

        const data = await response.json();
        if (!response.ok) {
            console.error("Azure client secret error:", data);
            return res.status(response.status).json({
                error: data.error?.message || "Azure could not create a Realtime client secret."
            });
        }

        if (!data.value) {
            return res.status(502).json({ error: "Azure response did not include a client secret." });
        }

        res.set("Cache-Control", "no-store").json({
            token: data.value,
            model: deployment,
            callsUrl: `${realtimeBase}/calls`
        });
    } catch (error) {
        console.error(error);
        res.status(500).json({ error: "Unable to create Azure Realtime session." });
    }
});

app.listen(process.env.PORT || 3000, () => {
    console.log(`Server listening on http://localhost:${process.env.PORT || 3000}`);
});
